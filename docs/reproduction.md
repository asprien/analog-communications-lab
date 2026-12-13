# Reproduction and portability

## Environment

The validated host uses Ubuntu 26.04.1 LTS, Python 3.14.4 and GNU Radio 3.10.12.0. Only in-tree GNU Radio blocks are referenced. Qt GUI programs need PyQt5 and GNU Radio's Qt bindings; canvas export needs the GTK3 GRC frontend. WAV I/O is supplied by GNU Radio/libsndfile. These are system dependencies and are not installed by `pip install -r requirements.txt`.

Use `/usr/bin/python3` on the validated Linux installation. If you create a virtual environment for the full suite, retain access to system GNU Radio packages:

```bash
/usr/bin/python3 -m venv --system-site-packages .venv
.venv/bin/python -c 'from gnuradio import gr; print(gr.version())'
```

Install missing analysis packages from `requirements.txt` as needed. Do not assume that arbitrary Python versions can load the distribution's binary GNU Radio modules. The requirements record one tested package combination, not an OS-level lockfile. No container or second GNU Radio version has been validated.

## Paths and outputs

Every GRC file-source/sink path, including disabled sinks, starts with `lab_root`, which reads `ANALOG_LAB_ROOT` or falls back to `.`. The launch helper derives the root from its own location and exports it. It works from another current directory and when the repository directory contains spaces. Direct GRC launch requires the exported variable or a working directory equal to the repository root.

- `data/generated/message.wav`: mono PCM16, 48 kHz; deterministic multitone, peak 0.95513916015625.
- `data/generated/am_iq.wav`: stereo PCM32, 125 kHz; I then Q, with constructed AM carriers and a 5.8 Hz beat pair.
- `data/generated/metadata.json`: marks input as synthetic and gives sample rates and message frequencies.
- `results/generated/`: local outputs, calibration and the synthetic run summary. Not distributed.
- `build/gui/` and `build/headless/`: temporary GRC copies and generated Python programs. Their generator license headers are preserved; they are not committed.

WAV sinks specify WAV format and PCM16 explicitly and use exactly one `.wav` suffix. Raw File Sinks write complex float32 `.cfile`, not WAV. AM output names encode `100*m`; FM names encode deviation in hertz. Noise output names encode nominal SNR. Full IQ sinks are finite when launched with the default generated input; repeating that input manually can grow files without bound.

The microphone capture outputs a separate local file and never replaces the synthetic message. Generated inputs and measured captures are intentionally not tracked by Git.

## Headless execution

The headless helper copies each graph to `build/headless`, replaces Qt/audio sinks with null sinks, makes WAV sources finite and explicitly reconnects past throttle blocks. Tone sources receive a finite Head block. AM/FM message WAV sinks are enabled in the temporary copy; small IQ tap sinks are added for tone tests. Original shipped DSP connections and parameters are otherwise retained, apart from requested experimental settings and pre-run synthetic noise calibration.

`--duration` on `run_flowgraph.py` bounds generated tone-source Head blocks. File-driven graphs use the actual WAV length. `reproduce.py --duration` generates that duration for file-driven inputs; tone checks use their default three-second observation. A missing generated input is a runtime error; run the input generator first.

## Historical verification with privately held recordings

Historical waveforms are not required for synthetic tests and are not distributed. If you already have authorized local copies, the following read-only command recomputes historical SNR and Welch comparisons:

```bash
/usr/bin/python3 scripts/analyze.py verify-historical --audio-dir /path/to/private/audio --iq /path/to/private/iq.wav
```

The audio directory must contain the ten original noise/reference WAV basenames described by `scripts/analyze.py`. The command prints numerical results without embedding the supplied paths. It never changes or copies the recordings. For the exact formulas, see [theory](theory.md).

## Canvas images

```bash
xvfb-run -a /usr/bin/python3 scripts/export_flowgraphs.py
```

This opens the ten sanitized graphs using GRC's GTK frontend, validates each page and exports the two README canvases. It uses internal GRC 3.10 APIs; future versions may require updates. The spectrum/SNR plots can be regenerated with `scripts/plot_results.py`.

## Clean-copy check

A release audit copied the distributable files to a temporary path containing spaces, omitted generated files, used an empty user configuration/state directory, a system-site-packages venv and an unrelated current directory, then regenerated inputs and reran the suite. This checks independence from the original project and working directory. It does not prove a fresh OS installation or independently installed binary dependencies; see [validation](validation.md).
