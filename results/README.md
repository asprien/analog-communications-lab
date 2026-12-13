# Results provenance

## Historical measurements

`historical/snr_validation.csv` and `historical/welch_spectrum.csv` are byte-for-byte copies of existing numerical measurement summaries. They contain no voice or IQ samples. Their SHA-256 hashes are recorded in `historical/provenance.json` along with anonymized read-only verification results.

The eight SNR values were independently recomputed against the locally available, excluded 48 kHz PCM16 WAVs using the released `scripts/analyze.py`. They agree with the preserved CSV. The full Welch CSV was recomputed from the excluded stereo PCM24 RF input with the convention in [theory](../docs/theory.md). The numerical match verifies that summary, not a right to redistribute the waveform.

The historical RF sample count is 11581440 at 125 ksample/s, giving 92.65152 s. Carrier and beat-frequency marker observations, the Bessel-null reading and historical FM bandwidths are documented in the English experiment notes. They retain their original level of precision. Full FM IQ recordings required for the reported 98%/99% speech bandwidths are absent, so those widths are retained as reported values only.

The raw SNR CSV's `Difference_dB` column compares **full-file** SNR against an earlier **trimmed-window** rounded value. It is not an alignment improvement or a new error correction. `Full_SNR_dB`, `Windowed_zero_lag_SNR_dB` and `Aligned_SNR_dB` must be distinguished.

## Synthetic baseline

`synthetic_baseline.json` records an actual three-second run of the released finite GNU Radio suite, with deterministic generated input. It is a software regression baseline, not a recording of a physical RF experiment or a substitute for the historical speech measurements. The `kind` field explicitly marks it synthetic.

`generated/` is ignored by Git and recreated locally. SNR depends on message statistics and detector/filter settings. Exact JSON equality also failed between two runs on the validated runtime: one AM SNR differed by approximately 0.0000062211 dB. The numerical comparison passes a 0.001 dB tolerance; the source of the last-digit variation was not isolated. No bit-identical output claim is made. Floating-point/library variations should be assessed with the stated measurement tolerances.

Plots under `assets/` are created by `scripts/plot_results.py`; the README images use local relative paths. No original report page or unreviewed screenshot is part of the release.
