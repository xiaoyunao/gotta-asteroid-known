# gotta_asteroid_1

最新论文工作稿：[`lightcurve_revision_20261127/`](lightcurve_revision_20261127/README.md)，包含97源光变候选、清稿/累计蓝色粗体PDF及复核记录（2026-11-27）。

GOTTA asteroid processing workspace.

This repository collects the useful known-asteroid processing and plotting
programs for GOTTA data, adapted from the SMT asteroid workflow and reference
scripts under `/Volumes/Foundation/Asteroid`.

Large FITS data products are kept locally and are not committed to git.

## Contents

- `remote_foundation/`: selected reference scripts and notebooks copied from
  `/Volumes/Foundation/Asteroid`
- `smt_known_asteroid/`: engineering version of the known-asteroid workflow
  copied from `/Users/island/Desktop/smt_asteroid/known_asteroid`
- `scripts/describe_fits_columns.py`: generate `docs/FITS_COLUMNS.md`
- `scripts/plot_gotta_asteroids.py`: draw publication-style orbit and RA/Dec summary plots
- `scripts/summarize_gotta_asteroids.py`: generate `docs/GOTTA_STATS.md`
- `docs/METHOD_KNOWN_ASTEROID_EXTRACTION.md`: method notes from photometric catalog to asteroid photometry
- `docs/PROCESSING_ORDER.md`: recommended processing order and useful-file notes
- `docs/FITS_COLUMNS.md`: `gotta_asteroids.fits` column dictionary
- `docs/FIGURES.md`: figure/output asset descriptions
- `outputs/`: tracked figure products and figure-support JSON
- `paper_draft/`: local manuscript drafts, reference materials, generated figures/tables, and compiled PDFs
- `revise1/`: verified RAA-2026-0492 submission source and first-revision workspace; see its README for baseline evidence and local compilation

## Local Data

Use `gotta_asteroids.fits` for paper figures and statistics. It is the filtered
GOTTA-only table and currently has `56230` rows and `164` columns. Large FITS
files are ignored by git.

## Useful Commands

```bash
python3 scripts/describe_fits_columns.py gotta_asteroids.fits --out docs/FITS_COLUMNS.md
/Users/island/opt/anaconda3/envs/astro/bin/python scripts/plot_gotta_asteroids.py gotta_asteroids.fits --outdir outputs
/Users/island/opt/anaconda3/envs/astro/bin/python scripts/summarize_gotta_asteroids.py gotta_asteroids.fits --md-out docs/GOTTA_STATS.md --json-out outputs/gotta_stats.json
/opt/anaconda3/bin/python3 scripts/generate_paper_products.py gotta_asteroids.fits --outdir paper_draft --paper-version v4
cd paper_draft && tectonic v4.tex --keep-logs --keep-intermediates
python3 -m py_compile scripts/*.py smt_known_asteroid/*.py remote_foundation/*.py
```
