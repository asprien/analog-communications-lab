#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the finite synthetic GNU Radio suite and record observed measurements."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from gnuradio import gr
from scipy import special
from generate_inputs import generate
from run_flowgraph import run
from analyze import read_pcm, output_snr, symmetric_bandwidth

ROOT = Path(__file__).resolve().parents[1]


def invoke(name, *args):
    subprocess.run([sys.executable, str(ROOT/'scripts/run_flowgraph.py'), name,
                    '--headless', *map(str, args)], check=True, timeout=60)


def main(duration):
    (ROOT/'results/generated/synthetic_measurements.json').unlink(missing_ok=True)
    meta = generate(duration=duration)
    observations = {'kind': 'synthetic', 'gnuradio': gr.version(), 'fixture': meta,
                    'snr': [], 'am_tone': [], 'fm_bandwidth': []}
    for name in ['am_receiver', 'audio_analysis', 'fm_bessel', 'noise_reference']:
        invoke(name)
    for level in [20, 10, 5, 0]:
        invoke('noise_comparison', '--snr', level)
        for mode in ['AM', 'FM']:
            _, ref = read_pcm(ROOT/f'results/generated/A5_{mode}_clean_ref.wav')
            _, test = read_pcm(ROOT/f'results/generated/{mode.lower()}_snr{level}.wav')
            result = output_snr(ref, test, align=False)
            result['alignment'] = 'zero lag: shared deterministic processing chain'
            result.update(mode=mode, nominal_input_db=level)
            observations['snr'].append(result)
    for m in [.7, 1., 1.2]:
        invoke('am_tone', '--modulation', m)
        iq = np.fromfile(ROOT/'results/generated/am_tone.cfile', dtype=np.complex64)
        expected = 1+m*np.cos(2*np.pi*1400*np.arange(len(iq))/48000)
        envelope_error = float(np.sqrt(np.mean((iq.real-expected)**2)))
        recovered = abs(iq)-1
        truth = expected-1
        distortion = float(np.sqrt(np.mean((recovered-truth)**2)))
        observations['am_tone'].append({'m': m, 'signed_envelope_rmse': envelope_error,
            'envelope_detector_rmse': distortion, 'samples': len(iq)})
        if envelope_error > .002 or (m == 1.2 and distortion < .05):
            raise AssertionError('AM envelope / overmodulation check failed')
    iq = np.fromfile(ROOT/'results/generated/fm_bessel.cfile', dtype=np.complex64)
    # Trim to a coherent integer number of tone periods to isolate line amplitudes.
    n = len(iq)//128*128
    z = iq[:n]
    t = np.arange(n)/179200
    lines = []
    for k in range(-3,4):
        measured = float(abs(np.mean(z*np.exp(-2j*np.pi*k*1400*t))))
        theory = float(6*abs(special.jv(k,1.0)))
        lines.append({'order': k, 'measured_amplitude': measured, 'theory_amplitude': theory})
        if abs(measured-theory) > .015:
            raise AssertionError(f'Bessel line {k} outside tolerance')
    observations['bessel_lines'] = lines
    for deviation in [9000,18000,36000]:
        invoke('fm_tone', '--deviation', deviation)
        invoke('fm_message', '--deviation', deviation)
        iq = np.fromfile(ROOT/f'results/generated/FM_full_d{deviation:05d}.cfile', dtype=np.complex64)
        observations['fm_bandwidth'].append({'deviation_hz': deviation,
            'symmetric_98_hz': symmetric_bandwidth(iq,192000,.98),
            'symmetric_99_hz': symmetric_bandwidth(iq,192000,.99),
            'carson_hz': 2*(deviation+4200)})
    for m in [.7,1.2]:
        invoke('am_message', '--modulation', m)
    (ROOT/'results/generated/synthetic_measurements.json').write_text(json.dumps(observations,indent=2)+'\n')
    print(json.dumps(observations,indent=2))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--duration', type=float, default=3.0)
    main(ap.parse_args().duration)
