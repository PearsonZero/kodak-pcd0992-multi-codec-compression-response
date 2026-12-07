# Multi-Codec Compression Response — Kodak PCD0992

**Historical measurements of SPDR-prepared Kodak images encoded with JPEG, JPEG XL, AVIF and WebP: per-pixel BPP 46–68% lower than the original 768 × 512 images encoded with the same settings (ratio of means; SPDR images at 2560 × 1707 from previously encoded JPEG sources, originals from lossless PNG).**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20210244.svg)](https://doi.org/10.5281/zenodo.20210244)

---

## Research status — December 2026

This repository preserves the historical May 2026 measurements. Images, encoded outputs, measurement JSONs, summary files, figures and `scripts/encode_and_measure.py` are unchanged. This README has been corrected, and a non-destructive verification script and a separately archived December 2026 exploratory experiment have been added. See [CORRECTIONS.md](CORRECTIONS.md).

The reported 46–68% figures compare SPDR images at 2560 × 1707 with original images at 768 × 512, per pixel. The SPDR sources had already been encoded once as JPEG; the originals are lossless PNGs. In every condition the SPDR files are 3.5–6.0 times larger in bytes on average. A December 2026 exploratory experiment found that a plain bicubic enlargement of each original to the same size gave population mean BPP within 1.6% of SPDR in all six JPEG and WebP conditions (see [Exploratory experiment](#december-2026-exploratory-experiment-plain-upscale-comparison)). The reported reductions therefore cannot be attributed specifically to SPDR or covariance reshaping. Nominal quality settings are not a common perceptual scale, and no matched-fidelity or rate–distortion comparison was made.

---

## Abstract

All 24 images from the Kodak Lossless True Color Image Suite (PCD0992) were encoded through four independent codec architectures — JPEG, JPEG XL, AVIF, and WebP — at three quality levels each, in both original and SPDR-processed form. Per-pixel BPP was lower for the SPDR images in every codec and quality condition, by 46% at JPEG Q60 up to 68% at AVIF Q90 (ratio of condition means).

The direction of the result is consistent across encoders that take substantially different approaches to colorspace transformation, prediction, block structure and entropy coding. The pixel data is not the only factor the two sides differ in, however: the SPDR inputs are larger (2560 × 1707 against 768 × 512) and had already been JPEG-encoded, while the originals are lossless PNGs. Those differences reach every encoder equally. The 288 SPDR encoded outputs and their measurements are included and can be checked with `scripts/verify_records.py`; the original-codec baselines survive only as aggregate values (see [Verification](#quick-verification)).

Baetzel, J. (2026). Kodak PCD0992 Inter-Channel Redundancy Series.

---

## Research Status

This repository documents historical experimental research. The findings have not undergone formal peer review. The SPDR file-level measurements can be verified from the included files; the original-codec baselines cannot be reconstructed from the repository (see [CORRECTIONS.md](CORRECTIONS.md)).

---

## Quick Verification

```
git clone https://github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response
cd kodak-pcd0992-multi-codec-compression-response
python3 -m pip install "Pillow>=11.2"
python3 scripts/verify_records.py
```

`verify_records.py` is read-only: it never encodes or rewrites anything in `data/`. It requires the complete population, with no missing or unexpected files, and checks it at three levels:

- **312 file records** (24 original PNGs and 288 encoded outputs) are each checked for SHA-256, byte size, image dimensions and pixel count against their records. BPP is checked both exactly (bytes × 8 / pixels) and with the historical rounding to four decimal places.
- **24 SPDR source images** have no records or recorded hashes in this repository. Each is checked for presence and dimensions, and its BPP is checked against the `spdr_source_bpp` stored in the output records that reference it.
- **Summary values.** Per-output reference fields, the per-codec detail files and the 12 SPDR summary means and ranges are recomputed. The original-codec means and ranges are historical aggregates that cannot be reconstructed, because the encoded originals were deleted after measurement. They must be present and valid, and each published reduction must be consistent with the two published means.

Pixel-derived statistics (correlations, channel statistics, eigenvalues, PCA fractions, condition number and spatial autocorrelation) are not recomputed.

Each run writes its report to a new folder under `verification_output/`, or to a new or empty folder given with `--output`. Any missing, unexpected, invalid or mismatched value fails the run with exit status 1. AVIF dimensions require a Pillow build with AVIF support (Pillow 11.2 or later). JPEG XL dimensions are read from the file header.

### Re-running the historical encoding

`scripts/encode_and_measure.py` is the original May 2026 script and is kept unchanged. **It writes into `data/`, replacing the published encoded files, their JSON records and the summary files.** Run it only on a separate copy of the repository, never on the copy you want to verify. It requires NumPy, Pillow, `cjxl`/`djxl` (libjxl) and `avifenc`/`avifdec` (libavif). Encoder versions affect the output bytes, so a re-run is not expected to reproduce the published files exactly.

---

## Codec Summary

| Codec | Quality | Original Mean BPP | SPDR Mean BPP | Reduction (ratio of means) |
|-------|---------|-------------------|---------------|----------------|
| JPEG | Q60 | 1.2132 | 0.6565 | 45.9% |
| JPEG | Q75 | 1.6011 | 0.8331 | 48.0% |
| JPEG | Q90 | 2.7990 | 1.3997 | 50.0% |
| JPEG XL | Q60 | 0.7320 | 0.2987 | 59.2% |
| JPEG XL | Q75 | 1.0183 | 0.3970 | 61.0% |
| JPEG XL | Q90 | 1.8795 | 0.7026 | 62.6% |
| AVIF | Q60 | 0.9132 | 0.3372 | 63.1% |
| AVIF | Q75 | 1.4572 | 0.4755 | 67.4% |
| AVIF | Q90 | 2.6015 | 0.8228 | 68.4% |
| WebP | Q60 | 0.8237 | 0.2772 | 66.3% |
| WebP | Q75 | 0.9984 | 0.3322 | 66.7% |
| WebP | Q90 | 2.0103 | 0.6873 | 65.8% |

BPP is calculated as `(file_size_bytes × 8) / pixel_count` at each image's own resolution: 768 × 512 for originals and 2560 × 1707 for SPDR images (11.1 times as many pixels). Historical means average per-image BPP values that were first rounded to four decimal places; exact byte-derived means differ by at most 0.00002 BPP (CORRECTIONS.md §3).

The reduction column is 1 − (SPDR mean / original mean). It is not a mean of per-image paired reductions, which cannot be computed because no per-image original-codec records were kept. Quality values are each codec's own setting, not a common perceptual scale, and no matched-fidelity or rate–distortion comparison was made. BPP is not file size: on average the SPDR files are 3.5–6.0 times larger in bytes than the corresponding original encodes in every condition (for example, AVIF Q90 averages about 449 kB for SPDR and about 128 kB for the original).

---

![BPP Reduction by Codec](figures/bpp_reduction_by_codec.png)

![BPP Comparison Original vs SPDR](figures/codec_comparison_bpp_2.png)

---

## Architectural Independence — historical hypothesis

*December 2026 note: this section is kept as written in May 2026. It states a hypothesis, not an established mechanism. The measurements here do not isolate covariance reshaping from the other differences between the two sides (resolution, source format and prior encoding), and those differences reach every codec in the same way. They remain plausible alternative explanations for the cross-codec consistency, and the December 2026 upscale experiment found that a plain enlargement alone produced a similar per-pixel difference in JPEG and WebP. The figure below is conceptual, not measured. See [CORRECTIONS.md](CORRECTIONS.md).*

Standard JPEG converts RGB to YCbCr using the BT.601 transform — a fixed linear rotation applied uniformly regardless of the image's actual inter-channel covariance structure. The Karhunen-Loève Transform defines the theoretical decorrelation optimum for any given image, but because it is image-specific, it has never been practical inside a fixed-format codec. The angular gap between BT.601's fixed basis and each image's KLT-optimal axes is the space where inter-channel redundancy passes through to the frequency domain untouched — a structural condition present in every standard encode.

SPDR operates within that gap by reshaping the covariance geometry of the pixel data in RGB space prior to encoding, reducing the angular mismatch before the encoder applies its fixed transform without modifying the encoder itself.

JPEG XL, AVIF, and WebP each approach colorspace conversion, block transforms, and entropy coding through entirely different architectures, none inheriting JPEG's implementation and each making independent decisions about how to represent the data it receives. The consistency of BPP reduction across all four is therefore a consequence of the reshaping occurring upstream of every pipeline, such that by the time encoding begins, a portion of the inter-channel redundancy has already been reduced.

![Covariance Geometry](figures/covariance_geometry_concept.png)

---

## Scope & Limitations

BPP comparisons in this repository are measured against each image's own pixel count. This normalizes file size by pixel count but does not remove the effect of the resolution difference between SPDR-processed images (2560×1707) and the unmodified Kodak originals (768×512): enlarging an image changes its spatial-frequency content, and the December 2026 upscale experiment shows that a plain enlargement alone produces a similar per-pixel difference in JPEG and WebP. The SPDR sources had also been JPEG-encoded before this study; the originals are lossless. All encoding is performed locally and directly, without platform pipeline processing; for platform pipeline measurements, the Verification Suite and Directional Perturbation repositories provide the relevant data.

---

## December 2026 exploratory experiment: plain upscale comparison

This is a separate exploratory experiment, archived in [`exploratory/2026-12-upscale-comparison/`](exploratory/2026-12-upscale-comparison/) with its script, per-image results, console output and environment record. It does not modify the historical results above. Each original PNG was enlarged to its SPDR image's exact size with Pillow bicubic or Lanczos resampling and encoded with the same JPEG and WebP settings.

| Codec | Q | SPDR mean BPP | Bicubic mean BPP | Bicubic vs SPDR (means) | SPDR lower than bicubic (per image) |
|---|---|---|---|---|---|
| JPEG | 60 | 0.6565 | 0.6562 | −0.05% | 19/24 |
| JPEG | 75 | 0.8331 | 0.8337 | +0.08% | 19/24 |
| JPEG | 90 | 1.3997 | 1.3932 | −0.46% | 18/24 |
| WebP | 60 | 0.2772 | 0.2772 | −0.01% | 19/24 |
| WebP | 75 | 0.3323 | 0.3315 | −0.21% | 19/24 |
| WebP | 90 | 0.6872 | 0.6763 | −1.60% | 17/24 |

The bicubic means are within 1.60% of SPDR in all six conditions and slightly lower in five. SPDR has the lower BPP for most individual images (111 of 144 image-condition pairs), but the mean of per-image ratios is slightly higher for SPDR in all six conditions. These are 24 images under six related conditions, not 144 independent observations. Lanczos enlargement gave higher BPP than SPDR in all six conditions. The sources have different encoding histories (SPDR from a previously encoded JPEG, the upscales from lossless PNG), no matched-fidelity or rate–distortion comparison was made, and JPEG XL and AVIF were not tested. See the folder's README for full results and limits.

---

## Dataset Provenance

The evaluation corpus is derived exclusively from the Kodak Lossless True Color Image Suite (PCD0992). Canonical source:

> https://r0k.us/graphics/kodak/

SPDR-processed source images are the same 24 images used in the SPDR Verification Suite, included in `data/` for self-contained verification.

---

## Validated Environment

- **Runtime:** Python 3.9+
- **Dependencies:** NumPy, Pillow
- **Codec tools:** cjxl / djxl (libjxl), avifenc / avifdec (libavif), Pillow (JPEG, WebP)
- **Operating System:** macOS (Darwin arm64)
- **Shell:** Zsh

BPP is calculated as `(file_size_bytes × 8) / pixel_count` — integer-derived and platform-independent.

---

## Measurement Schema

| Field | Description |
|-------|-------------|
| `source_file` | Filename |
| `format` | JPEG, JPEG XL, AVIF, or WebP |
| `resolution` | Width × Height |
| `pixels` | Total pixel count |
| `file_size_bytes` | File size on disk |
| `bpp` | Bits per pixel (`file_size_bytes × 8 / pixels`) |
| `correlations` | Pairwise Pearson R-G, R-B, G-B and average absolute |
| `channel_stats` | Per-channel mean, std, min, max |
| `PC1_pct` / `PC2_pct` / `PC3_pct` | PCA variance explained |
| `eigenvalues` | Covariance eigenvalues |
| `condition_number` | λ₁ / λ₃ |
| `spatial_autocorrelation_avg` | Mean lag-1 spatial autocorrelation |
| `sha256` | File hash for integrity verification |
| `spdr_source_file` / `spdr_source_bpp` | Encoded outputs only: the SPDR source image and its BPP |
| `original_bpp` | Encoded outputs only: BPP of the **lossless original PNG** (768 × 512) |
| `bpp_reduction_vs_original` | Encoded outputs only: reduction relative to the **lossless original PNG**, not to the original encoded with the same codec. Values of 86–99% therefore do not correspond to the summary table. Retained unchanged for compatibility. |

Stored `bpp` values are rounded to four decimal places; exact BPP can be recomputed from `file_size_bytes` and `pixels`.

---

## Repository Structure

| Directory | Contents | Role |
|-----------|----------|------|
| `data/` | 24 SPDR-processed source images (2560×1707 JPEG) | Evaluation inputs |
| `data/originals/` | 24 unmodified Kodak PCD0992 PNGs (768×512) | Reference baseline |
| `data/jpeg/q60/`, `q75/`, `q90/` | Encoded JPEGs + measurement JSONs | JPEG codec results |
| `data/jxl/q60/`, `q75/`, `q90/` | Encoded JXL files + measurement JSONs | JPEG XL codec results |
| `data/avif/q60/`, `q75/`, `q90/` | Encoded AVIF files + measurement JSONs | AVIF codec results |
| `data/webp/q60/`, `q75/`, `q90/` | Encoded WebP files + measurement JSONs | WebP codec results |
| `data/summary/` | `codec_comparison.json`, per-codec detail JSONs | Aggregate metrics (original-codec values are aggregate only) |
| `figures/` | Codec comparison and BPP reduction charts; conceptual geometry figure | Historical visual summaries |
| `scripts/` | `encode_and_measure.py` (historical; writes into `data/`), `verify_records.py` (read-only, added December 2026) | Encoding, measurement and verification |
| `exploratory/2026-12-upscale-comparison/` | Script, per-image CSV, console output, environment record | December 2026 exploratory experiment, separate from the historical results |

---

## Research Series

| # | Focus | Repository | DOI |
|---|-------|------------|-----|
| 1 | Statistical Characterization | [kodak-pcd0992-statistical-characterization](https://github.com/PearsonZero/kodak-pcd0992-statistical-characterization) | [10.5281/zenodo.20148205](https://doi.org/10.5281/zenodo.20148205) |
| 2 | BT.601 Decorrelation Gap | [kodak-pcd0992-bt601-decorrelation-gap](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap) | [10.5281/zenodo.20148225](https://doi.org/10.5281/zenodo.20148225) |
| 3 | Geometry of Misalignment | [kodak-pcd0992-geometry-of-misalignment](https://github.com/PearsonZero/kodak-pcd0992-geometry-of-misalignment) | [10.5281/zenodo.20148259](https://doi.org/10.5281/zenodo.20148259) |
| 3n | Orthogonal Constraint (Technical Note) | [kodak-pcd0992-orthogonal-constraint](https://github.com/PearsonZero/kodak-pcd0992-orthogonal-constraint) | [10.5281/zenodo.20148282](https://doi.org/10.5281/zenodo.20148282) |
| 4 | Directional Perturbation | [kodak-pcd0992-directional-perturbation-compression-response](https://github.com/PearsonZero/kodak-pcd0992-directional-perturbation-compression-response) | [10.5281/zenodo.20148312](https://doi.org/10.5281/zenodo.20148312) |
| 5 | Verification Suite | [kodak-pcd0992-spdr-verification-suite](https://github.com/PearsonZero/kodak-pcd0992-spdr-verification-suite) | [10.5281/zenodo.20148091](https://doi.org/10.5281/zenodo.20148091) |
| 6 | **Multi-Codec Compression Response** | **this repository** | [10.5281/zenodo.20210244](https://doi.org/10.5281/zenodo.20210244) |

---

## Citation

Baetzel, J. (2026). *Multi-Codec Compression Response: Codec-Independent BPP Reduction via Upstream RGB Covariance Reshaping Across the Kodak PCD0992 Suite.* GitHub.

*Correction notice (December 2026): this is the historical archived title and is kept unchanged. The repository does not establish a codec-independent reduction caused by covariance reshaping; see the research status notice and [CORRECTIONS.md](CORRECTIONS.md).*

Source repository: [github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response](https://github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response)

---

## License

Creative Commons Attribution 4.0 International (CC BY 4.0)
