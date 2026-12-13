# FM modulation and spectral measurements

- Launch `fm_tone`; its historical initial deviation is zero. Set deviation around 3367 Hz to investigate the first carrier minimum for the 1.4 kHz test tone. The automated suite runs nonzero deviations but does not perform a complete null sweep.
- Launch `fm_bessel` for beta = 1, deviation 1400 Hz and amplitude 6. Its 179200 sample/s rate gives 128 samples per message cycle. The headless suite measures seven line amplitudes and checks them against full-precision `scipy.special.jv` values.
- Launch `fm_message` with deviations 9000, 18000 and 36000 Hz. The 48 ksample/s message is interpolated by four; the channel and frequency modulator run at 192 ksample/s. Quadrature demodulation and 1:4 resampling recover 48 ksample/s audio.
- The headless helper enables the GUI design's disabled WAV sink and records a local IQ stream. `analyze.symmetric_bandwidth` estimates symmetric 98% and 99% widths from Welch power. The synthetic fixture has highest tone 4200 Hz, so its Carson estimates use that value, not the historical speech bandwidth.

IQ streams contain native-endian complex float32 samples without a header. Metadata (sample rate and deviation) comes from the flowgraph and run summary. They are temporary, regenerated outputs, not release assets. At 192 ksample/s, complex float32 costs 1.536 MB/s.

The retained theory also covers triangular-message FM: a unit triangle's largest slope is `4 f_m`, FM instantaneous-frequency deviation follows the triangle, and the integral of that message gives piecewise-quadratic phase. A Carson estimate requires a stated effective bandwidth because an ideal triangle has infinitely many harmonics. Narrowband FM approximates the quadrature component only when phase deviation is small; beta = 1 is not a strong small-angle approximation. These are analytical observations, not additional implemented flowgraphs.
