#!/usr/bin/env python3
"""Summarize the December 2026 upscale comparison from its archived per-image CSV.

Reads only 01_per_image_bpp.csv in this folder; encodes nothing.
Reports, for each codec and quality: condition means, the difference between
the bicubic and SPDR means, the mean of per-image ratios, and per-image counts.

Usage: python3 summarize.py
"""
import csv
import statistics as st
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("01_per_image_bpp.csv"))))
assert len(rows) == 144, f"expected 144 rows, found {len(rows)}"
cols = ("orig768", "spdr", "up_bicubic", "up_lanczos")
total_bic = total_lan = 0
print(f"{'codec':5} {'Q':>3} {'SPDR':>9} {'bicubic':>9} {'lanczos':>9}  {'bic vs SPDR':>11}  "
      f"{'mean pair':>9}  SPDR<bic  SPDR<lan")
for codec in ("JPEG", "WebP"):
    for q in ("60", "75", "90"):
        sub = [r for r in rows if r["codec"] == codec and r["quality"] == q]
        assert len(sub) == 24
        m = {c: st.mean(float(r[f"bpp_{c}"]) for r in sub) for c in cols}
        pair = st.mean(float(r["bpp_spdr"]) / float(r["bpp_up_bicubic"]) - 1 for r in sub)
        nb = sum(float(r["bpp_spdr"]) < float(r["bpp_up_bicubic"]) for r in sub)
        nl = sum(float(r["bpp_spdr"]) < float(r["bpp_up_lanczos"]) for r in sub)
        total_bic += nb
        total_lan += nl
        print(f"{codec:5} {q:>3} {m['spdr']:9.6f} {m['up_bicubic']:9.6f} {m['up_lanczos']:9.6f}  "
              f"{100 * (m['up_bicubic'] / m['spdr'] - 1):+10.3f}%  {100 * pair:+8.3f}%  "
              f"{nb:>5}/24  {nl:>5}/24")
print(f"\nSPDR lower than bicubic in {total_bic}/144 and lower than Lanczos in {total_lan}/144 "
      "image-condition pairs (24 images, six conditions; not independent).")
print("'bic vs SPDR': bicubic mean relative to SPDR mean (negative = bicubic lower).")
print("'mean pair': mean of per-image (SPDR / bicubic - 1) (positive = SPDR higher on average).")
