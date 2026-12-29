import io
import pandas as pd
from openpyxl.styles import Font, PatternFill
from utils.validator import number

COLOURS = {"🔴": "F4CCCC", "🟡": "FFF2CC", "🟢": "D9EAD3"}

def to_excel(df, original, audit):
    out = df.copy()
    for col in ("Debit", "Credit", "Balance"):
        out[col] = [number(v)[0] if number(v)[0] is not None else v for v in out[col]]
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        out.to_excel(writer, sheet_name="Cleaned_Statement", index=False)
        original.to_excel(writer, sheet_name="Original extracted", index=False)
        audit.to_excel(writer, sheet_name="Audit_History", index=False)
        for ws in writer.sheets.values():
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        cell.data_type = "s"  # keep as text, never run as a formula
                    if isinstance(cell.value, float):
                        cell.number_format = "#,##0.00"
            for cell in ws[1]:
                cell.font = Font(bold=True)
                ws.column_dimensions[cell.column_letter].width = 22
        sheet = writer.sheets["Cleaned_Statement"]
        for i, status in enumerate(out["Validation Status"], start=2):
            fill = PatternFill("solid", fgColor=COLOURS[status[0]])
            for cell in sheet[i]:
                cell.fill = fill
    return buffer.getvalue()