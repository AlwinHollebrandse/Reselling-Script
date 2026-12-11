"""Parse auction invoice PDFs in a folder into one 'Reselling Itemized <date>.csv'."""
import csv
import re
import sys
import traceback
from collections import Counter
from datetime import date
from pathlib import Path

LABEL = re.compile(r"^(Lot|Model|Quantity|Site|Location|Dimensions|Picked up)\b")
NOISE = re.compile(r"^(\d{1,2}/\d{1,2}/\d{2,4},|\S+://)")
LOT = re.compile("^Lot:\s*(\S+)")
QTY = re.compile("^Quantity:\s*(\d+)")
MONEY = re.compile(r"^\$[\d,]+\.\d\d$")
Y_TOL=3

COLUMNS = ["Auction", "Item Id", "Item Name", "Lot", "Quantity", "Purchase Price",
           "Retail Price", "AI Suggested Price", "List Price", "Sales Price", "Profit", "Notes"]
SUM_COLUMNS = ["Purchase Price", "Retail Price", "AI Suggested Price", "List Price", "Sales Price", "Profit"]


def read_pdf(path):
    """Return (page-1 text, text lines, totals). Lines/totals are (page, top, ...) tuples. """
    import pdfplumber

    lines, totals = [], []
    with pdfplumber.open(path) as pdf:
        first_text = pdf.pages[0].extract_text() or ""
        for p, page in enumerate(pdf.pages):
            words = page.extract_words(extra_attrs=["fontname", "size"])
            drop = set()
            for i, w in enumerate(words):
                if w["text"] != "Total":
                    continue
                cands = [(m["x0"], j) for j, m in enumerate(words)
                        if MONEY.match(m["text"]) and abs(m["top"] - w["top"]) < Y_TOL and m["x0"] > w["x0"]]
                if cands:
                    j = min(cands)[1]
                    drop.update({i, j})
                    totals.append((p, w["top"], words[j]["text"]))
            rows = []
            for i, w in sorted(enumerate(words), key=lambda t: t[1] ["top"]):
                if i in drop:
                    continue
                if rows and abs(w["top"] - rows[-1][0]) <= Y_TOL:
                    rows[-1][1].append(w)
                else:
                    rows.append([w["top"], [w]])
            for top, ws in rows:
                ws.sort(key=lambda w: w["x0"])
                fonts = Counter()
                for w in ws:
                    fonts[(w["fontname"], round (w["size"], 1))] += len(w["text"])
                lines.append((p, top, " ".join(w["text"] for w in ws), fonts.most_common(1)[0][0]))
    return first_text, lines, sorted(totals)


def parse_auction(first_text):
    m = re.search(r"Auction\s*#\s*(\w+)", first_text)
    return m.group(1) if m else ""


def parse_items(lines, totals):
    """lines: (page, top, text, font) in reading order. Returns [(name, lot, qty, total)]."""
    lines = [l for l in lines if not NOISE.match(l[2])]
    start = next((i for i, l in enumerate(lines) if l[2] == "Items"), None)
    if start is None:
        return []
    end = next((i for i in range(start + 1, len(lines))
                if lines[i][2].startswith("Date") and "Memo" in lines[i][2]), len(lines))
    sec = lines[start + 1:end]
    lot_idx = [i for i, l in enumerate(sec) if LOT.match(l[2])]
    used, items = set(), []
    for n, k in enumerate(lot_idx):
        page, top = sec[k][0], sec[k][1]
        block = []
        j = k - 1
        while j >= 0 and sec[j][0] == page and not LABEL.match(sec[j][2]) and j not in lot_idx:
            block.insert(0, sec[j])
            j -= 1
        name_lines = []
        for l in block:
            if name_lines and l[3] != name_lines[0][3]:
                break
            name_lines.append(l)
        nxt = lot_idx[n + 1] if n + 1 < len(lot_idx) else len(sec)
        qty = next((QTY.match(l[2]).group(1) for l in sec[k + 1:nxt] if QTY.match(l[2])), "")
        total = ""
        for t, (tp, tt, ant) in enumerate(totals):
            if t not in used and (tp, tt) >= (page, top - Y_TOL):
                used.add(t)
                total = ant
                break
        name = ""
        for l in name_lines:
            name += l[2] if not name or name.endswith("-") else " " + l[2]
        items.append((name, LOT.match(sec[k][2]).group(1), qty, total))
    return items


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    today = date.today().isoformat()
    out = folder / f"Reselling Itemized {today}.csv"
    pdfs = sorted(folder.glob("*.pdf"), key=lambda p: p.name.lower())
    if not pdfs:
        print("No PDF files found in (folder)")
        return 1
    rows = []
    for pdf in pdfs:
        try:
            first_text, lines, totals = read_pdf(pdf)
            auction = parse_auction(first_text)
            items = parse_items(lines, totals)
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)[-1]
            print(f"SKIPPED {pdf.name}: {e} (line {tb.lineno} in {tb.name}: {tb.line})")
            continue
        print(f"{pdf.name}: auction {auction or '?'}, {len(items)} items")
        for name, lot, qty, total in items:
            rows.append({"Auction": auction, "Item Id": f"{len(rows) + 1} - {today}", "Item Name": name,
                        "Lot": lot, "Quantity": qty, "Purchase Price": total})
    item_count = len(rows)
    if rows:
        last = len(rows) + 1
        total_row = {"Item Name": "Total"}
        for col in SUM_COLUMNS:
            letter = chr(ord("A") + COLUMNS.index(col))
            total_row[col] = f"=SUM({letter}2:{letter}{last})"
        rows.append(total_row)
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w =csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {item_count} items to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
