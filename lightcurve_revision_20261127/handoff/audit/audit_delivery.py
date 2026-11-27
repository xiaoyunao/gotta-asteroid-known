#!/usr/bin/env python3
"""Independent arithmetic audit of the 2026-11-27 SiTian period delivery.

Reads only delivered CSV points/curves/results. Does not import or execute
collaborator code, query catalogs, assign physical reliability, or modify input.
The robust clipping rule and fixed-period LONO definitions are reimplemented
from the supplied source. Diagnostic shape measures are presentation aids only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE.parent / 'input' / 'period_delivery_20261127'


def matrix(phase, order):
    angle = 2*np.pi*np.asarray(phase)
    return np.column_stack([np.ones(len(angle))]+[a for k in range(1, order+1)
                            for a in (np.cos(k*angle),np.sin(k*angle))])


def solve(phase, mag, error, order):
    x = matrix(phase,order)
    w = np.ones(len(mag)) if error is None else 1/np.asarray(error)
    return np.linalg.lstsq(x*w[:,None],mag*w,rcond=None)[0]


def robust_replay(phase, mag, error, order):
    # Inputs are the valid population. Iterative rejection is irreversible.
    keep = np.ones(len(mag),bool)
    for _ in range(5):
        p,y = phase[keep],mag[keep]
        e = None if error is None else error[keep]
        coeff = solve(p,y,e,order)
        residual = y-matrix(p,order)@coeff
        if e is not None:
            z = residual/e
            center = np.median(z)
            scale = max(1.0,1.4826*np.median(np.abs(z-center)))
            statistic = np.abs(z-center)/scale
            retained = statistic < 3
            if retained.sum() < len(retained)//2:
                retained[:] = False
                retained[np.argsort(statistic)[:len(retained)//2]] = True
        else:
            retained = np.abs(residual) < 3*np.std(residual)
            if retained.sum() < len(retained)//1.5:
                # This unweighted fallback is not reached by this delivery.
                retained[:] = False
                retained[np.argsort(np.abs(residual))[:int(len(retained)//1.5)]] = True
        if retained.all():
            break
        keep[np.flatnonzero(keep)] = retained
    coeff = solve(phase[keep],mag[keep],None if error is None else error[keep],order)
    return keep,coeff


def phase_gap(phase):
    phases = np.sort(phase)
    return float(np.diff(np.r_[phases,phases[0]+1]).max()) if len(phases) else np.nan


def center_nights(x,nights,w):
    y = x.copy()
    for n in np.unique(nights):
        s = nights==n
        y[s] -= np.average(y[s],axis=0,weights=w[s])
    return y


def lono(time,mag,error,nights,period,order,centered):
    if len(np.unique(nights)) < 2:
        return np.nan
    x = matrix((time*24/period)%1,order)
    w = 1/error**2
    y = mag.copy()
    if centered:
        x = center_nights(x[:,1:],nights,w)
        y = center_nights(y,nights,w)
    rms=[]
    sw=np.sqrt(w)
    for n in np.unique(nights):
        test=nights==n; train=~test
        coef,_,rank,_=np.linalg.lstsq(x[train]*sw[train,None],y[train]*sw[train],rcond=None)
        if rank!=x.shape[1]:
            return np.nan
        rms.append(float(np.sqrt(np.mean((y[test]-x[test]@coef)**2))))
    return float(np.mean(rms))


def scalar(value):
    if isinstance(value,(np.integer,)):return int(value)
    if isinstance(value,(np.floating,)):return None if not np.isfinite(value) else float(value)
    if isinstance(value,np.bool_):return bool(value)
    raise TypeError(type(value).__name__)


def main(input_dir,output,gotta_mask=None):
    output.mkdir(parents=True,exist_ok=True)
    table=pd.read_csv(input_dir/'sitian_verified_full_results.csv')
    seven=pd.read_csv(input_dir/'sitian_period_audit_7.csv')
    records=[]; checks=[]; night_records=[]; input_manifest=[]; point_cache={}
    def check(number,metric,actual,expected,atol=1e-8,rtol=1e-7):
        if isinstance(actual,str) or isinstance(expected,str):
            ok=actual==expected;delta=None
        elif pd.isna(actual) and pd.isna(expected):ok=True;delta=0.
        elif pd.isna(actual) or pd.isna(expected):ok=False;delta=None
        else:
            delta=float(actual)-float(expected)
            ok=bool(np.isclose(actual,expected,atol=atol,rtol=rtol))
        checks.append(dict(number=number,metric=metric,actual=actual,expected=expected,delta=delta,pass_check=ok))
    check(0,'unique result identifiers',table.number.nunique(),len(table),atol=0,rtol=0)
    ids=set(table.number.astype(int))
    for kind in ('points','curves'):
        file_ids={int(p.stem) for p in (input_dir/'sitian_verified_folded_points'/kind).glob('*.csv')}
        check(0,f'{kind} file identifiers',str(sorted(file_ids)),str(sorted(ids)))
    for _,row in table.iterrows():
        number=int(row.number);period=float(row.verified_period_h);order=int(row.verified_fit_order)
        pp=input_dir/'sitian_verified_folded_points'/'points'/f'{number}.csv'
        cp=input_dir/'sitian_verified_folded_points'/'curves'/f'{number}.csv'
        points=pd.read_csv(pp);curves=pd.read_csv(cp);point_cache[number]=points
        for path in (pp,cp):
            input_manifest.append(dict(path=str(path.relative_to(input_dir)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size))
        t=points.relative_time_days.to_numpy();y=points.mag.to_numpy();e=points.mag_err.to_numpy();jd=points.JD_emit.to_numpy()
        nights=points.observation_date.to_numpy();p=points.phase.to_numpy();keep=points.in_fit.to_numpy(bool);valid_saved=points.valid_for_fit.to_numpy(bool)
        error_ok=np.isfinite(e)&(e>0)
        use_error=row.selection_scope!='multi' or error_ok.all()
        valid=np.isfinite(t)&np.isfinite(y)
        if use_error:valid &= error_ok
        phase=(t*24/period)%1
        check(number,'valid_for_fit mismatches',np.count_nonzero(valid!=valid_saved),0,0,0)
        check(number,'in_fit outside valid',np.count_nonzero(keep&~valid),0,0,0)
        check(number,'object identifier mismatches',np.count_nonzero(points.number.to_numpy()!=number),0,0,0)
        check(number,'period max difference',np.max(abs(points.verified_period_h-period)),0,1e-12,0)
        reference_ratio=period/row.MPC_period if pd.notna(row.MPC_period) else np.nan
        check(number,'reference_ratio arithmetic',reference_ratio,row.reference_ratio,1e-12,0)
        check(number,'photometry field',str(sorted(points.photometry.unique())),str([row.photometry]))
        check(number,'phase max circular error',np.max(abs((p-phase+.5)%1-.5)),0,1e-11,0)
        check(number,'cycle mismatches',np.count_nonzero(points.cycle.to_numpy()!=np.floor(t*24/period)),0,0,0)
        check(number,'half_cycle mismatches',np.count_nonzero(points.half_cycle.to_numpy()!=np.where(phase<.5,1,2)),0,0,0)
        check(number,'phase_within_half max difference',np.max(abs(points.phase_within_half-(phase%.5))),0,1e-11,0)
        check(number,'relative time versus JD interval max error days',np.max(abs((t-t.min())-(jd-jd.min()))),0,2e-9,0)
        check(number,'observation dates',str(sorted(set(nights))),str(sorted(str(row.observation_dates).split('|'))))
        check(number,'night count',len(set(nights)),row.observation_nights,0,0)
        check(number,'first observation date',str(min(nights)),str(row.first_observation_date))
        check(number,'last observation date',str(max(nights)),str(row.last_observation_date))
        # Refit independently on the delivered final mask, then replay rejection.
        coeff=solve(phase[keep],y[keep],e[keep] if use_error else None,order)
        model=matrix(phase,order)@coeff;resid=y-model
        replay_mask,replay_coeff=robust_replay(phase[valid],y[valid],e[valid] if use_error else None,order)
        full_replay=np.zeros(len(points),bool);full_replay[valid]=replay_mask
        check(number,'replayed clipping mask mismatches',np.count_nonzero(full_replay!=keep),0,0,0)
        check(number,'replayed coefficients max difference',np.max(abs(coeff-replay_coeff)),0,1e-9,0)
        check(number,'point model max error mag',np.max(abs(model-points.model_mag)),0,1e-9,0)
        check(number,'point residual max error mag',np.max(abs(resid-points.residual_mag)),0,1e-9,0)
        curve=matrix(curves.phase.to_numpy(),order)@coeff
        check(number,'curve model max error mag',np.max(abs(curve-curves.model_mag)),0,1e-9,0)
        check(number,'curve grid max difference',np.max(abs(curves.phase-np.linspace(0,1,500))),0,1e-12,0)
        rms=np.sqrt(np.mean(resid[keep]**2)); chi=np.sum((resid[keep]/e[keep])**2) if use_error else np.nan
        red=chi/(keep.sum()-(2*order+1));amp=np.ptp(curve)
        baseline=np.ptp(t[valid])*24; span=sum(np.ptp(t[valid&(nights==n)]) for n in np.unique(nights[valid]))*24
        gap=phase_gap(phase[keep]);n_nights=len(np.unique(nights[valid]));ratio=span/period
        holdout=lono(t[valid],y[valid],e[valid] if use_error else np.ones(valid.sum()),nights[valid],period,order,True) if n_nights>=3 else np.nan
        for name,actual in [('verified_n_points',keep.sum()),('verified_fit_rms',rms),('verified_fit_chi2',chi),('verified_fit_chi2_red',red),('verified_amplitude',amp),('verified_baseline_hr',baseline),('verified_sum_night_spans_hr',span),('verified_observed_span_over_period',ratio),('verified_max_phase_gap',gap),('verified_fixed_period_holdout_rms',holdout)]:
            check(number,name,actual,row[name])
        if pd.notna(row.verified_first_half_points):
            for label,half in [('first',phase<.5),('second',phase>=.5)]:
                h=valid&half
                for metric,value in [('points',h.sum()),('gap',phase_gap(2*(phase[h]%.5))),('nights',len(np.unique(nights[h])))]:
                    check(number,f'verified_{label}_half_{metric}',value,row[f'verified_{label}_half_{metric}'])
        for n in np.unique(nights):
            s=(nights==n)&keep
            if s.any():
                night_records.append(dict(number=number,observation_date=n,cleaned_points=int((nights==n).sum()),fit_points=int(s.sum()),night_span_h=np.ptp(t[nights==n])*24,median_mag_err=float(np.median(e[s])),residual_mean_mag=float(np.mean(resid[s])),residual_weighted_mean_mag=float(np.average(resid[s],weights=1/e[s]**2)),residual_rms_mag=float(np.sqrt(np.mean(resid[s]**2))),phase_gap=phase_gap(phase[s])))
        dense=np.arange(10000)/10000.;dense_model=matrix(dense,order)@coeff
        nmax=int(((dense_model>np.roll(dense_model,1))&(dense_model>np.roll(dense_model,-1))).sum())
        nmin=int(((dense_model<np.roll(dense_model,1))&(dense_model<np.roll(dense_model,-1))).sum())
        half_diff=dense_model-np.roll(dense_model,5000)
        rec=dict(number=number,name=row['name'],grade=row.grade,scope=row.selection_scope,photometry=row.photometry,
                 original_period_h=row.P_refined,verified_period_h=period,group=row.verification_group,
                 reference_period_h_unverified=row.MPC_period,reference_ratio=reference_ratio,reference_match_supplied=row.reference_match,
                 n_cleaned=len(points),n_valid=int(valid.sum()),n_fit=int(keep.sum()),n_rejected=int((valid&~keep).sum()),
                 n_invalid_error=int((~error_ok).sum()),nights=n_nights,first_date=min(nights),last_date=max(nights),
                 duplicate_jd_rows=int(points.JD_emit.duplicated().sum()),duplicate_full_rows=int(points.duplicated().sum()),
                 relative_time_min=float(t.min()),time_origin_jd_median=float(np.median(jd-t)),time_origin_jd_spread=float(np.ptp(jd-t)),
                 fit_order=order,rms_mag=float(rms),chi2_red=float(red),amplitude_mag=float(amp),amplitude_over_rms=float(amp/rms),
                 median_mag_err=float(np.median(e[valid])),baseline_h=float(baseline),sum_night_spans_h=float(span),
                 observed_span_over_period=float(ratio),max_phase_gap=float(gap),retained_fraction=float(keep.sum()/valid.sum()),
                 fixed_period_lono_centered_rms=float(holdout),model_magnitude_maxima=nmax,model_magnitude_minima=nmin,
                 model_half_difference_rms_mag=float(np.sqrt(np.mean(half_diff**2))),
                 model_half_difference_ptp_mag=float(np.ptp(half_diff)),
                 known_alias_conflict=number in {25745,19376,46082,5424})
        records.append(rec)
    audited=pd.DataFrame(records);checks_df=pd.DataFrame(checks);night_df=pd.DataFrame(night_records)
    lono_rows=[]
    for _,row in seven.iterrows():
        number=int(row.number);points=point_cache[number];err=points.mag_err.to_numpy()
        if not (np.isfinite(err)&(err>0)).all():err=np.ones(len(err))
        t=points.relative_time_days.to_numpy();y=points.mag.to_numpy();night=points.observation_date.to_numpy()
        previous=table.loc[table.number==number].iloc[0]
        freq=24/row.period_h;delta=freq-24/previous.P_refined
        out=dict(number=number,hypothesis=row.hypothesis,period_h=row.period_h)
        for key,actual in [('observing_nights',len(np.unique(night))),('frequency_per_day',freq),('delta_frequency_from_current',delta),('spectral_window_at_delta_frequency',abs(np.exp(2j*np.pi*t*delta).mean())**2)]:
            out[key]=actual;out[key+'_difference']=actual-row[key]
        for order in (2,3,4):
            for centered in (False,True):
                key=f'holdout_rms_k{order}_'+('night_centered' if centered else 'shared_zero')
                actual=lono(t,y,err,night,row.period_h,order,centered)
                out[key]=actual;out[key+'_difference']=actual-row[key]
        lono_rows.append(out)
    lono_df=pd.DataFrame(lono_rows)
    audited.to_csv(output/'object_audit.csv',index=False)
    checks_df.to_csv(output/'numeric_checks.csv',index=False)
    checks_df.loc[~checks_df.pass_check].to_csv(output/'failed_checks.csv',index=False)
    night_df.to_csv(output/'night_diagnostics.csv',index=False)
    lono_df.to_csv(output/'seven_object_lono_recalculation.csv',index=False)
    table.loc[table.MPC_period.notna(),['number','name','grade','P_refined','verified_period_h','MPC_period','reference_ratio','reference_match','reference_source']].to_csv(output/'provided_reference_comparison.csv',index=False)
    # Ordered only for display review; no reliability decision or hidden composite score.
    priorities=audited.loc[audited.grade=='A'].sort_values(['amplitude_over_rms','nights'],ascending=[False,False])
    priorities.to_csv(output/'grade_A_display_diagnostics.csv',index=False)
    pd.DataFrame(input_manifest).to_csv(output/'input_point_curve_sha256.csv',index=False)
    needed={'instrument','telescope','filter','band','time_scale','exposure_id','original_JD','airmass','phase_angle','r_au','delta_au'}
    src_cols=list(next(iter(point_cache.values())).columns)
    refs=audited.loc[audited.reference_period_h_unverified.notna()].copy()
    summary=dict(input_directory=str(input_dir),results_rows=len(table),unique_objects=len(ids),point_files=len(list((input_dir/'sitian_verified_folded_points/points').glob('*.csv'))),curve_files=len(list((input_dir/'sitian_verified_folded_points/curves').glob('*.csv'))),grades=table.grade.value_counts().to_dict(),scopes=table.selection_scope.value_counts().to_dict(),grade_group_counts=pd.crosstab(table.grade,table.verification_group).to_dict(),photometry=table.photometry.value_counts().to_dict(),fit_orders=table.verified_fit_order.value_counts().to_dict(),cleaned_points=int(audited.n_cleaned.sum()),valid_points=int(audited.n_valid.sum()),fit_points=int(audited.n_fit.sum()),rejected_points=int(audited.n_rejected.sum()),objects_with_rejections=int((audited.n_rejected>0).sum()),invalid_errors=int(audited.n_invalid_error.sum()),duplicate_jd_rows=int(audited.duplicate_jd_rows.sum()),duplicate_full_rows=int(audited.duplicate_full_rows.sum()),first_date=audited.first_date.min(),last_date=audited.last_date.max(),night_dates=int(night_df.observation_date.nunique()),object_nights=len(night_df),check_count=len(checks_df),failed_check_count=int((~checks_df.pass_check).sum()),max_abs_model_error_mag=float(checks_df.loc[checks_df.metric=='point model max error mag','actual'].max()),max_abs_phase_error=float(checks_df.loc[checks_df.metric=='phase max circular error','actual'].max()),seven_audit_rows=len(lono_df),seven_audit_objects=int(lono_df.number.nunique()),seven_audit_max_abs_numeric_difference=float(lono_df.filter(regex='_difference$').abs().max().max()),reference_rows=len(refs),reference_near_one_to_one=int((abs(refs.reference_ratio-1)<=.05).sum()),reference_near_one_to_two=int((abs(refs.reference_ratio/.5-1)<=.05).sum()),verification_status=table.verification_status.value_counts().to_dict(),nonempty_verification_reasons=int(table.verification_reason.notna().sum()),new_period_uncertainty_fields=[c for c in table.columns if 'verified' in c and ('err' in c or 'uncert' in c)],original_period_error_nonnull={'low':int(table.P_err_low.notna().sum()),'high':int(table.P_err_high.notna().sum())},points_schema=src_cols,requested_metadata_absent_exact_names=sorted(needed-set(src_cols)),grade_is_not_physical_validation=True,reference_values_not_externally_verified=True,lono_definition='Mean of per-night unweighted RMS; weighted harmonic regression; fixed trial period. Night-centered variant estimates a per-night offset including on the held-out night. No training-only period optimization.',half_fields_population='valid_for_fit points before final clipping; max phase gap uses in_fit points',coverage_definition='Sum of each valid night max(time)-min(time), divided by selected period; includes intranight gaps and is not a unique-phase fraction.')
    summary.update(manual_grade_upgrades=int((table.grade!=table.original_grade).sum()),grade_A_single_night_objects=audited.loc[(audited.grade=='A')&(audited.nights==1),'number'].tolist(),model_extrema_counts_by_grade=pd.crosstab(audited.grade,audited.model_magnitude_maxima).to_dict(),scope_by_grade=pd.crosstab(table.grade,table.selection_scope).to_dict())
    bcols=['number','name','grade','selection_scope','observation_nights','single_period_group_count','single_period_group_nights','single_valid_selections','single_period_group_fraction','P_refined','verified_period_h']
    b=table.loc[table.grade=='B',bcols].copy()
    b['three_or_more_choices_but_fewer_than_three_nights']=(b.single_period_group_count>=3)&(b.single_period_group_nights<3)
    b.to_csv(output/'grade_B_selection_vs_nights.csv',index=False)
    summary['grade_B_three_or_more_choices_but_fewer_than_three_nights']=b.loc[b.three_or_more_choices_but_fewer_than_three_nights,'number'].tolist()
    summary['grade_B_group_support_metrics_missing']=b.loc[b.single_period_group_count.isna()|b.single_period_group_nights.isna(),'number'].tolist()
    main_ids=[7531,7558]
    candidates=audited.loc[(audited.grade=='A')&(audited.nights>=2)&(audited.model_magnitude_maxima==2)&~audited.known_alias_conflict&(~audited.reference_ratio.notna()|(abs(audited.reference_ratio-1)<=.05))&~audited.number.isin(main_ids)].sort_values('amplitude_over_rms',ascending=False).head(24).copy()
    main_candidates=audited.set_index('number').loc[main_ids].reset_index().copy()
    main_candidates['suggested_display_role']='main_candidate'
    main_candidates['within_role_priority']=[1,2]
    candidates['suggested_display_role']=['appendix_first18' if i<18 else 'appendix_backup6' for i in range(len(candidates))]
    candidates['within_role_priority']=np.arange(1,len(candidates)+1)
    ranked=pd.concat([main_candidates,candidates],ignore_index=True)
    ranked['physical_period_confirmed_by_this_audit']=False
    ranked['rank_scope']='Display-review priority only; no period determination. Appendix ordered by amplitude/RMS within explicitly filtered pool.'
    ranked.to_csv(output/'provisional_display_priority_2_plus_24.csv',index=False)
    if gotta_mask is not None and gotta_mask.exists():
        mask=pd.read_csv(gotta_mask,dtype={'query_id':str})
        mask=mask.loc[mask.accepted_1arcsec].copy()
        mask['number']=pd.to_numeric(mask.query_id,errors='coerce')
        mask['date']=pd.to_datetime(mask.epoch,unit='D',origin='1858-11-17').dt.strftime('%Y-%m-%d')
        overlap=[]
        for _,r in table.iterrows():
            selected=mask.loc[mask.number==r.number]; dates=set(str(r.observation_dates).split('|')); common=set(selected.date)&dates
            overlap.append(dict(number=int(r.number),name=r['name'],grade=r.grade,gotta_accepted_rows=len(selected),gotta_unique_dates=int(selected.date.nunique()),supplied_lc_dates=r.observation_dates,date_intersection='|'.join(sorted(common)),same_date_gotta_rows=int(selected.date.isin(dates).sum())))
        overlap=pd.DataFrame(overlap)
        overlap.to_csv(output/'gotta_identity_overlap.csv',index=False)
        summary['gotta_identity_overlap']={'mask_source':str(gotta_mask),'accepted_mask_rows':len(mask),'mask_unique_query_ids':int(mask.query_id.nunique()),'overlap_objects':int((overlap.gotta_accepted_rows>0).sum()),'same_date_objects':overlap.loc[overlap.date_intersection!='','number'].tolist(),'note':'Direct numeric query_id identity and calendar date only; no inference that supplied fits include any GOTTA exposure.'}

    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=scalar)+'\n')
    print(json.dumps({k:summary[k] for k in ['results_rows','grades','cleaned_points','valid_points','fit_points','rejected_points','objects_with_rejections','invalid_errors','duplicate_jd_rows','check_count','failed_check_count','seven_audit_max_abs_numeric_difference','first_date','last_date','reference_rows']},ensure_ascii=False,indent=2))
    if summary['failed_check_count']:
        print(checks_df.loc[~checks_df.pass_check].to_string(index=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=DEFAULT_INPUT)
    parser.add_argument('--output',type=Path,default=HERE)
    parser.add_argument('--gotta-mask',type=Path,default=HERE.parent/'previous_manuscript/source/analysis/selection_mask.csv.gz')
    a=parser.parse_args();main(a.input.resolve(),a.output.resolve(),a.gotta_mask.resolve())
