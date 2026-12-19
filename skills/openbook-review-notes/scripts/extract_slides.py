#!/usr/bin/env python3
"""Extract cleaned per-page text from course slide PDFs and optionally diff a merged PDF."""

import argparse
import os
import re
import sys

try:
    import pymupdf
except ImportError:
    print("ERROR: PyMuPDF is required. Install with: pip install pymupdf", file=sys.stderr)
    sys.exit(1)

BULLET_MAP = {
    "\uf06e": "- ",
    "\uf0d8": "  * ",
    "\uf070": "- ",
    "\uf0fc": "[v] ",
    "\uf06c": "- ",
    "\uf0b7": "- ",
    "\uf076": "- ",
    "\uf0a7": "- ",
    "\uf075": "- ",
    "\uf0e0": " -> ",
    "\uf0e8": " -> ",
    "\uf020": " ",
    "\u00d8": "- ",
    "\u2022": "- ",
    "": "- ",
    "": "- ",
    "": "  * ",
    "": "- ",
    "": "[v] ",
    "": "- ",
    "": "- ",
    "": "- ",
    "": "- ",
    "": "- ",
    "•": "- ",
}


def clean_text(text: str) -> str:
    for src, dst in BULLET_MAP.items():
        text = text.replace(src, dst)
    text = re.sub(r"[\ue000-\uf8ff]", " ", text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    out = []
    prev_empty = False
    for line in lines:
        if not line:
            if not prev_empty:
                out.append("")
            prev_empty = True
        else:
            out.append(line)
            prev_empty = False
    return "\n".join(out).strip()


def norm_fingerprint(text: str) -> str:
    s = re.sub(r"\s+", "", text)
    s = re.sub(r"\d+", "", s)
    return s.lower()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract cleaned text from slide PDFs and detect low-text pages."
    )
    parser.add_argument("--slides-dir", required=True, help="Directory containing lecture PDFs.")
    parser.add_argument("--out-dir", required=True, help="Output directory for .txt files.")
    parser.add_argument(
        "--merged-pdf",
        default=None,
        help="Optional merged PDF path/filename to diff against individual lecture PDFs.",
    )
    parser.add_argument(
        "--low-text-threshold",
        type=int,
        default=25,
        help="Character threshold below which a page is flagged as low-text (default: 25).",
    )
    parser.add_argument(
        "--skip",
        nargs="*",
        default=[],
        help="Optional PDF filenames inside slides-dir to skip.",
    )
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    merged_abs = None
    if args.merged_pdf:
        merged_abs = (
            args.merged_pdf
            if os.path.isabs(args.merged_pdf)
            else os.path.join(args.slides_dir, args.merged_pdf)
        )
        merged_abs = os.path.normcase(os.path.abspath(merged_abs))

    skip_set = {s.lower() for s in args.skip}
    pdf_files = []
    for fname in sorted(os.listdir(args.slides_dir)):
        if not fname.lower().endswith(".pdf"):
            continue
        if fname.lower() in skip_set:
            continue
        full = os.path.normcase(os.path.abspath(os.path.join(args.slides_dir, fname)))
        if merged_abs and full == merged_abs:
            continue
        pdf_files.append(fname)

    if not pdf_files:
        print(f"No lecture PDFs found in {args.slides_dir}", file=sys.stderr)
        return 1

    fingerprints = set()
    index_lines = ["# Slide Extraction Summary", ""]

    for idx, pdf_name in enumerate(pdf_files, start=1):
        pdf_path = os.path.join(args.slides_dir, pdf_name)
        doc = pymupdf.open(pdf_path)
        low_pages = []
        chunks = []
        for pno, page in enumerate(doc, start=1):
            cleaned = clean_text(page.get_text("text"))
            if len(cleaned) < args.low_text_threshold:
                low_pages.append(pno)
            fp = norm_fingerprint(cleaned)
            if len(fp) >= 20:
                fingerprints.add(fp[:120])
            chunks.append(f"=== PAGE {pno} ===\n{cleaned}")

        stem = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", os.path.splitext(pdf_name)[0]).strip("_")
        out_name = f"{idx:02d}_{stem}.txt"
        out_path = os.path.join(args.out_dir, out_name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(f"# SOURCE: {pdf_name} ({len(doc)} pages)\n\n")
            f.write("\n\n".join(chunks) + "\n")

        msg = (
            f"{out_name} <- {pdf_name}: {len(doc)}p, "
            f"low_txt_pages={len(low_pages)} {low_pages[:20]}"
        )
        print(msg)
        index_lines.append(f"- {msg}")

    if merged_abs and os.path.exists(merged_abs):
        doc_all = pymupdf.open(merged_abs)
        extra = []
        for pno, page in enumerate(doc_all, start=1):
            cleaned = clean_text(page.get_text("text"))
            fp = norm_fingerprint(cleaned)
            if len(fp) < args.low_text_threshold:
                continue
            if fp[:120] not in fingerprints:
                extra.append((pno, cleaned))

        print(
            f"\nMerged PDF ({os.path.basename(merged_abs)}): "
            f"total={len(doc_all)}p, unique_text_pages={len(extra)}"
        )
        index_lines.append(f"\nMerged PDF unique text pages: {len(extra)}")
        if extra:
            extra_path = os.path.join(args.out_dir, "extra_from_merged.txt")
            with open(extra_path, "w", encoding="utf-8") as f:
                f.write(f"# UNIQUE PAGES IN MERGED PDF ({len(extra)} pages)\n\n")
                for pno, txt in extra:
                    f.write(f"=== MERGED PAGE {pno} ===\n{txt}\n\n")
            print(f"Saved unique pages to {extra_path}")

    with open(os.path.join(args.out_dir, "INDEX.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(index_lines) + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
