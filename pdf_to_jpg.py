#!/usr/bin/env python3
"""Convert PDFs to high-quality JPGs, one folder per source PDF."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("pymupdf not found. Installing...", file=sys.stderr)
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "pymupdf"],
        check=True,
    )
    import pymupdf

DPI = 300
JPG_QUALITY = 95


def collect_pdfs(paths: list[Path], recursive: bool) -> list[Path]:
    found: list[Path] = []
    for p in paths:
        if not p.exists():
            print(f"warning: path not found: {p}", file=sys.stderr)
            continue
        if p.is_file():
            if p.suffix.lower() == ".pdf":
                found.append(p)
            else:
                print(f"warning: not a PDF, skipping: {p}", file=sys.stderr)
        elif p.is_dir():
            pattern = "**/*.pdf" if recursive else "*.pdf"
            found.extend(q for q in p.glob(pattern) if q.is_file())

    seen: set[Path] = set()
    unique: list[Path] = []
    for f in found:
        r = f.resolve()
        if r not in seen:
            seen.add(r)
            unique.append(f)
    unique.sort()
    return unique


def pick_output_dir(pdf: Path, override: Path | None) -> Path:
    parent = override if override is not None else pdf.parent
    stem = pdf.stem
    candidate = parent / stem
    n = 2
    while candidate.exists():
        candidate = parent / f"{stem}_{n}"
        n += 1
    candidate.mkdir(parents=True, exist_ok=False)
    return candidate


def convert_pdf(pdf: Path, out_dir: Path) -> int:
    doc = pymupdf.open(pdf)
    try:
        page_count = doc.page_count
        width = max(3, len(str(page_count)))
        for i in range(page_count):
            page = doc.load_page(i)
            pix = page.get_pixmap(dpi=DPI)
            out_path = out_dir / f"page_{i + 1:0{width}d}.jpg"
            pix.save(out_path, jpg_quality=JPG_QUALITY)
            print(f"  [{i + 1}/{page_count}] {pdf.name} -> {out_path.name}")
        return page_count
    finally:
        doc.close()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert PDFs to 300 DPI JPGs, one folder per PDF.",
    )
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="PDF files and/or directories containing PDFs.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Parent directory for output folders (default: alongside each PDF).",
    )
    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="When given a directory, only convert top-level PDFs (no subfolders).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    override = args.output.expanduser().resolve() if args.output else None
    if override is not None:
        override.mkdir(parents=True, exist_ok=True)

    pdfs = collect_pdfs([p.expanduser() for p in args.paths], recursive=not args.no_recursive)
    if not pdfs:
        print("No PDFs found.", file=sys.stderr)
        return 1

    print(f"Found {len(pdfs)} PDF(s).")
    converted = 0
    total_pages = 0
    out_dirs: list[Path] = []
    for pdf in pdfs:
        try:
            out_dir = pick_output_dir(pdf, override)
        except OSError as e:
            print(f"error: cannot create output dir for {pdf}: {e}", file=sys.stderr)
            continue
        print(f"\n{pdf} -> {out_dir}/")
        try:
            pages = convert_pdf(pdf, out_dir)
        except Exception as e:
            print(f"error: failed to convert {pdf}: {e}", file=sys.stderr)
            continue
        converted += 1
        total_pages += pages
        out_dirs.append(out_dir)

    print(
        f"\nConverted {converted}/{len(pdfs)} PDF(s), {total_pages} page(s) total."
    )
    if out_dirs:
        print("Output folders:")
        for d in out_dirs:
            print(f"  {d}")
    return 0 if converted == len(pdfs) else 2


if __name__ == "__main__":
    sys.exit(main())
