#!/usr/bin/env python3
"""Repeat strict half-cycle nested tests at the final local peak, on its fixed mask."""
import numpy as np
import pandas as pd
from review_periods import ROOT,boolean,solve

rows=[]
results=pd.read_csv(ROOT/'paper_period_results.csv')
for r in results[results.figure_role.notna()].itertuples():
    d=pd.read_csv(ROOT/r.points_path,dtype={'observation_date':str})
    keep=boolean(d.in_fit);d=d.loc[keep]
    t=d.relative_time_days.to_numpy();y=d.mag.to_numpy()
    e=d.mag_err.to_numpy();n=d.observation_date.to_numpy()
    for label,m in [('all',np.ones(len(d),bool))]+[(night,n==night) for night in np.unique(n)]:
        for mode in ['shared','night_offsets']:
            even=solve(t[m],y[m],e[m],n[m],24/r.period_adopted_h,list(range(2,2*r.fit_order+1,2)),mode)
            full=solve(t[m],y[m],e[m],n[m],24/r.period_adopted_h,list(range(1,2*r.fit_order+1)),mode)
            if even is None or full is None:
                rows.append(dict(number=r.number,night=label,zero_mode=mode,usable=False));continue
            scale=max(1,full['chi2']/(m.sum()-full['nparams']))
            delta=(even['chi2']-full['chi2'])/scale
            rows.append(dict(number=r.number,night=label,zero_mode=mode,usable=True,
                period_h=r.period_adopted_h,n_points=int(m.sum()),original_model_order=r.fit_order,
                even_harmonics=','.join(map(str,range(2,2*r.fit_order+1,2))),
                full_harmonics=','.join(map(str,range(1,2*r.fit_order+1))),
                variance_scale=scale,delta_scaled_chi2=delta,
                delta_scaled_bic=delta-(full['nparams']-even['nparams'])*np.log(m.sum())))
pd.DataFrame(rows).to_csv(ROOT/'analysis/final_peak_nested_tests.csv',index=False)
print(f'Final-peak strict nested comparisons: {len(rows)}.')
