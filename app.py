import hashlib
import re
import uuid
from datetime import datetime
from html import escape
import pandas as pd
import streamlit as st
from utils import db_manager as db
from utils.categorizer import categorize, CATEGORIES
from utils.exporter import to_excel
from utils.extractor import extract
from utils.validator import NAMES, analyse, number, parse_date

st.set_page_config(page_title="FinAudit Portal", page_icon="🏦", layout="wide")
st.markdown("""<style>
.stApp {background:#F8FAFC; color:#334155}
.block-container {padding:3.5rem 1.5rem 2rem}
.bar {background:#0F172A; color:#FFFFFF; border-radius:10px; padding:14px 20px; font-size:1.2rem}
.bar span {float:right; background:#1E3A8A; border-radius:20px; padding:2px 12px; font-size:0.8rem}
.kpi {background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:12px}
.kpi b {display:block; font-size:1.2rem; color:#0F172A}
.st-key-grid {overflow-x:auto; background:#FFFFFF; gap:0}
.st-key-grid div {gap:0}
.st-key-grid [data-testid="stHorizontalBlock"] {flex-wrap:nowrap; min-width:980px}
.st-key-grid [data-testid="stColumn"] {height:44px; overflow:hidden}
.st-key-grid [data-testid="stMarkdownContainer"] {margin:0}
.st-key-grid [data-testid="stPopover"], .st-key-grid [data-testid="stPopover"] div {width:100%}
.cell, .st-key-grid button {box-sizing:border-box; width:100%; height:44px; min-height:44px;
  margin:0; padding:0 8px; border:1px solid #E2E8F0; border-radius:0; background:#FFFFFF;
  font-size:13px; overflow:hidden; white-space:nowrap}
.cell {line-height:42px; text-overflow:ellipsis}
.st-key-grid button p {font-size:13px; width:100%; text-align:left; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis}
.head {background:#1E3A8A; color:#FFFFFF; font-weight:600}
.num {text-align:right; font-family:monospace}
.st-key-grid [class*="_num_"] button p {text-align:right; font-family:monospace}
.st-key-grid [class*="st-key-pend_"] button {background:#FEF3C7}
.st-key-grid [class*="st-key-ok_"] button {background:#DCFCE7}
.st-key-grid [class*="st-key-del_"] button {background:#FEE2E2}
.st-key-grid [class*="st-key-kept_"] button {background:#F1F5F9}
</style>""", unsafe_allow_html=True)

from utils.theme import apply_theme
apply_theme()
state = st.session_state
FIELDS = ["Date", "Description", "Category", "Debit", "Credit", "Balance"]
MONEY = ["Debit", "Credit", "Balance"]
WIDTHS = [0.6, 1.3, 2.6, 1.6, 1.4, 1.4, 1.5]
DONE = ("Approved", "Edited Approved Cell", "Edited Cell")

if "sid" not in st.query_params:
    st.query_params["sid"] = uuid.uuid4().hex
sid = st.query_params["sid"]
session = db.load_session(sid)

# ---------- sign-in gate ----------
if not session.get("emp_id"):
    _, middle, _ = st.columns([1, 1.4, 1])
    with middle:
        st.markdown("<div class='bar'>🏦 FinAudit Portal</div>", unsafe_allow_html=True)
        with st.form("login"):
            st.subheader("Employee Sign-In")
            st.write("Sign in to upload, read or audit bank statements.")
            emp_id = st.text_input("Employee ID (3 to 20 letters or numbers)").strip()
            emp_name = st.text_input("Employee Name").strip()
            if st.form_submit_button("Sign In", type="primary"):
                if (re.fullmatch(r"[A-Za-z0-9-]{3,20}", emp_id) and len(emp_name) >= 2
                        and not any(ch.isdigit() for ch in emp_name)):
                    db.save_session(sid, {"emp_id": emp_id, "emp_name": emp_name})
                    st.rerun()
                st.error("Enter a valid Employee ID and name.")
    st.stop()

def md(value):
    text = str(value) or "(empty)"
    for ch in "\\`*_[]$~<>#":
        text = text.replace(ch, "\\" + ch)
    return text

def shown(field, value):
    if field in MONEY and number(value)[0] is not None:
        return f"₹{number(value)[0]:,.2f}"
    return str(value) or "(empty)"

def cell(value, style=""):
    safe = escape(str(value)).replace("$", "&#36;") or "&nbsp;"
    st.markdown(f"<div class='cell {style}' title='{safe}'>{safe}</div>", unsafe_allow_html=True)

def sign_out():
    if session.get("doc"):
        db.delete_file(session["doc"])
    db.save_session(sid, {})
    uploads = state.get("uploads", 0) + 1
    state.clear()
    state.uploads = uploads

def remove_file():
    db.delete_file(session.pop("doc"))
    db.save_session(sid, session)
    state.pop("xlsx", None)

# ---------- top navigation ----------
left, right = st.columns([6, 1])
left.markdown(f"<div class='bar'>🏦 FinAudit Portal<span>{escape(session['emp_name'])} • "
              f"{escape(session['emp_id'])}</span></div>", unsafe_allow_html=True)
right.button("Sign Out", on_click=sign_out, width="stretch")

# ---------- active file ----------
doc_id = session.get("doc")
doc = db.load_doc(doc_id) if doc_id else None
if not doc:
    file = st.file_uploader("Upload statement (PDF, PNG or JPG)", type=["pdf", "png", "jpg", "jpeg"],
                            key=f"upload_{state.get('uploads', 0)}")
    if not file:
        st.info("Upload a statement to begin.")
        st.stop()
    data = file.getvalue()
    doc_id = hashlib.md5(data).hexdigest()
    if not db.load_doc(doc_id):
        bar = st.progress(0.0, "Reading document...")
        try:
            rows, opening, done, total, errors = extract(data, file.name, bar.progress)
        except Exception as e:
            st.error(f"Could not read this file: {e}")
            st.stop()
        df = pd.DataFrame(rows, columns=["Date", "Description", "Debit", "Credit", "Balance"])
        df = df.replace("", "Not found")
        df["Category"] = [categorize(d) for d in df["Description"]]
        if df.empty:
            st.error("No transactions found. " + " ".join(errors))
            st.stop()
        db.save_doc(doc_id, {"name": file.name, "df": df.to_dict("split"),
                             "original": df.to_dict("split"), "opening": opening,
                             "pages": f"{done} / {total}", "errors": errors, "reviewed": []})
    db.save_file(doc_id, file.name, data)
    session["doc"] = doc_id
    db.save_session(sid, session)
    state.uploads = state.get("uploads", 0) + 1
    st.rerun()

with st.container(border=True):
    a, b = st.columns([8, 1])
    a.markdown(f"📄 **{md(doc['name'])}** · {db.file_size(doc_id) / 1024:,.1f} KB")
    b.button("✕ Remove", on_click=remove_file, width="stretch")
for message in doc["errors"]:
    st.warning(message)

# ---------- validation ----------
df = pd.DataFrame(**doc["df"])
audit = db.load_audit(doc_id)
stamp = (doc_id, len(audit))
if state.get("stamp") != stamp:
    state.result, state.issues = analyse(df, doc["opening"])
    state.stamp = stamp
    state.pop("xlsx", None)
result = state.result
reviewed = {tuple(x) for x in doc["reviewed"]}
pending = {(x["id"], x["col"]): x for x in state.issues
           if (x["id"], x["col"], x["old"]) not in reviewed}
history = {}
for h in audit.to_dict("records"):
    history.setdefault((h["Row Number"] - 1, h["Column Name"]), []).append(h)
edited = {key for key, past in history.items() if past[-1]["Action Taken"] in DONE}

def act(row, col, new, action):
    current = db.load_doc(doc_id)
    table = pd.DataFrame(**current["df"])
    row = int(row)
    if col == "Row":
        old = " | ".join(str(v) for v in table.loc[row])
    else:
        old = str(table.at[row, col])
    if action == "Don't Approve":
        new = old
    if action == "Deleted" and col == "Row":
        table = table.drop(row)
    elif action != "Don't Approve":
        table.loc[row, col] = new
    if action in ("Deleted", "Don't Approve"):
        current["reviewed"].append([row, col, new])
    current["df"] = table.to_dict("split")
    db.save_doc(doc_id, current, [datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                session["emp_id"], session["emp_name"], row + 1, NAMES.get(col, col),
                action, old, new])

def save_edit(row, field, key, action, fmt):
    if state.get(f"clear_{key}"):
        act(row, field, "", "Deleted")
        return
    value = state.get(key)
    if value is None or not str(value).strip():
        return
    if field == "Date":
        value = value.strftime(fmt)
    elif field in MONEY:
        value = f"{value:,.2f}"
    if str(value) != str(df.at[row, field]):
        act(row, field, str(value).strip(), action)

def edit_form(i, field, value, last):
    key = f"edit_{doc_id}_{i}_{field}_{len(audit)}"
    fmt = "%d/%m/%Y"
    action = "Edited Approved Cell" if last in DONE else "Edited Cell"
    with st.form(f"form_{key}"):
        st.markdown("**Edit value**")
        if field == "Date":
            found = parse_date(value) or next(
                (d for v in df["Date"] if (d := parse_date(v))), None)
            fmt = found[1] if found else fmt
            current = parse_date(value)
            st.date_input("New date", current[0].date() if current else None, key=key,
                          format="DD/MM/YYYY")
        elif field == "Category":
            index = CATEGORIES.index(value) if value in CATEGORIES else None
            st.selectbox("New category", CATEGORIES, index=index, key=key)
        elif field in MONEY:
            st.number_input("New amount", value=number(value)[0], format="%.2f", key=key,
                            min_value=None if field == "Balance" else 0.0)
        else:
            st.text_input("New description", str(value), key=key)
        st.checkbox("Clear value", key=f"clear_{key}")
        st.form_submit_button("Save edit", on_click=save_edit,
                              args=(i, field, key, action, fmt))

def grid_cell(i, field, value):
    issue = pending.get((i, field))
    past = history.get((i, NAMES.get(field, field)), [])
    num = "num" if field in MONEY else "text"
    text = str(value) if field == "Row" else shown(field, value)
    if not issue and not past:
        cell(text, "num" if field in MONEY else "")
        return
    last = past[-1]["Action Taken"] if past else ""
    if issue:
        kind, icon = "pend", "⚠️"
    elif last == "Deleted":
        kind, icon = "del", "✕"
    elif last == "Don't Approve":
        kind, icon = "kept", "•"
    else:
        kind, icon = "ok", "✓"
    with st.container(key=f"{kind}_{num}_{i}_{field}"):
        with st.popover(f"{icon} {md(text)}", width="stretch"):
            if issue:
                fix = issue["suggestion"]
                st.markdown(f"**Issue:** {issue['kind'].capitalize()}")
                if field == "Row":
                    st.caption("Delete removes this whole row.")
                elif fix is None:
                    st.info("No value can be calculated.")
                else:
                    st.success(f"Suggested value: {md(shown(field, fix))}")
                choices = [("Approve", "Approved", fix), ("Delete", "Deleted", ""),
                           ("Don't Approve", "Don't Approve", "")]
                for column, (label, action, new) in zip(st.columns(3), choices):
                    column.button(label, key=f"{doc_id}_{i}_{field}_{label}", on_click=act,
                                  args=(i, field, new, action),
                                  disabled=label == "Approve" and fix is None)
            elif field != "Row":
                edit_form(i, field, value, last)
            for h in past:
                st.caption(md(f"{h['Action Taken']}: {h['Old Value'] or '(empty)'} → "
                              f"{h['New Value'] or '(empty)'} by {h['Employee ID']}"))

# ---------- KPI strip and export ----------
total_of = lambda c: sum(number(v)[0] or 0 for v in df[c])
kpis = [("Total Transactions", len(df)), ("Pending Issues", len(pending)),
        ("Approved/Edited Cells", len(edited)), ("Total Credits", f"₹{total_of('Credit'):,.2f}"),
        ("Total Debits", f"₹{total_of('Debit'):,.2f}")]
for column, (title, value) in zip(st.columns(5), kpis):
    column.markdown(f"<div class='kpi'>{title}<b>{value}</b></div>", unsafe_allow_html=True)

if st.button("Export Audited Excel", type="primary"):
    table = result.copy()
    table.insert(0, "Row", table.index + 1)
    state.xlsx = to_excel(table, pd.DataFrame(**doc["original"]), audit)
if "xlsx" in state:
    st.download_button("⬇️ Download file", state.xlsx, "audited_transactions.xlsx")

# ---------- grid ----------
a, b, c = st.columns([3, 1, 1])
view = a.radio("Filter", ["All Rows", "Issues Only", "Edited/Approved Cells"], horizontal=True)
size = b.selectbox("Rows per page", [25, 50])
wanted = {"Issues Only": {row for row, _ in pending},
          "Edited/Approved Cells": {row for row, _ in edited}}
ids = [i for i in result.index if view == "All Rows" or i in wanted[view]]
pages = max(1, -(-len(ids) // size))
state.page = min(state.get("page", 1), pages)
page = c.number_input(f"Page (of {pages})", 1, pages, key="page")

with st.container(key="grid"):
    titles = ["Row", "Date", "Description", "Category", "Money Out", "Money In", "Balance"]
    for column, title in zip(st.columns(WIDTHS), titles):
        with column:
            cell(title, "head")
    for i in ids[(page - 1) * size: page * size]:
        cols = st.columns(WIDTHS)
        with cols[0]:
            grid_cell(i, "Row", i + 1)
        for column, field in zip(cols[1:], FIELDS):
            with column:
                grid_cell(i, field, result.at[i, field])
if not ids:
    st.success("No rows match this filter.")

with st.expander("Audit history"):
    st.dataframe(audit, hide_index=True)