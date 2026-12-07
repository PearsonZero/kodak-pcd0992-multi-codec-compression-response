# December 2026 exploratory experiment: plain upscale comparison (JPEG and WebP)

This folder records a separate exploratory experiment run on December 5, 2026. It does not modify the historical May 2026 results in `data/`, and those results do not depend on it. It is a single exploratory run, not a validation study.

## Question

The historical comparison encodes SPDR images at 2560 × 1707 and originals at 768 × 512. This experiment asks how much of the per-pixel BPP difference also appears when the original is simply enlarged to the SPDR image's exact size, with no other processing.

## Method

The script is `01_upscale_baseline.py`, archived exactly as run. For each of the 24 images it encodes four inputs at Q60, Q75 and Q90:

- **orig768:** `data/originals/kodimNN.png`, as published.
- **spdr:** `data/KODIMNN_SPDR.jpg`, as published.
- **up_bicubic** and **up_lanczos:** the original PNG resized to the SPDR image's exact dimensions with Pillow `Image.BICUBIC` or `Image.LANCZOS`.

The encoder settings match `scripts/encode_and_measure.py`. JPEG uses `quality=q, subsampling=0`, and WebP uses `quality=q`. BPP is bytes × 8 / (width × height) at each image's own size. Encoding happened in memory, so no encoded files were kept. The environment is recorded in `environment.txt`: Python 3.13.18, Pillow 13.0.0, libjpeg-turbo 3.2.0, libwebp 1.6.0 and repository commit `2b428bb`.

As a calibration check, this run's `spdr` means match the published SPDR means for JPEG and WebP (`01_published_reference.txt`). Its `orig768` means match the published original-codec means to four decimal places for JPEG and to within 0.0001 for WebP.

## Results

Run `python3 summarize.py` to reproduce the table below from `01_per_image_bpp.csv`.

| Codec | Q | SPDR mean BPP | Bicubic mean BPP | Lanczos mean BPP | Bicubic mean vs SPDR mean | Mean of per-image (SPDR / bicubic − 1) | SPDR lower than bicubic | SPDR lower than Lanczos |
|---|---|---|---|---|---|---|---|---|
| JPEG | 60 | 0.656467 | 0.656170 | 0.676706 | −0.045% | +0.204% | 19/24 | 21/24 |
| JPEG | 75 | 0.833062 | 0.833732 | 0.859744 | +0.081% | +0.029% | 19/24 | 21/24 |
| JPEG | 90 | 1.399676 | 1.393207 | 1.434392 | −0.462% | +0.566% | 18/24 | 21/24 |
| WebP | 60 | 0.277238 | 0.277209 | 0.291144 | −0.010% | +0.851% | 19/24 | 22/24 |
| WebP | 75 | 0.332253 | 0.331547 | 0.347202 | −0.213% | +0.945% | 19/24 | 22/24 |
| WebP | 90 | 0.687239 | 0.676251 | 0.704874 | −1.599% | +2.279% | 17/24 | 21/24 |

- **Aggregate.** Bicubic population means are within 1.60% of SPDR in all six conditions, and bicubic has the slightly lower mean in five of the six; SPDR is lower only at JPEG Q75. Against Lanczos, SPDR has the lower mean in all six conditions.
- **Per image.** SPDR has lower BPP than bicubic in 111 of 144 image-condition pairs, and lower than Lanczos in 128 of 144.
- **Why the two views differ.** In every condition, the mean of the per-image ratios puts SPDR slightly above bicubic, even though SPDR is lower for most individual images. The images where bicubic is lower differ by larger margins than the images where SPDR is lower.

The 144 pairs come from 24 images measured in six related conditions. They are not 144 independent observations, and no significance test is implied.

## Interpretation and limits

- **Most of the historical per-pixel reduction also appears with a plain upscale.** This supports the earlier finding that the resolution difference is a major confound in the historical comparison (see `CORRECTIONS.md`).
- **The sources have different encoding histories.** The SPDR source is a JPEG that had already been encoded once. The bicubic and Lanczos inputs come from the lossless PNG, so the comparison is not perfectly matched.
- **No fidelity was matched or measured.** Nominal quality settings are not a common perceptual scale, and lower BPP does not imply equal or better image quality.
- **JPEG XL and AVIF were not included,** because their encoders were not available in that environment.
- **The upscale method matters.** Bicubic and Lanczos give different results.
- **This is one exploratory run.** Absolute BPP can shift slightly with other library versions.

The script also prints two lines comparing SPDR with the bicubic upscale (PSNR and the change in mean absolute correlation). They are archived unedited in `01_console.txt` as part of the run record. This README does not interpret them, and the per-image file behind them is not published.

## Files

| File | SHA-256 |
|---|---|
| `01_upscale_baseline.py` | `61aebf84b6d374d46b66c6ca9602a5f983ac55ae1249c862e8f170470adbf4e1` |
| `01_per_image_bpp.csv` | `a31de79e6b4a5905344c9fe236af0621a40757a5f4581853bf896db15df33121` |
| `01_console.txt` | `3e2aa29a38ebae85aff477fe19e44854dc53527d932f8f57aec7226f2058f825` |
| `01_published_reference.txt` | `c2b1d3324e53c5fa90959888726f3ea2d1956e167894b993cc1c1fa376bb725e` |
| `environment.txt` | `417984f357b9ea53afa2b36f4deb9697fcd490f3409c641d4bbce42dc3a63b95` |
| `summarize.py` | Added December 7, 2026; reads the CSV only |

The five archived files are byte-identical to those in the December audit reproduction package. To rerun the experiment, use `python3 01_upscale_baseline.py <path-to-this-repository> <new-output-folder>`. It reads `data/` and writes only to the output folder you give it.
