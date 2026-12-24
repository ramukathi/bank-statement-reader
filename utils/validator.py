import re
from datetime import datetime
import pandas as pd
from utils.categorizer import categorize, CATEGORIES

FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%Y-%m-%d")
NAMES = {"Date": "Date", "Description": "Description", "Category": "Category",
         "Debit": "Money Out", "Credit": "Money In", "Balance": "Balance"}

def text(value):
    s = "" if value is None or pd.isna(value) else str(value).strip()
    return "" if s.lower() in ("not found", "none", "nan") else s

def number(value):
    """Returns (number or None, is_invalid)."""
    s = text(value).replace(",", "").replace("₹", "")
    if not s:
        return None, False
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return float(s), False
    return None, True

def parse_date(value):
    for f in FORMATS:
        try:
            return datetime.strptime(text(value), f), f
        except ValueError:
            pass
    return None

def money(x):
    return "" if x is None or abs(x) < 0.005 else f"{x:,.2f}"

def guess_date(rows, i):
    before = next((d for r in reversed(rows[:i]) if (d := parse_date(r["Date"]))), None)
    after = next((d for r in rows[i + 1:] if (d := parse_date(r["Date"]))), None)
    if before and after:
        return (before[0] + (after[0] - before[0]) / 2).strftime(before[1])
    near = before or after
    return near[0].strftime(near[1]) if near else None

def follows(row, balance):
    """Does the next row's balance agree with this balance?"""
    if row is None or balance is None:
        return False
    b = number(row["Balance"])[0]
    d, c = number(row["Debit"])[0] or 0, number(row["Credit"])[0] or 0
    return b is not None and abs(balance - d + c - b) < 0.01

def analyse(df, opening=""):
    """Returns (table with statuses, list of issues with suggested values)."""
    rows = df.to_dict("records")
    previous, seen, issues, statuses, notes = number(opening)[0], set(), [], [], []
    for i, (row_id, r) in enumerate(zip(df.index, rows)):
        found, extra = {}, []   # column -> (kind, suggestion, is_red)

        def flag(col, kind, suggestion, red=True):
            found.setdefault(col, (kind, suggestion, red))

        debit, bad_d = number(r["Debit"])
        credit, bad_c = number(r["Credit"])
        balance, bad_b = number(r["Balance"])
        diff = None if previous is None or balance is None else round(balance - previous, 2)
        out_fix = money(-diff) if diff is not None and diff < 0 else None
        in_fix = money(diff) if diff is not None and diff > 0 else None

        if not parse_date(r["Date"]):
            flag("Date", "missing/invalid date", guess_date(rows, i))
        if bad_d: flag("Debit", "invalid Money Out", out_fix)
        if bad_c: flag("Credit", "invalid Money In", in_fix)
        if debit is not None and debit < 0: flag("Debit", "negative Money Out", money(-debit))
        if credit is not None and credit < 0: flag("Credit", "negative Money In", money(-credit))
        if debit and credit:
            if diff is not None and diff > 0:
                flag("Debit", "both Money Out and Money In", "")
            else:
                flag("Credit", "both Money Out and Money In", "")
        if debit is None and credit is None and not (bad_d or bad_c):
            col = "Credit" if in_fix else "Debit"
            flag(col, f"missing {NAMES[col]}", in_fix or out_fix)

        if debit and credit and diff:
            # check the balance using only the amount that will be kept
            debit, credit = (None, credit) if diff > 0 else (debit, None)
        expected = None
        if previous is not None and not (bad_d or bad_c):
            expected = round(previous - (debit or 0) + (credit or 0), 2)
        carry = balance if balance is not None else expected
        if balance is None:
            flag("Balance", "invalid balance" if bad_b else "missing balance",
                 None if expected is None else money(expected), bad_b)
        elif expected is not None and abs(expected - balance) > 0.01:
            nxt = rows[i + 1] if i + 1 < len(rows) else None
            # if the next row agrees with this balance, the amount is the wrong value
            if follows(nxt, balance) and diff:
                col = "Credit" if diff > 0 else "Debit"
                flag(col, f"mismatch in {NAMES[col]}", money(abs(diff)))
            else:
                flag("Balance", "mismatch in balance", money(expected))
                if follows(nxt, expected):
                    carry = expected
        elif expected is None:
            extra.append("Balance check unavailable")

        amount = text(r["Debit"]) or text(r["Credit"]) or "no amount"
        if not text(r["Description"]):
            flag("Description", "missing description", f"Unknown Transaction - {amount}", False)
        rule = categorize(r["Description"])
        if r["Category"] not in CATEGORIES or (r["Category"] == "Other" and rule != "Other"):
            flag("Category", "missing/uncategorized category", rule, False)
        key = tuple(text(r[c]) for c in ("Date", "Description", "Debit", "Credit", "Balance"))
        if key in seen:
            flag("Row", "possible duplicate", None, False)
        seen.add(key)
        previous = carry

        for col, (kind, suggestion, _) in found.items():
            issues.append({"id": row_id, "col": col, "kind": kind, "suggestion": suggestion,
                           "old": " | ".join(key) if col == "Row" else str(r[col])})
        red = any(v[2] for v in found.values())
        statuses.append("🔴 Invalid" if red else "🟡 Needs review" if found or extra else "🟢 Valid")
        notes.append("; ".join([v[0] for v in found.values()] + extra))
    result = df.copy()
    result["Validation Status"], result["Issues"] = statuses, notes
    return result, issues