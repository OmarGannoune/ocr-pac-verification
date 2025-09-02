# PAC Document Verification — CLI (PaddleOCR)

**Short description**
Small CLI tool to run automated checklist verification on PAC/BOQ PDF files.
It preprocesses PDF pages → runs PaddleOCR → counts occurrences of checklist items → generates `verification_report.xlsx` and moves files to `verified/` or `to_review/`.

---

## Repository layout (expected)

```
/cli/
  ├─ main.py
  ├─ ocr_utils.py
  ├─ report_utils.py
  ├─ file_utils.py
  ├─ checklist.json
  ├─ requirements.txt        # optional (see below)
/input/                      # put PDFs here
/to_review/                  # created by tool (files that need manual check)
 /verified/                  # created by tool (files that passed)
```

---

## Quick start (recommended)

1. Create & activate a Python virtual environment (Linux/macOS):

```bash
python -m venv venv
source venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install Python dependencies (example `requirements.txt` provided below):

```bash
pip install -r requirements.txt
```

3. Install system dependency for `pdf2image` (required to convert PDF → images):

* Ubuntu / Debian:

```bash
sudo apt-get update
sudo apt-get install -y poppler-utils
```

* macOS (Homebrew):

```bash
brew install poppler
```

4. Prepare input files: place the PDF files to verify into the `input/` folder.

5. Run the CLI:

```bash
python main.py --checklist pac_moa
```

**Outputs created**

* `verification_report.xlsx` — Excel report summarising results.
* Files moved from `input/` into either `verified/` or `to_review/`.

---

## Example `requirements.txt`

Put this file in the `/cli/` folder and install via `pip install -r requirements.txt`.
(Adjust versions or add GPU-specific `paddlepaddle` packages according to your environment.)

```
paddleocr
pdf2image
opencv-python
pillow
numpy
pandas
openpyxl
```

> **Note:** `paddleocr` pulls `paddlepaddle` as dependency. If you need GPU acceleration, follow the official PaddlePaddle install instructions for the correct CUDA version (install the matching `paddlepaddle` wheel before `paddleocr`).

---

## `checklist.json` format

Example:

```json
{
  "pac_moa": {
    "Bill of Quantity": 2,
    "FN6 Radio": 2,
    "FN6 Installation Transmission": 2,
    "Bon de commande": 2,
    "FN6 civil work": 1
  },
  "pac_rfi": {
    "Doc X": 3
  }
}
```

* Keys at top level: checklist names (passed to `--checklist`).
* Values: mapping `document name -> expected minimum page count` (or count heuristic).

---

## Command-line options

* `--checklist` (required) — the checklist key defined in `checklist.json`, e.g. `pac_moa`.

Example:

```bash
python main.py --checklist pac_moa
```

---

## How it works (brief)

1. `main.py` loads the selected checklist from `checklist.json`.
2. Iterates over every `.pdf` file in `input/`.
3. `ocr_utils.process_pdf()`:

   * Converts PDF pages to images (`pdf2image`).
   * Runs PaddleOCR on each image.
   * Counts occurrences of checklist keywords on each page.
4. `report_utils.generate_excel_report()` builds `verification_report.xlsx` with colored cells indicating missing items.
5. `file_utils.move_files()` moves PDFs to `to_review/` if they don't meet checklist expectations, otherwise to `verified/`.

---

## Troubleshooting & notes

* **Poppler error / pdf2image fails**: Make sure `poppler-utils` (Linux) or `poppler` (macOS) is installed.
* **PaddleOCR / paddlepaddle**: When installing on GPU machines, install the appropriate `paddlepaddle` wheel for your CUDA version first (see official PaddlePaddle docs). Using the default `pip install paddleocr` on CPU-only machines is usually fine but can be slower.
* **No output rows / blank report**: make sure `input/` contains PDFs and that the checklist name exactly matches the key in `checklist.json`.
* **Case sensitivity**: the OCR pipeline lower-cases text and performs `doc.lower()` matching. Ensure checklist keys reflect visible words expected in documents (avoid special punctuation).
* **Excel colors**: `report_utils` highlights cells red/green depending on whether counts meet expected values.
* **File-moving behavior**: the script will `shutil.move()` files from `input/` to `verified/` or `to_review/`. If you want to keep original PDFs, copy them into `input/` or modify `file_utils.move_files()` to copy instead of move.
* **Performance**: OCR is CPU/GPU intensive. For many PDFs, run on a machine with GPU or batch using workers.

---

## Known quirks / suggested fixes

While preparing the README I noticed two small issues you may want to check:

1. In `ocr_utils.py` the function ends with `return results,` — the trailing comma makes the return a single-element tuple (e.g. `(results,)`). This may cause `report_utils` to receive a tuple instead of a mapping when building the DataFrame. If you see unexpected behaviour, remove the trailing comma so it reads:

```python
return results
```

2. `report_utils.generate_excel_report()` expects `data` to be a mapping `filename -> counts` where `counts` is a mapping `doc -> int`. If `ocr_utils.process_pdf()` returns a tuple, adjust `main.py` to extract the first element:

```python
result = process_pdf(filepath, selected_checklist)
if isinstance(result, tuple):
    result = result[0]
```