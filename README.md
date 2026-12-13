# Analog Communications Lab

A GNU Radio laboratory for AM/FM modulation, demodulation, spectral analysis and noise performance. Ten flowgraphs and Python measurement tools support finite experiments with synthetic inputs.

**v1.0.0 candidate, unreleased.** Public sharing is on hold until academic assessment is complete.

## Objectives and experiments

Inspect carriers and beating, observe AM overmodulation, measure FM sidebands and bandwidth, and compare detector output SNR under shared Gaussian noise.

| Flowgraph | Experiment | Input / sample rate |
|---|---|---|
| `am_receiver` | Tunable AM receiver and fine carrier analysis | Synthetic stereo I/Q, 125 ksample/s |
| `audio_capture` | Optional microphone spectrum and WAV capture | Microphone, 48 ksample/s |
| `audio_analysis` | Time, spectrum and waterfall views | Synthetic message, 48 ksample/s |
| `am_tone` | Modulation index and overmodulation | 1.4 kHz tone, 48 ksample/s |
| `am_message` | AM modulation and envelope detection | Synthetic message, 48 ksample/s |
| `fm_tone` | Deviation and carrier-null inspection | 1.4 kHz tone, 192 ksample/s |
| `fm_message` | FM modulation and quadrature detection | 48 to 192 to 48 ksample/s |
| `fm_bessel` | Bessel spectral lines | beta = 1, amplitude = 6, 179.2 ksample/s |
| `noise_reference` | Noise-free AM/FM detector references | Synthetic message, 192 ksample/s channel |
| `noise_comparison` | Shared complex Gaussian noise, seed 42 | Nominal input SNR: 20, 10, 5, 0 dB |

Procedures: [AM and carriers](experiments/am.md), [FM and spectrum](experiments/fm.md), [noise and SNR](experiments/noise.md).

## System architecture

```text
Synthetic message -> normalization -> AM / FM -> shared noise -> detection -> LPF -> WAV
Stereo I/Q -> frequency translation / selection -> magnitude -> DC block -> audio
```

The 1.040 MHz and 15.4 MHz frequency labels represent complex-baseband RF centres; no RF transmission is implemented. The AM receiver displays a 640 kHz centre.

## Mathematical background

AM uses `z(t) = 1 + m x(t)`. A unit-cosine message produces sidebands of amplitude `m/2`; magnitude detection folds the envelope when `m > 1`. FM uses phase increments `2 pi delta_f x[n] / fs`. For one tone, `beta = delta_f / fm` and line amplitudes follow `J_n(beta)`.

Carson's estimate `2(delta_f + W)` and symmetric 98%/99% power bandwidth use different definitions. Output SNR compares each noisy detector output with its own clean reference. See [theory and measurement conventions](docs/theory.md).

## Requirements and installation

Validated: Ubuntu 26.04.1, GNU Radio/GRC **3.10.12.0**, Python 3.14.4, NumPy 2.3.5 and SciPy 1.16.3. No SDR hardware is required. Microphone capture and playback require local audio devices; GUI experiments require a display.

```bash
sudo apt install gnuradio python3-numpy python3-scipy python3-matplotlib python3-yaml
# Optional GRC canvas export under a virtual display:
sudo apt install xvfb gir1.2-gtk-3.0 python3-gi-cairo
```

Use the system Python that imports GNU Radio. `requirements.txt` records analysis versions; GNU Radio, Qt/GTK and libsndfile are system dependencies. Other versions/OS and a fresh OS installation remain unvalidated. See [environment details](docs/reproduction.md).

## Reproduce

From the repository root:

```bash
/usr/bin/python3 scripts/reproduce.py
/usr/bin/python3 -m unittest discover -s tests -v
```

The suite generates three-second **synthetic** inputs, runs nine finite flowgraphs without audio hardware and writes measurements to `results/generated/synthetic_measurements.json`. It checks AM envelopes and Bessel lines; the tests check WAVs, demodulation and bandwidth. `audio_capture` is excluded. Generated inputs, WAV/IQ files and compiled programs are ignored by Git.

For individual GUI experiments:

```bash
/usr/bin/python3 scripts/generate_inputs.py
/usr/bin/python3 scripts/run_flowgraph.py fm_bessel
/usr/bin/python3 scripts/run_flowgraph.py am_tone --modulation 1.2
```

Close each window before starting the next experiment. To compile only:

```bash
/usr/bin/python3 scripts/run_flowgraph.py noise_comparison --compile-only
```

The helper resolves paths from its location. For direct GRC editing, generate inputs first, then launch from the repository root:

```bash
export ANALOG_LAB_ROOT="$PWD"
gnuradio-companion flowgraphs/am_receiver.grc
```

Use the helper for synthetic noise comparisons: it recalibrates signal power before processing. Direct GRC runs retain historical power constants. [Reproduction details](docs/reproduction.md) explain paths and outputs.

## Experimental results

These are **historical measured output SNRs**, rechecked locally against excluded original WAVs. Each comparison removes 100 ms at both ends; best lag was zero. No gain fitting or DC removal is applied.

| Nominal input SNR (dB) | AM output SNR (dB) | FM output SNR (dB) |
|---:|---:|---:|
| 20 | 14.435252 | 25.420943 |
| 10 | 3.804291 | 15.196645 |
| 5 | -2.535503 | 0.920368 |
| 0 | -10.552064 | -13.319288 |

![Historical measured output SNR](assets/historical_snr.png)

The comparison applies to this message, channel and detector chain. Synthetic results are stored separately in [synthetic_baseline.json](results/synthetic_baseline.json) and are not equality targets for this table.

![Historical AM spectrum](assets/historical_spectrum.png)

Both plots use unchanged historical measurement CSVs. Mixed sideband energy near 639/640 kHz cannot be assigned uniquely to individual stations. Historical FM 99% bandwidths of 10.418, 20.461 and 40.840 kHz at 9/18/36 kHz deviation remain reported values: the required full IQ files are absent. See [results provenance](results/README.md).

## GNU Radio flowgraphs

Canvas exports from the sanitized GRC files:

![AM receiver flowgraph](assets/am_receiver.png)

![AM/FM shared-noise comparison flowgraph](assets/noise_comparison.png)

## Known limitations

- Private voice and third-party RF waveforms are excluded; synthetic inputs do not reconstruct historical measurements.
- Headless runs replace GUI/audio sinks and remove pacing. Physical audio and listening quality are untested.
- `fm_tone` starts at zero deviation; move its slider. The AM receiver retains gain 500, so check levels with other inputs.
- Exact synthetic JSON equality and numerical agreement are separate checks. Last-digit SNR differences have occurred; the repeatability tolerance is 0.001 dB. See [validation](docs/validation.md) for PASS / FAIL / BLOCKED results.

## Future work

Validate another GNU Radio version and a container, then extend automated carrier-null measurements.

## License

Project-owned GRC descriptions, independent numerical tools and configuration files use MIT. GNU Radio integration helpers use GPL-3.0-or-later; generated programs retain their generator notices. Documentation, plots and numerical summaries use CC BY 4.0, attributed to Analog Communications Lab contributors. See [LICENSE](LICENSE) and the [file-level license mapping](docs/licensing.md).
