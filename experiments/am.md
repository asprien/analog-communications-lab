# AM and carrier analysis

1. Run `scripts/generate_inputs.py` and launch `scripts/run_flowgraph.py am_receiver` using the system Python. `am_iq.wav` has I in channel 1 and Q in channel 2, at 125 ksample/s; it is a synthetic PCM32 fixture. The historical RF input was PCM24 and is excluded.
2. Tune `freq_offset` to -10000, -1000, 0 or 8000 Hz to inspect constructed carriers near the 640 kHz display centre. Use a narrow filter around the constructed -4.3/+1.5 Hz pair for beating. These signals do not identify real stations.
3. The selection FIR decimates by five to 25 ksample/s. A second 500 Hz low-pass and decimation by five gives a 5 ksample/s fine-spectrum branch. The magnitude/DC-block/audio branch resamples by 48/25 to 48 ksample/s.
4. Run `am_tone` with modulation indices 0.7, 1.0 and 1.2. Check signed extrema `1-m` and `1+m`, sideband amplitude `m/2`, and the folded magnitude envelope above unity index.
5. Use `am_message` for the multitone input. Its WAV sink is disabled in the original GUI design; the headless helper enables it to test demodulation. It also writes a complex float32 stream. Output filenames contain the selected modulation index, e.g. `AM_demod_m120.wav`.

`audio_analysis` displays the generated message spectrum and waterfall. `audio_capture` is an optional microphone path and writes `captured_audio.wav` locally. The capture is ignored by Git and is not used as the default message. No microphone, phoneme or personal voice recordings are distributed.

The original audio study included harmonic structure and fricative-band observations. Its identifying speech examples and listening scores are not redistributed. The synthetic multitone exercises spectral analysis without claiming to reproduce speech formants or phonetic measurements.

Historical receiver gain 500 is retained. Synthetic I/Q amplitude is intentionally small to suit that gain. Recheck levels when using another input to avoid excessive playback amplitude.
