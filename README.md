# 🏦 Automated Bank Statement Reader & Audit Portal

A web app that reads bank statements (PDF or image), turns them into a table of transactions, finds suspicious values, and exports an audited Excel file.

**Live app:** [INSERT LIVE STREAMLIT APP LINK]

> ⚠️ This is a prototype. Use only fictional or sample statements.

## What it does
You upload a statement. The app extracts each transaction, puts it in a category, checks it for mistakes and suggests corrections. A signed-in employee decides what to accept.

## Why it was built
- Typing statements by hand is slow and causes mistakes.
- Scanned statements cannot be searched or totalled.
- Wrong balances are easy to miss.
- Changes to financial data should show who made them and when.

## How it works
```
Upload → Read PDF text / clean the image → OCR → Build table
       → Validate → Review in the grid → Save (SQLite) → Export to Excel
```
1. Digital PDFs are read directly. Scanned pages and photos are cleaned with OpenCV and read with OCR.
2. Word positions decide which column each value belongs to.
3. Each row is checked. The main rule is `Previous Balance + Money In − Money Out = Balance`.
4. Problem cells are highlighted, and the employee resolves them one by one.
5. Every action is saved to the audit history.

## Features
- Upload PDF, JPG, JPEG, PNG, WEBP, TIFF or BMP
- Image straightening, shadow removal and contrast enhancement
- Local OCR, with optional Gemini vision AI
- Checks for dates, descriptions, categories, amounts, balances and duplicates
- In-cell **Approve / Delete / Don't Approve**, and controlled re-editing
- Side-by-side view of the original statement
- Pagination and filters
- Employee sign-in and audit history
- Saved work survives a page refresh
- Excel export with the data and audit history

## Tech stack
| Tool | Used for |
|---|---|
| Python, Streamlit | App logic and web screen |
| PyMuPDF, Pillow | Reading PDFs and images |
| OpenCV, NumPy | Image cleaning |
| EasyOCR, Gemini (optional) | Text recognition |
| Pandas | Transaction tables |
| SQLite | Saving sessions, edits and audit history |
| OpenPyXL | Excel export |

## Run it on your computer (Windows)

### 1. Install once
Open PowerShell and run:
```powershell
winget install Python.Python.3.12
winget install Git.Git
winget install UB-Mannheim.TesseractOCR
```
Close and reopen PowerShell.

### 2. Clone the project
```powershell
git clone https://github.com/ramukathi/[REPOSITORY-NAME].git
cd [REPOSITORY-NAME]
```

### 3. Create a virtual environment and install libraries
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
This download is large and can take several minutes.

### 4. Start the app
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501. Press `Ctrl + C` to stop.

On macOS or Linux, use `python3 -m venv .venv`, `.venv/bin/python` in place of the Windows path, and install Git and Tesseract with your package manager.

### 5. Optional: Gemini key
Enter a key in the app, or set it before starting:
```powershell
$env:GEMINI_API_KEY="your-key"
```
Page images are then sent to Google. Never commit your key to GitHub.

## Try it
1. Sign in with a test ID such as `EMP101` and any name.
2. Upload a file from `sample_statements/`.
3. Click a highlighted cell and choose an action.
4. Refresh the page to see that your work is saved.
5. Export the Excel file and open the audit history sheet.

The first scanned file takes longer because EasyOCR downloads its models.

## Limitations
- Handwriting, blurry photos and unusual layouts may be read incorrectly. Always compare with the original.
- Sign-in checks the format only. It is not real authentication.
- The audit history is not tamper-proof.
- Very large statements have not been load-tested.
- Cloud hosting may lose locally saved data after a restart.

## Future improvements
Secure login, a hosted database, automated tests, better handwriting recognition and more bank layouts.

## Author
**Ramu Kathi** · [github.com/ramukathi](https://github.com/ramukathi)

Built with the help of an AI assistant.
