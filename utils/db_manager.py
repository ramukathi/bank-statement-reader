"""Saves files, statements, sessions and audit history in SQLite."""
import json
import sqlite3
from contextlib import closing
import pandas as pd

LOG = ["Timestamp", "Employee ID", "Employee Name", "Row Number",
       "Column Name", "Action Taken", "Old Value", "New Value"]

def connect():
    con = sqlite3.connect("statement_audit.db", timeout=10)
    con.execute("CREATE TABLE IF NOT EXISTS docs (id TEXT PRIMARY KEY, data TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS files (id TEXT PRIMARY KEY, name TEXT, bytes BLOB)")
    con.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, data TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS audit (doc TEXT, ts TEXT, emp_id TEXT, "
                "emp_name TEXT, row_no INTEGER, col TEXT, action TEXT, old TEXT, new TEXT)")
    return closing(con)

def write(sql, values):
    with connect() as con, con:
        con.execute(sql, values)

def read(table, key):
    with connect() as con:
        row = con.execute(f"SELECT data FROM {table} WHERE id=?", (key,)).fetchone()
    return json.loads(row[0]) if row else None

def load_doc(doc_id):
    return read("docs", doc_id)

def load_session(sid):
    return read("sessions", sid) or {}

def save_session(sid, data):
    write("INSERT OR REPLACE INTO sessions VALUES (?, ?)", (sid, json.dumps(data)))

def save_file(doc_id, name, data):
    write("INSERT OR REPLACE INTO files VALUES (?, ?, ?)", (doc_id, name, data))

def delete_file(doc_id):
    write("DELETE FROM files WHERE id=?", (doc_id,))

def file_size(doc_id):
    with connect() as con:
        row = con.execute("SELECT length(bytes) FROM files WHERE id=?", (doc_id,)).fetchone()
    return row[0] if row else 0

def save_doc(doc_id, doc, entry=None):
    """Saves the table and its audit entry together."""
    with connect() as con, con:
        con.execute("INSERT OR REPLACE INTO docs VALUES (?, ?)", (doc_id, json.dumps(doc)))
        if entry:
            con.execute("INSERT INTO audit VALUES (?,?,?,?,?,?,?,?,?)", [doc_id, *entry])

def load_audit(doc_id):
    with connect() as con:
        rows = con.execute("SELECT ts, emp_id, emp_name, row_no, col, action, old, new "
                           "FROM audit WHERE doc=? ORDER BY rowid", (doc_id,)).fetchall()
    return pd.DataFrame(rows, columns=LOG)