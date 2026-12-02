# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project does

A Streamlit test runner for the **Hive** lending platform. It reads JSON payloads from an Excel input file, sends them to the Hive REST API to create entities (customers, contracts, trades), reads the created customer back from the LIQ_TEST SQL Server database, rebuilds a Hive-shaped JSON from the DB rows, and compares it field by field with the payload that was sent. A second (archived) tab converts customer payloads into LIQ SOAP XML and sends them to the SOAP endpoint.

## Running

```powershell
.\venv\Scripts\activate
streamlit run app.py
```

Run from the project root (`hivet-api-testing`): `TEMPLATE_PATH` (`./inputs/...`), the `.env` file, and `config_path="utils/payload/customer_mapping.yaml"` are all relative paths.

In the UI, click **Get / Refresh Token** in the sidebar before **Run Selected**.

## Environment variables

Loaded from `.env` in the project root (`app.py` and `custom_api/liq_db.py` call `load_dotenv(".env")`):
- `LOGIN` / `PASSWORD` — Hive API authentication
- `LIQ_LOGIN` / `LIQ_PASSWORD` — SQL Server (LIQ_TEST) credentials
- `SOAP_URL` — LIQ SOAP endpoint (SOAP tab only)

## Module map

```
app.py                         Streamlit UI and orchestration (entry point)
app_old.py                     previous version of app.py, kept for reference — not used
custom_api/hivet.py            Hivet: Hive REST client
custom_api/liq_db.py           LiqDB: pyodbc wrapper for LIQ_TEST
custom_api/soap_api.py         SoapApi: posts XML to SOAP_URL
queries/sql_queries.py         named SQL strings, imported as `sq`
queries/xml_queries.py         not imported anywhere
mapper/jsontoxml.py            customer JSON / DB rows -> LIQ SOAP XML
utils/const.py                 API URLs, headers, SERVER, DATABASE, TEMPLATE_PATH
utils/utils.py                 get_payloads() (and legacy save_results(), unused by app.py)
utils/payload/json_transformer.py  build_customer_json(): DataFrames + YAML mapping -> customer JSON
utils/payload/customer_mapping.yaml  mapping that drives build_customer_json
utils/payload/deal_mapping.yaml      deal mapping (not yet wired into app.py)
utils/payload/comparator.py    compare_fields() / diff_json(): payload vs reconstruction
```

```mermaid
flowchart TD
    APP["app.py"] -->|load payloads| UTILS["utils/utils.py"]
    UTILS -.reads.-> XLSX[("inputs/payload_data_input.xlsx")]
    APP -->|create entity| HIVET["custom_api/hivet.py"] -->|REST| HIVEAPI{{"Hive API"}}
    APP -->|run sq.*_query_new| LIQ["custom_api/liq_db.py"] -->|pyodbc| SQLDB[("LIQ_TEST")]
    APP -->|DataFrames| TRANS["json_transformer.py"] -.mapping.-> YAML[("customer_mapping.yaml")]
    APP -->|original vs reconstructed| COMP["comparator.py"]
    APP -->|build XML| MAP["mapper/jsontoxml.py"]
    APP -->|send XML| SOAP["custom_api/soap_api.py"] --> SOAPSRV{{"LIQ SOAP"}}
    HIVET -.URLs.-> CONST["utils/const.py"]
    APP -.SERVER, DATABASE.-> CONST
```

## Data flow — JSON Payloads tab

1. **Load** — `get_payloads()` reads `inputs/payload_data_input.xlsx`, sheet `Reconciliation`, from row 2: column 1 = payload type, column 3 = raw JSON string. Returns `(payloads, dataframe, payloads_type)`.
2. **Send** — for each selected row, `match` on type: `contract` → `Hivet.create_contract`, `customer` → `create_customer`, `lendershare` → `create_trade`. Result is `Pass` when response `status == "SUCCESS"`.
3. **Read back (customer only)** — skipped if the create failed or the payload has no `fullName`. Otherwise `LiqDB` runs `sq.customer_query_new` on `fullName` to get the customer id, then the other `sq.*_query_new` queries into a dict of DataFrames keyed by query name (`contact_location_query_new` and `rmi_location_query_new` are empty placeholders until their SQL is scoped to the customer).
4. **Rebuild** — `build_customer_json(dfs, config_path="utils/payload/customer_mapping.yaml")`. To change the reconstructed JSON shape, edit the YAML, not the Python.
5. **Compare** — `compare_fields(original, reconstructed)` returns one row per compared leaf; mismatches become `diffs` and turn the result to `Fail`. Shown in the Differences / All Fields / Raw JSON tabs.

### Comparison rules (`comparator.py`)

- The **original payload drives the comparison**: only keys present in the payload are compared; DB-only keys are ignored.
- Keys sent as `null` or `""` are still compared (`None` is treated as `""`).
- A payload key absent from the reconstruction → mismatch, reconstructed shown as `<missing>`.
- Lists are compared by index: extra DB items are flagged with original `<not provided>`; payload items with no DB counterpart are flagged `<missing>`.
- Scalars are compared case- and whitespace-insensitively (`str(v).strip().upper()`).
- `diff_json()` keeps its old signature (used by `app_old.py`) and returns only the mismatches.

## Data flow — SOAP XML tab (archived)

For each `customer` payload, four operations are offered: Create Customer (XML from JSON only), Insert RMI, Update Customer Location, Update Consolidated Customer. The last three look up the customer id, contacts, and RMI ids in LIQ_TEST (`sq.customer_query`, `sq.contact_query`, `sq.rmi_query`) at run time, build the XML with `mapper/jsontoxml.py`, and send it with `SoapApi.execute_xml_query`.

## Key classes

- **`Hivet`** — `get_token()` fetches a Bearer token (env `LOGIN`/`PASSWORD`); `_post()` adds the token, retries once with a fresh token on 401, patches the known malformed response (`"logMessages":}` → `null`), and returns a `{"exception","status","message"}` dict on non-JSON responses. Create methods post the raw payload string; `update_customer` JSON-serializes a dict first. Base URL `http://az1-srp-triodos.tesselate.local:8081/api` (internal network only).
- **`LiqDB`** — context manager; server `10.1.10.7,1434`, database `LIQ_TEST`, requires **ODBC Driver 17 for SQL Server**. `execute(sql, params)` returns a DataFrame with columns from `cursor.description`.

## Dependencies

`requirements.txt`: `pandas==3.0.2`, `pyodbc==5.3.0`, `python-dotenv`, `streamlit`, `requests`, `PyYAML`, `openpyxl` (Excel engine for all Excel I/O).
