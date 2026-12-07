# HCASA Homework 04

This project analyses word n-gram frequencies in the supplied air traffic control
radiotelephony transcripts for TU Clausthal's HCASA course, winter semester
2026/27.

Place the course-provided `transcripts.zip` beside this README. It contains the
`.jcor` JSON records used as input.

## Submission files

- [HW04_Ngrams.xlsx](HW04_Ngrams.xlsx) contains five sheets with the 100 most
  frequent sequences of each length. Each sheet includes an Excel column chart
  of its top 30 entries using absolute counts.
- [HW04_Method.pdf](HW04_Method.pdf) contains the flowchart, a code excerpt,
  six implementation notes, and corpus totals in two A4 pages.

## Reproduce the results

Run these commands from this directory. `uv` uses Python 3.12 and installs the
dependencies listed in `requirements.txt`.

```sh
uv run --no-project --python 3.12 --with-requirements requirements.txt python make_workbook.py
uv run --no-project --python 3.12 --with-requirements requirements.txt python make_report.py
```

The analysis splits the `abstraction_layer_word_sequence` field on whitespace,
preserving case and other characters, including transcript annotations. It
counts every overlapping window within each transcript. Equal counts are
ordered by phrase text so ties at the table and chart cutoffs are reproducible.

The supplied archive contains 1,137 transcripts and 19,050 whitespace-delimited
tokens. The course PDF and input archive are kept locally.
