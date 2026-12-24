# Scanned Bank Statement Reader

## Setup on Windows (PowerShell)
1. Install Python 3.12: `winget install Python.Python.3.12`
2. Install Tesseract OCR: `winget install UB-Mannheim.TesseractOCR`
   (keep the default folder `C:\Program Files\Tesseract-OCR`)
3. Close and reopen PowerShell, unzip the project, then:

```powershell
cd "$HOME\Downloads\scanned-bank-statement-reader"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
The browser opens at http://localhost:8501. Press Ctrl+C to stop.

## What each file does
| File | Job |
|---|---|
| app.py | The screen: upload, dashboard, editable table, download |
| utils/extractor.py | Reads PDFs/images (OCR if scanned) and builds rows |
| utils/categorizer.py | Picks a category using keywords |
| utils/validator.py | Finds suspicious values |
| utils/exporter.py | Creates the coloured Excel file |
| make_samples.py | Recreates the fictional statements |
| requirements.txt | List of libraries |
| exports/ | A place to keep your downloaded Excel files |

## Test each feature (demo script)
1. Upload `statement1_northstar.pdf`: 16 transactions, 2 pages, two-line descriptions joined.
2. See red rows: invalid date, balance mismatch, `1,2OO.00` (letter O), both debit and credit.
3. Change `31/02/2026` to `04/10/2026`: that row turns green at once.
4. Change `1,2OO.00` to `1275.00`: the number error clears.
5. Upload `statement2_bluepeak_scanned.pdf` (tests OCR and a different layout).
   The first row is yellow until you type `40000` as the opening balance.
6. Upload `statement2_page1.png` to test image upload.
7. Change a description to "Pizza order": the category becomes Food.
8. Download Excel: check the Corrected and Original extracted sheets.

A wrong balance can also flag the row after it, because that row is checked against it.

## Limits
Needs a table with Date, Description, Debit/Withdrawals, Credit/Deposits and Balance headings.
Works best on straight, clear scans. Always compare the rows with the original statement.
