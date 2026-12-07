#!/usr/bin/env python3
"""Non-destructive verification of the published Multi-Codec records.

Added December 2026. This script only reads `data/`. It never encodes, decodes
to disk, renames or rewrites any historical file, and it writes its report to a
new output folder that must not already contain files.

Coverage:
  * Population: 24 SPDR sources, 24 original PNGs and 24 original records,
    and 24 encoded outputs plus 24 records in each of the 12 codec/quality
    folders, with no missing or unexpected entries.
  * 312 file records (24 originals, 288 encoded outputs): SHA-256, byte size,
    image dimensions read from the file, recorded pixel count, and BPP both
    exact (bytes * 8 / pixels) and as the historical value rounded to four
    decimal places.
  * 24 SPDR source images: these have no records or recorded hashes in this
    repository. They are checked for presence and readable dimensions, and
    their exact BPP is checked against the spdr_source_bpp stored in the 12
    output records that reference each source.
  * Per-output reference fields (spdr_source_bpp, original_bpp and
    bpp_reduction_vs_original), recomputed from the source and original files;
  * the per-codec detail files against the per-image records;
  * the 12 SPDR summary means and ranges, using the historical convention
    (mean of per-image BPP already rounded to four places) and reporting the
    exact byte-derived mean alongside.

What it cannot verify:
  * `original_mean_bpp`, `original_bpp_range` and therefore the exact
    `mean_bpp_reduction` in data/summary/codec_comparison.json. The historical
    script encoded the originals through each codec, measured them and then
    deleted the encoded files (scripts/encode_and_measure.py, lines 366-367).
    No per-image records were kept, so these aggregate baselines cannot be
    reconstructed from the repository. The script reports them as historical
    values and checks only that each reduction is arithmetically consistent
    with the two published means.
    Missing or invalid published baseline values are reported as failures.
  * Pixel-derived statistics (correlations, channel statistics, eigenvalues,
    PCA fractions, condition number, spatial autocorrelation) are not
    recomputed; they are read only where the detail files repeat them.

Exit status is 0 only if every check passes; any missing file, unexpected
file, mismatch or reused output folder exits with status 1.

Usage:
  python3 scripts/verify_records.py [--output DIR]
"""
import argparse
import datetime
import hashlib
import json
import math
import statistics as st
import struct
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CODECS = {"jpeg": ".jpg", "jxl": ".jxl", "avif": ".avif", "webp": ".webp"}
QUALITIES = (60, 75, 90)
IDS = [f"{i:02d}" for i in range(1, 25)]
SUMMARY_FILES = {"codec_comparison.json", "jpeg_detail.json", "jxl_detail.json",
                 "avif_detail.json", "webp_detail.json"}


class Failures:
    def __init__(self):
        self.items = []

    def add(self, where, msg):
        self.items.append(f"{where}: {msg}")


# ── file helpers ─────────────────────────────────────────────────────────
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path, fails):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception as e:  # noqa: BLE001
        fails.add(str(path.relative_to(ROOT)), f"cannot read JSON ({e})")
        return None


class _Bits:
    """LSB-first bit reader used for the JPEG XL size header."""

    def __init__(self, data):
        self.data, self.pos = data, 0

    def u(self, n):
        v = 0
        for i in range(n):
            byte = self.data[self.pos >> 3]
            v |= ((byte >> (self.pos & 7)) & 1) << i
            self.pos += 1
        return v

    def u32_size(self):
        sel = self.u(2)
        return self.u((9, 13, 18, 30)[sel]) + 1


def _jxl_codestream(data):
    if data[:2] == b"\xff\x0a":
        return data
    if data[:12] != b"\x00\x00\x00\x0cJXL \r\n\x87\n":
        raise ValueError("not a JPEG XL file")
    pos, partial = 0, b""
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        header = 8
        if size == 1:
            size = struct.unpack(">Q", data[pos + 8:pos + 16])[0]
            header = 16
        elif size == 0:
            size = len(data) - pos
        body = data[pos + header:pos + size]
        if kind == b"jxlc":
            return body
        if kind == b"jxlp":
            partial += body[4:]
            if len(partial) >= 64:
                return partial
        pos += size
    if partial:
        return partial
    raise ValueError("no JPEG XL codestream box")


def jxl_size(path):
    """Read width and height from a JPEG XL SizeHeader without decoding pixels."""
    data = _jxl_codestream(Path(path).read_bytes())
    if data[:2] != b"\xff\x0a":
        raise ValueError("bad JPEG XL codestream signature")
    b = _Bits(data[2:])
    small = b.u(1)  # one flag governs both dimensions
    if small:
        height = (b.u(5) + 1) * 8
    else:
        height = b.u32_size()
    ratio = b.u(3)
    if ratio == 0:
        if small:
            width = (b.u(5) + 1) * 8
        else:
            width = b.u32_size()
    else:
        num, den = ((1, 1), (12, 10), (4, 3), (3, 2), (16, 9), (5, 4), (2, 1))[ratio - 1]
        width = height * num // den
    return width, height


def image_size(path):
    if path.suffix.lower() == ".jxl":
        return jxl_size(path)
    with Image.open(path) as im:
        return im.size


def bpp_exact(nbytes, pixels):
    return nbytes * 8 / pixels


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _positive_number(v):
    return _number(v) and v > 0


def close(a, b, tol):
    return _number(a) and _number(b) and abs(a - b) <= tol


# ── checks ───────────────────────────────────────────────────────────────
def check_population(fails):
    expected = {f"KODIM{i}_SPDR.jpg" for i in IDS}
    expected_dirs = {"originals", "summary", *CODECS}
    found = {p.name for p in DATA.iterdir()}
    for name in sorted(expected - found):
        fails.add("data/", f"missing SPDR source {name}")
    for name in sorted(found - expected - expected_dirs):
        fails.add("data/", f"unexpected entry {name}")
    for d in sorted(expected_dirs - found):
        fails.add("data/", f"missing folder {d}/")

    orig_dir = DATA / "originals"
    if orig_dir.is_dir():
        want = {f"kodim{i}.png" for i in IDS} | {f"kodim{i}_original.json" for i in IDS}
        have = {p.name for p in orig_dir.iterdir()}
        for n in sorted(want - have):
            fails.add("data/originals/", f"missing {n}")
        for n in sorted(have - want):
            fails.add("data/originals/", f"unexpected {n}")

    for codec, ext in CODECS.items():
        cdir = DATA / codec
        if not cdir.is_dir():
            continue
        have_q = {p.name for p in cdir.iterdir()}
        want_q = {f"q{q}" for q in QUALITIES}
        for n in sorted(want_q - have_q):
            fails.add(f"data/{codec}/", f"missing folder {n}/")
        for n in sorted(have_q - want_q):
            fails.add(f"data/{codec}/", f"unexpected {n}")
        for q in QUALITIES:
            qdir = cdir / f"q{q}"
            if not qdir.is_dir():
                continue
            want = ({f"kodim{i}_spdr_{codec}_q{q}{ext}" for i in IDS}
                    | {f"kodim{i}_{codec}_q{q}.json" for i in IDS})
            have = {p.name for p in qdir.iterdir()}
            for n in sorted(want - have):
                fails.add(f"data/{codec}/q{q}/", f"missing {n}")
            for n in sorted(have - want):
                fails.add(f"data/{codec}/q{q}/", f"unexpected {n}")

    sdir = DATA / "summary"
    if sdir.is_dir():
        have = {p.name for p in sdir.iterdir()}
        for n in sorted(SUMMARY_FILES - have):
            fails.add("data/summary/", f"missing {n}")
        for n in sorted(have - SUMMARY_FILES):
            fails.add("data/summary/", f"unexpected {n}")


def check_file_record(img_path, rec, fails, counters):
    where = str(img_path.relative_to(ROOT))
    if not img_path.is_file() or rec is None:
        return None
    nbytes = img_path.stat().st_size
    if rec.get("source_file") != img_path.name:
        fails.add(where, f"source_file {rec.get('source_file')!r} differs from file name")
    if rec.get("file_size_bytes") != nbytes:
        fails.add(where, f"bytes {nbytes} vs recorded {rec.get('file_size_bytes')}")
    if rec.get("sha256") != sha256(img_path):
        fails.add(where, "SHA-256 differs from record")
    try:
        w, h = image_size(img_path)
    except Exception as e:  # noqa: BLE001
        fails.add(where, f"cannot read image dimensions ({e})")
        return None
    if rec.get("resolution") != f"{w}x{h}":
        fails.add(where, f"dimensions {w}x{h} vs recorded {rec.get('resolution')}")
    if rec.get("pixels") != w * h:
        fails.add(where, f"pixels {w * h} vs recorded {rec.get('pixels')}")
    exact = bpp_exact(nbytes, w * h)
    if not close(rec.get("bpp"), round(exact, 4), 1e-9):
        fails.add(where, f"bpp {rec.get('bpp')} vs round(exact, 4) = {round(exact, 4)}")
    counters["record_files"] += 1
    return {"bytes": nbytes, "pixels": w * h, "bpp_exact": exact, "bpp_rounded": rec.get("bpp")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ap.add_argument("--output", type=Path,
                    default=ROOT / "verification_output" / f"run_{stamp}",
                    help="new or empty folder for the report (default: a new timestamped folder)")
    args = ap.parse_args()

    out = args.output.resolve()
    if out == DATA or DATA in out.parents:
        print(f"FAIL: output folder must not be inside data/: {out}")
        return 1
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        print(f"FAIL: output folder already contains files; use a new folder: {out}")
        return 1

    fails = Failures()
    counters = {"record_files": 0, "sources": 0, "records": 0}
    check_population(fails)

    # sources
    sources = {}
    for i in IDS:
        p = DATA / f"KODIM{i}_SPDR.jpg"
        if p.is_file():
            with Image.open(p) as im:
                w, h = im.size
            sources[i] = {"name": p.name, "bpp_exact": bpp_exact(p.stat().st_size, w * h)}
            counters["sources"] += 1

    # originals
    originals = {}
    for i in IDS:
        png, js = DATA / "originals" / f"kodim{i}.png", DATA / "originals" / f"kodim{i}_original.json"
        rec = load_json(js, fails) if js.is_file() else None
        if rec is not None:
            counters["records"] += 1
        r = check_file_record(png, rec, fails, counters)
        if r is not None:
            originals[i] = r

    # encoded outputs
    per_condition = {}
    detail_rows = {}
    for codec, ext in CODECS.items():
        for q in QUALITIES:
            key = (codec, q)
            per_condition[key] = []
            for i in IDS:
                qdir = DATA / codec / f"q{q}"
                img = qdir / f"kodim{i}_spdr_{codec}_q{q}{ext}"
                js = qdir / f"kodim{i}_{codec}_q{q}.json"
                rec = load_json(js, fails) if js.is_file() else None
                if rec is None:
                    continue
                counters["records"] += 1
                r = check_file_record(img, rec, fails, counters)
                if r is None:
                    continue
                where = str(img.relative_to(ROOT))
                src = sources.get(i)
                if src is None or rec.get("spdr_source_file") != src["name"]:
                    fails.add(where, f"spdr_source_file {rec.get('spdr_source_file')!r} not found")
                elif not close(rec.get("spdr_source_bpp"), round(src["bpp_exact"], 4), 1e-9):
                    fails.add(where, f"spdr_source_bpp {rec.get('spdr_source_bpp')} vs {round(src['bpp_exact'], 4)}")
                org = originals.get(i)
                if org is None or not close(rec.get("original_bpp"), org["bpp_rounded"], 1e-9):
                    fails.add(where, f"original_bpp {rec.get('original_bpp')} does not match original record")
                else:
                    expect = round((1 - rec["bpp"] / rec["original_bpp"]) * 100, 2)
                    if not close(rec.get("bpp_reduction_vs_original"), expect, 1e-9):
                        fails.add(where, f"bpp_reduction_vs_original {rec.get('bpp_reduction_vs_original')} vs {expect}")
                r.update(image=f"kodim{i}", record=rec)
                per_condition[key].append(r)

    # detail files
    for codec in CODECS:
        path = DATA / "summary" / f"{codec}_detail.json"
        det = load_json(path, fails) if path.is_file() else None
        if det is None:
            continue
        for q in QUALITIES:
            rows = det.get(f"q{q}", [])
            by_img = {r["image"]: r for r in per_condition[(codec, q)]}
            if len(rows) != 24 or {row.get("image") for row in rows} != {f"kodim{i}" for i in IDS}:
                fails.add(f"data/summary/{codec}_detail.json q{q}", f"{len(rows)} rows; expected the 24 images")
            for row in rows:
                r = by_img.get(row.get("image"))
                if r is None:
                    continue
                rec = r["record"]
                for k, v in (("bpp", rec["bpp"]), ("file_size_bytes", rec["file_size_bytes"]),
                             ("original_bpp", rec.get("original_bpp")),
                             ("bpp_reduction_vs_original", rec.get("bpp_reduction_vs_original")),
                             ("avg_abs_r", rec["correlations"]["avg_abs_r"])):
                    if row.get(k) != v:
                        fails.add(f"data/summary/{codec}_detail.json q{q} {row.get('image')}",
                                  f"{k} {row.get(k)} vs record {v}")

    # summary
    summary_rows = []
    path = DATA / "summary" / "codec_comparison.json"
    summ = load_json(path, fails) if path.is_file() else None
    for codec in CODECS:
        for q in QUALITIES:
            rows = per_condition[(codec, q)]
            where = f"data/summary/codec_comparison.json {codec} q{q}"
            s = (summ or {}).get(codec, {}).get(f"q{q}")
            if s is None:
                fails.add(where, "missing entry")
                continue
            if len(rows) != 24:
                fails.add(where, f"only {len(rows)} of 24 verified outputs; summary not checked")
                continue
            hist_mean = st.mean(r["bpp_rounded"] for r in rows)
            exact_mean = st.mean(r["bpp_exact"] for r in rows)
            if not close(s.get("spdr_mean_bpp"), round(hist_mean, 4), 1e-9):
                fails.add(where, f"spdr_mean_bpp {s.get('spdr_mean_bpp')} vs historical-convention mean {round(hist_mean, 4)}")
            rng = [round(min(r["bpp_rounded"] for r in rows), 4), round(max(r["bpp_rounded"] for r in rows), 4)]
            if s.get("spdr_bpp_range") != rng:
                fails.add(where, f"spdr_bpp_range {s.get('spdr_bpp_range')} vs {rng}")
            if s.get("images") != 24:
                fails.add(where, f"images {s.get('images')} vs 24")
            om, red, orng = s.get("original_mean_bpp"), s.get("mean_bpp_reduction"), s.get("original_bpp_range")
            consistent = False
            if not _positive_number(om):
                fails.add(where, f"original_mean_bpp missing or invalid: {om!r}")
            elif not _number(red):
                fails.add(where, f"mean_bpp_reduction missing or invalid: {red!r}")
            elif not (isinstance(orng, list) and len(orng) == 2 and all(_positive_number(v) for v in orng)
                      and orng[0] <= om <= orng[1]):
                fails.add(where, f"original_bpp_range missing, invalid or not containing the mean: {orng!r}")
            elif not _positive_number(s.get("spdr_mean_bpp")):
                pass  # already reported as a spdr_mean_bpp mismatch
            else:
                implied = (1 - s["spdr_mean_bpp"] / om) * 100
                consistent = abs(implied - red) <= 0.01
                if not consistent:
                    fails.add(where, f"mean_bpp_reduction {red} inconsistent with published means ({implied:.2f})")
            summary_rows.append({
                "codec": codec, "quality": q,
                "spdr_mean_bpp_published": s.get("spdr_mean_bpp"),
                "spdr_mean_bpp_historical_convention": hist_mean,
                "spdr_mean_bpp_exact": exact_mean,
                "original_mean_bpp_published_not_reconstructable": om,
                "reduction_published_ratio_of_means": s.get("mean_bpp_reduction"),
                "reduction_consistent_with_published_means": consistent,
                "spdr_mean_bytes": st.mean(r["bytes"] for r in rows),
                "original_mean_bytes_implied": om * 393216 / 8 if _positive_number(om) else None,
            })

    # report
    out.mkdir(parents=True, exist_ok=True)
    ok = not fails.items
    report = {
        "result": "PASS" if ok else "FAIL",
        "repository_root": str(ROOT),
        "file_records_verified": counters["record_files"],
        "spdr_sources_checked": counters["sources"],
        "records_read": counters["records"],
        "failures": fails.items,
        "conditions": summary_rows,
        "not_reconstructable": ["original_mean_bpp", "original_bpp_range",
                                "exact mean_bpp_reduction (depends on original_mean_bpp)"],
    }
    (out / "verification_report.json").write_text(json.dumps(report, indent=2) + "\n")

    lines = [f"Multi-Codec record verification: {report['result']}",
             f"File records verified (hash, bytes, dimensions, BPP): {counters['record_files']} of 312",
             f"SPDR sources checked (presence, dimensions, reference BPP): {counters['sources']} of 24", ""]
    lines.append(f"{'codec':5} {'Q':>3} {'published':>9} {'hist.mean':>12} {'exact mean':>12} {'orig mean*':>10} {'reduction*':>10}")
    fmt = lambda v, spec: format(v, spec) if _number(v) else f"{'invalid':>{spec.split('.')[0]}}"
    for r in summary_rows:
        lines.append(f"{r['codec']:5} {r['quality']:>3} {fmt(r['spdr_mean_bpp_published'], '9.4f')} "
                     f"{r['spdr_mean_bpp_historical_convention']:>12.6f} {r['spdr_mean_bpp_exact']:>12.6f} "
                     f"{fmt(r['original_mean_bpp_published_not_reconstructable'], '10.4f')} "
                     f"{fmt(r['reduction_published_ratio_of_means'], '9.2f')}%")
    lines += ["", "* Historical aggregate baseline; the per-image original-codec encodes were",
              "  deleted after measurement and cannot be reconstructed. The reduction is a",
              "  ratio of the two published means and is checked for consistency only.", ""]
    if fails.items:
        lines.append(f"{len(fails.items)} failure(s):")
        lines += [f"  - {f}" for f in fails.items[:200]]
        if len(fails.items) > 200:
            lines.append(f"  ... {len(fails.items) - 200} more in verification_report.json")
    lines.append(f"Report folder: {out}")
    text = "\n".join(lines)
    (out / "verification_report.txt").write_text(text + "\n")
    print(text)
    if ok and (counters["record_files"] != 312 or counters["sources"] != 24 or counters["records"] != 312):
        print("FAIL: population count differs from expected")
        return 1
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
