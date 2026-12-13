#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Export real GRC canvas images. Requires the GNU Radio 3.10 GTK frontend."""
import os
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("PangoCairo", "1.0")
from gnuradio import gr
from gnuradio.grc.gui.Platform import Platform
from gnuradio.grc.gui.Application import Application
from gnuradio.grc.gui.Utils import make_screenshot
from gi.repository import GLib

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ.pop('ANALOG_LAB_ROOT', None)  # Show relative fixture paths in canvas labels.
platform = Platform(version=gr.version(), version_parts=(gr.major_version(), gr.api_version(), gr.minor_version()),
                    prefs=gr.prefs(), install_prefix=gr.prefix())
platform.build_library()
files = sorted((ROOT/'flowgraphs').glob('*.grc'))
app = Application([str(p) for p in files], platform)
errors = []


def export():
    try:
        pages = app.main_window.get_pages()
        for page in pages:
            graph = page.flow_graph
            graph.update()
            if not graph.is_valid():
                raise RuntimeError(f'Invalid GRC canvas: {Path(page.file_path).stem}')
            if Path(page.file_path).stem in ('am_receiver', 'noise_comparison'):
                print(Path(page.file_path).stem, graph.get_extents(), flush=True)
                make_screenshot(graph, str(ROOT/'assets'/(Path(page.file_path).stem+'.png')))
        print(f'Opened and validated {len(pages)} GRC GUI pages; exported two canvases')
    except Exception as exc:
        errors.append(str(exc))
    app.quit()
    return False


GLib.timeout_add(5000, export)
app.run([])
if errors:
    raise SystemExit('; '.join(errors))
