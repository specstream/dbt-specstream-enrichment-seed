import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT)]

from mock_specstream import Mock  # noqa: E402

import ingest  # noqa: E402

FIX = HERE / "fixtures"


class ListsMock(Mock):
    """Answers the sample and rows routes with the fixture rows: 2 rows a page, 5 cents a row."""

    def _handler(self):
        base = super()._handler()
        mock = self

        class Handler(base):
            def do_GET(self):
                url = urllib.parse.urlsplit(self.path)
                params = dict(urllib.parse.parse_qsl(url.query))
                mock.calls.append({"path": url.path, "params": params, "headers": dict(self.headers)})
                name = {v: k for k, v in ingest.DATASETS.items()}[params["page"]]
                with (FIX / f"specstream_{name}.csv").open() as f:
                    table = list(csv.reader(f))
                head, body = table[0], table[1:]
                labels = [h.replace("_", " ").capitalize() for h in head[2:]]
                rows = [{"_id": r[0], "_date": r[1] or None, **dict(zip(labels, r[2:]))} for r in body]
                if url.path == "/v1/data/lists/sample":
                    return self._send(200, {"page": params["page"], "columns": labels, "rows": rows})
                if not self.headers.get("Authorization"):
                    return self._send(401, {"error": {"code": "missing_api_key", "message": "Send your API key.", "details": {}}})
                if params["max_cents"] == "0":
                    return self._send(200, {"rows": [], "columns": labels, "new_rows_waiting": len(rows), "price_cents_all": 5 * len(rows)})
                start = int(params.get("cursor") or 0)
                batch = rows[start:start + 2][: int(params["max_cents"]) // 5]
                end = start + len(batch)
                self._send(200, {"columns": labels, "rows": batch, "charged_rows": len(batch), "price_cents": 5 * len(batch),
                                 "next_cursor": str(end) if end < len(rows) else None})

        return Handler


class IngestTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock = ListsMock().__enter__()
        os.environ["SPECSTREAM_API_BASE"] = cls.mock.base

    @classmethod
    def tearDownClass(cls):
        cls.mock.__exit__(None, None, None)

    def setUp(self):
        self.mock.calls.clear()
        self.seeds = Path(tempfile.mkdtemp())
        ingest.SEEDS = self.seeds
        os.environ.pop("SPECSTREAM_API_KEY", None)

    def tearDown(self):
        shutil.rmtree(self.seeds)

    def test_snake_case(self):
        self.assertEqual(ingest.snake("Inspections, 24 months"), "inspections_24_months")
        self.assertEqual(ingest.snake("_id"), "row_id")
        self.assertEqual(ingest.snake("Added by FMCSA"), "added_by_fmcsa")

    def test_sample_needs_no_key(self):
        ingest.main(["--sample"])
        self.assertEqual(sorted(p.name for p in self.seeds.iterdir()), sorted(f"specstream_{n}.csv" for n in ingest.DATASETS))
        self.assertTrue(all("Authorization" not in c["headers"] for c in self.mock.calls))
        rows = list(csv.DictReader((self.seeds / "specstream_fmcsa_new_carriers.csv").open()))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["phone"], "")
        self.assertEqual(rows[3]["row_date"], "")

    def test_rows_need_a_key(self):
        with self.assertRaises(SystemExit):
            ingest.main(["--max-cents", "100"])

    def test_price_only_writes_nothing(self):
        os.environ["SPECSTREAM_API_KEY"] = "test-key"
        ingest.main(["--only", "form_d"])
        self.assertEqual(list(self.seeds.iterdir()), [])
        self.assertEqual(self.mock.calls[0]["params"]["max_cents"], "0")

    def test_rows_share_one_budget(self):
        os.environ["SPECSTREAM_API_KEY"] = "test-key"
        ingest.main(["--max-cents", "25", "--only", "form_d", "--only", "eu_tenders"])
        tenders = list(csv.DictReader((self.seeds / "specstream_eu_tenders.csv").open()))
        form_d = list(csv.DictReader((self.seeds / "specstream_form_d.csv").open()))
        self.assertEqual((len(form_d), len(tenders)), (4, 1), "20 cents on Form D, the last 5 on the tenders")


class DbtTest(unittest.TestCase):
    def test_dbt_build_on_fixtures(self):
        dbt = shutil.which("dbt")
        if not dbt:
            self.skipTest("pip install -r requirements.txt to build the dbt project")
        work = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(ROOT, work / "p", ignore=shutil.ignore_patterns(".git", "target", "logs", "*.duckdb"))
            for f in FIX.glob("*.csv"):
                shutil.copy(f, work / "p" / "seeds" / f.name)
            (work / "p" / "profiles.yml").write_text(
                "specstream_enrichment:\n  target: duckdb\n  outputs:\n    duckdb:\n      type: duckdb\n      path: test.duckdb\n")
            run = subprocess.run([dbt, "build", "--profiles-dir", "."], cwd=work / "p", capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout[-3000:])
            import duckdb

            con = duckdb.connect(str(work / "p" / "test.duckdb"))
            top = con.execute("select potential_value_usd, source_url from govcon_recompetes limit 1").fetchone()
            self.assertGreater(top[0], 0)
            self.assertTrue(top[1].startswith("https://"))
            self.assertIsNone(con.execute("select estimated_value from stg_eu_tenders where row_id like '%blank%'").fetchone()[0])
            self.assertEqual(con.execute("select count(*) from stg_fmcsa_new_carriers where phone is null").fetchone()[0], 4)
            self.assertEqual(con.execute("select typeof(usdot_number) from stg_fmcsa_new_carriers limit 1").fetchone()[0], "VARCHAR")
        finally:
            shutil.rmtree(work)


if __name__ == "__main__":
    unittest.main()
