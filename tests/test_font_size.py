# -*- coding: utf-8 -*-
import io
import os
import re

from PyPDF2 import PdfReader
from reportlab.pdfgen import canvas

from pdf_text_overlay import pdf_writer

FONT = os.path.join(
    os.path.dirname(__file__), "..", "examples", "Lato-Italic.ttf"
)


def _blank_pdf():
    buf = io.BytesIO()
    can = canvas.Canvas(buf)
    can.showPage()
    can.save()
    buf.seek(0)
    return buf


def _font_sizes(output):
    buf = io.BytesIO()
    output.write(buf)
    data = PdfReader(buf).pages[0].get_contents().get_data()
    return [
        float(size)
        for size in re.findall(rb"/[A-Za-z0-9+]+\s+([\d.]+)\s+Tf", data)
    ]


def test_font_size_does_not_leak_to_next_variable():
    configuration = [{
        "page_number": 0,
        "variables": [
            {"name": "big", "x-coordinate": 100, "y-coordinate": 700,
             "font_size": 30},
            {"name": "small", "x-coordinate": 100, "y-coordinate": 650},
        ],
    }]
    with open(FONT, "rb") as font:
        output = pdf_writer(
            _blank_pdf(), configuration,
            {"big": "BIG", "small": "SMALL"}, font,
        )
    assert _font_sizes(output)[-2:] == [30, 10]


def test_pdf_writer_font_size_is_used():
    configuration = [{
        "page_number": 0,
        "variables": [
            {"name": "name", "x-coordinate": 100, "y-coordinate": 700},
        ],
    }]
    with open(FONT, "rb") as font:
        output = pdf_writer(
            _blank_pdf(), configuration, {"name": "Name"}, font,
            font_size=14,
        )
    assert _font_sizes(output)[-1:] == [14]
