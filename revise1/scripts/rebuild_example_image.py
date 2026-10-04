#!/usr/bin/env python3
"""Replot the submitted Fig. 1 with the same 1 arcsec association criterion."""
import json
from pathlib import Path
import shutil
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / 'vendor'))
import make_fig1_review as original


def main():
    source = ROOT.parent / 'reviewer_figures_20260701/source_data'
    original.IMAGE_PATH = source / 'stpxl-0592_20250204_0001_3.fits.gz'
    original.MATCH_PATH = source / '20250204_matched_asteroids.fits'
    original.LOCAL_TOTAL = ROOT.parent / 'gotta_asteroids.fits'
    original.HERE = ROOT / 'build'
    rows = original.source_rows()
    accepted = [r for r in rows if np.isfinite(r['sep']) and 0 <= r['sep'] <= 1]
    assert len(rows) == 31 and len(accepted) == 27
    assert set(original.DRAFT_TARGET_INDICES).issubset({r['idx'] for r in accepted})
    data, mjd = original.load_image()
    original.plot_four_target_draft(data, mjd, accepted)
    for suffix in ('png', 'pdf'):
        shutil.copy2(original.HERE / f'fig1_review_cutouts.{suffix}',
                     ROOT / f'figures/sitian_pilot_asteroid_statistics.{suffix}')
    (ROOT / 'analysis/fig1_selection.json').write_text(json.dumps({
        'original_count': len(rows), 'accepted_count': len(accepted),
        'preserved_target_indices': original.DRAFT_TARGET_INDICES,
        'accepted': accepted, 'removed': [r for r in rows if r not in accepted],
        'note': 'Original four targets and display stretches preserved; four rejected markers removed.'
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
