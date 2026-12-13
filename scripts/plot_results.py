#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Redraw preserved numerical results without academic report screenshots."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                     'axes.spines.right': False, 'savefig.dpi': 160})
with (ROOT/'results/historical/snr_validation.csv').open() as handle:
    rows=list(csv.DictReader(handle))
fig, ax=plt.subplots(figsize=(8,4.3),layout='constrained')
for mode, color in [('AM','#146b8c'),('FM','#b14c28')]:
    data=sorted([r for r in rows if r['Mode']==mode],key=lambda r:float(r['Input_SNR_dB']))
    ax.plot([float(r['Input_SNR_dB']) for r in data],
            [float(r['Aligned_SNR_dB']) for r in data], 'o-',label=mode,color=color)
ax.set(xlabel='Nominal input SNR (dB)',ylabel='Measured output SNR (dB)',
       title='Historical AM/FM measurements',xticks=[0,5,10,20])
ax.grid(alpha=.2); ax.legend(title='Detector')
fig.savefig(ROOT/'assets/historical_snr.png'); plt.close(fig)
f,p=np.loadtxt(ROOT/'results/historical/welch_spectrum.csv',delimiter=',',skiprows=1).T
fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for ax,lo,hi in [(axes[0],625,655),(axes[1],638.7,640.3)]:
    mask=(f>=lo)&(f<=hi)
    ax.plot(f[mask],p[mask],color='#146b8c',lw=.8)
    ax.set(xlabel='Display RF frequency (kHz)',ylim=(-140,float(np.max(p[mask]))+5),xlim=(lo,hi))
    ax.grid(alpha=.2)
axes[0].set(ylabel='Relative bin power (dB)',title='Historical mixed AM spectrum')
axes[1].set(title='Nearby carriers at 639 / 640 kHz')
fig.savefig(ROOT/'assets/historical_spectrum.png'); plt.close(fig)
