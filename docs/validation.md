# Validation record - v1.0.0 candidate

Final pre-publication audit: 2026-12-13. **PASS** means an executed check met its stated criterion; **FAIL** means an observed mismatch; **BLOCKED** means a check was unavailable or not executed. JSON exact equality and numerical agreement are separate tests. Initial preparation records remain in [release-audit.json](release-audit.json); the latest section is `final_prepublication_audit`.

## Current results

| Check | Status | Evidence / scope |
|---|---|---|
| Clean-copy reproduction | PASS | Two complete synthetic runs from the 44 distributable files, empty user configuration, new system-site-packages venv, path with spaces and unrelated working directory; nine finite flowgraphs |
| Unit/integration tests | PASS | 8/8 on each run, no skips |
| GNU Radio compatibility | PASS | Installed GNU Radio/GRC 3.10.12.0; all ten graphs compile and open/validate in GTK3 GRC |
| README experiment commands | PASS | Input generation, full suite, tests, compile-only, two GUI examples and direct GRC startup exercised; GUI windows closed automatically/offscreen |
| JSON byte equality | FAIL | baseline/run1, baseline/run2 and run1/run2 all differ |
| JSON parsed-value equality | FAIL | AM SNR and corresponding error power differ; this is not just whitespace/serialization |
| JSON numerical agreement | PASS | Maximum SNR difference 0.0000100088952 dB; absolute tolerance 0.001 dB. Reference/error power use relative tolerance 0.001 and absolute tolerance 1e-12. All other fields, types, ordering and counts agree exactly; all numbers finite |
| AM, FM and WAV checks | PASS | AM envelope RMSE below 0.002 and overmodulation distortion above 0.05; seven Bessel amplitudes within 0.015 of theory; WAV format/single suffix, detector fidelity and increasing bandwidth checks pass |
| README links / four images | PASS | 15 local links resolve. All four PNGs decode, are readable and were visually/metadata reviewed |
| Historical plot regeneration | PASS | Both CSV plots reproduce identical pixels |
| Exact GRC canvas pixels | FAIL | Both canvas exports preserve dimensions/content but differ in text appearance/colour; screenshots were not replaced |
| GRC canvas content | PASS | Fresh exports match blocks, connections, parameters and rates; both are readable |
| Historical/synthetic separation | PASS | Historical table/plots are labelled and match the CSVs; synthetic results have separate locations and explicit labels |
| Historical SNR / Welch recheck | PASS | Eight private original WAV pairs reproduce SNR with zero difference and zero lag; max Welch error 1.28e-13 dB |
| File-level licenses | PASS | 17 MIT, 3 GPL-3.0-or-later, 21 CC BY 4.0, 3 license notices/texts; all 44 files covered in the license mapping |
| Privacy / portability / size | PASS | All 44 files reviewed; 21 GRC file fields portable; no known identifying text, common secrets, recordings, symlinks or files over 5 MiB |
| Original preservation | PASS | 56 original project/archive files still match the initial SHA-256 snapshot |
| External GNU Radio FAQ | BLOCKED | Documentation reference returned HTTP 403 to automated retrieval; README links are all local |
| Fresh OS installation | BLOCKED | Apt commands reviewed but not run; installed GNU Radio/Qt/GTK and numerical binary dependencies reused |
| Physical audio / listening | BLOCKED | Microphone, speakers and subjective listening not tested; headless checks substitute null sinks |
| Other GNU Radio versions / OS | BLOCKED | Only the stated runtime validated |
| Independent historical reproduction | BLOCKED | Private voice/RF inputs excluded; full FM speech IQ files absent |
| Independent ownership proof | BLOCKED | Technical provenance cannot independently authenticate rights in supplied designs/measurements; third-party waveforms and teaching material remain excluded |
| Public release | BLOCKED | Academic assessment must finish; no commit, tag, remote, push or release created |

## Interpretation

The candidate is numerically reproducible within the stated tolerances on the validated runtime. The archived synthetic baseline was not replaced to force equality. Small AM SNR/power differences remain unexplained, and exact output identity is not claimed. Canvas raster differences concern text rendering, while visual/structural checks pass.

README was shortened from 1213 to 949 words. The synthetic SNR example now uses zero lag: periodic multitone input can produce ambiguous alignment peaks. `.gitattributes`, `.gitignore` and `requirements.txt` now carry explicit MIT SPDX comments, and all 44 files have an explicit license mapping. Experiment code, GRC files, measured CSVs, baseline JSON and PNG assets were unchanged.

Generated inputs/outputs and caches remain outside the candidate folder. Running tests alone before regeneration skips three integration tests; the recorded 8/8 results used actual generated outputs in the clean temporary copy. Finite batch runs intentionally remove throttles; GRC flow-control warnings in those copies are expected.

The clean-copy check reuses system binary packages and does not establish a fresh OS installation. Physical receiver behaviour, calibrated RF power and legal ownership beyond the supplied provenance remain outside the verified scope. Public publication stays on hold until academic assessment is complete.
