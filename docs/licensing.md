# Licensing and provenance

This is a mixed-license source repository. A root MIT notice does not override file-level notices or third-party licenses.

| Material | Scope and license |
|---|---|
| Ten sanitized GRC descriptions | Project-owned graph configurations, MIT; they refer to installed blocks without vendoring their implementations |
| `scripts/generate_inputs.py`, `scripts/analyze.py`, `scripts/plot_results.py`, `tests/test_lab.py`, `.gitattributes`, `.gitignore`, `requirements.txt` | Independent numerical/source tools, MIT |
| `scripts/run_flowgraph.py`, `scripts/reproduce.py`, `scripts/export_flowgraphs.py` | Project-owned GNU Radio integration helpers, GPL-3.0-or-later |
| Generated Python programs | Generated on the user's machine; retain the GNU Radio generator's `GPL-3.0` notice; ignored, not redistributed here |
| English documentation, numerical summaries and original/replotted figures | CC BY 4.0; attribution: Analog Communications Lab contributors |
| License texts | Unmodified applicable license texts; their own copying terms apply |
| GNU Radio, NumPy, SciPy, Matplotlib, PyYAML, Qt/GTK, libsndfile | External system/Python dependencies; not vendored or relicensed |

GNU Radio's [official licensing FAQ](https://wiki.gnuradio.org/index.php?title=FAQ) identifies its GPL licensing. The original generated programs already carry GPL notices. They were excluded as reproducible outputs, rather than rewritten with an MIT header. GPL text is supplied in [licenses/GPL-3.0.txt](../licenses/GPL-3.0.txt). Documentation/data terms are supplied in [licenses/CC-BY-4.0.txt](../licenses/CC-BY-4.0.txt).

The GRC sources are adapted from the project owner's supplied flowgraphs. Signal processing parameters and topology were retained; titles/authors/identifying metadata, file paths and ambiguous class/output names were changed. New synthetic generators and finite test helpers were added. The numerical SNR and Welch summaries originate in the project owner's analysis; their values were not edited. The replotting scripts change presentation only.

The original RF input was attributed in the private report to a third-party SDR recording. No redistribution permission for the waveform was established, so no RF recording, audio excerpt or raw third-party dataset is included. The retained Welch CSV is a derived numerical power measurement made in this project, not the source RF samples. No license here grants rights over the excluded recording or its broadcast content.

Personal voice recordings, their demodulated outputs, phoneme clips, university instructions, academic PDF pages, handwritten sheets and third-party teaching material are excluded. Existing PDF pages and screenshots were not reused because they contain identifying text/paths. The README canvases were freshly exported from sanitized graphs. Spectrum and SNR figures were regenerated from project measurement summaries.

This preparation records technical provenance; it cannot independently authenticate authorship of every supplied source. The owner must resolve any third-party contribution discovered later before publication. Academic assessment must be complete before making the repository public, as requested by the owner. No remote repository, commit, push or public release has been created.

## File-level coverage (44 distributable files)

- **MIT (17):** ten `flowgraphs/*.grc` files; `scripts/analyze.py`, `scripts/generate_inputs.py`, `scripts/plot_results.py`, `tests/test_lab.py`, `.gitattributes`, `.gitignore`, `requirements.txt`. Each has an MIT SPDX comment.
- **GPL-3.0-or-later (3):** `scripts/run_flowgraph.py`, `scripts/reproduce.py`, `scripts/export_flowgraphs.py`. Each has a GPL SPDX comment; generated programs keep their own generator notices.
- **CC BY 4.0 (21):** `README.md`, `CHANGELOG.md`; all seven files in `docs/`; all three files in `experiments/`; all four `assets/*.png`; `results/README.md`, `results/synthetic_baseline.json`, and the three files in `results/historical/`. This includes documentation/audit metadata. Attribution: Analog Communications Lab contributors. Original numerical CSVs are kept byte-for-byte; their license is stated here rather than inserted into the data.
- **License notices/texts (3):** `LICENSE` defines scope and reproduces MIT terms; `licenses/GPL-3.0.txt` and `licenses/CC-BY-4.0.txt` retain their applicable copying terms. They are not relicensed under MIT or CC BY.

This mapping checks the stated permissions and notices. Independent proof of ownership of the supplied designs and measurement summaries is unavailable; the mapping does not certify third-party rights or academic publication clearance.
