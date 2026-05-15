# Multi-Codec Compression Response — Kodak PCD0992

**Upstream RGB covariance reshaping produces consistent BPP reduction across four independent codec architectures — 46–68% across JPEG, JPEG XL, AVIF, and WebP — without modification to any encoder.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20210244.svg)](https://doi.org/10.5281/zenodo.20210244)

---

## Abstract

All 24 images from the Kodak Lossless True Color Image Suite (PCD0992) were encoded through four independent codec architectures — JPEG, JPEG XL, AVIF, and WebP — at three quality levels each, in both original and SPDR-processed form. The resulting BPP reduction is consistent across every codec and quality level tested, ranging from 46% at JPEG Q60 to 68% at AVIF Q90.

Although these encoders were developed independently and implement substantially different approaches to colorspace transformation, prediction, block structure, and entropy coding, the compression response remains directionally consistent across all four systems, with the only shared factor being the pixel data entering each pipeline. All measurements are deterministic and reproducible from the provided source materials, encoded outputs, and verification scripts.

Baetzel, J. (2026). Kodak PCD0992 Inter-Channel Redundancy Series.

---

## Research Status

This repository documents ongoing experimental research and reproducible observations. The reported findings have not undergone formal peer review. All measurements are deterministic and independently verifiable from the provided source materials.

---

## Quick Verification

```
git clone https://github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response
cd kodak-pcd0992-multi-codec-compression-response
pip install numpy Pillow
brew install jpeg-xl libavif
python3 scripts/encode_and_measure.py
```

Runtime varies by system; AVIF encoding is the primary bottleneck. All outputs are deterministic.

---

## Codec Summary

| Codec | Quality | Original Mean BPP | SPDR Mean BPP | Mean Reduction |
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

BPP is calculated as `(file_size_bytes × 8) / pixel_count` at each image's own resolution.

---

![BPP Reduction by Codec](figures/bpp_reduction_by_codec.png)

![BPP Comparison Original vs SPDR](figures/codec_comparison_bpp_2.png)

---

## Architectural Independence

Standard JPEG converts RGB to YCbCr using the BT.601 transform — a fixed linear rotation applied uniformly regardless of the image's actual inter-channel covariance structure. The Karhunen-Loève Transform defines the theoretical decorrelation optimum for any given image, but because it is image-specific, it has never been practical inside a fixed-format codec. The angular gap between BT.601's fixed basis and each image's KLT-optimal axes is the space where inter-channel redundancy passes through to the frequency domain untouched — a structural condition present in every standard encode.

SPDR operates within that gap by reshaping the covariance geometry of the pixel data in RGB space prior to encoding, reducing the angular mismatch before the encoder applies its fixed transform without modifying the encoder itself.

JPEG XL, AVIF, and WebP each approach colorspace conversion, block transforms, and entropy coding through entirely different architectures, none inheriting JPEG's implementation and each making independent decisions about how to represent the data it receives. The consistency of BPP reduction across all four is therefore a consequence of the reshaping occurring upstream of every pipeline, such that by the time encoding begins, a portion of the inter-channel redundancy has already been reduced.

![Covariance Geometry](figures/covariance_geometry_concept.png)

---

## Scope & Limitations

BPP comparisons in this repository are measured against each image's own pixel count, which accommodates the resolution difference between SPDR-processed images (2560×1707) and the unmodified Kodak originals (768×512). This methodology is consistent with the approach established in Paper 4 and the Verification Suite. All encoding is performed locally and directly, without platform pipeline processing; for platform pipeline measurements, the Verification Suite and Directional Perturbation repositories provide the relevant data.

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
| `data/summary/` | `codec_comparison.json`, per-codec detail JSONs | Aggregate metrics |
| `figures/` | Codec comparison and BPP reduction charts | Visual summaries |
| `scripts/` | `encode_and_measure.py` | Encoding and measurement |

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
| 6 | **Multi-Codec Compression Response** | **this repository** | — |

---

## Citation

Baetzel, J. (2026). *Multi-Codec Compression Response: Codec-Independent BPP Reduction via Upstream RGB Covariance Reshaping Across the Kodak PCD0992 Suite.* GitHub.

Source repository: [github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response](https://github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response)

---

## License

Creative Commons Attribution 4.0 International (CC BY 4.0)
