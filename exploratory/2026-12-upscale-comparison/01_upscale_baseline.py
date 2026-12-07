#!/usr/bin/env python3
"""Test 1 - Resolution confound in the Multi-Codec repo (JPEG + WebP).

For each of the 24 Kodak images, encode three inputs at Q60/Q75/Q90 with the
same Pillow settings as scripts/encode_and_measure.py in the Multi-Codec repo:
  orig768   - data/originals/kodimNN.png (768x512 or 512x768), as published
  spdr      - data/KODIMNN_SPDR.jpg (2560x1707), as published
  up_bicubic, up_lanczos - the ORIGINAL PNG resized to the SPDR image's exact
              size with Pillow Image.BICUBIC / Image.LANCZOS. No other change.

JPEG: img.save(buf, "JPEG", quality=q, subsampling=0)   (same as repo)
WebP: img.save(buf, "WebP", quality=q)                   (same as repo)
BPP = file_size_bytes * 8 / (width * height), each image at its own size.

Also reports, per image, PSNR of the SPDR image against the bicubic upscale
of the original, and Avg |r| (mean absolute R-G, R-B, G-B Pearson r) of both.

Usage: python3 01_upscale_baseline.py /path/to/multi-codec-compression-response OUT_DIR
"""
import csv, io, sys, statistics as st
from pathlib import Path
import numpy as np
from PIL import Image

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
QS = (60, 75, 90)

def bpp(img, fmt, q):
    b = io.BytesIO()
    if fmt == "JPEG":
        img.save(b, "JPEG", quality=q, subsampling=0)
    else:
        img.save(b, "WebP", quality=q)
    w, h = img.size
    return len(b.getvalue()) * 8 / (w * h)

def avg_abs_r(a):
    c = np.corrcoef(a.reshape(-1, 3).T)
    return (abs(c[0, 1]) + abs(c[0, 2]) + abs(c[1, 2])) / 3

rows, geo = [], []
for i in range(1, 25):
    o = Image.open(repo / f"data/originals/kodim{i:02d}.png").convert("RGB")
    s = Image.open(repo / f"data/KODIM{i:02d}_SPDR.jpg").convert("RGB")
    ub = o.resize(s.size, Image.BICUBIC)
    ul = o.resize(s.size, Image.LANCZOS)
    imgs = {"orig768": o, "spdr": s, "up_bicubic": ub, "up_lanczos": ul}
    for fmt in ("JPEG", "WebP"):
        for q in QS:
            r = {"image": f"kodim{i:02d}", "codec": fmt, "quality": q}
            for k, im in imgs.items():
                r[f"bpp_{k}"] = round(bpp(im, fmt, q), 6)
            rows.append(r)
    a, b = np.asarray(s, float), np.asarray(ub, float)
    psnr = 10 * np.log10(255 ** 2 / ((a - b) ** 2).mean())
    geo.append({"image": f"kodim{i:02d}", "spdr_size": f"{s.size[0]}x{s.size[1]}",
                "psnr_spdr_vs_bicubic_upscale_dB": round(psnr, 3),
                "avg_abs_r_original": round(avg_abs_r(np.asarray(o, float)), 6),
                "avg_abs_r_spdr": round(avg_abs_r(a), 6)})

with open(out / "01_per_image_bpp.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(out / "01_per_image_spdr_vs_upscale.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(geo[0])); w.writeheader(); w.writerows(geo)

print(f"{'codec':5} {'Q':>3} {'orig768':>8} {'SPDR':>8} {'bicubic':>8} {'lanczos':>8}  red_SPDR red_bicubic red_lanczos  SPDR<bicubic")
for fmt in ("JPEG", "WebP"):
    for q in QS:
        sub = [r for r in rows if r["codec"] == fmt and r["quality"] == q]
        m = {k: st.mean(r[f"bpp_{k}"] for r in sub) for k in ("orig768", "spdr", "up_bicubic", "up_lanczos")}
        red = lambda k: 100 * (1 - m[k] / m["orig768"])
        n = sum(r["bpp_spdr"] < r["bpp_up_bicubic"] for r in sub)
        print(f"{fmt:5} {q:>3} {m['orig768']:8.4f} {m['spdr']:8.4f} {m['up_bicubic']:8.4f} {m['up_lanczos']:8.4f}  "
              f"{red('spdr'):7.1f}% {red('up_bicubic'):10.1f}% {red('up_lanczos'):10.1f}%   {n}/24")
p = [g["psnr_spdr_vs_bicubic_upscale_dB"] for g in geo]
print(f"\nPSNR SPDR vs bicubic upscale: mean {st.mean(p):.2f} dB, range {min(p):.2f}-{max(p):.2f}")
print("Mean |change| in Avg |r| (original -> SPDR): %.4f" % st.mean(abs(g['avg_abs_r_spdr'] - g['avg_abs_r_original']) for g in geo))
