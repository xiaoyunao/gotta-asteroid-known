#!/usr/bin/env python3
"""Independent checks of final phases, fits, intervals, masks and manuscript assets."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
import pandas as pd
from review_periods import ROOT,INPUT,boolean


def fit(t,y,e,f,k):
    x=np.column_stack([np.ones(len(t))]+[fun(2*np.pi*j*t*f) for j in range(1,k+1)
                                       for fun in (np.cos,np.sin)])
    c=np.linalg.lstsq(x/e[:,None],y/e,rcond=None)[0]
    return c,x@c,float(np.sum(((y-x@c)/e)**2))


def main():
    oldhash=pd.read_csv(ROOT/'handoff/audit/input_point_curve_sha256.csv')
    for r in oldhash.itertuples():
        assert hashlib.sha256((INPUT/r.path).read_bytes()).hexdigest()==r.sha256
    df=pd.read_csv(ROOT/'paper_period_results.csv')
    assert len(df)==df.number.nunique()==97
    choices=pd.read_csv(ROOT/'figure_selection.csv')
    assert len(choices)==choices.number.nunique()==20
    assert choices.role.eq('main').sum()==2 and choices.role.eq('appendix').sum()==18
    table=(ROOT/'clean_source/tables/period_candidates.tex').read_text()
    assert set(map(int,re.findall(r'^(\d+) &',table,re.M)))==set(df.number)
    maxphase=maxcurve=maxrms=0.
    for r in df.itertuples():
        orig=pd.read_csv(INPUT/f'sitian_verified_folded_points/points/{r.number}.csv')
        d=pd.read_csv(ROOT/r.points_path);curve=pd.read_csv(ROOT/r.curve_path)
        assert len(d)==len(orig)==r.n_cleaned
        for col in ['JD_emit','relative_time_days','mag','mag_err']:
            assert np.allclose(orig[col],d[col],rtol=0,atol=1e-12)
        assert np.array_equal(boolean(orig.in_fit),boolean(d.in_fit))
        keep=boolean(d.in_fit);assert keep.sum()==r.n_fit
        t=d.relative_time_days.to_numpy();y=d.mag.to_numpy();e=d.mag_err.to_numpy()
        expected=(t*24/r.period_adopted_h)%1
        maxphase=max(maxphase,float(abs(expected-d.phase).max()))
        c,pred,q=fit(t[keep],y[keep],e[keep],24/r.period_adopted_h,r.fit_order)
        x=np.column_stack([np.ones(len(curve))]+[fun(2*np.pi*j*curve.phase) for j in range(1,r.fit_order+1) for fun in (np.cos,np.sin)])
        maxcurve=max(maxcurve,float(abs(x@c-curve.model_mag).max()))
        maxrms=max(maxrms,abs(float(np.sqrt(np.mean((y[keep]-pred)**2)))-r.rms_mag))
        assert np.allclose(d.residual_mag,d.mag-d.model_mag,atol=1e-12)
        if pd.notna(r.period_err_low_h):
            nu=keep.sum()-len(c)-1;scale=max(1,q/nu)
            for pp in [r.period_adopted_h-r.period_err_low_h,r.period_adopted_h+r.period_err_high_h]:
                _,_,end=fit(t[keep],y[keep],e[keep],24/pp,r.fit_order)
                assert abs((end-q)/scale-1)<1e-5
    assert maxphase<1e-10 and maxcurve<1e-10 and maxrms<1e-10
    text=(ROOT/'clean_source/main.tex').read_text()
    refs=set(re.findall(r'\\bibitem\[[^\]]+\]\{([^}]+)\}',text))
    cites={k for group in re.findall(r'\\cite\w*(?:\[[^\]]*\])*\{([^}]+)\}',text) for k in group.split(',')}
    assert not cites-refs
    combined=text+'\n'+''.join(p.read_text() for p in (ROOT/'clean_source/tables').glob('*.tex'))
    labels=re.findall(r'\\label\{([^}]+)\}',combined);assert len(labels)==len(set(labels))
    for image in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',text):
        assert (ROOT/'clean_source'/image).exists(),image
    previous=ROOT/'previous_manuscript/clean_source'
    protected=json.loads((ROOT/'analysis/protected_asset_hashes.json').read_text())
    for name,sha in protected.items():
        assert hashlib.sha256((ROOT/'clean_source'/name).read_bytes()).hexdigest()==sha
    assert '12 reliable' not in text and '24 retained' not in text
    result=dict(input_hashes_checked=len(oldhash),objects=97,
        fitted_points=int(df.n_fit.sum()),cleaned_points=int(df.n_cleaned.sum()),
        main_panels=2,appendix_panels=18,overlap=0,
        new_local_intervals=int(df.period_err_low_h.notna().sum()),
        max_phase_difference=maxphase,max_curve_difference_mag=maxcurve,
        max_rms_difference_mag=maxrms,all_masks_preserved=True,
        all_non_lc_figures_and_statistics_tables_unchanged=True,
        missing_citations=sorted(cites-refs),unique_labels=True)
    (ROOT/'analysis/product_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
