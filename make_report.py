"""Generate the two-page A4 methods report for HCASA Homework 04."""

import argparse
from inspect import getsourcelines
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from ngrams import count_ngrams, read_transcripts, top_ngrams

WIDTH, HEIGHT = A4
MARGIN = 49
CONTENT_WIDTH = WIDTH - 2 * MARGIN
INK = HexColor("#161616")
GREEN = HexColor("#018D50")
GRAY = HexColor("#606060")
BAND = HexColor("#E6E6E6")
PALE = HexColor("#F3F3F3")
WORDMARK = Path(__file__).with_name("assets") / "tu-clausthal.png"

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=11, leading=15, textColor=INK)


def page_heading(pdf: Canvas, number: int, title: str) -> None:
    rail_left = WIDTH - 40
    pdf.setFillColor(BAND)
    pdf.rect(rail_left, 0, 28, HEIGHT, fill=1, stroke=0)
    pdf.drawImage(str(WORDMARK), 27, HEIGHT - 38, width=194, height=37)
    pdf.setFillColor(GRAY)
    pdf.setFont("Helvetica", 9)
    pdf.drawString(MARGIN, HEIGHT - 55, "HCASA  |  Homework 04")
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica", 26)
    pdf.drawString(MARGIN, HEIGHT - 87, title)
    pdf.setFillColor(GRAY)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(MARGIN, 33, "TU Clausthal, Institute for Informatics")
    pdf.drawString(MARGIN, 22, "DLR Braunschweig, Institute of Flight Guidance")
    pdf.drawRightString(WIDTH - MARGIN, 22, "HCASA  |  Winter 2026/27")
    pdf.drawCentredString(rail_left + 14, 22, str(number))


def paragraph(pdf: Canvas, text: str, top: float, indent: int = 0) -> float:
    block = Paragraph(text, BODY)
    _, height = block.wrap(CONTENT_WIDTH - indent, HEIGHT)
    block.drawOn(pdf, MARGIN + indent, top - height)
    return top - height


def section(pdf: Canvas, title: str, y: float) -> None:
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(MARGIN, y, title)


def flowchart(pdf: Canvas, top: float) -> None:
    steps = [
        ("Read the ZIP archive", "Open each .jcor member and decode its JSON."),
        ("Split the word sequence", "Read the specified field and split it on whitespace."),
        ("Slide a window for each n", "Count each consecutive sequence of 1 to 5 tokens."),
        ("Rank each set of counts", "Sort by count, then by phrase text to break ties."),
        ("Write the Excel workbook", "Export 100 rows and chart 30 of them for each n."),
    ]
    for index, (label, action) in enumerate(steps):
        if index:
            pdf.setStrokeColor(GREEN)
            x = WIDTH / 2
            pdf.line(x, top + 14, x, top + 3)
            pdf.line(x, top + 3, x - 3, top + 6)
            pdf.line(x, top + 3, x + 3, top + 6)

        pdf.setFillColor(PALE)
        pdf.rect(MARGIN, top - 42, CONTENT_WIDTH, 42, fill=1, stroke=0)
        pdf.setFillColor(GREEN)
        pdf.rect(MARGIN, top - 42, 3, 42, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(MARGIN + 13, top - 15, label)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica", 10)
        pdf.drawString(MARGIN + 13, top - 30, action)
        top -= 57


def write_report(archive: Path, output: Path) -> None:
    transcripts = list(read_transcripts(archive))
    counts = count_ngrams(transcripts)

    pdf = Canvas(str(output), pagesize=A4, invariant=True)
    pdf.setTitle("HCASA Homework 04 | Word n-gram analysis")
    page_heading(pdf, 1, "Word n-gram analysis")
    top = paragraph(
        pdf,
        f"The analysis counted adjacent words and transcript tokens from "
        f"{len(transcripts):,} radiotelephony records, using the "
        "<b>abstraction_layer_word_sequence</b> field of each .jcor file.",
        HEIGHT - 105,
    )
    section(pdf, "Implementation flow", top - 23)
    flowchart(pdf, top - 34)

    section(pdf, "Processing choices", 367)
    top = 353
    for bullet in [
        "<b>Environment.</b> The scripts run with Python 3.12 through uv in a Linux "
        "terminal. uv installs the dependencies listed in requirements.txt.",
        "<b>Input validation.</b> Each record must supply the target field as a "
        "string. An invalid record produces an error showing its archive path.",
        "<b>Tokenization.</b> Whitespace splitting handles repeated spaces and preserves "
        "case, apostrophes, partial words and annotation tokens such as [hes].",
        "<b>Window boundaries.</b> A window advances one token at a time and starts "
        "over for each transcript. Every occurrence contributes to the count.",
        "<b>Ties.</b> Equal counts are ordered by the original phrase text. This "
        "makes the order and membership at the cutoff reproducible.",
        "<b>Display.</b> XlsxWriter creates the five worksheets. The top-30 charts "
        "use absolute counts and vertical labels to fit longer sequences.",
    ]:
        pdf.setFillColor(GREEN)
        pdf.rect(MARGIN, top - 9, 4, 4, fill=1, stroke=0)
        top = paragraph(pdf, bullet, top, indent=13) - 7
    pdf.showPage()

    page_heading(pdf, 2, "Counting and results")
    section(pdf, "Counting loop", HEIGHT - 122)
    top = paragraph(
        pdf,
        "The inner loop takes a slice of length n at every starting position "
        "where the full sequence fits.",
        HEIGHT - 134,
    ) - 17
    lines, first_line = getsourcelines(count_ngrams)
    code_height = 22 + 15 * len(lines)
    pdf.setFillColor(PALE)
    pdf.rect(MARGIN, top - code_height, CONTENT_WIDTH, code_height, fill=1, stroke=0)
    pdf.setFont("Courier", 8.6)
    for index, line in enumerate(lines):
        baseline = top - 18 - index * 15
        pdf.setFillColor(GRAY)
        pdf.drawRightString(MARGIN + 23, baseline, str(first_line + index))
        pdf.setFillColor(INK)
        pdf.drawString(MARGIN + 33, baseline, line.rstrip())

    summary_top = top - code_height - 34
    section(pdf, "Corpus totals and leading sequences", summary_top)
    y = summary_top - 28
    columns = (MARGIN + 9, MARGIN + 143, MARGIN + 215, MARGIN + 231, WIDTH - MARGIN - 10)
    pdf.setFillColor(BAND)
    pdf.rect(MARGIN, y - 7, CONTENT_WIDTH, 22, fill=1, stroke=0)

    pdf.setFillColor(INK)
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawString(columns[0], y, "Order")
    pdf.drawRightString(columns[1], y, "Total windows")
    pdf.drawRightString(columns[2], y, "Distinct")
    pdf.drawString(columns[3], y, "First ranked sequence")
    pdf.drawRightString(columns[4], y, "Count")

    for order, frequencies in counts.items():
        y -= 24
        [(phrase, frequency)] = top_ngrams(frequencies, 1) or [("—", 0)]
        if order % 2:
            pdf.setFillColor(PALE)
            pdf.rect(MARGIN, y - 7, CONTENT_WIDTH, 22, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Helvetica", 10)
        pdf.drawString(columns[0], y, f"{order}-gram")
        pdf.drawRightString(columns[1], y, f"{frequencies.total():,}")
        pdf.drawRightString(columns[2], y, f"{len(frequencies):,}")
        pdf.drawString(columns[3], y, phrase)
        pdf.drawRightString(columns[4], y, f"{frequency:,}")

    leading_five = top_ngrams(counts[5], 2)
    if len(leading_five) == 2 and leading_five[0][1] == leading_five[1][1]:
        [(first, frequency), (second, _)] = leading_five
        paragraph(
            pdf,
            f"<b>{escape(first)}</b> and <b>{escape(second)}</b> "
            f"share the highest 5-gram count of {frequency:,}.",
            y - 27,
        )
    paragraph(
        pdf,
        "The analysis uses the course-provided transcripts.zip. The Excel workbook contains the "
        "ranked tables and histograms.",
        y - 73,
    )
    pdf.showPage()
    pdf.save()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("transcripts.zip"))
    parser.add_argument("--output", type=Path, default=Path("HW04_Method.pdf"))
    args = parser.parse_args()
    write_report(args.archive, args.output)


if __name__ == "__main__":
    main()
