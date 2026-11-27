#!/usr/bin/env python3
"""Targeted period review on immutable delivered cleaned points.

No period-dependent clipping in candidate comparisons. Fits use the same
heteroscedastic Gaussian loss for every candidate. Conditional night-offset
validation estimates only a held-out constant from the test night.
"""
from pathlib import Path
import json
import hashlib
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar, brentq

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT/'handoff/input/period_delivery_20261127'
OUT = ROOT/'analysis'
POOL = [7531,7558,82547,79589,22542,97776,4479,171725,116513,72918,
        105186,2175,50292,54005,84768,12148,56658,145572,32707,172339,
        30863,9828,21304,11338,23221,140983]
CONFLICTS = [25745,19376,46082,5424]


def boolean(s):
    if s.dtype == bool: return s.to_numpy()
    x=s.astype(str).str.lower()
    assert x.isin(['true','false']).all()
    return x.eq('true').to_numpy()


def harmonics(t, frequency, ks):
    angle=2*np.pi*np.asarray(t)*frequency
    return np.column_stack([f(k*angle) for k in ks for f in (np.cos,np.sin)])


def solve(t,y,e,night,frequency,ks,mode='shared'):
    x=harmonics(t,frequency,ks)
    if mode=='shared': z=np.ones((len(t),1))
    else: z=(night[:,None]==np.unique(night)[None,:]).astype(float)
    x=np.column_stack([z,x]); w=1/e
    coef,_,rank,sing=np.linalg.lstsq(x*w[:,None],y*w,rcond=1e-10)
    if rank!=x.shape[1] or sing[0]/sing[-1]>1e10:
        return None
    residual=y-x@coef
    return dict(chi2=float(np.sum((residual/e)**2)),coef=coef,residual=residual,
                nparams=x.shape[1],harmonic_coef=coef[z.shape[1]:],
                intercept=float(coef[0]))


def refine(t,y,e,night,seed,halfwidth,ks,mode):
    lo,hi=seed-halfwidth,seed+halfwidth
    def loss(f):
        fit=solve(t,y,e,night,f,ks,mode)
        return np.inf if fit is None else fit['chi2']
    grid=np.linspace(lo,hi,17)
    values=np.array([loss(f) for f in grid])
    if not np.isfinite(values).any(): return None
    idx=int(np.argmin(values))
    # An edge optimum is recorded, never silently renamed as another peak.
    if idx in (0,len(grid)-1):
        freq=grid[idx]
    else:
        opt=minimize_scalar(loss,bounds=(grid[idx-1],grid[idx+1]),method='bounded',
                            options={'xatol':1e-10})
        freq=opt.x
    fit=solve(t,y,e,night,freq,ks,mode)
    return freq,fit,abs(freq-seed)>.98*halfwidth


def candidates(row,old,t):
    p=float(row.verified_period_h)
    pairs=[('exported',24/p),('half_exported',48/p),('double_exported',12/p)]
    p0=float(row.P_refined); f0=24/p0
    for delta in [-1,1]:
        if f0+delta>0:
            pairs.extend([(f'photometric_day{delta:+d}',f0+delta),
                          (f'double_photometric_day{delta:+d}',(f0+delta)/2)])
    for r in old.itertuples():
        if int(r.number)==int(row.number):
            pairs.append(('audit_'+r.hypothesis,24/r.period_h))
    if np.isfinite(row.MPC_period):
        pairs.append(('supplied_reference',24/row.MPC_period))
    # Near-identical supplied seeds share a basin, retaining all source labels.
    resolution=1/np.ptp(t)
    groups=[]
    for label,f in pairs:
        if not .05<=f<=48: continue
        found=next((g for g in groups if abs(g['frequency']-f)<.15*resolution),None)
        if found: found['labels'].append(label)
        else: groups.append(dict(frequency=f,labels=[label]))
    for g in groups:
        sep=min([abs(g['frequency']-h['frequency']) for h in groups if g is not h] or [np.inf])
        g['halfwidth']=min(.35*resolution,.24*sep,.04*g['frequency'])
    return groups


def review(row,old):
    number=int(row.number)
    points=pd.read_csv(INPUT/f'sitian_verified_folded_points/points/{number}.csv',
                       dtype={'observation_date':str})
    valid=boolean(points.valid_for_fit)
    d=points.loc[valid]
    t=d.relative_time_days.to_numpy();y=d.mag.to_numpy();e=d.mag_err.to_numpy()
    n=d.observation_date.to_numpy()
    assert np.isfinite(e).all() and (e>0).all()
    records=[];nested=[]
    groups=candidates(row,old,t)
    for g in groups:
        for k in [2,3,4]:
            for mode in ['shared','night_offsets']:
                ks=list(range(1,k+1))
                allfit=refine(t,y,e,n,g['frequency'],g['halfwidth'],ks,mode)
                if allfit is None: continue
                f,fit,edge=allfit
                for held in np.unique(n):
                    test=n==held; train=~test
                    base=dict(number=number,candidate='|'.join(g['labels']),seed_frequency_cpd=g['frequency'],
                        halfwidth_cpd=g['halfwidth'],order=k,zero_mode=mode,held_night=held,
                        n_train=int(train.sum()),n_test=int(test.sum()),
                        full_frequency_cpd=f,full_period_h=24/f,
                        full_chi2=fit['chi2'],full_bic=fit['chi2']+fit['nparams']*np.log(len(t)),
                        full_at_bound=edge)
                    if len(np.unique(n[train]))<2:
                        records.append(dict(base,usable=False,reason='fewer_than_two_training_nights'));continue
                    # Candidate basin is fixed using full temporal baseline and seed
                    # separation; only training data set the optimum.
                    result=refine(t[train],y[train],e[train],n[train],g['frequency'],g['halfwidth'],ks,mode)
                    if result is None:
                        records.append(dict(base,usable=False,reason='rank_deficient'));continue
                    ff,trained,at_bound=result
                    pred=harmonics(t[test],ff,ks)@trained['harmonic_coef']
                    if mode=='shared':
                        offset=trained['intercept']
                    else:
                        offset=float(np.average(y[test]-pred,weights=1/e[test]**2))
                    residual=y[test]-pred-offset
                    phase=np.sort((t[train]*ff)%1)
                    gap=float(np.diff(np.r_[phase,phase[0]+1]).max())
                    if gap>.5:
                        records.append(dict(base,usable=False,reason='training_phase_gap_above_half_cycle',
                                            train_max_gap=gap));continue
                    records.append(dict(base,usable=True,reason='',frequency_cpd=ff,
                        period_h=24/ff,train_at_bound=at_bound,train_max_gap=gap,
                        test_offset_mag=offset,held_rms_mag=float(np.sqrt(np.mean(residual**2))),
                        held_weighted_rms_mag=float(np.sqrt(np.average(residual**2,weights=1/e[test]**2))),
                        held_chi2=float(np.sum((residual/e[test])**2))))
    # Strict nested symmetry test: even 2,4 vs 1,2,3,4 at same fixed full period.
    f=24/row.verified_period_h
    for label,sel in [('all',np.ones(len(t),bool))]+[(night,n==night) for night in np.unique(n)]:
        for mode in ['shared','night_offsets']:
            even=solve(t[sel],y[sel],e[sel],n[sel],f,[2,4],mode)
            full=solve(t[sel],y[sel],e[sel],n[sel],f,[1,2,3,4],mode)
            if even is None or full is None: continue
            dof=sel.sum()-full['nparams'];scale=max(1,full['chi2']/dof)
            delta=(even['chi2']-full['chi2'])/scale
            nested.append(dict(number=number,night=label,zero_mode=mode,frequency_cpd=f,
                n_points=int(sel.sum()),even_chi2=even['chi2'],full_chi2=full['chi2'],
                variance_scale=scale,delta_scaled_chi2=delta,
                delta_scaled_bic=delta-(full['nparams']-even['nparams'])*np.log(sel.sum()),
                note='Fixed-period nested test; nightly tests are not independent period searches.'))
    return records,nested


def main():
    OUT.mkdir(exist_ok=True)
    results=pd.read_csv(INPUT/'sitian_verified_full_results.csv')
    old=pd.read_csv(INPUT/'sitian_period_audit_7.csv')
    records=[];nested=[]
    for number in CONFLICTS+POOL:
        row=results.loc[results.number==number].iloc[0]
        rec,nest=review(row,old);records.extend(rec);nested.extend(nest)
        pd.DataFrame(records).to_csv(OUT/'candidate_training_refined_lono.csv',index=False)
        pd.DataFrame(nested).to_csv(OUT/'half_cycle_nested_tests.csv',index=False)
        print(f'Reviewed {number}: {len(rec)} leave-night rows',flush=True)
    df=pd.DataFrame(records);good=df[df.usable==True]
    summary=good.groupby(['number','candidate','order','zero_mode'],sort=False).agg(
        usable_folds=('held_night','size'),mean_night_rms=('held_rms_mag','mean'),
        median_night_rms=('held_rms_mag','median'),worst_night_rms=('held_rms_mag','max'),
        mean_weighted_rms=('held_weighted_rms_mag','mean'),sum_held_chi2=('held_chi2','sum'),
        at_boundary_folds=('train_at_bound','sum'),full_period_h=('full_period_h','first'),
        full_bic=('full_bic','first')).reset_index()
    summary.to_csv(OUT/'candidate_summary.csv',index=False)
    config=dict(candidate_neighborhood='min(0.35/T_full, 0.24*nearest_seed_frequency_separation, 0.04*f)',
        seed_merge='within 0.15/T_full; retain source labels',frequency_unit='cycles/day',
        loss='sum((m-model)/mag_err)^2',orders=[2,3,4],
        clipping='none; all delivered valid cleaned rows common across candidates',
        test_night_offset='estimated on test only in conditional night-offset shape scenario',
        fold_ineligibility='fewer than two training nights, rank/condition failure, training phase gap >0.5',
        supported_policy='No automatic ABC/selected mapping. Physical interpretation requires separately documented evidence.',
        inputs_sha256=hashlib.sha256((INPUT/'sitian_verified_full_results.csv').read_bytes()).hexdigest())
    (OUT/'review_config.json').write_text(json.dumps(config,indent=2)+'\n')


if __name__=='__main__':main()
