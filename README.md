# Résumé reading check

Checks whether the dates in your résumé stay next to the right job when software reads the PDF.

I redesigned my résumé with the dates in a column on the left. It looked fine. One PDF reader understood it, and another put all the dates together in a block, away from the jobs. I only found out because I tried a second reader, so I turned that check into a small tool.

## Use it

You need Python 3.9 or later.

```bash
python3 -m pip install pypdf
python3 check.py resume.pdf
```

Add `--text` to see exactly what each reader gets.

## What it tells you

With [the dates in a column](examples/dates-in-a-column.pdf):

```
pypdf: all 3 date ranges stay with their job
PDFKit: 3 of 3 date ranges are separated from their job
  Mar 2024 – Present
  Jan 2021 – Feb 2024
  Sep 2018 – Dec 2020
```

With [the dates on the same line as the job](examples/dates-with-the-job.pdf):

```
pypdf: all 3 date ranges stay with their job
PDFKit: all 3 date ranges stay with their job
```

The person in the examples is made up.

## How to fix it

Write the job, the company and the dates on one line, in a single column: `Product Designer · Example Studio, Lisbon · Mar 2024 – Present`.

## Limits

- It uses pypdf and PDFKit, the reader built into macOS. On Windows and Linux only pypdf runs, so it can miss this problem.
- It isn't an applicant tracking system (ATS). Each one reads PDFs its own way, so a good result here is a good sign, not a guarantee.
- It looks for date ranges with years, in English or Spanish, such as `Sep 2025 – Present` or `2019 – 2022`. It doesn't judge the content.

## Who made it

Idea, criteria and testing by [Adrián Medina](https://adrianmedina.design), product designer. Code written by Claude Code.
