# -*- coding: utf-8 -*-
"""
AgriPrecisa: message shown when output files already exist (2.4.0), shared by the tools.
Replace them, save every output with the next free number ("_2", "_3"...) or go back.
"""
import os

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QMessageBox

from ..core.paths import ADD_SUFFIX, GO_BACK, OVERWRITE, file_taken, next_free_suffix, with_suffix
from ..i18n import tr


def ask_existing(parent, title, taken, n):
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(title)
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText(tr("mdt_w4_exists", names="<br>".join(os.path.basename(p) for p in taken), n=n))
    b_replace = box.addButton(tr("mdt_w4_replace"), QMessageBox.ButtonRole.DestructiveRole)
    b_suffix = box.addButton(tr("mdt_w4_add_suffix"), QMessageBox.ButtonRole.AcceptRole)
    box.addButton(tr("mdt_w4_go_back"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(b_suffix)
    box.exec()
    clicked = box.clickedButton()
    return OVERWRITE if clicked is b_replace else ADD_SUFFIX if clicked is b_suffix else GO_BACK


def resolve_existing(paths, ask):
    """
    ``paths``: {key: path}. When some exist, ``ask(taken, n)`` decides. Returns the paths to
    use (with "_n" on every one when the suffix was chosen), or None to go back.
    """
    taken = [p for p in paths.values() if p and file_taken(p)]
    if not taken:
        return dict(paths)
    n = next_free_suffix([p for p in paths.values() if p])
    choice = ask(taken, n)
    if choice == GO_BACK:
        return None
    if choice == ADD_SUFFIX:
        return {k: with_suffix(p, n) if p else p for k, p in paths.items()}
    return dict(paths)
