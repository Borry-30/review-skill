#!/usr/bin/env python3
"""Verify XeLaTeX build log, TOC numbering, mock question coverage, and render PNG previews."""

import argparse
import os
import re
import sys

try:
    import pymupdf
except ImportError:
    pymupdf = None


def parse_pages(spec: str, total: int) -> list[int]:
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        p = int(part)
        if p < 0:
            p = total + 1 + p
        if 1 <= p <= total:
            pages.add(p)
    return sorted(pages)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check LaTeX log metrics, verify PDF questions, and render sample PNG pages."
    )
    parser.add_argument("--tex-dir", required=True, help="Directory with compiled LaTeX outputs.")
    parser.add_argument("--jobname", required=True, help="Base filename without extension.")
    parser.add_argument("--preview-dir", default=None, help="Directory to save rendered PNG pages.")
    parser.add_argument(
        "--pages",
        default="1,2,3,4,-1",
        help="Comma-separated 1-based page numbers to render (negative counts from end).",
    )
    parser.add_argument("--dpi", type=int, default=130, help="DPI for PNG preview rendering.")
    parser.add_argument(
        "--overfull-threshold",
        type=float,
        default=15.0,
        help="Report Overfull hbox warnings wider than this many pt (default: 15.0).",
    )
    parser.add_argument(
        "--expect-questions",
        type=int,
        default=0,
        help="If > 0, check that numbered questions 1..N appear in PDF text.",
    )
    parser.add_argument(
        "--question-prefix",
        default="模拟题",
        help="Prefix before question numbers (default: 模拟题).",
    )
    args = parser.parse_args()

    log_path = os.path.join(args.tex_dir, f"{args.jobname}.log")
    toc_path = os.path.join(args.tex_dir, f"{args.jobname}.toc")
    pdf_path = os.path.join(args.tex_dir, f"{args.jobname}.pdf")

    if not os.path.exists(log_path):
        print(f"ERROR: Log file not found: {log_path}", file=sys.stderr)
        return 1

    with open(log_path, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()

    errs = [l for l in lines if l.startswith("! ")]
    missing_chars = sorted(set(l for l in lines if "Missing character:" in l))
    multiply_defined = [
        l for l in lines if "multiply-defined" in l or "multiply defined" in l
    ]
    undefined_refs = [
        l
        for l in lines
        if "undefined" in l.lower() and ("reference" in l.lower() or "citation" in l.lower())
    ]
    overfulls = []
    for l in lines:
        m = re.search(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", l)
        if m and float(m.group(1)) > args.overfull_threshold:
            overfulls.append(l)

    print(
        f"LOG CHECK: Fatal errors={len(errs)}, Missing chars={len(missing_chars)}, "
        f"Multiply-defined={len(multiply_defined)}, Undefined refs={len(undefined_refs)}, "
        f"Overfull>{args.overfull_threshold:g}pt={len(overfulls)}"
    )
    for label, items in [
        ("ERR", errs[:10]),
        ("MISSING_CHAR", missing_chars[:10]),
        ("MULT_DEF", multiply_defined[:5]),
        ("UNDEF_REF", undefined_refs[:10]),
        ("OVERFULL", overfulls[:10]),
    ]:
        for item in items:
            print(f"  [{label}] {item}")

    if os.path.exists(toc_path):
        print("\nTOC CHAPTERS:")
        with open(toc_path, encoding="utf-8", errors="ignore") as f:
            for l in f:
                if "{chapter}" in l:
                    print(" ", l.strip())

    has_failure = any([errs, missing_chars, multiply_defined, undefined_refs, overfulls])

    if not os.path.exists(pdf_path):
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    size_kb = os.path.getsize(pdf_path) / 1024
    if pymupdf is None:
        print(f"\nPDF exists ({size_kb:.1f} KB). Install pymupdf for text/PNG verification.")
        return 1 if has_failure else 0

    doc = pymupdf.open(pdf_path)
    last_chars = len(doc[-1].get_text("text")) if len(doc) else 0
    print(f"\nPDF CHECK: total_pages={len(doc)}, size={size_kb:.1f} KB, last_page_chars={last_chars}")

    if args.expect_questions > 0:
        full_text = "\n".join(p.get_text("text") for p in doc)
        missing_q = []
        for i in range(1, args.expect_questions + 1):
            pat = rf"{re.escape(args.question_prefix)}\s*{i}\s*[：:]"
            if not re.search(pat, full_text):
                missing_q.append(i)
        print(f"QUESTION CHECK (1..{args.expect_questions}, prefix='{args.question_prefix}'): missing={missing_q}")
        if missing_q:
            has_failure = True

    if args.preview_dir and len(doc):
        os.makedirs(args.preview_dir, exist_ok=True)
        pages = parse_pages(args.pages, len(doc))
        for pno in pages:
            out_path = os.path.join(args.preview_dir, f"page_{pno:02d}.png")
            doc[pno - 1].get_pixmap(dpi=args.dpi).save(out_path)
        print(f"RENDERED PREVIEW PAGES: {pages} -> {args.preview_dir}")

    return 1 if has_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
