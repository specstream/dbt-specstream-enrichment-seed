# dbt seeds and models for SpecStream's B2B datasets

Load five of SpecStream's ready commercial datasets into your warehouse as dbt seeds, typed by staging models, with the source URL of every row kept:

| Seed | SpecStream list | Rows on December 2, 2026 |
|---|---|---|
| `specstream_expiring_contracts` | [Federal contracts expiring in the next 90 days](https://specstream.ai/data/expiring-contracts) (USAspending) | 107,720 |
| `specstream_form_d` | [SEC Form D filings](https://specstream.ai/data/form-d) | 45,530 |
| `specstream_fda_510k` | [FDA 510(k) and PMA clearances](https://specstream.ai/data/fda-clearances) | 11,085 |
| `specstream_eu_tenders` | [Open public tenders in Europe and the UK](https://specstream.ai/data/tenders) (TED, Find a Tender, Contracts Finder) | 28,683 |
| `specstream_fmcsa_new_carriers` | [Trucking companies FMCSA newly registers](https://specstream.ai/data/carriers/new), last 30 days | 10,761 |

```bash
pip install -r requirements.txt
python ingest.py --sample                  # the 10 newest rows of each list, free, no key
cp profiles.example.yml profiles.yml
dbt build --profiles-dir .
```

## What you get

* `seeds/_seeds.yml` loads every column as text, so a blank cell or a leading zero in a USDOT number or CIK survives the load.
* `models/staging/stg_*.sql` types each column with the `as_number` and `as_date` macros, which turn a blank or malformed cell into NULL on DuckDB, Postgres, Snowflake and BigQuery.
* `models/marts/govcon_recompetes.sql`: federal contracts coming up for recompete, largest potential value first, with the incumbent, agency, set aside and USAspending link.
* `models/marts/new_carriers_by_state.sql`: new trucking carriers by state and day added, with their power units.
* `unique` and `not_null` tests on every row id.

## Full rows, with a key

```bash
export SPECSTREAM_API_KEY=...              # https://specstream.ai/workspace
python ingest.py                           # prices the new rows waiting in each list, writes nothing
python ingest.py --max-cents 500 --since 2026-11-01    # up to $5 of rows in all, then dbt build
```

Rows are paid from purchased credit (the free sign up credit covers searches and page reads). A row costs 5 cents the first time your account takes it, and a row it already had comes again free, so a weekly `python ingest.py --max-cents ...` pays only for new rows. `--max-cents` is one budget shared by all five lists, in the order above. Contact columns such as Phone and Email are blank in samples and filled where the source publishes them in paid rows. A list bought whole, as CSV or Excel, is on its page in the [data catalog](https://specstream.ai/data); the [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) includes 5,000 ready list rows a month.

To receive these lists as a weekly file instead, the [SEC Form D feed](https://specstream.ai/sec-form-d-feed), [FDA monitor](https://specstream.ai/fda-monitor), [tenders monitor](https://specstream.ai/tenders-monitor) and [new trucking carriers monitor](https://specstream.ai/carriers-monitor) send CSV and JSON by email every week, from $199/mo.

## Test

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The tests run `ingest.py` against a local stand-in for the sample and rows routes, and `dbt build` on DuckDB from the fixtures in [`tests/fixtures`](tests/fixtures). They check the snake_case column names, that samples need no key and rows do, that `max_cents=0` prices and writes nothing, that one budget is shared across lists and follows the cursor, and that the models turn blank values, dates and numbers into NULLs, keep USDOT numbers as text and rank recompetes by value. They need no key and spend nothing. Tested on dbt Core 1.12.7 with dbt-duckdb 1.11.1.

## Prices

| | Price |
|---|---|
| Fast search (`speed: "fast"`), up to 10 results | $1 per 1,000 searches, 937 ms median over 6,548 live calls in the 7 days to December 1, 2026 |
| Default search, with a cited answer when the question has one | $5 per 1,000 searches |
| Extract, a page read as Markdown | $0.80 per 1,000 pages read |
| Free credit on sign up | $2, which is 2,000 fast searches or 2,500 pages read, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

SpecStream is the live web data engine: first on WideSearch and 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)).

## Links

* Data catalog: [specstream.ai/data](https://specstream.ai/data)
* For the same lists through Airflow, see [airflow-specstream-monitor-dag](https://github.com/specstream/airflow-specstream-monitor-dag)
* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Extract API: [specstream.ai/extract-api](https://specstream.ai/extract-api)
* API reference: [specstream.ai/docs/api](https://specstream.ai/docs/api)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* Get a key: [specstream.ai/workspace](https://specstream.ai/workspace)

## Related data and plans

* Open samples with DOIs: [UK new companies 2026](https://zenodo.org/records/24810777), [industrial manufacturers in 45 countries](https://zenodo.org/records/24808956) and [chain store locations across 11 countries](https://zenodo.org/records/24814024)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
