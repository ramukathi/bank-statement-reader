# 🏦 Automated Bank Statement Reader & Audit Portal

A web app that reads bank statements (PDF or image), turns them into a table of transactions, finds suspicious values and exports an audited Excel file.

**Live app:** https://bank-statement-reader-nvuckccnwgafnnfm7nwtrr.streamlit.app/?sid=bea601b9f54945d08aec1350624cb1d0

> ⚠️ This is a prototype. Use only fictional or sample statements.

## What it does
You upload a statement. The app extracts each transaction, categorizes it, checks it for mistakes and suggests corrections. A signed-in employee decides what to accept.

## Why it was built
- Typing statements by hand is slow and causes mistakes.
- Scanned statements cannot be searched or totalled.
- Wrong balances are easy to miss.
- Changes to financial data should show who made them and when.

## How it works
```
Upload → Read PDF / clean image → OCR → Build table
       → Validate → Review → Save → Export to Excel
```
1. Digital PDFs are read directly. Scans and photos are cleaned with OpenCV and read with OCR.
2. Word positions decide which column each value belongs to.
3. Each row is checked using `Previous Balance + Money In − Money Out = Balance`.
4. Problem cells are highlighted for the employee to resolve.
5. Every action is saved to the audit history.

## Features
- Upload PDF, JPG, JPEG, PNG, WEBP, TIFF or BMP
- Image straightening, shadow removal and contrast enhancement
- Local OCR, with optional Gemini vision AI
- Checks for dates, descriptions, categories, amounts, balances and duplicates
- In-cell **Approve / Delete / Don't Approve**, with controlled re-editing
- Original statement preview
- Pagination and filters
- Employee sign-in and audit history
- Saved work survives a page refresh
- Excel export with data and audit history

## Tech stack
| Tool | Used for |
|---|---|
| Python, Streamlit | App logic and web screen |
| PyMuPDF, Pillow | Reading PDFs and images |
| OpenCV, NumPy | Image cleaning |
| EasyOCR, Gemini (optional) | Text recognition |
| Pandas | Transaction tables |
| SQLite | Saved work and audit history |
| OpenPyXL | Excel export |

## Run it locally (Windows)

### 1. Install the tools
```powershell
winget install Python.Python.3.12
winget install Git.Git
winget install UB-Mannheim.TesseractOCR
```
Close and reopen PowerShell.

### 2. Clone the project
```powershell
git clone https://github.com/ramukathi/bank-statement-reader.git
cd bank-statement-reader
```

### 3. Install the libraries
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
This can take several minutes.

### 4. Start the app
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501. Press `Ctrl + C` to stop.

The first scanned file takes longer because EasyOCR downloads its models.

## Limitations
- Handwriting, blurry photos and unusual layouts may be read incorrectly.
- Sign-in is not real authentication.
- The audit history is not tamper-proof.
- Very large statements have not been load-tested.
- Cloud hosting may lose saved data after a restart.

## Future improvements
Secure login, a hosted database, automated tests, better handwriting recognition and support for more bank layouts.

## Author
**Ramu Kathi** · [github.com/ramukathi](https://github.com/ramukathi)