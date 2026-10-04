#!/usr/bin/env python3
"""Reproduce revise1 selection, geometry checks, tables and non-light-curve figures."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

import astropy
import astropy.units as u
from astropy.constants import c
from astropy.coordinates import EarthLocation, SkyCoord, get_body, get_body_barycentric
from astropy.time import Time
from astropy.utils import iers
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / 'vendor'))
import generate_paper_products as legacy
import make_ecliptic_healpix as skyplot
import make_orbit_revision as orbitplot
import matplotlib.pyplot as plt

SITE = EarthLocation(lon=117.575*u.deg, lat=40.393*u.deg, height=960*u.m)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def quantile(values, p):
    a = np.asarray(values, float)
    a = a[np.isfinite(a)]
    return float(np.percentile(a, p)) if len(a) else None


def rms(values):
    a = np.asarray(values, float)
    a = a[np.isfinite(a)]
    return float(np.sqrt(np.mean(a*a))) if len(a) else None


def topocentric_solar_elongation(df):
    """Astrometric Sun-observer-target angle, retaining the observer as vertex.

    RA/Dec are the stored topocentric asteroid directions in ICRF axes. Subtract
    the observer position from the barycentric Sun before taking a dot product;
    a finite-distance get_sun(...).icrs direction has the wrong origin.
    """
    t = Time(df.epoch.to_numpy(), format='mjd', scale='utc')
    observer = get_body_barycentric('earth', t) + SITE.get_gcrs_posvel(t)[0]
    sun = get_body_barycentric('sun', t)
    for _ in range(3):
        delay = ((sun-observer).norm()/c).to(u.day)
        sun = get_body_barycentric('sun', t-delay)
    vector = sun-observer
    target = SkyCoord(df.ra.to_numpy()*u.deg, df.dec.to_numpy()*u.deg, frame='icrs')
    angle = target.separation(SkyCoord(vector, frame='icrs')).deg
    return angle, vector.norm().to_value(u.au)


def summarize(df):
    counts = df.groupby('query_id').size()
    result = dict(detections=len(df), objects=df.query_id.nunique(), nights=df.night.nunique(),
                  fields=df.field_id.nunique(), exposures=df.source_file.nunique(),
                  separation_p16=quantile(df.sep_arcsec,16), separation_median=quantile(df.sep_arcsec,50),
                  separation_p84=quantile(df.sep_arcsec,84), separation_rms=rms(df.sep_arcsec),
                  ra_rms=rms(df.dra_cosdec_arcsec), dec_rms=rms(df.ddec_arcsec),
                  ra_median=quantile(df.dra_cosdec_arcsec,50),dec_median=quantile(df.ddec_arcsec,50),
                  magnitude=quantile(df[legacy.ADOPTED_MAG],50),magerr=quantile(df[legacy.ADOPTED_MAGERR],50),
                  ephemeris_magnitude=quantile(df.mag,50),snr=quantile(df.snr_aper_proxy,50),
                  angular_rate=quantile(df.ang_rate_arcsec_hour,50),r_AU=quantile(df.r_AU,50),
                  delta_AU=quantile(df.delta_AU,50),solar_elongation=quantile(df.elongation_deg,50),
                  phase_angle=quantile(df.phase_deg,50),repeat_median=quantile(counts,50),
                  repeat_mean=float(counts.mean()),repeat_p84=quantile(counts,84),repeat_max=int(counts.max()),
                  rate_valid=int(np.isfinite(df.ang_rate_arcsec_hour).sum()),
                  geometry_missing=int(legacy.truthy(df.horizons_failed).sum()))
    for name, flag in [('neo','object_neo_bool'),('pha','object_pha_bool')]:
        sub=df[df[flag]]
        result[name]={'detections':len(sub),'objects':sub.query_id.nunique(),
                      'magnitude':quantile(sub[legacy.ADOPTED_MAG],50),
                      'angular_rate':quantile(sub.ang_rate_arcsec_hour,50),
                      'separation':quantile(sub.sep_arcsec,50)}
    return result


def bins(df, column, edges, minimum=1):
    rows=[]
    for i,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
        selection=np.isfinite(df[column]) & (df[column]>=lo) & (df[column]<hi)
        if i==len(edges)-2:
            selection=np.isfinite(df[column]) & (df[column]>=lo) & (df[column]<=hi)
        sub=df[selection]
        rows.append(dict(left=float(lo),right=float(hi),center=float(np.sqrt(lo*hi) if column=='ang_rate_arcsec_hour' else (lo+hi)/2),
                         count=len(sub),displayed=len(sub)>=minimum,p16=quantile(sub.sep_arcsec,16),
                         median=quantile(sub.sep_arcsec,50),p84=quantile(sub.sep_arcsec,84),rms=rms(sub.sep_arcsec),
                         ra_rms=rms(sub.dra_cosdec_arcsec),dec_rms=rms(sub.ddec_arcsec)))
    return pd.DataFrame(rows)


def grouped_tables(df):
    work=df.copy()
    other=work.object_orbit_class_code.isin(['AST','CEN'])
    work.loc[other,'object_orbit_class_code']='Other'
    work.loc[other,'object_orbit_class_name']='Other / unclassified'
    orbit=work.groupby(['object_orbit_class_code','object_orbit_class_name']).agg(
        detections=('query_id','size'),objects=('query_id','nunique'),magnitude=(legacy.ADOPTED_MAG,'median'),separation=('sep_arcsec','median')).reset_index().sort_values('detections',ascending=False)
    orbit['detection_percent']=orbit.detections/len(df)*100
    orbit['object_percent']=orbit.objects/df.query_id.nunique()*100
    assert orbit.objects.sum()==df.query_id.nunique()
    obj=df.groupby('query_id').agg(name=('name','first'),detections=('query_id','size'),nights=('night','nunique'),
        first_mjd=('epoch','min'),last_mjd=('epoch','max'),magnitude=(legacy.ADOPTED_MAG,'median'),orbit_class=('object_orbit_class_code','first')).reset_index()
    obj['baseline_days']=obj.last_mjd-obj.first_mjd
    return orbit,obj.sort_values(['detections','query_id'],ascending=[False,True])


def replace_rows(path, rows):
    text=path.read_text()
    before,rest=text.split('\\midrule\n',1)
    _,after=rest.split('\\bottomrule',1)
    path.write_text(before+'\\midrule\n'+'\n'.join(' & '.join(row)+r' \\' for row in rows)+'\n\\bottomrule'+after)


def write_tables(df, summary, orbit, objects):
    s=summary
    rows=[('Accepted source--ephemeris matches',f"{s['detections']:,}",'Recovered detections'),
          ('Distinct known asteroids',f"{s['objects']:,}",'Unique asteroid identifiers'),
          ('Effective observing nights',str(s['nights']),'Recovered sample date coverage'),
          ('Total fields',str(s['fields']),'Grouped by pointing metadata'),
          ('NEO-class objects',str(s['neo']['objects']),'Asteroid metadata'),
          ('PHA-class objects',str(s['pha']['objects']),'Asteroid metadata'),
          ('Median ephemeris magnitude',f"{s['ephemeris_magnitude']:.2f}",'Predicted brightness'),
          (r'Median $g_{\rm aper}$',f"{s['magnitude']:.2f}",'Adopted aperture magnitude'),
          (r'Median $\sigma_{g_{\rm aper}}$',f"{s['magerr']:.2f} mag",'Aperture uncertainty'),
          ('Median aperture S/N proxy',f"{s['snr']:.2f}",'Flux/error in adopted aperture'),
          ('Median observed-minus-predicted separation',f"{s['separation_median']:.2f} arcsec",'Accepted associations'),
          ('84th-percentile observed-minus-predicted separation',f"{s['separation_p84']:.2f} arcsec",'Accepted associations'),
          ('Radial residual RMS',f"{s['separation_rms']:.2f} arcsec",r'$\sqrt{\langle s^2\rangle}$'),
          (r'RMS in $\Delta\alpha\cos\delta$',f"{s['ra_rms']:.2f} arcsec",'Coordinate residual'),
          (r'RMS in $\Delta\delta$',f"{s['dec_rms']:.2f} arcsec",'Coordinate residual'),
          ('Median angular rate',r'\mbox{'+f"{s['angular_rate']:.2f}"+r' arcsec h$^{-1}$}',f"{s['rate_valid']:,} finite values"),
          ('Median solar elongation',f"{s['solar_elongation']:.2f} deg",'Local topocentric calculation')]
    replace_rows(ROOT/'tables/overall_statistics.tex',rows)
    rows=[]
    for _,r in orbit.iterrows():
        rows.append([r.object_orbit_class_code,r.object_orbit_class_name,f'{r.detections:,}',f'{r.detection_percent:.2f}',f'{r.objects:,}',f'{r.object_percent:.2f}',f'{r.magnitude:.2f}',f'{r.separation:.2f}'])
    replace_rows(ROOT/'tables/orbit_class_statistics.tex',rows)
    rows=[]
    for _,r in objects.head(5).iterrows():
        rows.append([r.query_id,r['name'],str(r.detections),str(r.nights),f'{r.first_mjd:.1f}',f'{r.last_mjd:.1f}',f'{r.baseline_days:.1f}',f'{r.magnitude:.2f}',r.orbit_class])
    replace_rows(ROOT/'tables/most_observed_objects.tex',rows)


def plot_astrometry(df, mag_bins, rate_bins):
    fig,axes=plt.subplots(2,2,figsize=legacy.FOUR_PANEL_FIGSIZE)
    legacy.histogram(axes[0,0],df.sep_arcsec,np.linspace(0,1,61),'Separation [arcsec]',logy=True)
    for p,ls,label in [(50,'--','median'),(84,':','84th percentile')]:
        val=quantile(df.sep_arcsec,p)
        axes[0,0].axvline(val,color='black',ls=ls,lw=1.4,label=f'{label}={val:.3f}')
    axes[0,0].set_xlim(0,1.02);axes[0,0].legend(fontsize=21)
    legacy.histogram(axes[0,1],df.dra_cosdec_arcsec,np.linspace(-1,1,61),r'$\Delta\alpha\cos\delta$ [arcsec]',logy=True,color='#59a14f')
    legacy.histogram(axes[1,0],df.ddec_arcsec,np.linspace(-1,1,61),r'$\Delta\delta$ [arcsec]',logy=True,color='#f28e2b')
    legacy.density_colored_scatter(axes[1,1],df[legacy.ADOPTED_MAG],df.sep_arcsec,legacy.ADOPTED_MAG_LABEL+' [mag]','Separation [arcsec]',xbins=260,ybins=190,xlim=(10,21),ylim=(0,1),point_size=3)
    m=mag_bins.where(mag_bins.displayed)
    axes[1,1].plot(m.center,m['median'],color='#d62728',lw=2.2,label='binned median')
    axes[1,1].fill_between(m.center,m.p16,m.p84,color='#d62728',alpha=.42,label='16--84 percentile')
    axes[1,1].legend(fontsize=21,loc='upper left')
    fig.tight_layout();legacy.save_figure(fig,ROOT/'figures/astrometric_residuals')
    fig,ax=plt.subplots(figsize=(10,5.3))
    d=df[np.isfinite(df.ang_rate_arcsec_hour)&(df.ang_rate_arcsec_hour>0)]
    legacy.density_colored_scatter(ax,d.ang_rate_arcsec_hour,d.sep_arcsec,r'Angular rate [arcsec h$^{-1}$]','Separation [arcsec]',xbins=260,ybins=190,xscale='log',xlim=(.7,150),ylim=(0,1),point_size=3)
    r=rate_bins.where(rate_bins.displayed)
    ax.plot(r.center,r['median'],color='#d62728',lw=2.2,label='binned median')
    ax.fill_between(r.center,r.p16,r.p84,color='#d62728',alpha=.42,label='16--84 percentile')
    ax.legend(fontsize=18,loc='upper left');ax.tick_params(labelsize=22)
    fig.tight_layout();legacy.save_figure(fig,ROOT/'figures/separation_vs_rate')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=ROOT.parent/'gotta_asteroids.fits')
    parser.add_argument('--stats-only',action='store_true')
    args=parser.parse_args()
    out=ROOT/'analysis';out.mkdir(exist_ok=True)
    iers.conf.auto_download=False
    iers.earth_orientation_table.set(iers.IERS_A.open(str(ROOT/'reference/finals2000A.all')))
    raw=legacy.add_derived(legacy.load_table(args.input))
    old=summarize(raw)
    raw['source_row']=np.arange(len(raw))
    obs=SkyCoord(raw.RA_Win.to_numpy()*u.deg,raw.DEC_Win.to_numpy()*u.deg,frame='icrs')
    pred=SkyCoord(raw.ra.to_numpy()*u.deg,raw.dec.to_numpy()*u.deg,frame='icrs')
    exact=obs.separation(pred).arcsec
    component_difference=float(np.max(np.abs(raw.sep_arcsec-exact)))
    raw['sep_arcsec']=exact
    mask=np.isfinite(exact)&(exact>=0)&(exact<=1)
    old_elongation=raw.elongation_deg.copy()
    raw['elongation_deg'],sun_distance=topocentric_solar_elongation(raw)
    df=raw.loc[mask].copy()
    new=summarize(df)
    assert not df.duplicated(['source_file','objID']).any()
    assert not df.duplicated(['source_file','query_id']).any()
    assert np.max(df.sep_arcsec)<=1
    assert abs(new['separation_rms']**2-new['ra_rms']**2-new['dec_rms']**2)<1e-7
    audit=raw[['source_row','source_file','objID','query_id','epoch','sep_arcsec','dra_cosdec_arcsec','ddec_arcsec','elongation_deg']].copy()
    audit['accepted_1arcsec']=mask
    audit.to_csv(out/'selection_mask.csv.gz',index=False)
    audit[~mask].to_csv(out/'removed_associations.csv',index=False)
    orbit,objects=grouped_tables(df)
    old_orbit,old_objects=grouped_tables(raw)
    for name,table in [('orbit_class_old',old_orbit),('orbit_class_new',orbit),('objects_old',old_objects),('objects_new',objects)]:
        table.to_csv(out/(name+'.csv'),index=False)
    mag_edges=np.linspace(10,21,23)
    display=df[(df.ang_rate_arcsec_hour>=.7)&(df.ang_rate_arcsec_hour<=150)]
    rate_edges=np.logspace(np.log10(display.ang_rate_arcsec_hour.quantile(.002)),np.log10(display.ang_rate_arcsec_hour.quantile(.998)),21)
    mag_bins=bins(df,legacy.ADOPTED_MAG,mag_edges,40)
    rate_bins=bins(display,'ang_rate_arcsec_hour',rate_edges,20)
    for label,d in [('old',raw),('new',df)]:
        bins(d,legacy.ADOPTED_MAG,np.arange(12,21)).to_csv(out/f'astrometry_by_magnitude_{label}.csv',index=False)
        bins(d,'ang_rate_arcsec_hour',[0,10,20,40,80,160,320,1000,np.inf]).to_csv(out/f'astrometry_by_rate_{label}.csv',index=False)
    mag_bins.to_csv(out/'fig7_magnitude_bins.csv',index=False)
    rate_bins.to_csv(out/'fig8_rate_bins.csv',index=False)
    # Independent frame-transform and distance-triangle checks across months and elongations.
    pick=[]
    month=Time(raw.epoch.to_numpy(),format='mjd').strftime('%Y-%m')
    for mo in np.unique(month):
        sub=raw.loc[month==mo].sort_values('elongation_deg')
        pick.extend(sub.iloc[np.linspace(0,len(sub)-1,5,dtype=int)].index.tolist())
    smp=raw.loc[sorted(set(pick))]
    t=Time(smp.epoch.to_numpy(),format='mjd',scale='utc')
    apparent=get_body('sun',t,location=SITE,ephemeris='builtin')
    # Unit direction removes aberration without translating a finite-distance Sun.
    direction=SkyCoord(ra=apparent.ra,dec=apparent.dec,frame=apparent.frame.replicate_without_data()).icrs
    angle=SkyCoord(smp.ra.to_numpy()*u.deg,smp.dec.to_numpy()*u.deg,frame='icrs').separation(direction).deg
    tri=(smp.delta_AU.to_numpy()**2+sun_distance[smp.index]**2-smp.r_AU.to_numpy()**2)/(2*smp.delta_AU.to_numpy()*sun_distance[smp.index])
    geom=smp[['source_row','query_id','epoch','ra','dec','r_AU','delta_AU','phase_deg','elongation_deg']].copy()
    geom['legacy_wrong_origin_deg']=old_elongation.loc[smp.index]
    geom['independent_frame_check_deg']=angle
    geom['distance_triangle_deg']=np.degrees(np.arccos(np.clip(tri,-1,1)))
    geom['frame_difference_arcsec']=(angle-geom.elongation_deg)*3600
    geom.to_csv(out/'geometry_spot_checks.csv',index=False)
    assert np.max(np.abs(geom.frame_difference_arcsec))<.2
    valid_rate=np.isfinite(df.ang_rate_arcsec_hour)&(df.ang_rate_arcsec_hour>0)
    payload={'input_path':str(args.input.resolve()),'input_sha256':digest(args.input),
             'iers_sha256':digest(ROOT/'reference/finals2000A.all'),'astropy_version':astropy.__version__,
             'old':old,'new':new,'removed':int((~mask).sum()),'sphere_minus_components_max_abs_arcsec':component_difference,
             'corrected_elongation_before_filter':quantile(raw.elongation_deg,50),
             'geometry_spot_check_count':len(geom),'geometry_frame_check_max_abs_arcsec':float(abs(geom.frame_difference_arcsec).max()),
             'fig7_histogram_count':int(np.histogram(df.sep_arcsec,bins=np.linspace(0,1,61))[0].sum()),
             'fig7_mag_valid_count':int(np.isfinite(df[legacy.ADOPTED_MAG]).sum()),
             'fig7_mag_display_count':int(df[legacy.ADOPTED_MAG].between(10,21).sum()),
             'fig8_positive_rate_count':int(valid_rate.sum()),'fig8_display_count':len(display),
             'fig8_below_display_count':int((valid_rate&(df.ang_rate_arcsec_hour<.7)).sum()),
             'fig8_above_display_count':int((valid_rate&(df.ang_rate_arcsec_hour>150)).sum()),
             'bin_rules':{'magnitude_min_count':40,'rate_min_count':20,'rate_display_limits':[.7,150],
                          'rate_bin_edges':'0.2--99.8 percentiles of displayed positive-rate sample; 20 log bins',
                          'sparse_bins':'NaN gaps, not connected across missing bins'},
             'provenance':'Stored metadata identify SBDB/JPL and Horizons augmentation. No new remote asteroid queries; existing non-elongation columns retained.',
             'validations':{'zero_duplicate_source_objID':True,'zero_duplicate_source_object':True,'histogram_count_matches':int(np.histogram(df.sep_arcsec,bins=np.linspace(0,1,61))[0].sum())==len(df)}}
    (out/'statistics.json').write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps(payload,indent=2),flush=True)
    if args.stats_only:return
    write_tables(df,new,orbit,objects)
    legacy.setup_style()
    plot_astrometry(df,mag_bins,rate_bins)
    legacy.plot_geometry(df,ROOT/'figures')
    legacy.plot_photometry(df,ROOT/'figures')
    legacy.plot_temporal(df,ROOT/'figures')
    cols={col:df[col].to_numpy() for col in df.columns}
    skyplot.plot_ecliptic_healpix(cols,ROOT/'figures/gotta_ecliptic_healpix_nside64.png',ROOT/'figures/gotta_ecliptic_healpix_nside64.pdf')
    orbitplot.plot_orbits(cols,ROOT/'figures/asteroid_orbits.png',ROOT/'figures/asteroid_orbits.pdf')
    print('Updated Tables 1--3 and Figures 3--9.',flush=True)

if __name__=='__main__':main()
