# AM/FM noise and SNR

Run the reference first, then each noise setting separately:

```bash
/usr/bin/python3 scripts/generate_inputs.py
/usr/bin/python3 scripts/run_flowgraph.py noise_reference --headless
/usr/bin/python3 scripts/run_flowgraph.py noise_comparison --headless --snr 20
/usr/bin/python3 scripts/run_flowgraph.py noise_comparison --headless --snr 10
/usr/bin/python3 scripts/run_flowgraph.py noise_comparison --headless --snr 5
/usr/bin/python3 scripts/run_flowgraph.py noise_comparison --headless --snr 0
/usr/bin/python3 scripts/analyze.py snr results/generated/A5_AM_clean_ref.wav results/generated/am_snr20.wav
```

Use zero-lag comparison for this periodic synthetic fixture, matching the batch suite. Correlation-based delay search can select equivalent periodic peaks; reserve `--align` for inputs with an identifiable delay.

Each run is finite, shares the input and noise realization between the two branches, and writes mono PCM16 at 48 kHz. The helper calculates signal normalization before processing. Constructor parameters and filenames are selected before graph creation; this prevents opening an old experiment's file during a parameter change.

Do not move the SNR slider while recording: a file would otherwise contain mixed conditions. Run `scripts/reproduce.py` for the complete sequence and a JSON summary. Do not compare synthetic output against the historical SNR table as an equality target: message statistics, power normalization and duration differ.

The historical baseline has a documented unit-power normalization and zero best lag. Historical AM/FM output-SNR advantages reverse at 0 dB. The finite shared-noise simulation demonstrates behavior of these particular detectors and filters, including a low-SNR FM threshold effect; it does not establish a universal receiver comparison.
