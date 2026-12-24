# Multi-Codec Compression Response — Kodak PCD0992

**A comparative investigation of downstream encoding response across multiple codec architectures, examining the relationship between upstream photographic preparation and the resulting encoded representation.**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20210244.svg)](https://doi.org/10.5281/zenodo.20210244)

---

<a name="research-status--december-2026"></a>

## Research status

This investigation examines the relationship between upstream photographic preparation and encoding behavior across distinct codec architectures. Of particular interest is the extent to which the characteristics of the photographic input influence its subsequent encoded representation.

The measured response is consistent across all twelve codec-quality conditions, with the prepared photographic population exhibiting lower mean encoding density at its respective image dimensions. These differences occur alongside larger absolute encoded file sizes.

A complementary investigation of conventional image resampling identifies comparable encoding densities under bicubic enlargement within the evaluated JPEG and WebP conditions. This establishes resampling as an important variable in the examination of photographic preparation and downstream compression.

The independent contribution of covariance geometry to encoding behavior remains an open experimental question, providing a direction for controlled comparative investigation at matched dimensions and fidelity.

The primary encoding investigation and the separately documented exploratory resampling comparison retain independent measurement records. An independently executable verification framework supports examination of the archived file-level measurements.

The findings await formal peer review. Methodological qualifications and verification scope are documented in [CORRECTIONS.md](CORRECTIONS.md).

---

<a name="abstract"></a>

## Overview

The characteristics of a photographic signal are established in part through its preparation before encoding. Of particular interest is how those characteristics relate to encoding behavior across distinct computational architectures.

Building upon the preceding investigations of photographic signal geometry and downstream processing, this study examines the encoding response of the 24 photographs within the Kodak Lossless True Color Image Suite (PCD0992).

The photographic population is evaluated using JPEG and JPEG XL alongside AVIF and WebP, each at three nominal quality settings. The prepared source population is identical to that examined in the Verification Suite, extending the investigation from platform processing into direct local encoding.

Across all twelve codec-quality conditions, the prepared population exhibits lower mean bits per pixel relative to the original-resolution population. The relative differences range from 45.9% under JPEG at Q60 to 68.4% under AVIF at Q90, calculated from ratios of population means.

The magnitude of this difference increases with nominal quality in the JPEG, JPEG XL and AVIF conditions, whereas WebP exhibits a comparatively stable relative response.

The comparison encompasses prepared JPEG inputs measuring 2560 × 1707 pixels and original lossless PNG inputs measuring 768 × 512 pixels, or their orientation equivalents. Despite the lower encoding density, the prepared-image outputs average between 3.5 and 6 times the absolute file size of the corresponding original-image encodes.

A complementary investigation examines the relationship between conventional image resampling and encoding response. Bicubic enlargement produces population mean BPP within 1.6% of the prepared population across the six evaluated JPEG and WebP conditions, with slightly lower means in five. Lanczos enlargement produces higher mean BPP in all six conditions (see [Exploratory experiment](#exploratory-resampling-comparison)).

These observations establish the importance of resampling methodology in comparative encoding research. Differences in preparation history remain relevant, while the relationship between encoding density and photographic fidelity requires examination under matched experimental conditions.

The repository provides 288 prepared-image encoded outputs and their corresponding measurement records, together with the historical aggregate measurements of the original-resolution population. An independently executable [verification framework](#quick-verification) supports examination of the archived file-level results.

The investigation establishes an empirical foundation for examining the relationship between photographic preparation and architectural encoding response without modification to the downstream codecs.

Baetzel, J. (2026). Kodak PCD0992 Inter-Channel Redundancy Series.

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
- **24 prepared source images** have no records or recorded hashes in this repository. Each is checked for presence and dimensions, and its BPP is checked against the `spdr_source_bpp` stored in the output records that reference it.
- **Summary values.** Per-output reference fields, the per-codec detail files and the 12 prepared-image summary means and ranges are recomputed. The original-codec means and ranges are historical aggregates that cannot be reconstructed, because the encoded originals were deleted after measurement. They must be present and valid, and each published reduction must be consistent with the two published means.

Pixel-derived statistics (correlations, channel statistics, eigenvalues, PCA fractions, condition number and spatial autocorrelation) are not recomputed.

Each run writes its report to a new folder under `verification_output/`, or to a new or empty folder given with `--output`. Any missing, unexpected, invalid or mismatched value fails the run with exit status 1. AVIF dimensions require a Pillow build with AVIF support (Pillow 11.2 or later). JPEG XL dimensions are read from the file header.

### Re-running the historical encoding

`scripts/encode_and_measure.py` is the original encoding script and is kept unchanged. **It writes into `data/`, replacing the published encoded files, their JSON records and the summary files.** Run it only on a separate copy of the repository, never on the copy you want to verify. It requires NumPy, Pillow, `cjxl`/`djxl` (libjxl) and `avifenc`/`avifdec` (libavif). Encoder versions affect the output bytes, so a re-run is not expected to reproduce the published files exactly.

---

## Codec Summary

| Codec | Quality | Original Mean BPP | Prepared Mean BPP | Reduction (ratio of means) |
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

BPP is calculated as `(file_size_bytes × 8) / pixel_count` at each image's own resolution: 768 × 512 for originals and 2560 × 1707 for prepared images (11.1 times as many pixels). Historical means average per-image BPP values that were first rounded to four decimal places; exact byte-derived means differ by at most 0.00002 BPP (CORRECTIONS.md §3).

The reduction column is 1 − (prepared mean / original mean). It is not a mean of per-image paired reductions, which cannot be computed because no per-image original-codec records were kept. Quality values are each codec's own setting, not a common perceptual scale, and no matched-fidelity, matched-bitrate or rate–distortion comparison was made. BPP is not file size: on average the prepared files are 3.5–6.0 times larger in bytes than the corresponding original encodes in every condition (for example, AVIF Q90 averages about 449 kB for the prepared output and about 128 kB for the original).

---

![BPP Reduction by Codec](figures/bpp_reduction_by_codec.png)

**Figure 1.** Relative differences in population mean encoding density across four codec architectures and three nominal quality settings. Comparisons are calculated between the prepared and original-resolution photographic populations at their respective image dimensions. The reported percentages characterize differences in bits per pixel rather than absolute file size or matched-fidelity encoding efficiency.

![BPP comparison: original and prepared inputs](figures/codec_comparison_bpp_2.png)

**Figure 2.** Population mean bits per pixel for outputs encoded from the original and prepared photographic inputs across the evaluated encoding conditions. Each quality panel uses its own vertical-axis scale. The measurements characterize the response of each encoder to the respective input populations under the documented settings.

---

## Upstream Signal Preparation and Encoding Architecture

Photographic preparation and downstream encoding represent distinct stages in the representation of a digital photographic signal.

The theoretical motivation for this investigation concerns whether modifications to the statistical organization of the photographic input can influence subsequent encoding behavior across different computational architectures.

The consistency of the measured encoding response provides a basis for investigating this relationship. Its underlying mechanism, however, cannot be isolated from the accompanying differences in image dimensions and prior encoding history within the present experimental framework.

<a name="architectural-independence--historical-hypothesis"></a>

### Relationship to encoding architecture

In conventional JPEG color transformation, the normalized BT.601-derived YCbCr reference directions are fixed and not mutually orthogonal. The image-specific Karhunen–Loève transform diagonalizes the RGB covariance matrix, establishing a reference for linear decorrelation rather than an assured optimum for coding performance.

A central research question is whether upstream modification of photographic covariance structure influences the encoded representation without modifying the downstream encoders. The measured differences across JPEG, JPEG XL, AVIF and WebP motivate examination of this question across distinct encoding architectures.

The comparisons do not isolate the contribution of covariance geometry from differences in spatial dimensions, resampling, source format or prior encoding. Conventional enlargement produces comparable encoding densities in the separate JPEG and WebP comparison. The relationship between upstream statistical structure and encoding efficiency therefore remains a hypothesis requiring controlled comparisons at matched dimensions and fidelity. The conceptual illustration below represents the research motivation, not a measured causal mechanism. See [CORRECTIONS.md](CORRECTIONS.md) for the historical interpretation and qualification.

![Covariance Geometry](figures/covariance_geometry_concept.png)

---

## Scope & Limitations

BPP comparisons in this repository are measured against each image's own pixel count. This normalizes file size by pixel count but does not remove the effect of the resolution difference between prepared images (2560×1707) and the unmodified Kodak originals (768×512): enlarging an image changes its spatial-frequency content, and the separate resampling comparison shows that conventional enlargement produces similar encoding densities in the evaluated JPEG and WebP conditions. The prepared sources had also been JPEG-encoded before this study; the originals are lossless. All encoding is performed locally and directly, without platform pipeline processing; for platform pipeline measurements, the Verification Suite and Directional Perturbation repositories provide the relevant data.

---

<a name="december-2026-exploratory-experiment-plain-upscale-comparison"></a>

## Exploratory resampling comparison

A separate exploratory experiment examines conventional enlargement, independently of the primary codec investigation. Its records are archived in [`exploratory/2026-12-upscale-comparison/`](exploratory/2026-12-upscale-comparison/) with its script, per-image results, console output and environment record. The primary encoding measurements remain distinct. Each original PNG was enlarged to its corresponding prepared image's exact size with Pillow bicubic or Lanczos resampling and encoded with the same JPEG and WebP settings.

| Codec | Q | Prepared mean BPP | Bicubic mean BPP | Bicubic vs prepared (means) | Prepared lower than bicubic (per image) |
|---|---|---|---|---|---|
| JPEG | 60 | 0.6565 | 0.6562 | −0.05% | 19/24 |
| JPEG | 75 | 0.8331 | 0.8337 | +0.08% | 19/24 |
| JPEG | 90 | 1.3997 | 1.3932 | −0.46% | 18/24 |
| WebP | 60 | 0.2772 | 0.2772 | −0.01% | 19/24 |
| WebP | 75 | 0.3323 | 0.3315 | −0.21% | 19/24 |
| WebP | 90 | 0.6872 | 0.6763 | −1.60% | 17/24 |

The bicubic means are within 1.60% of the prepared population in all six conditions and slightly lower in five. The prepared outputs have the lower BPP for most individual image-condition pairs (111 of 144), but the mean of per-image ratios is slightly higher for the prepared population in all six conditions. These are 24 images under six related conditions, not 144 independent observations. Lanczos enlargement exhibits higher mean BPP than the prepared population in all six conditions; the prepared outputs have lower BPP in 128 of 144 image-condition pairs. The sources have different encoding histories (prepared source from a previously encoded JPEG, the upscales from lossless PNG), no matched-fidelity or rate–distortion comparison was made, and JPEG XL and AVIF were not tested. This is a single exploratory run; input-comparison PSNR is not encoded-output fidelity. See the folder's README for full results and limits.

---

## Dataset Provenance

The evaluation corpus is derived exclusively from the Kodak Lossless True Color Image Suite (PCD0992). Canonical source:

> https://r0k.us/graphics/kodak/

The prepared source images are the same 24 images used in the Verification Suite, included in `data/` for self-contained verification.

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
| `spdr_source_file` / `spdr_source_bpp` | Encoded outputs only: the prepared source image and its BPP |
| `original_bpp` | Encoded outputs only: BPP of the **lossless original PNG** (768 × 512) |
| `bpp_reduction_vs_original` | Encoded outputs only: reduction relative to the **lossless original PNG**, not to the original encoded with the same codec. Values of 86–99% therefore do not correspond to the summary table. Retained unchanged for compatibility. |

Stored `bpp` values are rounded to four decimal places; exact BPP can be recomputed from `file_size_bytes` and `pixels`.

---

## Repository Structure

| Directory | Contents | Role |
|-----------|----------|------|
| `data/` | 24 prepared source images (2560×1707 JPEG) | Evaluation inputs |
| `data/originals/` | 24 unmodified Kodak PCD0992 PNGs (768×512) | Reference baseline |
| `data/jpeg/q60/`, `q75/`, `q90/` | Encoded JPEGs + measurement JSONs | JPEG codec results |
| `data/jxl/q60/`, `q75/`, `q90/` | Encoded JXL files + measurement JSONs | JPEG XL codec results |
| `data/avif/q60/`, `q75/`, `q90/` | Encoded AVIF files + measurement JSONs | AVIF codec results |
| `data/webp/q60/`, `q75/`, `q90/` | Encoded WebP files + measurement JSONs | WebP codec results |
| `data/summary/` | `codec_comparison.json`, per-codec detail JSONs | Aggregate metrics (original-codec values are aggregate only) |
| `figures/` | Codec comparison and BPP reduction charts; conceptual geometry figure | Historical visual summaries |
| `scripts/` | `encode_and_measure.py` (historical; writes into `data/`), `verify_records.py` (read-only) | Encoding, measurement and verification |
| `exploratory/2026-12-upscale-comparison/` | Script, per-image CSV, console output, environment record | Independent exploratory resampling comparison |

---

## Research Series

| # | Focus | Repository | DOI |
|---|-------|------------|-----|
| 1 | Statistical Characterization | [kodak-pcd0992-statistical-characterization](https://github.com/PearsonZero/kodak-pcd0992-statistical-characterization) | [10.5281/zenodo.20148205](https://doi.org/10.5281/zenodo.20148205) |
| 2 | BT.601 Decorrelation Gap | [kodak-pcd0992-bt601-decorrelation-gap](https://github.com/PearsonZero/kodak-pcd0992-bt601-decorrelation-gap) | [10.5281/zenodo.20148225](https://doi.org/10.5281/zenodo.20148225) |
| 3 | Geometry of Misalignment | [kodak-pcd0992-geometry-of-misalignment](https://github.com/PearsonZero/kodak-pcd0992-geometry-of-misalignment) | [10.5281/zenodo.20148259](https://doi.org/10.5281/zenodo.20148259) |
| 3n | Orthogonal Constraint (Technical Note) | [kodak-pcd0992-orthogonal-constraint](https://github.com/PearsonZero/kodak-pcd0992-orthogonal-constraint) | [10.5281/zenodo.20148282](https://doi.org/10.5281/zenodo.20148282) |
| 4 | Directional Perturbation | [kodak-pcd0992-directional-perturbation-compression-response](https://github.com/PearsonZero/kodak-pcd0992-directional-perturbation-compression-response) | [10.5281/zenodo.20148312](https://doi.org/10.5281/zenodo.20148312) |
| 5 | Verification Suite | [Verification Suite](https://github.com/PearsonZero/kodak-pcd0992-spdr-verification-suite) | [10.5281/zenodo.20148091](https://doi.org/10.5281/zenodo.20148091) |
| 6 | **Multi-Codec Compression Response** | **this repository** | [10.5281/zenodo.20210244](https://doi.org/10.5281/zenodo.20210244) |

---

## Citation

Baetzel, J. (2026). *Multi-Codec Compression Response: Codec-Independent BPP Reduction via Upstream RGB Covariance Reshaping Across the Kodak PCD0992 Suite.* GitHub.

*The citation retains the archived title. The measurements do not establish a codec-independent reduction attributable to covariance reshaping; see [CORRECTIONS.md](CORRECTIONS.md).*

Source repository: [github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response](https://github.com/PearsonZero/kodak-pcd0992-multi-codec-compression-response)

---

## License

Creative Commons Attribution 4.0 International (CC BY 4.0)
