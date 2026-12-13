# Release preparation report

Candidate: v1.0.0, unreleased. Preparation date: 2026-12-13.

The repository contains ten sanitized GRC designs, independent synthetic inputs, finite execution tools, English experiment/theory documents, historical numerical evidence and validation checks. The source project and academic archive were only read; a private SHA-256 baseline is used to verify that they remain unchanged.

## Preserved engineering work

AM carrier analysis and fine-spectrum beating, audio spectral views, modulation-index sweeps and overmodulation, FM modulation/quadrature demodulation, Bessel spectra, symmetric occupied-power bandwidth, common-noise comparison and output-SNR measurement remain represented. Historical waveform-dependent claims retain their original limits. Theory is rewritten independently of the assignment format, including tone sidebands, Bessel power, triangular-message phase behavior, narrowband limitations and sampling conventions.

## Exclusions

| Source category | Reason |
|---|---|
| Two academic report PDFs, including scanned handwritten sheets | Identifying headers/signatures, institution/assessment framing and potential third-party material |
| All 21 source WAVs | Personal voice, voice-derived outputs or third-party RF waveform; no recordings redistributed |
| Two source complex-float IQ excerpts | Voice-derived, regenerated data; unsuitable release assets |
| Seven generated source Python files | Reproducible GRC output, stale paths, GPL notices and some duplicate class IDs |
| Nine original audit PNGs and one pasted source screenshot | Source paths/identity may be visible; fresh canvases and CSV replotting used instead |
| Original terminal audit text | Identifying header; replaced by anonymous numerical verification |
| Academic ZIP and assignment instructions | Archive remains untouched outside this repository; original assignment content not republished |
| Generated test WAV/IQ, build programs and caches | Recreated locally, excluded by .gitignore and removed from the final candidate folder |

Two project-created numerical CSV summaries are preserved unchanged. No third-party RF waveform or raw RF sample dataset is included. See [licensing](licensing.md) for the distinction between the project measurements and their excluded input.

## Remaining limits and publication

The numerical baseline does not replace the excluded historical message, microphone hardware or full FM speech IQ recordings. Other GNU Radio versions/OS and fresh binary dependency installations remain unvalidated. Authorship cannot be independently authenticated by this technical audit.

The candidate is intended to be reviewable locally; public sharing remains on hold until academic assessment is complete. Git has no commit, tag or remote. No GitHub action was performed.

Suggested repository description:

> GNU Radio experiments for AM/FM modulation, demodulation, spectral analysis and noise performance, with reproducible synthetic inputs.

Suggested topics: `gnu-radio`, `analog-communications`, `digital-signal-processing`, `am-modulation`, `fm-modulation`, `software-defined-radio`, `spectral-analysis`, `python`, `engineering-education`.

The final audit summary and distributable file tree are appended after the portable-copy checks.
## Final pre-publication audit

Two clean-copy runs reproduced all nine supported finite flowgraphs; eight tests passed on each run and ten GRC files compiled/opened. README links/images and commands were checked, with physical audio and fresh OS installation explicitly excluded from PASS results.

Exact JSON bytes and exact parsed values are **FAIL** across the archived baseline and both new runs. Numerical agreement is **PASS**: maximum SNR difference 0.0000100088952 dB against a 0.001 dB limit. Power uses relative tolerance 0.001 / absolute tolerance 1e-12; all other fields match exactly. Historical CSV/baseline values were preserved. Exact canvas raster equality is also **FAIL** due to differing text appearance/colour; canvas content and readability are **PASS**.

README was reduced from 1213 to 949 words; a synthetic SNR example now uses zero lag. Three configuration files received MIT SPDX comments. All 44 files have explicit license coverage: 17 MIT, 3 GPL helpers, 21 CC BY documents/results/images and 3 license texts/notices. No experiment implementation or measured data was changed.

Fresh OS install, physical audio, other runtimes, excluded historical-input reproduction, independent ownership proof and academic/publication clearance remain **BLOCKED**. The documentation's GNU Radio FAQ returned HTTP 403 to automated retrieval. Full current evidence and limitations are in [validation](validation.md) and the `final_prepublication_audit` section of [release-audit.json](release-audit.json).

The candidate is ready for technical review on the validated runtime with these disclosed limits. Public release remains on hold until academic assessment is complete. No commit, tag, remote, push or hosted release was created.

## Initial preparation summary

- Original project and archive: 56 files checked against the initial SHA-256 snapshot; zero changes.
- All ten source graphs preserve their original DSP blocks, numerical defaults, enabled/disabled states and connections. Twenty-one file-path fields are portable; identifying options and colliding class IDs were sanitized.
- Ten graphs compile and open/validate in GRC. Nine run with finite synthetic inputs. Four non-hardware Qt GUI graphs were separately started, processed events and stopped.
- Eight tests pass with generated outputs, both in the prepared repository and a portable copy. The portable copy uses empty user configuration, a new system-site-packages venv, a path with spaces and a different working directory.
- Historical SNR recomputation matches all eight CSV values; Welch power error is at most approximately 1.28e-13 dB.
- Exact synthetic JSON equality: **FAIL**. One AM 20 dB output SNR varies by 0.0000062211 dB. Numerical comparison: **PASS** within 0.001 dB. The last-digit variation was not isolated.
- Physical audio, a fresh OS install, other GNU Radio versions/OS and unavailable full-IQ historical bandwidth checks remain **BLOCKED**.
- Known identifying text and image metadata checks pass. The four README images were visually reviewed. No original WAV/IQ, PDF, academic archive or generated Python output is retained.
- Local Markdown links and staged Git whitespace checks pass. Historical CSV byte identity is preserved through `.gitattributes`.
- Generated inputs, WAV/IQ, compiled programs and caches are removed from the final candidate. After cleanup, the integration tests skip until `scripts/reproduce.py` regenerates their inputs/outputs; they previously passed with actual outputs.
- Public release remains **BLOCKED** until academic assessment is complete. No commit, tag, remote, push or hosted release exists.

See [machine-readable audit](release-audit.json) and [validation details](validation.md). The payload is approximately 2.3 MiB; Git object storage is additional. No individual distributable file exceeds 5 MiB.

## Distributable file tree

```text
analog-communications-lab/
├── assets/
│   ├── am_receiver.png
│   ├── historical_snr.png
│   ├── historical_spectrum.png
│   └── noise_comparison.png
├── docs/
│   ├── licensing.md
│   ├── path-audit.json
│   ├── release-audit.json
│   ├── release-report.md
│   ├── reproduction.md
│   ├── theory.md
│   └── validation.md
├── experiments/
│   ├── am.md
│   ├── fm.md
│   └── noise.md
├── flowgraphs/
│   ├── am_message.grc
│   ├── am_receiver.grc
│   ├── am_tone.grc
│   ├── audio_analysis.grc
│   ├── audio_capture.grc
│   ├── fm_bessel.grc
│   ├── fm_message.grc
│   ├── fm_tone.grc
│   ├── noise_comparison.grc
│   └── noise_reference.grc
├── licenses/
│   ├── CC-BY-4.0.txt
│   └── GPL-3.0.txt
├── results/
│   ├── historical/
│   │   ├── provenance.json
│   │   ├── snr_validation.csv
│   │   └── welch_spectrum.csv
│   ├── README.md
│   └── synthetic_baseline.json
├── scripts/
│   ├── analyze.py
│   ├── export_flowgraphs.py
│   ├── generate_inputs.py
│   ├── plot_results.py
│   ├── reproduce.py
│   └── run_flowgraph.py
├── tests/
│   └── test_lab.py
├── .gitattributes
├── .gitignore
├── CHANGELOG.md
├── LICENSE
├── README.md
└── requirements.txt
```
