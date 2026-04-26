# pdf_to_jpg

Convert PDFs to high-quality JPGs. Each PDF gets its own folder named after the source file, with one JPG per page.

## Requirements

- Python 3.9+
- [PyMuPDF](https://pymupdf.readthedocs.io/) — auto-installed on first run if missing.

## Quick start

```bash
python3 pdf_to_jpg.py path/to/file.pdf
```

Produces `path/to/file/page_001.jpg`, `page_002.jpg`, … at **300 DPI**, **JPG quality 95**.

## Install as a global command (optional)

To call it as `pdf_to_jpg` from anywhere instead of `python3 pdf_to_jpg.py`:

```bash
./install.sh
```

This:
- Makes `pdf_to_jpg.py` executable.
- Symlinks it to `~/.local/bin/pdf_to_jpg`.
- Ensures `~/.local/bin` is on your `PATH` (adds a line to `~/.zshrc`, `~/.bash_profile`, or `~/.profile` depending on your shell).

Open a new terminal afterwards (or `source ~/.zshrc`) and run:

```bash
pdf_to_jpg --help
pdf_to_jpg ~/Desktop/report.pdf
```

**Uninstall:** `rm ~/.local/bin/pdf_to_jpg`. The symlink is the only thing the installer creates outside of this folder (besides the optional PATH line in your shell rc).

> Note: the symlink points back to `pdf_to_jpg.py` in this folder, so don't move or rename this directory after installing — or re-run `./install.sh` if you do.

## Behavior

- **Output location**: by default, the new folder is created next to each source PDF. Override with `-o/--output DIR` to send all output folders into one parent directory.
- **Folder name**: matches the PDF stem (`invoice.pdf` → `invoice/`).
- **Conflicts**: if the target folder already exists, a numbered sibling is created (`invoice_2/`, `invoice_3/`, …). Existing files are never overwritten.
- **Filenames**: `page_001.jpg`, `page_002.jpg`, … zero-padded to at least 3 digits (more if the PDF has 1000+ pages).
- **Recursion**: when you pass a directory, all `.pdf` files inside are processed recursively by default. Pass `--no-recursive` to limit to top-level files only.
- **Errors**: a corrupt or unreadable PDF is reported but does not stop the rest of the batch.

## Commands

### Convert a single PDF

```bash
python3 pdf_to_jpg.py report.pdf
```

→ creates `./report/page_001.jpg, …`

### Convert several PDFs at once

```bash
python3 pdf_to_jpg.py a.pdf b.pdf c.pdf
```

→ creates `./a/`, `./b/`, `./c/` each with their own JPGs.

### Convert every PDF in a folder (recursive)

```bash
python3 pdf_to_jpg.py ~/Documents/scans
```

→ walks `~/Documents/scans` and any subfolders. Each PDF gets a sibling output folder next to it.

### Convert only top-level PDFs in a folder

```bash
python3 pdf_to_jpg.py ~/Documents/scans --no-recursive
```

→ ignores PDFs in subfolders.

### Send all output to a single directory

```bash
python3 pdf_to_jpg.py ~/Documents/scans -o ~/Desktop/converted
```

→ creates `~/Desktop/converted/<pdfname>/` for each PDF, regardless of where the source PDF lives.

### Mix files and folders

```bash
python3 pdf_to_jpg.py one.pdf ~/Documents/scans extra.pdf
```

→ files are processed directly; folders are scanned. Duplicates are de-duplicated.

## Output structure

Given:

```
~/Desktop/
  invoice.pdf      (4 pages)
  contract.pdf     (12 pages)
```

After `python3 pdf_to_jpg.py ~/Desktop/invoice.pdf ~/Desktop/contract.pdf`:

```
~/Desktop/
  invoice.pdf
  invoice/
    page_001.jpg
    page_002.jpg
    page_003.jpg
    page_004.jpg
  contract.pdf
  contract/
    page_001.jpg
    page_002.jpg
    …
    page_012.jpg
```

Re-running the same command produces `invoice_2/` and `contract_2/` — originals untouched.

## Exit codes

- `0` — all PDFs converted successfully.
- `1` — no PDFs found in the given paths.
- `2` — at least one PDF failed (others may have succeeded; check stderr).

## Tuning

DPI (`300`) and JPG quality (`95`) are constants near the top of [pdf_to_jpg.py](pdf_to_jpg.py). Edit those if you need different output.
