#!/usr/bin/env python3
"""
Multi-Codec Compression Response — Encode & Measure
Encodes 24 SPDR-processed Kodak images and 24 originals through
JPEG, JPEG XL, AVIF, and WebP at Q60, Q75, and Q90.

Outputs per-image JSON measurements and codec summary JSONs.

Requirements:
    pip install numpy Pillow
    brew install jpeg-xl libavif

Usage:
    python3 scripts/encode_and_measure.py
"""

import os
import sys
import json
import hashlib
import subprocess
import numpy as np
from PIL import Image
from pathlib import Path


# ── paths ────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
SPDR_DIR = ROOT / "data"
ORIG_DIR = ROOT / "data" / "originals"
DATA_DIR = ROOT / "data"
SUMMARY_DIR = DATA_DIR / "summary"

CODECS = ["jpeg", "jxl", "avif", "webp"]
QUALITIES = [60, 75, 90]


# ── helpers ──────────────────────────────────────────────────────────────
def sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_bpp(filepath):
    """Get BPP for any image file, handling JXL and AVIF decoding."""
    filepath = Path(filepath)
    ext = filepath.suffix.lower()
    file_size = os.path.getsize(filepath)

    if ext == ".jxl":
        tmp = filepath.with_suffix(".bpp_tmp.png")
        subprocess.run(["djxl", str(filepath), str(tmp)], capture_output=True)
        img = Image.open(tmp)
        w, h = img.size
        img.close()
        tmp.unlink(missing_ok=True)
    elif ext == ".avif":
        tmp = filepath.with_suffix(".bpp_tmp.png")
        subprocess.run(["avifdec", str(filepath), str(tmp)], capture_output=True)
        img = Image.open(tmp)
        w, h = img.size
        img.close()
        tmp.unlink(missing_ok=True)
    else:
        img = Image.open(filepath)
        w, h = img.size
        img.close()

    pixels = w * h
    bpp = file_size * 8 / pixels
    return round(bpp, 4), file_size, w, h


def measure_image(filepath):
    """Measure an image file and return the standard JSON schema."""
    filepath = Path(filepath)
    ext = filepath.suffix.lower()

    # Pillow can't open JXL or AVIF — decode to temp PNG first
    if ext == ".jxl":
        tmp = filepath.with_suffix(".measure.png")
        subprocess.run(["djxl", str(filepath), str(tmp)], capture_output=True)
        img = Image.open(tmp)
        file_size = os.path.getsize(filepath)
    elif ext == ".avif":
        tmp = filepath.with_suffix(".measure.png")
        subprocess.run(["avifdec", str(filepath), str(tmp)], capture_output=True)
        img = Image.open(tmp)
        file_size = os.path.getsize(filepath)
    else:
        img = Image.open(filepath)
        tmp = None
        file_size = os.path.getsize(filepath)

    arr = np.array(img).astype(np.float64)
    w, h = img.size
    pixels = w * h
    bpp = file_size * 8 / pixels

    r = arr[:, :, 0].flatten()
    g = arr[:, :, 1].flatten()
    b = arr[:, :, 2].flatten()

    # correlations
    rg = float(np.corrcoef(r, g)[0, 1])
    rb = float(np.corrcoef(r, b)[0, 1])
    gb = float(np.corrcoef(g, b)[0, 1])
    avg_abs_r = (abs(rg) + abs(rb) + abs(gb)) / 3

    # channel stats
    def ch_stats(ch, name):
        return {
            "channel": name,
            "mean": round(float(np.mean(ch)), 4),
            "std": round(float(np.std(ch)), 4),
            "min": int(np.min(ch)),
            "max": int(np.max(ch)),
        }

    # PCA
    data = np.stack([r, g, b], axis=1)
    cov_matrix = np.cov(data, rowvar=False)
    eigenvalues = np.linalg.eigvalsh(cov_matrix)[::-1]
    total_var = eigenvalues.sum()
    pc1 = float(eigenvalues[0] / total_var * 100)
    pc2 = float(eigenvalues[1] / total_var * 100)
    pc3 = float(eigenvalues[2] / total_var * 100)
    condition = float(eigenvalues[0] / eigenvalues[2]) if eigenvalues[2] > 0 else float("inf")

    # spatial autocorrelation (lag-1 horizontal, per channel)
    def spatial_autocorr(ch_2d):
        a = ch_2d[:, :-1].flatten()
        b_arr = ch_2d[:, 1:].flatten()
        return float(np.corrcoef(a, b_arr)[0, 1])

    sa_r = spatial_autocorr(arr[:, :, 0])
    sa_g = spatial_autocorr(arr[:, :, 1])
    sa_b = spatial_autocorr(arr[:, :, 2])
    sa_avg = (sa_r + sa_g + sa_b) / 3

    fmt = filepath.suffix.lower().lstrip(".")
    format_name = {
        "jpg": "JPEG", "jpeg": "JPEG",
        "jxl": "JPEG XL",
        "avif": "AVIF",
        "webp": "WebP",
        "png": "PNG",
    }.get(fmt, fmt.upper())

    if tmp and tmp.exists():
        tmp.unlink()

    return {
        "source_file": filepath.name,
        "format": format_name,
        "resolution": f"{w}x{h}",
        "pixels": pixels,
        "file_size_bytes": file_size,
        "bpp": round(bpp, 4),
        "correlations": {
            "R_G": round(rg, 6),
            "R_B": round(rb, 6),
            "G_B": round(gb, 6),
            "avg_abs_r": round(avg_abs_r, 6),
        },
        "channel_stats": [
            ch_stats(r, "R"),
            ch_stats(g, "G"),
            ch_stats(b, "B"),
        ],
        "PC1_pct": round(pc1, 4),
        "PC2_pct": round(pc2, 4),
        "PC3_pct": round(pc3, 4),
        "eigenvalues": [round(float(e), 4) for e in eigenvalues],
        "condition_number": round(condition, 4),
        "spatial_autocorrelation_avg": round(sa_avg, 6),
        "sha256": sha256(filepath),
    }


def encode_jpeg(input_path, output_path, quality):
    img = Image.open(input_path)
    img.save(output_path, "JPEG", quality=quality, subsampling=0)


def encode_webp(input_path, output_path, quality):
    img = Image.open(input_path)
    img.save(output_path, "WebP", quality=quality)


def encode_jxl(input_path, output_path, quality):
    # cjxl needs PNG input
    tmp_png = output_path.with_suffix(".tmp.png")
    img = Image.open(input_path)
    img.save(tmp_png)
    subprocess.run(
        ["cjxl", str(tmp_png), str(output_path), "-q", str(quality), "-e", "3"],
        capture_output=True,
    )
    tmp_png.unlink(missing_ok=True)


def encode_avif(input_path, output_path, quality):
    # avifenc needs PNG input
    tmp_png = output_path.with_suffix(".tmp.png")
    img = Image.open(input_path)
    img.save(tmp_png)
    subprocess.run(
        ["avifenc", str(tmp_png), str(output_path), "-q", str(quality), "-s", "6"],
        capture_output=True,
    )
    tmp_png.unlink(missing_ok=True)


ENCODERS = {
    "jpeg": (encode_jpeg, ".jpg"),
    "jxl": (encode_jxl, ".jxl"),
    "avif": (encode_avif, ".avif"),
    "webp": (encode_webp, ".webp"),
}


# ── main ─────────────────────────────────────────────────────────────────
def main():
    # find SPDR images
    spdr_files = sorted(SPDR_DIR.glob("*.jpg"))
    if not spdr_files:
        spdr_files = sorted(SPDR_DIR.glob("*.jpeg"))
    if not spdr_files:
        print("ERROR: No SPDR images found in data/")
        sys.exit(1)

    # find originals
    orig_files = sorted(ORIG_DIR.glob("*.png"))
    if not orig_files:
        print("ERROR: No original PNGs found in data/originals/")
        sys.exit(1)

    print(f"Found {len(spdr_files)} SPDR images")
    print(f"Found {len(orig_files)} original images")
    print()

    # ── measure originals baseline ───────────────────────────────────
    print("Measuring originals...")
    orig_measurements = {}
    for f in orig_files:
        name = f.stem.lower()
        m = measure_image(f)
        orig_measurements[name] = m
        json_path = DATA_DIR / "originals" / f"{name}_original.json"
        with open(json_path, "w") as jf:
            json.dump(m, jf, indent=2)
        print(f"  {name}: {m['bpp']:.4f} BPP")

    # ── encode and measure SPDR through each codec ───────────────────
    summary_data = {}

    for codec in CODECS:
        encoder, ext = ENCODERS[codec]
        summary_data[codec] = {}

        for q in QUALITIES:
            q_dir = DATA_DIR / codec / f"q{q}"
            q_dir.mkdir(parents=True, exist_ok=True)
            summary_data[codec][f"q{q}"] = []

            print(f"\nEncoding {codec.upper()} Q{q}...")

            for spdr_file in spdr_files:
                stem = spdr_file.stem.lower().replace("_spdr", "")
                out_name = f"{stem}_spdr_{codec}_q{q}{ext}"
                out_path = q_dir / out_name

                # encode
                try:
                    encoder(spdr_file, out_path, q)
                except Exception as e:
                    print(f"  ERROR encoding {spdr_file.name}: {e}")
                    continue

                if not out_path.exists():
                    print(f"  ERROR: output not created for {spdr_file.name}")
                    continue

                # measure
                m = measure_image(out_path)

                # add SPDR source reference
                spdr_m = measure_image(spdr_file)
                m["spdr_source_bpp"] = spdr_m["bpp"]
                m["spdr_source_file"] = spdr_file.name

                # add original reference if available
                orig_key = stem
                if orig_key in orig_measurements:
                    orig_bpp = orig_measurements[orig_key]["bpp"]
                    m["original_bpp"] = orig_bpp
                    m["bpp_reduction_vs_original"] = round(
                        (1 - m["bpp"] / orig_bpp) * 100, 2
                    )

                # save JSON
                json_path = q_dir / f"{stem}_{codec}_q{q}.json"
                with open(json_path, "w") as jf:
                    json.dump(m, jf, indent=2)

                summary_data[codec][f"q{q}"].append(
                    {
                        "image": stem,
                        "bpp": m["bpp"],
                        "file_size_bytes": m["file_size_bytes"],
                        "original_bpp": m.get("original_bpp"),
                        "bpp_reduction_vs_original": m.get("bpp_reduction_vs_original"),
                        "avg_abs_r": m["correlations"]["avg_abs_r"],
                    }
                )

                print(f"  {stem}: {m['bpp']:.4f} BPP", end="")
                if "bpp_reduction_vs_original" in m:
                    print(f" ({m['bpp_reduction_vs_original']:+.1f}%)", end="")
                print()

    # ── also encode originals through each codec for fair comparison ──
    print("\n\nEncoding originals through each codec for baseline comparison...")
    orig_codec_data = {}

    for codec in CODECS:
        encoder, ext = ENCODERS[codec]
        orig_codec_data[codec] = {}

        for q in QUALITIES:
            orig_codec_data[codec][f"q{q}"] = []

            print(f"\nOriginals → {codec.upper()} Q{q}...")

            for orig_file in orig_files:
                stem = orig_file.stem.lower()
                out_name = f"{stem}_original_{codec}_q{q}{ext}"
                out_path = DATA_DIR / "originals" / out_name

                try:
                    encoder(orig_file, out_path, q)
                except Exception as e:
                    print(f"  ERROR encoding {orig_file.name}: {e}")
                    continue

                if not out_path.exists():
                    print(f"  ERROR: output not created for {orig_file.name}")
                    continue

                bpp, file_size, w, h = get_bpp(out_path)

                orig_codec_data[codec][f"q{q}"].append(
                    {
                        "image": stem,
                        "bpp": bpp,
                        "file_size_bytes": file_size,
                    }
                )

                print(f"  {stem}: {bpp:.4f} BPP")

                # clean up encoded original (we only need the measurement)
                out_path.unlink(missing_ok=True)

    # ── build summary ────────────────────────────────────────────────
    print("\n\nBuilding summary...")
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

    codec_summary = {}
    for codec in CODECS:
        codec_summary[codec] = {}
        for q in QUALITIES:
            qk = f"q{q}"
            spdr_entries = summary_data[codec][qk]
            orig_entries = orig_codec_data[codec][qk]

            spdr_bpps = [e["bpp"] for e in spdr_entries]
            orig_bpps = [e["bpp"] for e in orig_entries]

            spdr_mean = sum(spdr_bpps) / len(spdr_bpps) if spdr_bpps else 0
            orig_mean = sum(orig_bpps) / len(orig_bpps) if orig_bpps else 0
            reduction = (1 - spdr_mean / orig_mean) * 100 if orig_mean > 0 else 0

            codec_summary[codec][qk] = {
                "spdr_mean_bpp": round(spdr_mean, 4),
                "original_mean_bpp": round(orig_mean, 4),
                "mean_bpp_reduction": round(reduction, 2),
                "spdr_bpp_range": [
                    round(min(spdr_bpps), 4),
                    round(max(spdr_bpps), 4),
                ] if spdr_bpps else [],
                "original_bpp_range": [
                    round(min(orig_bpps), 4),
                    round(max(orig_bpps), 4),
                ] if orig_bpps else [],
                "images": len(spdr_entries),
            }

    # save codec comparison
    with open(SUMMARY_DIR / "codec_comparison.json", "w") as f:
        json.dump(codec_summary, f, indent=2)

    # save per-codec detail
    for codec in CODECS:
        with open(SUMMARY_DIR / f"{codec}_detail.json", "w") as f:
            json.dump(summary_data[codec], f, indent=2)

    # ── print results table ──────────────────────────────────────────
    print("\n")
    print("=" * 72)
    print("MULTI-CODEC COMPRESSION RESPONSE — SUITE SUMMARY")
    print("=" * 72)
    print()
    print(f"{'Codec':<8s}  {'Quality':<8s}  {'Orig BPP':>10s}  {'SPDR BPP':>10s}  {'Reduction':>10s}")
    print("-" * 52)

    for codec in CODECS:
        for q in QUALITIES:
            qk = f"q{q}"
            d = codec_summary[codec][qk]
            print(
                f"{codec.upper():<8s}  Q{q:<7d}  {d['original_mean_bpp']:>10.4f}  "
                f"{d['spdr_mean_bpp']:>10.4f}  {d['mean_bpp_reduction']:>9.1f}%"
            )
        print()

    print("=" * 72)
    print("Results saved to data/summary/")
    print("Per-image JSONs saved to data/{codec}/q{60,75,90}/")
    print()


if __name__ == "__main__":
    main()
