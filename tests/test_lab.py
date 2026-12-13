# SPDX-License-Identifier: MIT
"""Unit, repository and generated-output checks. Missing integration data is SKIP."""
import csv
import re
import sys
import unittest
import wave
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from analyze import output_snr, read_pcm


class Measurements(unittest.TestCase):
    def test_delay_alignment_with_known_noise(self):
        rng = np.random.default_rng(72)
        ref = rng.normal(0,.1,30000)
        noisy = np.roll(ref, 37)+rng.normal(0,.01,len(ref))
        result = output_snr(ref, noisy, align=True)
        self.assertEqual(result['lag_samples'], 37)
        self.assertAlmostEqual(result['snr_db'],20,delta=.3)

    def test_invalid_measurements_rejected(self):
        for a,b in [(np.zeros(10),np.zeros(10)), (np.ones(10000),np.ones(10001)),
                    (np.full(10000,np.nan),np.ones(10000))]:
            with self.assertRaises(ValueError):
                output_snr(a,b)

    def test_historical_power_to_snr_consistency(self):
        with (ROOT/'results/historical/snr_validation.csv').open() as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 8)
        for row in rows:
            calculated=10*np.log10(float(row['Reference_power'])/float(row['Error_power']))
            self.assertAlmostEqual(calculated,float(row['Aligned_SNR_dB']),places=10)


class Repository(unittest.TestCase):
    def test_flowgraph_paths_and_unique_ids(self):
        ids=[]
        for path in (ROOT/'flowgraphs').glob('*.grc'):
            raw=path.read_text()
            self.assertNotRegex(raw,r'/home/|/Users/|[A-Za-z]:\\|\.wav\.wav')
            graph=yaml.safe_load(raw)
            ids.append(graph['options']['parameters']['id'])
            self.assertEqual(ids[-1],path.stem)
            self.assertEqual(graph['options']['parameters']['author'],'')
            for block in graph['blocks']:
                if 'file' in block['parameters']:
                    self.assertTrue(block['parameters']['file'].startswith("lab_root + '/"))
        self.assertEqual(len(ids),10)
        self.assertEqual(len(set(ids)),10)

    def test_markdown_local_links(self):
        for path in ROOT.rglob('*.md'):
            if any(part in ['build','.git','.venv'] for part in path.relative_to(ROOT).parts):
                continue
            for link in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',path.read_text()):
                if re.match(r'\w+://',link) or link.startswith('#'):
                    continue
                self.assertTrue((path.parent/link.split('#')[0]).exists(),f'{path.name}: {link}')


@unittest.skipUnless((ROOT/'results/generated/synthetic_measurements.json').exists(),
                     'Run scripts/reproduce.py first; no integration outputs present')
class GeneratedOutputs(unittest.TestCase):
    def test_all_noise_wavs_complete(self):
        expected=['A5_AM_clean_ref','A5_FM_clean_ref']
        expected += [f'{mode}_snr{level}' for mode in ['am','fm'] for level in [20,10,5,0]]
        frames=[]
        for stem in expected:
            path=ROOT/f'results/generated/{stem}.wav'
            self.assertTrue(path.exists(),stem)
            with wave.open(str(path)) as wav:
                self.assertEqual((wav.getframerate(),wav.getnchannels(),wav.getsampwidth()),(48000,1,2))
                self.assertGreater(wav.getnframes(),24000)
                frames.append(wav.getnframes())
        self.assertEqual(len(set(frames)),1)
        self.assertFalse(list((ROOT/'results/generated').glob('*.wav.wav')))

    def test_demodulation_fidelity(self):
        _,message=read_pcm(ROOT/'data/generated/message.wav')
        peak=np.max(abs(message))
        targets=[('AM_demod_m070',.8*.7),('FM_demod_d09000',.8),
                 ('FM_demod_d18000',.8),('FM_demod_d36000',.8)]
        for stem, gain in targets:
            _,measured=read_pcm(ROOT/f'results/generated/{stem}.wav')
            n=min(len(message),len(measured))
            result=output_snr(gain*message[:n]/peak,measured[:n],align=True)
            self.assertGreater(result['snr_db'],35, f'{stem}: {result}')

    def test_bandwidth_increases_with_deviation(self):
        import json
        result=json.loads((ROOT/'results/generated/synthetic_measurements.json').read_text())
        widths=[r['symmetric_99_hz'] for r in result['fm_bandwidth']]
        self.assertTrue(all(a<b for a,b in zip(widths,widths[1:])))
        self.assertTrue(all(0<w<192000 for w in widths))


if __name__ == '__main__':
    unittest.main(verbosity=2)
