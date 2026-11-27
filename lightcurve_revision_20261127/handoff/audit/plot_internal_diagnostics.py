#!/usr/bin/env python3
"""Internal visual check of delivered fits; not a publication figure."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
HERE=Path(__file__).resolve().parent
INPUT=HERE.parent/'input/period_delivery_20261127'
IDS=[7531,7558,4479,2175,25745,5424,82547,79589,22542,116513,97776,1928]
table=pd.read_csv(HERE/'object_audit.csv').set_index('number')
fig,axes=plt.subplots(4,3,figsize=(15,16),constrained_layout=True)
for ax,number in zip(axes.flat,IDS):
    points=pd.read_csv(INPUT/'sitian_verified_folded_points/points'/f'{number}.csv')
    curve=pd.read_csv(INPUT/'sitian_verified_folded_points/curves'/f'{number}.csv')
    row=table.loc[number]
    nights=sorted(points.observation_date.unique())
    for i,night in enumerate(nights):
        p=points.loc[(points.observation_date==night)&points.in_fit]
        c=plt.get_cmap('tab10')(i)
        ax.errorbar(p.phase,p.mag,yerr=p.mag_err,fmt='none',color=c,alpha=.15,lw=.45,zorder=1)
        ax.scatter(p.phase,p.mag,s=7,c=[c],alpha=.6,label=night,zorder=2)
    bad=points.loc[~points.in_fit]
    ax.scatter(bad.phase,bad.mag,s=14,c='gray',marker='x',lw=.7,zorder=1)
    ax.plot(curve.phase,curve.model_mag,c='black',lw=1.4,zorder=3)
    ax.set_title(f"({number}) {row['name']}   {row.verified_period_h:.5f} h\nN={row.n_fit}, nights={row.nights}, RMS={row.rms_mag:.3f}, amp/RMS={row.amplitude_over_rms:.2f}",fontsize=10)
    ax.set_xlim(0,1);ax.set_xlabel('Delivered phase');ax.set_ylabel('Delivered mag')
    ax.invert_yaxis();ax.legend(fontsize=6,ncol=2,framealpha=.6)
fig.suptitle('INTERNAL DIAGNOSTIC — delivered adopted periods; no new physical-period validation',fontsize=15)
fig.savefig(HERE/'internal_selected_folds.png',dpi=130)
plt.close(fig)
