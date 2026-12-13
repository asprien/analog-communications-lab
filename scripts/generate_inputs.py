#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate deterministic synthetic fixtures; never contains recorded speech or RF."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]


def generate(root=ROOT, duration=3.0):
    if not np.isfinite(duration) or duration < 0.5 or duration > 60:
        raise ValueError('duration must be between 0.5 and 60 seconds')
    folder = root / 'data/generated'
    folder.mkdir(parents=True, exist_ok=True)
    (root / 'results/generated').mkdir(parents=True, exist_ok=True)
    fs = 48000
    t = np.arange(round(duration * fs)) / fs
    message = (np.cos(2*np.pi*1400*t) + 0.35*np.cos(2*np.pi*2600*t)
               + 0.15*np.cos(2*np.pi*4200*t))
    message *= 0.95513916015625 / np.max(np.abs(message))
    pcm = np.round(message * 32768).astype('<i2')
    wavfile.write(folder / 'message.wav', fs, pcm)
    # I/Q channels encode complex baseband around a display centre of 640 kHz.
    iq_fs = 125000
    t = np.arange(round(duration * iq_fs)) / iq_fs
    iq = np.zeros(len(t), dtype=np.complex128)
    for offset, level, tone in [(-10000, .10, 1000), (-1000, .025, 900),
                                (0, .035, 1200), (8000, .08, 1600)]:
        iq += level * (1+.5*np.cos(2*np.pi*tone*t)) * np.exp(2j*np.pi*offset*t)
    # Explicit co-channel pair for beat-frequency teaching; not station evidence.
    iq += .018*np.exp(2j*np.pi*(-4.3)*t) + .018*np.exp(2j*np.pi*1.5*t)
    wavfile.write(folder / 'am_iq.wav', iq_fs,
                  np.round(.002*np.column_stack([iq.real, iq.imag])*2**31).astype('<i4'))
    meta = {'kind': 'synthetic', 'duration_s': duration, 'audio_rate_hz': fs,
            'iq_rate_hz': iq_fs, 'audio_peak': float(np.max(np.abs(pcm.astype(float)))/32768),
            'message_tones_hz': [1400, 2600, 4200], 'beat_pair_separation_hz': 5.8,
            'note': 'No historical waveform is reconstructed by these fixtures.'}
    (folder / 'metadata.json').write_text(json.dumps(meta, indent=2)+'\n')
    return meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--duration', type=float, default=3.0)
    args = ap.parse_args()
    print(json.dumps(generate(duration=args.duration), indent=2))
