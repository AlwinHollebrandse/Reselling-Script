# Reselling-Script Auction PDF to CSV

Converts Auction Pdfs into a custom csv format per customer requirements

## One-time setup (Windows)

1. **Install Python,** Download fron https://www.python.org/downloads/ and run the installer.
    **Tick the bar "Add python.exe to PATH"** on the first screen, then click Install.
2. **Install pipenv.** Open the Start menu, type 'cmd', press Enter, and run: 
```
py -m pip install --user pipenv
```
3. **Put this folder somewhere easy to find** (for example, your Documents folder). It contains "parse_invoices.py", "Pipfile", "run.bat", and this README.

You only do these steps once. The first time you run the tool it will download what it needs, which takes a minute or two and needs internet.

## How to use it

Pick whichever option is easiest. All three do the same thing.

### Option 1: Drag and drop (recommended)

1. Put all your invoice PDFs into one folder (any folder, any location).
2. Drag that **folder** and drop it onto `run.bat`.
3. A black window opens and shows progress. When it says `Wrote N itens to...` press any key to close it.
4. The spreadsheet is in the **same folder as your PDFs**.

### Option 2: Double-click

1. Copy your invoice PDFs into this folder (next to `run.bat`).
2. Double-click `run.bat`.
3. The spreadsheet is created in this folder.

### Option 3: Command Line

Open Command Prompt in this folder and run:
```
py -m pipenv install
py -m pipenv run python parse_invoices.py "C:\path\to\your pdf folder"
```
Leave off the folder path to use this folder.

## The output file

- Named `Reselling-Itemized-YYYY-MM-DD.csv` using today's date (for example `Reselling-Itemized-2026-12-10.csv`).
- Columns: Auction, Item Id, Item Name, Lot, Quantity, Purchase Price, Retail Price, AI Suggested Price, List Price, Sales Price, Profit, Notes.
- Retail Price, AI Suggested Price, List Price, Sales Price, Profit, Notes are left blank for you to fill in.
- Item Id looks like `1-2026-12-10`, `2-2026-12-10`, and so on. Numbering starts at 1 on every run and continues across all PDFs in that run.

## Important: overwriting

- **Running the tool twice on the same day overwrites that day's CSV.** If you already typed prices or other notes into today's file, they will be lost.
- Before re-running on the same day, **rename or move** the existing CSV (for example, add "-edited" to the name).
- A run on a different day creates a new file and does not touch older ones.
- Every run reads seallee PDFs in the folder, so if you add new invoices later, put only the new ones in a fresh folder to aveld duplicate rovs.
- If the CSV is open in Excel when you run the tool, it can't save. Close the file first.

## Troubleshooting

- **"No PDF files found"**: the folder you used has no `.pdf` files.
- **`SKIPPED <file>`**: that PDF couldn't be read. The rest still process. Check that it is an unmodified Invoice.
- **"pipenv is not recognized"**: redo setup step 2, and make sure Python was installed with "Add python.exe to PATH" ticked.
- **Wrong or missing item names/prices**: send the PDF and the CSV to whoever gave you this tool.