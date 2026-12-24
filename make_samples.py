"""Creates two fictional statements. Run: python make_samples.py"""
import pymupdf as fitz

ITEMS = [  # description, debit, credit
    ("Salary credit Example Widgets Ltd", 0, 85000), ("House rent payment", 22000, 0),
    ("Grocery purchase Green Basket", 2450, 0), ("Electricity bill", 1830, 0),
    ("ATM cash withdrawal", 5000, 0), ("Cab ride to office|reference TRIP-4471 evening", 420, 0),
    ("Fashion store purchase", 3999, 0), ("UPI transfer from Test Friend", 0, 1500),
    ("Income tax instalment", 6000, 0), ("Restaurant dinner", 1275, 0),
    ("NEFT transfer to savings|monthly goal reference 88213", 10000, 0),
    ("Internet broadband bill", 999, 0), ("Fuel station payment", 2100, 0),
    ("Interest earned", 0, 312), ("Book store order", 760, 0), ("Metro card recharge", 500, 0)]

def make(path, bank, header, datefmt, xs, swap, scanned, errors, show_opening):
    doc, balance = fitz.open(), 40000.0
    for i, (desc, dr, cr) in enumerate(ITEMS):
        if i % 8 == 0:
            page = doc.new_page()
            def put(x, y, s, right=False, size=10):
                page.insert_text((x - (fitz.get_text_length(s, fontsize=size) if right else 0), y), s, fontsize=size)
            put(40, 50, bank, size=16)
            put(40, 70, "Customer: Asha Example   Account: XXXX-0000   (FICTIONAL SAMPLE)")
            if i == 0 and show_opening:
                put(40, 90, "Opening Balance: 40,000.00")
            for k, (name, x) in enumerate(zip(header, xs)):
                put(x, 120, name, right=k > 1)
            put(260, 800, f"Page {i // 8 + 1} of 2")
            y = 145
        balance += cr - dr
        row = {"date": datefmt.format(i + 1), "dr": f"{dr:,.2f}" if dr else "",
               "cr": f"{cr:,.2f}" if cr else "", "bal": f"{balance:,.2f}", "desc": desc}
        row.update(errors.get(i, {}))
        amounts = [row["cr"], row["dr"]] if swap else [row["dr"], row["cr"]]
        lines = row["desc"].split("|")
        put(xs[0], y, row["date"]); put(xs[1], y, lines[0])
        for value, x in zip(amounts + [row["bal"]], xs[2:]):
            put(x, y, value, right=True)
        for extra in lines[1:]:
            y += 13
            put(xs[1], y, extra)
        y += 28
    if scanned:  # turn every page into a picture, like a real scan
        pictures = fitz.open()
        for n, p in enumerate(doc):
            pix = p.get_pixmap(dpi=200)
            if n == 0:
                pix.save("sample_statements/statement2_page1.png")
            pictures.new_page().insert_image(p.rect, stream=pix.tobytes("png"))
        doc = pictures
    doc.save(path, deflate=True)

make("sample_statements/statement1_northstar.pdf", "Northstar Fictional Bank",
     ["Date", "Description", "Debit", "Credit", "Balance"], "{:02d}/10/2026",
     [40, 110, 405, 480, 555], False, False,
     {3: {"date": "31/02/2026"}, 6: {"bal": "99,999.00"}, 9: {"dr": "1,2OO.00"},
      12: {"cr": "2,100.00"}}, True)
make("sample_statements/statement2_bluepeak_scanned.pdf", "BluePeak Imaginary Co-operative Bank",
     ["Txn Date", "Particulars", "Deposits", "Withdrawals", "Balance"], "{:02d} Nov 2026",
     [30, 110, 390, 480, 560], True, True,
     {4: {"desc": ""}, 8: {"bal": ""}, 13: {"bal": "12,345.00"}}, False)
