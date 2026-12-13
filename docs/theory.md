# Signal and measurement conventions

## Baseband AM and envelope detection

The complex envelope is `z_AM(t) = A_c [1 + m x(t)]`; the real RF interpretation is `Re{z_AM(t) exp(j 2 pi f_c t)}`. A frequency-sink centre label does not create an RF oscillator. For `x(t) = cos(2 pi f_m t)`, the carrier has amplitude `A_c` and each sideband has amplitude `A_c m/2`.

For `m <= 1`, magnitude detection followed by DC subtraction recovers a scaled message. For `m > 1`, `|1 + m x(t)|` folds negative portions. Ideal linear AM still contains only three tone lines; distortion occurs in the envelope detector. New RF sidebands require a nonlinear transmitter effect such as clipping and must not be inferred merely from `m > 1`.

## Passive-envelope detector constraints

For an ideal sinusoidal AM envelope with `0 < m < 1`, the extrema give `m = (V_max - V_min)/(V_max + V_min)`. This assumes an unfolded envelope and is invalid once magnitude detection folds an overmodulated signal.

A diode/RC detector needs a time constant long compared with the carrier period yet short enough to follow the envelope. A common ideal no-diagonal-clipping bound is `RC <= sqrt(1-m^2)/(2 pi f_m m)`, while carrier suppression asks for `RC >> 1/(2 pi f_c)`. Device drops, loading and ripple require a real circuit model; no physical RC detector was built or tested here. This retained circuit theory is distinct from the software magnitude detector.

## Carriers, beating and resolution

Two nearby carriers with frequency separation `delta` give an envelope beat rate of `|delta|`. Historical fine-spectrum markers near 639995.7 and 640001.5 Hz imply about 5.8 Hz separation, or a beat period near 0.1724 s. These are approximate marker readings; individual peaks were not conclusively assigned to stations.

At 125 ksample/s and 32768 FFT points, bin spacing is 3.814697 Hz. Decimating to 5 ksample/s gives 0.152588 Hz bins at the same FFT size. Bin spacing alone does not specify the ability to resolve two carriers: window width, drift and observation duration matter.

The historical mixed spectrum has carriers at 639.000549 and 640.000000 kHz, about 999.4507 Hz apart. A nominal 9/10 kHz channel-plan intersection of 8.5 kHz is geometry, not a measured separation of the two stations' sidebands. Nearby energy cannot be assigned uniquely from the mixed recording.

## FM, Bessel coefficients and bandwidth

The discrete phase increment is `phi[n]-phi[n-1] = 2 pi delta_f x[n]/fs`. Quadrature demodulation uses `fs/(2 pi delta_f)` to recover a normalized message when the deviation is nonzero and phase increments remain unambiguous.

For a sinusoid, `beta = delta_f/f_m` and the real passband expansion contains lines at `f_c + n f_m`, with signed coefficient `A_c J_n(beta)`. A negative coefficient denotes a phase reversal; plotted line magnitudes use its absolute value. A real cosine of peak amplitude `a` has average power `a^2/(2R)` across resistance `R`.

The single-tone spectrum experiment uses `A_c = 6`, `beta = 1`, `f_m = 1400 Hz`. Full-precision Bessel coefficients give total real passband power `A_c^2/(2R) = 18 W` for `R = 1 ohm`. The smallest symmetric set retaining 98% of this theoretical power contains orders -2 through +2 and spans 5.6 kHz. These are theoretical units and parameters, not calibrated RF output power.

The first zero of `J_0` is approximately 2.4048256; a 1400 Hz tone therefore predicts a carrier null at 3366.756 Hz deviation. The historical GUI minimum was read near 3366 Hz. Finite FFT windows and marker precision limit that observation.

Carson's estimate `B = 2(delta_f + W)` uses peak deviation and a specified message-bandwidth convention. For speech, `delta_f/W` is a deviation ratio, not a single-tone Bessel index. A symmetric occupied-power measurement instead chooses the smallest radius around baseband DC containing the requested fraction of integrated spectral power. The carrier is included. A strong carrier can make this width much smaller than the apparent sideband extent.

## Welch spectrum

Historical verification uses the full stereo I/Q record at 125 ksample/s, left channel I and right channel Q, normalized to full-scale PCM. Settings are a **symmetric** Hann window (`np.hanning(32768)`), 32768-sample segments, 16384-sample overlap, `detrend=False`, two-sided output and `scaling='spectrum'`. Apply FFT shift and add the 640 kHz display centre. Relative levels are `10 log10(P)`, not calibrated dBm.

Both details matter: SciPy's default detrending removes DC from each segment, changing a carrier at the baseband centre; a periodic Hann window differs slightly from the symmetric window. The historical CSV is reproduced to floating-point precision only with the specified convention.

## Shared-noise comparison

Both channels use the same complex Gaussian noise source with seed 42. Historical clean complex powers were 1.0094756453 for AM and 0.9999937297 for FM, producing scale factors `k_AM = 0.9952955841`, `k_FM = 1.0000031352`. These constants belong to the original message. They are retained in the GRC sources for traceability.

The synthetic runner peak-normalizes its input and measures AM power after the same GNU Radio 4:1 interpolator before setting new scale factors. Unit-envelope FM uses `k_FM = 1`. Noise amplitude is `10^(-SNR_dB/20)`. The displayed input SNR is a nominal channel setting; this release does not claim a new independent measurement of injected noise power for every run.

AM uses magnitude detection, subtraction of `k_AM`, and scaling by `1/(k_AM*m)`. FM uses quadrature demodulation and both branches use identical 6.5 kHz low-pass filters, 1 kHz transition, Hamming window and decimation by four, then a gain of 0.1 before PCM16 output.

## Output SNR

Use each detector's own noise-free output as its reference. Remove the first/last 4800 samples (100 ms at 48 kHz). Search lags within +/-4800 samples using normalized correlation against the fixed reference window. Positive lag means that the measured waveform is delayed. Compare the aligned samples without fitting gain, removing DC or rescaling error.

`SNR_out = 10 log10(mean(r^2)/mean((y-r)^2))`

The historical eight files all had zero best lag and 1690209 compared samples. Full-file, untrimmed SNR values differ by approximately 0.024 to 0.026 dB and must not be substituted silently. At low SNR, an output-SNR advantage alone does not establish perceptual quality.
