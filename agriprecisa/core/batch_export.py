# -*- coding: utf-8 -*-
"""
AgriPrecisa: names of the files written by "Reproject and export layers to Shapefile" (2.5.0).

No QGIS imports, unit-tested. Each layer becomes "[layer name][suffix].shp" in the chosen
folder; layers with the same name in one run get _2, _3...; files that already exist are
replaced or kept, the new file then taking the next free number.
"""

import os

from .paths import file_taken, sanitize_file_name, with_suffix

DEFAULT_SUFFIX = "_Proj"
# What to do when an output file already exists (parameter of the algorithm)
EXISTING_ASK, EXISTING_KEEP_BOTH, EXISTING_REPLACE = 0, 1, 2


def export_file_name(layer_name, suffix=DEFAULT_SUFFIX):
    """'Talhão 1' + '_Proj' -> 'Talhão 1_Proj.shp' (characters not allowed in file names become _)."""
    return sanitize_file_name(f"{layer_name}{suffix or ''}") + ".shp"


def planned_paths(layer_names, folder, suffix=DEFAULT_SUFFIX):
    """
    One .shp path per layer, in the same order. Two layers with the same name (for example
    two 'pontos' from different folders) would overwrite each other, so the second gets _2,
    the third _3... (comparison ignores upper and lower case, as Windows does).
    """
    out, used = [], set()
    for name in layer_names:
        path = os.path.join(folder, export_file_name(name, suffix))
        cand, k = path, 2
        while cand.lower() in used:
            cand, k = with_suffix(path, k), k + 1
        used.add(cand.lower())
        out.append(cand)
    return out


def taken_paths(paths):
    """Paths whose Shapefile (any of its .shp, .dbf, .shx, .prj... parts) already exists."""
    return [p for p in paths if file_taken(p)]


def keep_both(paths):
    """
    'Keep both': the old files stay and each new file that would replace one takes the
    smallest free number (_2, _3...), never repeating a name used by another layer of the run.
    """
    used = {p.lower() for p in paths}
    out = []
    for path in paths:
        if not file_taken(path):
            out.append(path)
            continue
        n = 2
        while file_taken(with_suffix(path, n)) or with_suffix(path, n).lower() in used:
            n += 1
        new = with_suffix(path, n)
        used.add(new.lower())
        out.append(new)
    return out
