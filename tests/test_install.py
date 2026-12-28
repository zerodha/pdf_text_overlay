# -*- coding: utf-8 -*-
"""
    test_install.py

    Install the package in a clean virtualenv and use it, so that a dependency
    missing from setup.py is caught even if the test environment has it.

    :copyright: (c) 2018 by Zerodha Technology.
    :license: see LICENSE for details.
"""
import os
import shutil
import subprocess
import sys
import venv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = """
import io
import sys

from pypdf import PdfReader
from pdf_text_overlay import pdf_writer

configuration = [{
    "page_number": 0,
    "variables": [{"name": "name", "x-coordinate": 100, "y-coordinate": 700}],
}]
with open(sys.argv[1], "rb") as pdf, open(sys.argv[2], "rb") as font:
    output = pdf_writer(pdf, configuration, {"name": "Overlay works"}, font)
    result = io.BytesIO()
    output.write(result)
assert "Overlay works" in PdfReader(result).pages[0].extract_text()
"""


def test_clean_install(tmp_path):
    # Build from a copy, so that build files do not end up in the repository
    source = tmp_path / "source"
    shutil.copytree(
        ROOT, str(source),
        ignore=shutil.ignore_patterns(".*", "build", "dist", "*.egg-info")
    )

    env_dir = tmp_path / "venv"
    venv.create(str(env_dir), with_pip=True)
    bin_dir = "Scripts" if sys.platform == "win32" else "bin"
    python = str(env_dir / bin_dir / "python")

    subprocess.check_call([python, "-m", "pip", "install", str(source)])
    subprocess.check_call(
        [
            python, "-c", SCRIPT,
            os.path.join(ROOT, "tests", "blank.pdf"),
            os.path.join(ROOT, "examples", "Lato-Italic.ttf"),
        ],
        cwd=str(tmp_path)
    )
