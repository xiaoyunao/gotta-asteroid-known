#!/usr/bin/env python3
"""Check revision invariants and record the untouched light-curve dependencies."""
import hashlib
import json
from pathlib import Path
import re
import zipfile
import numpy as np
import pandas as pd
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]


def main():
    stats = json.loads((ROOT/'analysis/statistics.json').read_text())
    source = Path(stats['input_path'])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == stats['input_sha256']
    mask = pd.read_csv(ROOT/'analysis/selection_mask.csv.gz')
    keep = mask.accepted_1arcsec
    assert len(mask) == stats['old']['detections']
    assert keep.sum() == stats['new']['detections']
    assert keep.equals(mask.sep_arcsec.between(0, 1) & np.isfinite(mask.sep_arcsec))
    assert not mask[keep].duplicated(['source_file', 'query_id']).any()
    with fits.open(source) as hd:
        d = hd[1].data
        ids = np.array([x.decode().strip() if isinstance(x, bytes) else str(x).strip() for x in d['query_id']])
        lcids = re.findall(r'^(\d+) &', (ROOT/'tables/period_reliable_objects.tex').read_text(), re.M)
        rows = []
        for obj in lcids:
            m = ids == obj
            rows.append(dict(object_id=obj, original_gotta_count=int(m.sum()),
                             accepted_gotta_count=int((m & keep).sum()),
                             removed_gotta_count=int((m & ~keep).sum())))
        pd.DataFrame(rows).to_csv(ROOT/'analysis/lightcurve_filter_impact.csv', index=False)
        valid_geometry = {c: int(np.isfinite(d[c][keep]).sum()) for c in ['r_AU','delta_AU','phase_deg','ang_rate_arcsec_hour']}
        assert set(valid_geometry.values()) == {55661}
    text = (ROOT/'main.tex').read_text()
    cites = {k for group in re.findall(r'\\cite\w*(?:\[[^\]]*\])*\{([^}]+)\}', text) for k in group.split(',')}
    refs = set(re.findall(r'\\bibitem\[[^\]]+\]\{([^}]+)\}', text))
    assert not cites-refs
    with zipfile.ZipFile(ROOT/'reference/GOTTA_Prototype__Known_Asteroid_Extraction_and_Statistical_Performance_Evaluation.zip') as z:
        old = z.read('main.tex').decode()
        assert old[:old.index('\\abstract{')] == text[:text.index('\\abstract{')]
        ack = lambda s: s[s.index('\\begin{acknowledgements}'):s.index('\\end{acknowledgements}')]
        assert ack(old) == ack(text)
        untouched = ['raa.cls', 'raa.bst', 'figures/flowchart.pdf', 'tables/period_reliable_objects.tex',
                     'figures/lightcurve_reliable.png', 'figures/lightcurve_questionable.png',
                     'figures/lightcurve_25745_reliable_crop.png', 'figures/lightcurve_51965_questionable_crop.png']
        for name in untouched:
            assert z.read(name) == (ROOT/name).read_bytes(), name
    assert 'No matched rotation period is found for these objects in the external period database queried in this work.' in text
    assert '90.16' not in text and '56,230' not in text and '16,053' not in text
    geom = pd.read_csv(ROOT/'analysis/geometry_spot_checks.csv')
    assert abs(geom.frame_difference_arcsec).max() < .2
    payload = dict(raw_input_unchanged=True, mask_and_counts=True, unique_source_object=True,
                   author_frontmatter_unchanged=True, acknowledgements_unchanged=True,
                   unchanged_assets=untouched, missing_citations=sorted(cites-refs),
                   unused_bibliography_keys=sorted(refs-cites), geometry_finite_counts=valid_geometry,
                   lc_affected=[r for r in rows if r['removed_gotta_count']],
                   independent_geometry_max_difference_arcsec=float(abs(geom.frame_difference_arcsec).max()),
                   distance_triangle_max_difference_deg=float(abs(geom.distance_triangle_deg-geom.elongation_deg).max()))
    (ROOT/'analysis/validation.json').write_text(json.dumps(payload, indent=2)+'\n')
    print(json.dumps(payload, indent=2))


if __name__ == '__main__':
    main()
