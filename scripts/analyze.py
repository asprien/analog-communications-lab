#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Numerical measurement helpers; paths are supplied by the caller."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy import signal, special
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]


def read_pcm(path):
    rate, pcm = wavfile.read(path)
    if pcm.dtype != np.int16 or pcm.ndim != 1 or rate != 48000:
        raise ValueError(f'Expected mono 48 kHz PCM16: {Path(path).name}')
    return rate, pcm.astype(np.float64)/32768


def output_snr(reference, measured, trim=4800, align=False):
    r = np.asarray(reference, dtype=np.float64)
    x = np.asarray(measured, dtype=np.float64)
    if len(r) != len(x) or len(r) <= 2*trim or not np.all(np.isfinite(r)) or not np.all(np.isfinite(x)):
        raise ValueError('Signals must be finite, equal length, and longer than the trimmed window')
    core = r[trim:len(r)-trim] if trim else r
    lag = 0
    if align and trim:
        dots = signal.correlate(x, core, mode='valid', method='fft')
        sums = np.r_[0., np.cumsum(x*x)]
        power = sums[len(core):] - sums[:-len(core)]
        denom = np.sqrt(np.maximum(power, 1e-300)*np.sum(core*core))
        lag = int(np.argmax(dots/denom))-trim
    test = x[trim+lag:len(r)-trim+lag] if trim else x
    ref_power = float(np.mean(core*core))
    error_power = float(np.mean((test-core)**2))
    if ref_power == 0:
        raise ValueError('Reference is silent')
    snr = float(10*np.log10(ref_power/error_power)) if error_power else float('inf')
    return {'snr_db': snr, 'lag_samples': lag, 'compared_samples': len(core),
            'reference_power': ref_power, 'error_power': error_power}


def welch_iq(iq, fs, nfft=32768):
    f, p = signal.welch(iq, fs=fs, window=np.hanning(nfft), nperseg=nfft,
                        noverlap=nfft//2, detrend=False, return_onesided=False, scaling='spectrum')
    return np.fft.fftshift(f), np.fft.fftshift(p)


def symmetric_bandwidth(iq, fs, fraction=.99, nfft=32768):
    if not 0 < fraction < 1:
        raise ValueError('fraction must be between zero and one')
    f, p = welch_iq(iq, fs, nfft)
    order = np.argsort(np.abs(f))
    total = p.sum()
    if total <= 0:
        raise ValueError('IQ signal is silent')
    index = np.searchsorted(np.cumsum(p[order]), fraction*total)
    return float(2*abs(f[order[index]]))


def verify_historical(audio_dir=None, iq_path=None):
    evidence = {'kind': 'local historical verification', 'snr': [], 'welch': None}
    if audio_dir is not None:
        with (ROOT/'results/historical/snr_validation.csv').open() as handle:
            for row in csv.DictReader(handle):
                mode, level = row['Mode'], row['Input_SNR_dB']
                _, ref = read_pcm(audio_dir/f'A5_{mode}_clean_ref.wav')
                _, test = read_pcm(audio_dir/f'{mode.lower()}_snr{level}.wav')
                result = output_snr(ref, test, align=True)
                result.update(mode=mode, nominal_input_db=int(level),
                    difference_db=result['snr_db']-float(row['Aligned_SNR_dB']))
                evidence['snr'].append(result)
    if iq_path is not None:
        fs, pcm = wavfile.read(iq_path)
        if fs != 125000 or pcm.ndim != 2 or pcm.shape[1] != 2 or pcm.dtype != np.int32:
            raise ValueError('Historical input must be stereo 125 kHz PCM24 (left-justified int32)')
        iq = (pcm[:,0].astype(float)+1j*pcm[:,1].astype(float))/2**31
        f, p = welch_iq(iq, fs)
        old = np.loadtxt(ROOT/'results/historical/welch_spectrum.csv', delimiter=',', skiprows=1)
        evidence['welch'] = {'max_frequency_error_khz': float(np.max(abs(f/1000+640-old[:,0]))),
            'max_power_error_db': float(np.max(abs(10*np.log10(p)-old[:,1]))),
            'window': 'symmetric Hann', 'detrend': False, 'scaling': 'spectrum',
            'nperseg': 32768, 'noverlap': 16384}
    return evidence


def bessel_table():
    return [{'order': n, 'coefficient': float(special.jv(n, 1.0)),
             'line_amplitude': float(6*abs(special.jv(n, 1.0)))} for n in range(-6, 7)]


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='command', required=True)
    snr = sub.add_parser('snr')
    snr.add_argument('reference', type=Path)
    snr.add_argument('measured', type=Path)
    snr.add_argument('--align', action='store_true')
    verify = sub.add_parser('verify-historical')
    verify.add_argument('--audio-dir', type=Path)
    verify.add_argument('--iq', type=Path)
    sub.add_parser('bessel')
    args = ap.parse_args()
    if args.command == 'snr':
        _, r = read_pcm(args.reference)
        _, x = read_pcm(args.measured)
        result = output_snr(r, x, align=args.align)
    elif args.command == 'verify-historical':
        if args.audio_dir is None and args.iq is None:
            ap.error('Provide --audio-dir or --iq; historical recordings are not bundled')
        result = verify_historical(args.audio_dir, args.iq)
    else:
        result = bessel_table()
    print(json.dumps(result, indent=2))
