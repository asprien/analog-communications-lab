#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile or launch a flowgraph; headless mode substitutes monitor/audio sinks."""
import argparse
import types
import json
import os
from pathlib import Path
import subprocess
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
NAMES = sorted(p.stem for p in (ROOT/'flowgraphs').glob('*.grc'))


def prepare(name, headless=False, duration=3.0, snr=20, modulation=None, deviation=None):
    graph = yaml.safe_load((ROOT/'flowgraphs'/f'{name}.grc').read_text())
    settings = {'snr_db': snr, 'm': modulation, 'delta_f': deviation}
    for block in graph['blocks']:
        if block['name'] in settings and settings[block['name']] is not None:
            block['parameters']['value'] = str(settings[block['name']])
    if headless:
        if name == 'audio_capture':
            raise ValueError('Microphone capture requires a real audio device; use audio_analysis for synthetic input')
        graph['options']['parameters']['generate_options'] = 'no_gui'
        # Keep every DSP block. Replace only GUI/audio monitors and pacing.
        for block in graph['blocks']:
            kind, par = block['id'], block['parameters']
            if kind.startswith('variable_qtgui'):
                block['id'] = 'variable'
                block['parameters'] = {'value': par['value']}
            elif kind.startswith('qtgui_') or kind == 'audio_sink':
                dtype = par.get('type', 'float') if kind != 'audio_sink' else 'float'
                block['id'] = 'blocks_null_sink'
                block['parameters'] = {'type': dtype, 'vlen': '1'}
            elif kind == 'blocks_wavfile_source':
                par['repeat'] = 'False'
            elif kind == 'blocks_wavfile_sink' and name in ('am_message', 'fm_message'):
                block['states']['state'] = 'enabled'
            elif kind == 'blocks_throttle2':
                # Bypassed throttle forwards samples without real-time pacing.
                block['states']['state'] = 'bypassed'
        # Explicitly reconnect throttle fanout; GRC 3.10 bypass generation can
        # leave dangling connections when a throttle feeds several monitor sinks.
        for throttle in [b for b in graph['blocks'] if b['id'] == 'blocks_throttle2']:
            key = throttle['name']
            incoming = [c for c in graph['connections'] if c[2] == key]
            outgoing = [c for c in graph['connections'] if c[0] == key]
            graph['connections'] = [c for c in graph['connections'] if key not in (c[0], c[2])]
            graph['connections'].extend([i[0], i[1], o[2], o[3]] for i in incoming for o in outgoing)
            graph['blocks'].remove(throttle)
        if name in ('am_tone', 'fm_tone', 'fm_bessel'):

            head = {'name': 'finite_head', 'id': 'blocks_head',
                    'parameters': {'type': 'float', 'num_items': f'int(samp_rate*{duration!r})', 'vlen': '1'},
                    'states': {'coordinate': [1800, 400], 'rotation': 0, 'state': 'enabled'}}
            graph['blocks'].append(head)
            source = 'analog_sig_source_x_0'
            for conn in graph['connections']:
                if conn[0] == source:
                    conn[0] = 'finite_head'
            graph['connections'].append([source, '0', 'finite_head', '0'])
        # Small, reproducible IQ observables for quantitative tests (ignored by Git).
        tap = {'am_tone': 'blocks_float_to_complex_0',
               'fm_tone': 'analog_frequency_modulator_fc_0',
               'fm_bessel': 'blocks_multiply_const_vxx_0'}.get(name)
        if tap:
            graph['blocks'].append({'name': 'test_iq_sink', 'id': 'blocks_file_sink',
                'parameters': {'type': 'complex', 'vlen': '1', 'unbuffered': 'False',
                               'append': 'False', 'file': f"lab_root + '/results/generated/{name}.cfile'"},
                'states': {'coordinate': [1800, 500], 'rotation': 0, 'state': 'enabled'}})
            graph['connections'].append([tap, '0', 'test_iq_sink', '0'])
    target = ROOT/'build'/('headless' if headless else 'gui')
    target.mkdir(parents=True, exist_ok=True)
    grc_path = target/f'{name}.grc'
    grc_path.write_text(yaml.safe_dump(graph, sort_keys=False))
    env = dict(os.environ, ANALOG_LAB_ROOT=str(ROOT))
    subprocess.run(['grcc', '-o', str(target), str(grc_path)], env=env, check=True)
    return target/f'{name}.py'


def calibrate_noise(tb):
    """Recompute power constants for the supplied synthetic WAV, before start()."""
    import numpy as np
    from scipy.io import wavfile
    from gnuradio import blocks, filter, gr
    rate, pcm = wavfile.read(ROOT/'data/generated/message.wav')
    if rate != 48000 or pcm.ndim != 1 or pcm.dtype != np.int16:
        raise ValueError('Expected mono PCM16 at 48 kHz')
    x = pcm.astype(np.float64)/32768
    peak = float(np.max(np.abs(x)))
    if peak == 0:
        raise ValueError('Message is silent')
    g = gr.top_block()
    src = blocks.vector_source_f((x/peak).tolist(), False)
    interp = filter.rational_resampler_fff(interpolation=4, decimation=1, taps=[], fractional_bw=0)
    sink = blocks.vector_sink_f()
    g.connect(src, interp, sink)
    g.run()
    up = np.asarray(sink.data(), dtype=np.float64)
    power = float(np.mean((1+tb.m*up)**2))
    tb.set_audio_peak(peak)
    tb.set_k_am(1/np.sqrt(power))
    tb.set_k_fm(1.0)
    return {'kind': 'synthetic', 'audio_peak': peak, 'am_unscaled_power': power,
            'k_am': tb.k_am, 'k_fm': tb.k_fm,
            'note': 'Applied before run; historical GRC constants remain in the source.'}


def load_generated(name, path):
    # Source compilation avoids stale same-second generated bytecode.
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_text(), str(path), 'exec'), module.__dict__)
    return getattr(module, name)


def run(name, duration=3.0, snr=20, modulation=None, deviation=None):
    os.environ['ANALOG_LAB_ROOT'] = str(ROOT)
    path = prepare(name, headless=True, duration=duration, snr=snr, modulation=modulation, deviation=deviation)
    tb = load_generated(name, path)()
    if name in ('noise_reference', 'noise_comparison'):
        # Filename changes happen before processing. Never move the SNR slider mid-file.
        calibration = calibrate_noise(tb)
        (ROOT/'results/generated/calibration.json').write_text(json.dumps(calibration, indent=2)+'\n')
    tb.start()
    tb.wait()
    # close WAV writers explicitly to flush the RIFF lengths.
    for value in vars(tb).values():
        if value.__class__.__name__ in ('wavfile_sink', 'file_sink'):
            value.close()
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('name', choices=NAMES)
    ap.add_argument('--headless', action='store_true')
    ap.add_argument('--compile-only', action='store_true')
    ap.add_argument('--duration', type=float, default=3.0)
    ap.add_argument('--snr', type=int, choices=[0, 5, 10, 20], default=20)
    ap.add_argument('--modulation', type=float)
    ap.add_argument('--deviation', type=float)
    args = ap.parse_args()
    (ROOT/'results/generated').mkdir(parents=True, exist_ok=True)
    if args.compile_only:
        prepare(args.name, args.headless, args.duration, args.snr, args.modulation, args.deviation)
    elif args.headless:
        run(args.name, args.duration, args.snr, args.modulation, args.deviation)
    else:
        path = prepare(args.name, snr=args.snr, modulation=args.modulation, deviation=args.deviation)
        from PyQt5 import Qt
        os.environ['ANALOG_LAB_ROOT'] = str(ROOT)
        app = Qt.QApplication(sys.argv)
        tb = load_generated(args.name, path)()
        if args.name in ('noise_reference', 'noise_comparison'):
            calibrate_noise(tb)
        tb.start()
        tb.show()
        app.aboutToQuit.connect(lambda: (tb.stop(), tb.wait()))
        app.exec_()


if __name__ == '__main__':
    main()
