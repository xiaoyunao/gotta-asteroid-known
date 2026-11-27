#!/usr/bin/env python3
"""Produce one canonical 97-object result set and consistent point/model exports."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from review_periods import ROOT,INPUT,OUT,boolean,solve,harmonics,refine,POOL,CONFLICTS

# Author-accepted compact option: 18 appendix examples, distinct from 2 main.
# These remain candidate examples, not a quality-ranked or confirmed population.
APPENDIX=[82547,22542,97776,4479,171725,116513,72918,105186,2175,
          50292,54005,84768,12148,56658,145572,32707,172339,30863]


def interval(t,y,e,n,period,order):
    f0=24/period;hw=min(.35/np.ptp(t),.04*f0)
    opt=refine(t,y,e,n,f0,hw,list(range(1,order+1)),'shared')
    f,fit,edge=opt
    nu=len(t)-fit['nparams']-1
    scale=max(1,fit['chi2']/nu)
    # Gaussian profile conditional on an estimated common multiplicative
    # variance scale. It does not include alias, harmonic or correlated systematics.
    def target(ff):
        s=solve(t,y,e,n,ff,list(range(1,order+1)),'shared')
        return s['chi2']-fit['chi2']-scale
    roots=[]
    for sign in [-1,1]:
        previous=f; step=hw/4096
        end=f+sign*hw
        root=None
        while step<=2*hw:
            trial=f+sign*min(step,hw)
            if target(trial)>=0:
                root=brentq(target,min(previous,trial),max(previous,trial),xtol=1e-12)
                break
            previous=trial
            if abs(trial-end)<1e-12:break
            step*=1.65
        roots.append(root)
    if edge or any(r is None for r in roots):
        return period,None,None,None,edge
    adopted=24/f
    return adopted,adopted-24/roots[1],24/roots[0]-adopted,scale,edge


def main():
    pointsdir=ROOT/'final_data/points';curvedir=ROOT/'final_data/curves'
    pointsdir.mkdir(parents=True,exist_ok=True);curvedir.mkdir(parents=True,exist_ok=True)
    data=pd.read_csv(INPUT/'sitian_verified_full_results.csv')
    records=[];selections=[];diagnostics=[]
    for r in data.itertuples(index=False):
        number=int(r.number)
        path=INPUT/f'sitian_verified_folded_points/points/{number}.csv'
        d=pd.read_csv(path,dtype={'observation_date':str})
        d['point_id']=np.arange(len(d))
        valid=boolean(d.valid_for_fit);mask=boolean(d.in_fit)
        assert np.all(mask<=valid)
        t=d.relative_time_days.to_numpy();y=d.mag.to_numpy();e=d.mag_err.to_numpy();n=d.observation_date.to_numpy()
        period=float(r.verified_period_h);order=int(r.verified_fit_order)
        lo=hi=scale=None;edge=False
        role='main' if number in [7531,7558] else ('appendix' if number in APPENDIX else '')
        if role:
            period,lo,hi,scale,edge=interval(t[mask],y[mask],e[mask],n[mask],period,order)
        f=24/period
        fit=solve(t[mask],y[mask],e[mask],n[mask],f,list(range(1,order+1)))
        phase=(t*f)%1
        model=fit['intercept']+harmonics(t,f,list(range(1,order+1)))@fit['harmonic_coef']
        grid=np.linspace(0,1,500)
        gridmodel=fit['intercept']+harmonics(grid,1,list(range(1,order+1)))@fit['harmonic_coef']
        curve=pd.DataFrame(dict(phase=grid,model_mag=gridmodel))
        d['input_verified_period_h']=d.verified_period_h
        d['period_adopted_h']=period;d['phase']=phase
        d['half_cycle']=np.where(phase<.5,1,2)
        d['phase_within_half']=np.where(phase<.5,phase,phase-.5)
        d['cycle']=np.floor(t*f).astype(int)
        d['model_mag']=model;d['residual_mag']=y-model
        d.to_csv(pointsdir/f'{number}.csv',index=False)
        curve.to_csv(curvedir/f'{number}.csv',index=False)
        nights=sorted(set(n));phasefit=np.sort(phase[mask])
        gap=float(np.diff(np.r_[phasefit,phasefit[0]+1]).max())
        baseline=float(np.ptp(t[valid])*24)
        spans=sum(np.ptp(t[valid&(n==night)])*24 for night in nights)
        reference_used=number in [7531,4479,2175]
        if number in CONFLICTS:
            reason='daily_alias_and_half_period_competition; training-refined comparisons remain model/night dependent'
        elif number in [7531,4479,2175]:
            reason='reference_consistent_candidate; supplied_reference_seen_in_selection; full_rotation_vs_photometric_repeat_not_uniquely_established'
        elif len(nights)<3:
            reason='only_one_or_two_nights; insufficient_training_nights_for_multi_fold_stability; harmonic_alias_not_resolved'
        elif number==7558:
            reason='night_dependent_residual_shape; half_period_and_alias_interpretation_remains_conditional'
        elif number in POOL:
            reason='targeted_harmonic_alias_tests_do_not_establish_unique_physical_rotation_across_model_settings'
        else:
            reason='not_individually_resolved_beyond_delivery; competing_harmonic_or_sampling_alias_not_excluded'
        # Conservative statuses are deliberate: a named reference without original
        # quality metadata is not promoted to supported, nor is internal grade A.
        record=dict(number=number,name=r.name,photometry=r.photometry,selection_scope=r.selection_scope,
            date_first=min(nights),date_last=max(nights),n_nights=len(nights),
            n_cleaned=len(d),n_fit=int(mask.sum()),period_adopted_h=period,
            period_err_low_h=lo,period_err_high_h=hi,
            period_interval_level='conditional_68.27_percent' if lo is not None else '',
            period_interval_method='delta_chi2_1_scaled_gaussian_fixed_mask_shared_zero' if lo is not None else 'not_estimated',
            period_interpretation='photometric_candidate_physical_rotation_unresolved',
            period_status='tentative',evidence_basis='reference_assisted' if reference_used else 'delivered_photometry',
            decision_reason=reason,fit_order=order,amplitude_mag=float(np.ptp(gridmodel)),
            rms_mag=float(np.sqrt(np.mean(fit['residual']**2))),
            chi2_red=float(fit['chi2']/(mask.sum()-fit['nparams'])),
            baseline_hr=baseline,sum_night_spans_hr=spans,max_phase_gap=gap,
            reference_period_h=r.MPC_period,reference_source=r.reference_source,
            reference_original_citation='not_retained_in_delivery' if np.isfinite(r.MPC_period) else '',
            reference_used_in_selection=(reference_used if reference_used or not np.isfinite(r.MPC_period) else None),input_grade=r.grade,
            figure_role=role,figure_order=([7531,7558].index(number)+1 if role=='main' else APPENDIX.index(number)+1 if role else ''),
            points_path=f'final_data/points/{number}.csv',curve_path=f'final_data/curves/{number}.csv',
            input_hash=hashlib.sha256(path.read_bytes()).hexdigest(),
            input_period_h=float(r.verified_period_h),interval_variance_scale=scale,
            input_in_fit_mask_preserved=True,
            metadata_status='author_declined_further_source_details_use_neutral_magnitude_and_data_description')
        records.append(record)
        for night in nights:
            m=mask&(n==night);res=y[m]-model[m]
            lag=np.corrcoef(res[:-1],res[1:])[0,1] if len(res)>2 and np.std(res)>0 else np.nan
            diagnostics.append(dict(number=number,night=night,n_fit=int(m.sum()),
                mean_residual=float(np.average(res,weights=1/e[m]**2)),
                rms=float(np.sqrt(np.mean(res**2))),lag1_residual_correlation=lag))
        if role:
            selections.append(dict(role=role,panel_order=record['figure_order'],number=number,
                period_status=record['period_status'],
                reason=('Large-amplitude candidate with supplied reference comparison' if number==7531 else
                        'Lower-amplitude candidate illustrating remaining night-dependent scatter' if number==7558 else
                        'Selected multi-night candidate fold; displayed as tentative, not a confirmed or best-solution class'),
                date_colors=json.dumps(dict(zip(nights,range(len(nights)))))))
    df=pd.DataFrame(records).sort_values('number')
    assert len(df)==df.number.nunique()==97
    df.to_csv(ROOT/'paper_period_results.csv',index=False)
    pd.DataFrame(selections).sort_values(['role','panel_order']).to_csv(ROOT/'figure_selection.csv',index=False)
    pd.DataFrame(diagnostics).to_csv(OUT/'final_night_residuals.csv',index=False)
    summary=dict(objects=len(df),cleaned=int(df.n_cleaned.sum()),in_fit=int(df.n_fit.sum()),
        status_counts=df.period_status.value_counts().to_dict(),
        first_date=df.date_first.min(),last_date=df.date_last.max(),
        main_examples=2,appendix_examples=len(APPENDIX),new_intervals=int(df.period_err_low_h.notna().sum()),
        supported_count=0,
        interpretation='No claim of 97 physical rotation determinations. Conservative candidate catalogue; reference consistency recorded without upgrading original-reference quality.',
        updated_periods=df.loc[df.period_adopted_h!=df.input_period_h,['number','input_period_h','period_adopted_h']].to_dict('records'))
    (OUT/'paper_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
