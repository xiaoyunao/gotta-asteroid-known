#!/usr/bin/env python3
"""Render canonical CSV points with true errors, calendar-night colors and models."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from review_periods import ROOT,boolean


def formatted_period(r,tex=False):
    p=float(r.period_adopted_h)
    if pd.notna(r.period_err_low_h):
        lo=float(r.period_err_low_h);hi=float(r.period_err_high_h)
        # Two significant digits in the larger local error.
        places=max(0,1-int(np.floor(np.log10(max(lo,hi)))))
        if tex: return f'{p:.{places}f}'+'^{+'+f'{hi:.{places}f}'+'}_{-'+f'{lo:.{places}f}'+'}'
        return f'$P_{{adopt}}={p:.{places}f}'+'^{+'+f'{hi:.{places}f}'+'}_{-'+f'{lo:.{places}f}'+'}$ h'
    return f'{p:.3f}'+(r'\;(-- )' if tex else ' h')


def panel(ax,r,main=False):
    d=pd.read_csv(ROOT/r.points_path,dtype={'observation_date':str})
    curve=pd.read_csv(ROOT/r.curve_path)
    fit=boolean(d.in_fit)
    dates=sorted(d.observation_date.unique())
    colors={date:plt.get_cmap('tab10')(i%10) for i,date in enumerate(dates)}
    for date in dates:
        sel=(d.observation_date==date).to_numpy()&fit
        ax.errorbar(d.phase[sel],d.mag[sel],yerr=d.mag_err[sel],fmt='none',
                    ecolor=colors[date],alpha=.45,elinewidth=.55,zorder=1,rasterized=True)
        ax.scatter(d.phase[sel],d.mag[sel],s=6 if main else 4.5,color=colors[date],
                   alpha=.82,linewidths=0,zorder=3,label=date,rasterized=True)
    rejected=~fit
    ax.errorbar(d.phase[rejected],d.mag[rejected],yerr=d.mag_err[rejected],fmt='x',
                color='#999999',alpha=.55,elinewidth=.5,ms=3,mew=.5,zorder=2,rasterized=True)
    ax.plot(curve.phase,curve.model_mag,'k-',lw=1.45,zorder=5)
    name=str(r['name'])
    if len(name)>15:name=name[:14]+'…'
    ax.set_title(f'({int(r.number)}) {name}\n'+formatted_period(r),fontsize=11.1 if main else 10.6,pad=5)
    ax.text(.98,.97,'Tentative',transform=ax.transAxes,ha='right',va='top',fontsize=8.2,
            bbox=dict(facecolor='white',alpha=.82,edgecolor='none',pad=1.5),zorder=6)
    # Cover every delivered row including rejected points and their real errors.
    low=np.min(d.mag-d.mag_err);high=np.max(d.mag+d.mag_err)
    pad=.05*(high-low)
    ax.set_ylim(high+pad,low-pad);ax.set_xlim(0,1)
    ax.set_xticks([0,.5,1]);ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.set_xlabel('Phase',fontsize=12 if main else 11.5,labelpad=2)
    ax.set_ylabel('Magnitude (mag)',fontsize=12 if main else 11.5,labelpad=2)
    ax.tick_params(labelsize=10.5 if main else 10,length=3,pad=2)
    ax.grid(alpha=.18,lw=.5)
    if main:ax.legend(fontsize=6.6,loc='lower center',ncol=1,framealpha=.85,
                      handlelength=.8,borderpad=.3,labelspacing=.2)
    return {date:matplotlib.colors.to_hex(color) for date,color in colors.items()}


def main():
    plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'ps.fonttype':42,
                         'axes.linewidth':.7,'mathtext.default':'regular'})
    results=pd.read_csv(ROOT/'paper_period_results.csv').set_index('number',drop=False)
    selection=pd.read_csv(ROOT/'figure_selection.csv')
    figdir=ROOT/'clean_source/figures';manifest=[]
    for role,shape,size,name in [('main',(1,2),(7.1,3.5),'lightcurve_examples'),
                                 ('appendix',(6,3),(7.1,10.4),'lightcurve_appendix')]:
        selected=selection[selection.role==role].sort_values('panel_order')
        assert len(selected)==np.prod(shape)
        fig,axes=plt.subplots(*shape,figsize=size,squeeze=False)
        for ax,s in zip(axes.ravel(),selected.itertuples()):
            r=results.loc[s.number];colors=panel(ax,r,main=role=='main')
            manifest.append(dict(number=int(s.number),role=role,panel=int(s.panel_order),colors=colors,
                period_h=float(r.period_adopted_h),points=int(r.n_cleaned),
                fitted_points=int(r.n_fit),period_status=r.period_status,
                x_label='Phase',y_label='Magnitude (mag)'))
        fig.subplots_adjust(left=.10 if role=='main' else .12,right=.985,bottom=.14 if role=='main' else .04,
                            top=.88 if role=='main' else .96,wspace=.45 if role=='main' else .80,hspace=.92)
        fig.savefig(figdir/(name+'.pdf'),dpi=400)
        fig.savefig(figdir/(name+'.png'),dpi=400)
        plt.close(fig)
    (ROOT/'analysis/figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Rendered main 2 and appendix 18 panels directly from canonical points/curves.')


if __name__=='__main__':main()
