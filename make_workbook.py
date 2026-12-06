"""Export ranked n-gram tables and histograms to an Excel workbook."""

import argparse
from pathlib import Path

from xlsxwriter import Workbook
from xlsxwriter.worksheet import Worksheet

from ngrams import count_ngrams, read_transcripts, top_ngrams


TABLE_HEADER_ROW = 3
CHART_LIMIT = 30


def insert_histogram(
    workbook: Workbook, sheet: Worksheet, order: int, row_count: int
) -> None:
    shown = min(CHART_LIMIT, row_count)
    first = TABLE_HEADER_ROW + 1
    last = TABLE_HEADER_ROW + shown
    chart = workbook.add_chart({"type": "column"})
    chart.add_series({
        "categories": [sheet.name, first, 0, last, 0],
        "values": [sheet.name, first, 1, last, 1],
        "fill": {"color": "#007F82"},
        "border": {"none": True},
        "gap": 45,
    })
    chart.set_title({
        "name": f"{order}-gram histogram | Top {shown}",
        "name_font": {"color": "#153349", "size": 15},
    })
    chart.set_x_axis({
        "interval_unit": 1,
        "num_font": {"rotation": -90, "size": 9, "color": "#415564"},
        "major_tick_mark": "none",
    })
    chart.set_y_axis({
        "name": "Occurrences",
        "min": 0,
        "num_format": "#,##0",
        "major_gridlines": {"visible": True, "line": {"color": "#DDE6EB"}},
    })
    chart.set_legend({"none": True})
    chart.set_size({"width": 1080, "height": 550})
    sheet.insert_chart("D2", chart)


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
            sheet.freeze_panes(TABLE_HEADER_ROW + 1, 0)
            if rows:
                sheet.add_table(TABLE_HEADER_ROW, 0, TABLE_HEADER_ROW + len(rows), 1, {
                    "style": "Table Style Medium 2",
                    "data": rows,
                    "columns": [
                        {"header": "Word sequence"},
                        {"header": "Occurrences", "format": integer},
                    ],
                })
                insert_histogram(workbook, sheet, order, len(rows))
            else:
                sheet.write_row(TABLE_HEADER_ROW, 0, ["Word sequence", "Occurrences"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("transcripts.zip"))
    parser.add_argument("--output", type=Path, default=Path("HW04_Ngrams.xlsx"))
    args = parser.parse_args()
    write_workbook(args.archive, args.output)


if __name__ == "__main__":
    main()
