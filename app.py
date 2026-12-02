import json
import os
import xml.dom.minidom

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv(dotenv_path=".env")

from custom_api.hivet import Hivet
from custom_api.liq_db import LiqDB
from utils.const import SERVER, DATABASE
from utils.utils import get_payloads
import queries.sql_queries as sq
from utils.payload.json_transformer import build_customer_json
from utils.payload.comparator import compare_fields
from custom_api.soap_api import SoapApi
from mapper.jsontoxml import (
    build_customer_xml,
    build_rmi_xml,
    build_update_customer_location_xml,
    build_update_conso_customer_xml,
)

st.set_page_config(page_title="Hive Test Runner", layout="wide")
st.title("Hive Test Runner")

# ── Session state ─────────────────────────────────────────────────────────────
if "hive" not in st.session_state:
    st.session_state.hive = Hivet()
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "results" not in st.session_state:
    st.session_state.results = {}
if "comparisons" not in st.session_state:
    st.session_state.comparisons = {}
if "xml_results" not in st.session_state:
    st.session_state.xml_results = {}

# ── Sidebar: authentication ───────────────────────────────────────────────────
with st.sidebar:
    st.header("Authentication")
    auth_status = st.empty()

    if st.button("Get / Refresh Token", use_container_width=True):
        try:
            st.session_state.hive.get_token()
            st.session_state.authenticated = True
        except Exception as e:
            st.session_state.authenticated = False
            st.error(str(e))

    if st.session_state.authenticated:
        auth_status.success("Token active")
    else:
        auth_status.warning("Not authenticated")

# ── Top-level tabs ────────────────────────────────────────────────────────────
# tab_json, tab_soap = st.tabs(["JSON Payloads", "SOAP XML"])
tab_json, tab_soap = st.tabs(["JSON Payloads", "SOAP XML (Archived)"])

try:
    payloads, _data, payloads_type = get_payloads()
except Exception as e:
    st.error(f"Failed to load template: {e}")
    st.stop()

rows = []
for i, (ptype, payload) in enumerate(zip(payloads_type, payloads)):
    preview = json.dumps(payload) if isinstance(payload, dict) else str(payload)
    rows.append({
        "#": i + 1,
        "Run": True,
        "Type": str(ptype),
        "Payload Preview": preview[:120] + "…" if len(preview) > 120 else preview,
    })

df_display = pd.DataFrame(rows)

# ── JSON Payloads tab ─────────────────────────────────────────────────────────
with tab_json:


    # ── Payload table ─────────────────────────────────────────────────────────

    st.subheader(f"Payloads  ·  {len(payloads)} loaded")

    edited = st.data_editor(
        df_display,
        column_config={
            "#": st.column_config.NumberColumn(width="small"),
            "Run": st.column_config.CheckboxColumn("Run?", width="small"),
            # "Type": st.column_config.SelectboxColumn(
            #     "Type",
            #     options=["contract", "customer"],
            #     width="small",
            # ),
            "Payload Preview": st.column_config.TextColumn("Payload Preview", width="large"),
        },
        use_container_width=True,
        hide_index=True,
        disabled=["#", "Payload Preview"],
        key="jsontab"
    )

    with st.expander("Inspect full payloads"):
        for i, payload in enumerate(payloads):
            body = json.dumps(payload, indent=2) if isinstance(payload, dict) else str(payload)
            st.caption(f"#{i + 1}  —  {payloads_type[i]}")
            st.code(body, language="json")

    # ── Run controls ──────────────────────────────────────────────────────────
    col_run, col_clear, _ = st.columns([1, 1, 6])
    run_clicked = col_run.button("Run Selected", type="primary", use_container_width=True)
    clear_clicked = col_clear.button("Clear Results", use_container_width=True)

    if clear_clicked:
        st.session_state.results = {}
        st.session_state.comparisons = {}
        st.rerun()

    if run_clicked:
        if not st.session_state.authenticated:
            st.error("Authenticate first — use the sidebar.")
        else:
            to_run = edited[edited["Run"]].index.tolist()
            if not to_run:
                st.warning("No rows selected.")
            else:
                progress = st.progress(0)
                status_line = st.empty()

                for step, idx in enumerate(to_run):
                    payload = payloads[idx]
                    payload_type = str(edited.loc[idx, "Type"])
                    parsed_payload = None
                    customer_name = None
                    if payload_type.lower() == "customer":
                        try:
                            parsed_payload = json.loads(payload) if isinstance(payload, str) else payload
                            customer_name = parsed_payload.get("fullName")
                        except (TypeError, json.JSONDecodeError) as parse_err:
                            st.session_state.results[idx] = {
                                "result": "Error",
                                "status": "ERROR",
                                "message": f"Payload is not valid JSON: {parse_err}",
                                "exception": str(parse_err),
                            }
                            progress.progress((step + 1) / len(to_run))
                            continue

                    status_line.caption(f"Running #{idx + 1}  ({payload_type})…")

                    try:
                        match payload_type.lower():
                            case "contract":
                                response = st.session_state.hive.create_contract(payload)
                            case "customer":
                                response = st.session_state.hive.create_customer(payload)
                            case "lendershare":
                                response = st.session_state.hive.create_trade(payload)
                            # case "lendershare":
                            #     st.session_state.results[idx] = {
                            #         "result": "Skip",
                            #         "status": "SKIPPED",
                            #         "message": "lendershare not yet implemented",
                            #         "exception": "",
                            #     }
                            #     progress.progress((step + 1) / len(to_run))
                            #     continue
                            case _:
                                raise ValueError(f"Unknown payload type: {payload_type}")

                        st.session_state.results[idx] = {
                            "result": "Pass" if response.get("status") == "SUCCESS" else "Fail",
                            "status": response.get("status", ""),
                            "message": str(response.get("message", "")),
                            "exception": str(response.get("exception", "")),
                        }

                        # Only reconcile against the DB when the create actually succeeded —
                        # otherwise the lookup finds nothing and the real API error gets buried.
                        skip_reason = None
                        if payload_type.lower() == "customer":
                            if st.session_state.results[idx]["result"] != "Pass":
                                detail = (st.session_state.results[idx]["message"]
                                          or st.session_state.results[idx]["exception"]
                                          or "no message returned")
                                status = st.session_state.results[idx]["status"] or "no status"
                                skip_reason = f"customer was not created — API returned {status}: {detail}"
                            elif not customer_name:
                                skip_reason = ("payload has no 'fullName', so the customer cannot be "
                                               "looked up in the database")

                        if payload_type.lower() == "customer" and skip_reason:
                            st.session_state.comparisons[idx] = {"skipped": skip_reason}
                        elif payload_type.lower() == "customer":
                            try:
                                with LiqDB(server=SERVER, database=DATABASE,
                                           login=os.getenv("LIQ_LOGIN"),
                                           password=os.getenv("LIQ_PASSWORD")) as liq_db:
                                    customer_df = liq_db.execute(sq.customer_query_new, params=(customer_name,))
                                    if customer_df.empty:
                                        raise LookupError(
                                            f"no customer with fullName '{customer_name}' in "
                                            f"{DATABASE}.LS2USER.VLS_CUSTOMER — the API reported success "
                                            f"but the record is not readable back, so check whether the "
                                            f"name was stored differently"
                                        )
                                    customer_id = customer_df.iloc[0, 0]
                                    dfs = {
                                        "customer_query_new": customer_df,
                                        "alias_query_new": liq_db.execute(sq.alias_query_new,
                                                                          params=(customer_id,)),
                                        "mis_code_query_new": liq_db.execute(sq.mis_code_query_new,
                                                                             params=(customer_id,)),
                                        "profile_query_new": liq_db.execute(sq.profile_query_new,
                                                                            params=(customer_id,)),
                                        "contact_query_new": liq_db.execute(sq.contact_query_new,
                                                                            params=(customer_id,)),
                                        "address_query_new": liq_db.execute(sq.address_query_new,
                                                                            params=(customer_id,)),
                                        "locations_query_new": liq_db.execute(sq.locations_query_new,
                                                                              params=(customer_id,)),
                                        "address_query2_new": liq_db.execute(sq.address_query2_new,
                                                                             params=(customer_id,)),
                                        "rmi_root_query_new": liq_db.execute(sq.rmi_root_query_new,
                                                                             params=(customer_id,)),
                                        "sg_query_new": liq_db.execute(sq.sg_query_new,
                                                                       params=(customer_id,)),
                                        "sg_assoc_query_new": liq_db.execute(sq.sg_assoc_query_new,
                                                                             params=(customer_id,)),
                                        "sg_rmi_query_new": liq_db.execute(sq.sg_rmi_query_new,
                                                                           params=(customer_id,)),
                                        "rmi_message_query_new": liq_db.execute(sq.rmi_message_query_new),
                                        "swift_role_query_new": liq_db.execute(sq.swift_role_query_new),
                                        # pending SQL fixes (queries not yet scoped to customer_id)
                                        "contact_location_query_new": pd.DataFrame(columns=["locationId", "contactRef"]),
                                        "rmi_location_query_new": pd.DataFrame(columns=["locationId", "rmiRef"])

                                    }

                                reconstructed = build_customer_json(dfs, config_path="utils/payload/customer_mapping.yaml")
                                original_parsed = parsed_payload
                                field_rows = compare_fields(original_parsed, reconstructed)
                                diffs = {
                                    r["path"]: {"original": r["original"], "reconstructed": r["reconstructed"]}
                                    for r in field_rows if not r["match"]
                                }

                                st.session_state.comparisons[idx] = {
                                    "diffs": diffs,
                                    "field_rows": field_rows,
                                    "original": original_parsed,
                                    "reconstructed": reconstructed,
                                    "total_fields": len(field_rows),
                                }
                                st.session_state.results[idx]["result"] = "Pass" if not diffs else "Fail"
                            except Exception as db_err:
                                st.session_state.comparisons[idx] = {"error": str(db_err)}

                    except Exception as e:
                        st.session_state.results[idx] = {
                            "result": "Error",
                            "status": "ERROR",
                            "message": str(e),
                            "exception": str(e),
                        }

                    progress.progress((step + 1) / len(to_run))

                status_line.empty()
                progress.empty()

    # ── Results ───────────────────────────────────────────────────────────────
    if st.session_state.results:
        st.subheader("Results")

        result_rows = [
            {
                "#": idx,
                "Type": payloads_type[idx],
                "Result": res["result"],
                "Message": res["message"],
                "Exception": res["exception"],
            }
            for idx, res in sorted(st.session_state.results.items())
        ]
        result_df = pd.DataFrame(result_rows)

        _COLORS = {"Pass": "color: green; font-weight: bold",
                   "Fail": "color: red; font-weight: bold",
                   "Error": "color: orange; font-weight: bold",
                   "Skip": "color: gray; font-weight: bold"}

        st.dataframe(
            result_df.style.map(lambda v: _COLORS.get(v, ""), subset=["Result"]),
            use_container_width=True,
            hide_index=True,
        )

        counts = result_df["Result"].value_counts()
        for col, (label, n) in zip(st.columns(len(counts)), counts.items()):
            col.metric(label, n)

    # ── JSON Comparisons ──────────────────────────────────────────────────────
    if st.session_state.comparisons:
        st.subheader("JSON Comparisons  ·  Customer payloads")

        for idx, comp in sorted(st.session_state.comparisons.items()):
            if "skipped" in comp:
                st.warning(f"Payload #{idx + 1} — comparison skipped: {comp['skipped']}")
                continue

            if "error" in comp:
                st.error(f"Payload #{idx + 1} — DB error: {comp['error']}")
                continue

            diffs = comp["diffs"]
            total = comp["total_fields"]
            match_count = total - len(diffs)
            pct = int(100 * match_count / total) if total else 0
            icon = "🟢" if not diffs else "🔴"

            with st.expander(
                f"{icon} Payload #{idx + 1} — {match_count}/{total} fields match ({pct}%)",
                expanded=bool(diffs),
            ):
                m1, m2, m3 = st.columns(3)
                m1.metric("Total Fields", total)
                m2.metric("Matching", match_count)
                m3.metric("Differences", len(diffs))

                tab_diff, tab_all, tab_raw_json = st.tabs(["Differences", "All Fields", "Raw JSON"])

                with tab_diff:
                    if not diffs:
                        st.success("All fields match — original payload and DB reconstruction are identical.")
                    else:
                        diff_rows = [
                            {
                                "Field": path,
                                "Original (sent)": str(vals["original"]),
                                "Reconstructed (DB)": str(vals["reconstructed"]),
                            }
                            for path, vals in sorted(diffs.items())
                        ]
                        diff_df = pd.DataFrame(diff_rows)
                        st.dataframe(
                            diff_df.style.apply(
                                lambda row: ["background-color: #ffd6d6"] * len(row), axis=1
                            ),
                            use_container_width=True,
                            hide_index=True,
                        )

                with tab_all:
                    field_rows = comp.get("field_rows") or compare_fields(
                        comp["original"], comp["reconstructed"]
                    )
                    all_rows = [
                        {
                            "Field": r["path"],
                            "Original (sent)": str(r["original"]),
                            "Reconstructed (DB)": str(r["reconstructed"]),
                            "Status": "✓" if r["match"] else "✗",
                        }
                        for r in sorted(field_rows, key=lambda r: r["path"])
                    ]
                    all_df = pd.DataFrame(all_rows)

                    def _color_row(row):
                        bg = "#d6f5d6" if row["Status"] == "✓" else "#ffd6d6"
                        return [f"background-color: {bg}"] * len(row)

                    st.dataframe(
                        all_df.style.apply(_color_row, axis=1),
                        use_container_width=True,
                        hide_index=True,
                    )

                with tab_raw_json:
                    c1, c2 = st.columns(2)
                    c1.caption("Original — sent to Hive API")
                    c1.code(json.dumps(comp["original"], indent=2), language="json")
                    c2.caption("Reconstructed — read back from DB")
                    c2.code(json.dumps(comp["reconstructed"], indent=2), language="json")

#── SOAP XML tab ──────────────────────────────────────────────────────────────
with tab_soap:
    st.subheader("SOAP XML — Generated from Loaded Payloads")

    def _prettify(raw):
        p = xml.dom.minidom.parseString(raw).toprettyxml(indent="  ")
        return "\n".join(ln for ln in p.splitlines() if ln.strip())

    def _build_conso_payload(parsed, rmi_ids):
        """Map CCProfile from the input JSON + DB RMI IDs into the payload
        expected by build_update_conso_customer_xml."""
        result = []
        for profile in parsed.get("CCProfile", []):
            locations = []
            for loc in profile.get("CCLocation", []):
                sgs = [
                    {"alias": sg["alias"], "remittanceInstructionIds": rmi_ids}
                    for sg in loc.get("CCServicingGroup", [])
                    if sg.get("alias")
                ]
                locations.append({
                    "locationCode": loc.get("locationCode"),
                    "remittanceInstructionIds": rmi_ids,
                    "servicingGroups": sgs,
                })
            result.append({
                "profileType": profile.get("profileType", "BORR"),
                "locations": locations,
            })
        return result

    # mode:
    #   "direct"  — XML built from JSON alone, sent as-is
    #   "auto_db" — XML built at run time: custId + extra data fetched from DB automatically
    _OPS = [
        ("Create Customer",              "direct",  lambda d: build_customer_xml(d),           None),
        ("Insert RMI",                   "auto_db", lambda d: build_rmi_xml(d, "__CUST_ID__"), "custId resolved automatically from DB at run time"),
        ("Update Customer Location",     "auto_db", None,                                       "custId and contact locations resolved automatically from DB at run time"),
        ("Update Consolidated Customer", "auto_db", None,                                       "custId and RMI IDs resolved automatically from DB at run time"),
    ]

    xml_payloads = []
    for i, (ptype, payload) in enumerate(zip(payloads_type, payloads)):
        parsed = json.loads(payload) if isinstance(payload, str) else payload
        if ptype.lower() == "customer":
            for op_name, mode, preview_fn, note in _OPS:
                entry = {
                    "payload_idx": i, "type": ptype, "operation": op_name, "mode": mode,
                    "parsed": parsed, "raw_xml": None, "pretty_xml": None,
                    "error": None, "note": note,
                }
                if preview_fn is not None:
                    try:
                        _r = preview_fn(parsed)
                        entry["raw_xml"] = _r
                        entry["pretty_xml"] = _prettify(_r)
                    except Exception as _exc:
                        entry["error"] = str(_exc)
                xml_payloads.append(entry)
        else:
            xml_payloads.append({
                "payload_idx": i, "type": ptype, "operation": "—", "mode": "unsupported",
                "parsed": parsed, "raw_xml": None, "pretty_xml": None,
                "error": f"No XML builders for type '{ptype}'", "note": None,
            })

    # ── Operations table ──────────────────────────────────────────────────────
    st.subheader(f"Operations  ·  {len(xml_payloads)} generated")

    def _status(x):
        if x["mode"] == "direct":
            return "Ready" if x["raw_xml"] else "Error"
        return "Auto (DB)"  # auto_db

    xml_df = pd.DataFrame([
        {
            "Payload #": x["payload_idx"] + 1,
            "Run": x["mode"] in ("direct", "auto_db"),
            "Type": x["type"],
            "Operation": x["operation"],
            "Status": _status(x),
        }
        for x in xml_payloads
    ])

    edited_xml = st.data_editor(
        xml_df,
        column_config={
            "Payload #": st.column_config.NumberColumn(width="small"),
            "Run": st.column_config.CheckboxColumn("Run?", width="small"),
            "Type": st.column_config.TextColumn(width="small"),
            "Operation": st.column_config.TextColumn(width="large"),
            "Status": st.column_config.TextColumn(width="small"),
        },
        use_container_width=True,
        hide_index=True,
        disabled=["Payload #", "Type", "Operation", "Status"],
        key="xmltab",
    )

    # ── Inspect: JSON left, XML operations as tabs on right ───────────────────
    with st.expander("Inspect payloads — JSON & generated XML"):
        grouped: dict = {}
        for x in xml_payloads:
            grouped.setdefault(x["payload_idx"], []).append(x)

        for payload_idx, ops in grouped.items():
            st.caption(f"Payload #{payload_idx + 1}  —  {ops[0]['type']}")
            col_json, col_xml = st.columns(2)
            with col_json:
                st.caption("Original JSON")
                st.code(json.dumps(ops[0]["parsed"], indent=2), language="json")
            with col_xml:
                op_tabs = st.tabs([op["operation"] for op in ops])
                for op_tab, op in zip(op_tabs, ops):
                    with op_tab:
                        if op["pretty_xml"]:
                            if op["note"]:
                                st.info(op["note"])
                            st.code(op["pretty_xml"], language="xml")
                        elif op["note"]:
                            st.info(op["note"])
                        elif op["error"]:
                            st.warning(op["error"])

    # ── Run controls ──────────────────────────────────────────────────────────
    col_exec, col_clear_soap, _ = st.columns([1, 1, 6])
    exec_clicked = col_exec.button("Run Selected", type="primary", use_container_width=True, key="run_soap")
    clear_soap_clicked = col_clear_soap.button("Clear Results", use_container_width=True, key="clear_soap")

    if clear_soap_clicked:
        st.session_state.xml_results = {}
        st.rerun()

    if exec_clicked:
        if not st.session_state.authenticated:
            st.error("Authenticate first — use the sidebar.")
        else:
            to_run = edited_xml[edited_xml["Run"]].index.tolist()
            if not to_run:
                st.warning("No rows selected.")
            else:
                progress = st.progress(0)
                status_line = st.empty()
                for step, row_idx in enumerate(to_run):
                    x = xml_payloads[row_idx]
                    label = f"Payload #{x['payload_idx'] + 1} — {x['operation']}"
                    status_line.caption(f"Running {label}…")
                    try:
                        if x["mode"] == "direct":
                            run_xml = x["raw_xml"]
                            run_pretty = x["pretty_xml"]

                        else:  # auto_db: fetch custId + op-specific data in one connection
                            full_name = x["parsed"].get("fullName")
                            op = x["operation"]
                            with LiqDB(server=SERVER, database=DATABASE,
                                       login=os.getenv("LIQ_LOGIN"),
                                       password=os.getenv("LIQ_PASSWORD")) as liq_db:
                                cust_df = liq_db.execute(sq.customer_query, params=(full_name,))
                                cust_pk = cust_df.iloc[0, 0]
                                custid = str(cust_pk)
                                if op == "Update Customer Location":
                                    location_df = liq_db.execute(sq.contact_query, params=(cust_pk,))
                                elif op == "Update Consolidated Customer":
                                    rmi_id_df = liq_db.execute(sq.rmi_query, params=(cust_pk,))

                            if op == "Insert RMI":
                                run_xml = build_rmi_xml(x["parsed"], custid)
                            elif op == "Update Customer Location":
                                run_xml = build_update_customer_location_xml(custid, location_df)
                            elif op == "Update Consolidated Customer":
                                rmi_ids = [
                                    str(v) for v in rmi_id_df["remittanceInstructionId"].tolist()
                                ]
                                # conso_payload = _build_conso_payload(x["parsed"], rmi_ids)
                                run_xml = build_update_conso_customer_xml(custid, x["parsed"], rmi_ids, location_df)
                            else:
                                raise ValueError(f"Unknown auto_db operation: {op}")
                            run_pretty = _prettify(run_xml)

                        soap = SoapApi()
                        resp = soap.execute_xml_query(run_xml)
                        st.session_state.xml_results[row_idx] = {
                            "label": label,
                            "status_code": resp.status_code,
                            "text": resp.text,
                            "request": run_pretty,
                        }
                    except Exception as e:
                        st.session_state.xml_results[row_idx] = {
                            "label": label,
                            "error": str(e),
                            "request": x.get("pretty_xml") or "",
                        }
                    progress.progress((step + 1) / len(to_run))
                status_line.empty()
                progress.empty()

    # ── Results ───────────────────────────────────────────────────────────────
    if st.session_state.xml_results:
        st.subheader("Results")
        for row_idx, resp in sorted(st.session_state.xml_results.items()):
            with st.expander(resp.get("label", f"Row {row_idx}"), expanded=True):
                if "error" in resp:
                    st.error(f"Request failed: {resp['error']}")
                    if resp.get("request"):
                        st.code(resp["request"], language="xml")
                else:
                    status = resp["status_code"]
                    color = "green" if status < 300 else "red"
                    st.markdown(f"**Status:** :{color}[{status}]")
                    col_req, col_res = st.columns(2)
                    with col_req:
                        st.caption("Request — XML sent")
                        st.code(resp["request"], language="xml")
                    with col_res:
                        st.caption("Response")
                        try:
                            _p = xml.dom.minidom.parseString(resp["text"]).toprettyxml(indent="  ")
                            _p = "\n".join(ln for ln in _p.splitlines() if ln.strip())
                        except Exception:
                            _p = resp["text"]
                        st.code(_p, language="xml")
