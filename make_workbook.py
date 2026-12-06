"""Export the five ranked n-gram tables to an Excel workbook."""

import argparse
from pathlib import Path

from xlsxwriter import Workbook

from ngrams import count_ngrams, read_transcripts, top_ngrams


def write_workbook(archive: Path, output: Path) -> None:
    counts = count_ngrams(read_transcripts(archive))
    with Workbook(output) as workbook:
        workbook.set_properties({
            "title": "HCASA Homework 04 | ATC word n-grams",
            "subject": "Absolute frequencies of contiguous word sequences",
        })
        heading = workbook.add_format({
            "bold": True, "font_size": 18, "font_color": "#153349",
        })
        note = workbook.add_format({"font_color": "#415564"})
        integer = workbook.add_format({"num_format": "#,##0"})

        for order, frequencies in counts.items():
            name = f"{order}-gram"
            rows = top_ngrams(frequencies)
            sheet = workbook.add_worksheet(name)
            sheet.hide_gridlines(2)
            sheet.set_column("A:A", 49)
            sheet.set_column("B:B", 15)
            sheet.set_row(0, 27)
            sheet.merge_range("A1:B1", f"{name} frequencies", heading)
            sheet.merge_range(
                "A2:B2",
                f"{len(frequencies):,} distinct sequences  |  {frequencies.total():,} windows counted",
                note,
            )
            sheet.freeze_panes(4, 0)
            sheet.write_row("A4", ["Word sequence", "Occurrences"])
            if rows:
                sheet.add_table(3, 0, 3 + len(rows), 1, {
                    "style": "Table Style Medium 2",
                    "data": rows,
                    "columns": [
                        {"header": "Word sequence"},
                        {"header": "Occurrences", "format": integer},
                    ],
                })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("transcripts.zip"))
    parser.add_argument("--output", type=Path, default=Path("HW04_Ngrams.xlsx"))
    args = parser.parse_args()
    write_workbook(args.archive, args.output)


if __name__ == "__main__":
    main()
