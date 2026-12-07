# Research corrections and clarification — December 7, 2026

This document corrects the interpretation and verification instructions for the historical Multi-Codec Compression Response repository. The images, encoded outputs, measurement JSONs, summary files, figures and `scripts/encode_and_measure.py` are unchanged. The archived May 2026 version remains available in Git history (commit `2b428bb`) and through its original archival record (DOI 10.5281/zenodo.20210244). Repository metadata and the Zenodo record are not changed by this correction.

## 1. Comparison conditions

The historical comparison encodes SPDR images at 2560 × 1707 (or 1707 × 2560) and original images at 768 × 512 (or 512 × 768) with the same codec settings. BPP is then compared per pixel. The two sides differ in three ways besides any covariance change:

- **Resolution.** The SPDR images have 11.11 times as many pixels. Normalizing by pixel count does not remove the effect of enlargement on spatial-frequency content.
- **Source format and encoding history.** The SPDR inputs (`data/KODIMNN_SPDR.jpg`) are JPEGs that were encoded before this study. The originals are lossless PNGs.
- **Source population.** The 24 SPDR sources are byte-identical to the Verification Suite's clean set. They are not the Paper IV ABC comparison condition.

The original headline said that covariance reshaping "produces" the reduction, and the abstract said the pixel data was "the only shared factor." Both statements went beyond the evidence and have been revised. The differences listed above reach every codec equally, so consistency across codecs does not by itself isolate covariance reshaping as the cause.

## 2. Reduction figures and absolute file size

Each published "Mean Reduction" is a ratio of condition means: 1 − (mean SPDR BPP / mean original BPP). It is not a mean of per-image paired reductions. Paired reductions cannot be computed, because `encode_and_measure.py` measured the originals encoded with each codec and then deleted those files (lines 366–367) without writing per-image records. Only the aggregate `original_mean_bpp` and `original_bpp_range` survive, and they cannot be reconstructed from the repository.

In a separate December 2026 run, re-encoding the original PNGs in memory with Pillow (JPEG and WebP only) reproduced the published JPEG original means to four decimal places and the WebP means to within 0.0001 (`exploratory/2026-12-upscale-comparison/`). This supports the published JPEG and WebP baselines. It does not reconstruct them, and it does not cover JPEG XL or AVIF.

BPP is not file size. In every condition the SPDR files average 3.5–6.0 times as many bytes as the corresponding original encodes. For example, at AVIF Q90 the SPDR files average about 449 kB and the original encodes about 128 kB (implied from the published mean).

Quality values (Q60, Q75, Q90) are each codec's own parameter, not a common perceptual scale. No matched-fidelity, matched-bitrate or rate–distortion comparison was made.

## 3. Rounding convention (resolves ledger item VI-D03)

The historical script rounds each per-image BPP to four decimal places (lines 74 and 162) before averaging. Means of those rounded values reproduce all 12 published SPDR means, including the WebP Q75 and Q90 values (0.3322 and 0.6873). These differ in the last digit from the exact byte-derived means (0.332253 and 0.687239). The largest difference between the historical-convention mean and the exact mean in any condition is 0.000013 BPP. `verify_records.py` reports both.

## 4. Per-file field `bpp_reduction_vs_original`

In each encoded-output record, `original_bpp` is the BPP of the lossless original PNG. `bpp_reduction_vs_original` is therefore the reduction relative to the lossless PNG, not relative to the original encoded with the same codec. Its values range from 86% to 99%, and they do not correspond to the summary table. The field is retained unchanged for compatibility, and its meaning is now documented in the README schema.

## 5. Verification instructions

The original Quick Verification command ran `encode_and_measure.py`, which writes into `data/`. It re-encodes all 288 outputs and overwrites their records, the 24 original records and the summary files. Encoder versions affect the output bytes, so following the instructions would replace the published record with different files.

The instructions now use a new read-only script, `scripts/verify_records.py`. It requires the complete population with no missing or unexpected entries, and checks it at three levels:

- **312 file records** (24 originals and 288 encoded outputs): SHA-256, byte size, dimensions, pixel count, and BPP both exact and historically rounded.
- **24 SPDR source images**, which have no records or hashes in this repository: presence, dimensions, and BPP against the `spdr_source_bpp` stored in the referencing output records.
- **Summary values**: reference fields, detail files, and the SPDR summary means and ranges. The original-codec aggregates must be present and valid, and consistent with each published reduction, but they cannot be reconstructed.

Pixel-derived statistics (correlations, channel statistics, eigenvalues, PCA fractions, condition number, spatial autocorrelation) are not recomputed. The script writes its report only to a new or empty folder and exits with status 1 on any missing, invalid or mismatched value. The historical script is unchanged and is documented as writing into `data/`.

On December 7, 2026, `verify_records.py` passed on the canonical files: 312 of 312 file records verified and 24 of 24 sources checked. It failed as intended on temporary copies for these cases:

- a missing output
- a missing source
- an unexpected file
- a modified image byte
- a modified record value
- a modified summary mean
- a modified detail entry
- a missing, null, zero or non-numeric original mean
- a missing or inconsistent reduction
- an invalid original range
- a reused output folder
- an output folder inside `data/`

The canonical files were not modified.

## 6. "Architectural Independence" and the conceptual figure

The "Architectural Independence" section said that cross-codec consistency is "therefore a consequence of the reshaping." The section is kept as written and is now labelled as a historical hypothesis, not an established causal mechanism. The shared differences described in §1 remain plausible alternative explanations. `figures/covariance_geometry_concept.png` is a conceptual illustration, not a measurement.

## 7. December 2026 exploratory experiment: plain upscale comparison

This is a separate exploratory experiment, not a modification of the May 2026 results. Its materials are archived in `exploratory/2026-12-upscale-comparison/`: the original script, per-image CSV, console output, published reference values and environment record, all byte-identical to the December audit reproduction package, plus a summary script that reads the CSV only.

For JPEG and WebP at Q60, Q75 and Q90, each original PNG was enlarged to its SPDR image's exact size with bicubic or Lanczos resampling and encoded with the repository's settings. The results were as follows:

- **Means.** Bicubic population means were within 1.60% of SPDR in all six conditions and slightly lower in five.
- **Per image.** SPDR had lower BPP in 19/24, 19/24 and 18/24 JPEG images (Q60, Q75, Q90) and in 19/24, 19/24 and 17/24 WebP images, for 111 of 144 image-condition pairs in total.
- **Paired ratios.** The mean of per-image ratios was slightly higher for SPDR in all six conditions (+0.03% to +2.28%). SPDR was lower for most images, but by smaller margins than the images where bicubic was lower.
- **Lanczos.** Lanczos enlargement gave higher mean BPP than SPDR in all six conditions, and higher BPP than SPDR in 128 of 144 pairs.

The 144 pairs come from 24 images under six related conditions. They are not independent observations, and no significance test is implied.

Limitations: the sources have different encoding histories (SPDR from a previously encoded JPEG, the enlargements from lossless PNG). No matched-fidelity or rate–distortion comparison was made. JPEG XL and AVIF were not tested, because their encoders were unavailable. This is a single exploratory run, and results depend on the resampling method and library versions. The archived console output also reports PSNR between each SPDR source and the bicubic enlargement of its original. This measures how similar the two encoder inputs are; it is not a fidelity measurement of any encoded output.

The experiment supports §1: most of the historical per-pixel difference also appears when the original is simply enlarged to the same size.

## 8. Citation title

The historical archived title ("Codec-Independent BPP Reduction via Upstream RGB Covariance Reshaping…") is kept unchanged with a correction notice. The repository does not establish a codec-independent reduction caused by covariance reshaping. Changes to the citation title, Zenodo versions and repository metadata are deferred to a consolidated final review.

## 9. Not changed

- **Historical materials.** The historical images, encoded outputs and measurement records are retained, including the per-channel statistics and processed images. Publication policy for these materials is deferred to a series-wide decision.
- **Figures.** The figures are unchanged and should be read with this document.
- **Outstanding work.** Matched-resolution, matched-source-format controls, per-image original-codec baselines, rate–distortion curves, JPEG XL and AVIF upscale comparisons, and full-resolution fidelity inspection all remain outstanding. Unfavorable and null results should be reported alongside favorable ones.
