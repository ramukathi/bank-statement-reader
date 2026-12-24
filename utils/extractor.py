"""Reads words and their positions, then rebuilds the statement table."""
import io, os, re, shutil
import pymupdf as fitz
import pytesseract
from PIL import Image

WINDOWS_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if not shutil.which("tesseract") and os.path.exists(WINDOWS_PATH):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_PATH

HEADERS = {"desc": ("description", "particulars", "narration"),
           "debit": ("debit", "withdrawals"), "credit": ("credit", "deposits"),
           "balance": ("balance",)}

def ocr_words(img):
    scale = 595 / img.width  # same units as an A4 PDF page
    d = pytesseract.image_to_data(img, config="--psm 6", output_type=pytesseract.Output.DICT)
    return [(l * scale, t * scale, (l + w) * scale, (t + h) * scale, s.strip())
            for l, t, w, h, s in zip(d["left"], d["top"], d["width"], d["height"], d["text"])
            if s.strip() not in ("", "|")]

def page_words(page):
    words = [w[:5] for w in page.get_text("words")]
    if len(words) > 15:          # normal (digital) PDF
        return words
    zoom = 2480 / page.rect.width  # scanned page: run OCR
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    return ocr_words(Image.open(io.BytesIO(pix.tobytes("png"))))

def to_lines(words):
    lines = []
    for w in sorted(words, key=lambda w: (w[1] + w[3]) / 2):
        y = (w[1] + w[3]) / 2
        if lines and abs(y - lines[-1][0]) < 5:
            lines[-1][1].append(w)
        else:
            lines.append((y, [w]))
    return [(y, sorted(ws)) for y, ws in lines]

def find_header(ws):
    found = {}
    for w in ws:
        for key, names in HEADERS.items():
            if w[4].lower().strip(":") in names:
                found[key] = w
    return found if len(found) == 4 else None

def parse_page(words, cols, rows):
    """Adds this page's transactions to rows. Returns (columns, opening balance)."""
    opening, last_y, in_table = None, None, False
    for y, ws in to_lines(words):
        text = " ".join(w[4] for w in ws)
        header = find_header(ws)
        if header:
            cols, in_table = header, True
            continue
        m = re.search(r"opening balance\D*?(-?[\d,]+\.\d{2})", text, re.I)
        if m:
            opening = m.group(1)
            continue
        if not cols or (not in_table and not re.match(r"\d", text)):
            continue
        num_start = min(cols[k][0] for k in ("debit", "credit", "balance")) - 25
        cell = {"Date": [], "Description": [], "debit": [], "credit": [], "balance": []}
        for w in ws:
            if w[0] < cols["desc"][0] - 5:
                cell["Date"].append(w[4])
            elif w[2] > num_start and re.search(r"\d", w[4]):
                key = min(("debit", "credit", "balance"), key=lambda k: abs(cols[k][2] - w[2]))
                cell[key].append(w[4])
            else:
                cell["Description"].append(w[4])
        c = {k: " ".join(v) for k, v in cell.items()}
        money = c["debit"] or c["credit"] or c["balance"]
        if re.search(r"\d", c["Date"]) or (money and not re.search("total|closing", text, re.I)):
            rows.append({"Date": c["Date"], "Description": c["Description"], "Debit": c["debit"],
                         "Credit": c["credit"], "Balance": c["balance"]})
            last_y, in_table = y, True
        elif last_y and y - last_y < 18 and c["Description"] and not c["Date"] and not money:
            rows[-1]["Description"] = (rows[-1]["Description"] + " " + c["Description"]).strip()
            last_y = y
    return cols, opening

def extract(data, filename, progress=None):
    rows, errors, cols, opening, done = [], [], None, "", 0
    if filename.lower().endswith(".pdf"):
        doc = fitz.open(stream=data, filetype="pdf")
        total, get = len(doc), lambda i: page_words(doc[i])
    else:
        total, get = 1, lambda i: ocr_words(Image.open(io.BytesIO(data)).convert("RGB"))
    for i in range(total):
        try:
            before = len(rows)
            cols, found = parse_page(get(i), cols, rows)
            opening = opening or found or ""
            if len(rows) == before:
                errors.append(f"Page {i + 1}: no transactions found.")
            else:
                done += 1
        except pytesseract.TesseractNotFoundError:
            errors.append(f"Page {i + 1}: Tesseract OCR is not installed (see README).")
        except Exception as e:
            errors.append(f"Page {i + 1}: {e}")
        if progress:
            progress((i + 1) / total, f"Processed page {i + 1} of {total}")
    return rows, opening, done, total, errors
