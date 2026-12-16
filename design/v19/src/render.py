"""Render the v19 HTML sources to PDF and page PNGs with headless Chrome (Playwright).

    python design/v19/src/render.py
"""
import os
import subprocess
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "..", "build")
os.makedirs(BUILD, exist_ok=True)
JOBS = [("portfolio.html", "Hidden_Extremes_Portfolio_v19_design_prototype.pdf", None),
        ("poster.html", "Hidden_Extremes_Poster_v19_design_prototype.pdf", None)]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for src, out, _ in JOBS:
        if not os.path.exists(os.path.join(HERE, src)):
            continue
        pg = b.new_page()
        pg.goto("file://" + os.path.join(HERE, src))
        pg.wait_for_load_state("networkidle")
        pg.evaluate("document.fonts.ready")
        pg.pdf(path=os.path.join(BUILD, out), prefer_css_page_size=True, print_background=True)
        print("wrote", out)
    b.close()

for out in os.listdir(BUILD):
    if out.endswith(".pdf"):
        stem = os.path.join(BUILD, out[:-4])
        subprocess.run(["pdftoppm", "-r", "60", "-png", os.path.join(BUILD, out), stem], check=True)
