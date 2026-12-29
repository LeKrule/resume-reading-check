#!/usr/bin/env python3
"""Read a résumé PDF with two different readers and flag dates that lost their job.

Usage: python3 check.py resume.pdf [--text]
"""
import argparse
import re
import subprocess
import sys

MONTH = r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|ene|abr|ago|dic)[a-z]*\.?\s+)?"
DATE = MONTH + r"(?:19|20)\d{2}"
NOW = r"(?:present|now|today|current|actualidad|presente|hoy)"
RANGE = re.compile(rf"{DATE}\s*(?:-|–|—|to|a)\s*(?:{DATE}|{NOW})", re.I)

# macOS only: the text PDFKit extracts, the engine behind Preview.
PDFKIT = """
ObjC.import('PDFKit');
function run(argv) {
  const doc = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(argv[0]));
  return doc.isNil() ? '' : ObjC.unwrap(doc.string);
}
"""


def read_pypdf(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("pypdf is missing. Install it with: python3 -m pip install pypdf")
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def read_pdfkit(path):
    done = subprocess.run(
        ["osascript", "-l", "JavaScript", "-e", PDFKIT, path],
        capture_output=True, text=True, check=True,
    )
    return done.stdout


def loose_dates(text):
    """Date ranges on a line with no other words, or sharing it with other ranges."""
    found = []
    for line in text.splitlines():
        ranges = RANGE.findall(line)
        rest = re.sub(r"[\W_]+", "", RANGE.sub("", line))
        if ranges and (len(ranges) > 1 or not rest):
            found.extend(ranges)
    return found


def main():
    parser = argparse.ArgumentParser(description="Check how two PDF readers see your résumé.")
    parser.add_argument("pdf")
    parser.add_argument("--text", action="store_true", help="also print the text each reader gets")
    args = parser.parse_args()

    readers = {"pypdf": read_pypdf}
    if sys.platform == "darwin":
        readers["PDFKit"] = read_pdfkit
    else:
        print("PDFKit only exists on macOS, so this run uses one reader.\n")

    problems = False
    for name, read in readers.items():
        try:
            text = read(args.pdf)
        except Exception as error:
            sys.exit(f"{name} could not open {args.pdf}: {error}")
        total, loose = len(RANGE.findall(text)), loose_dates(text)
        if not text.strip():
            verdict = "no text found, the PDF is probably an image"
        elif not total:
            verdict = "text found, but no date ranges to check"
        elif loose:
            verdict = f"{len(loose)} of {total} date ranges are separated from their job"
        else:
            verdict = f"all {total} date ranges stay with their job"
        problems = problems or not text.strip() or bool(loose)
        print(f"{name}: {verdict}")
        for date in loose:
            print(f"  {date}")
        if args.text:
            print(f"\n{text.strip()}\n")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
