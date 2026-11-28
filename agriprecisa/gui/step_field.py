# -*- coding: utf-8 -*-
"""
AgriPrecisa: numeric field with step buttons (2.4.0), used instead of sliders.

    [−0,10] [−0,01] [ 0,25 m ] [+0,01] [+0,10] [↺]

The value can be typed (applied with Enter or when the field loses focus) or changed with the
buttons: a fine step (the last decimal shown) and a coarse step. The last button restores the
recommended value. ``valueChanged`` is emitted at once; pages that recompute a preview wait for
a short pause (``Debounce``), so several clicks in a row cost a single recomputation.
"""

from qgis.PyQt.QtCore import QEvent, Qt, QTimer, pyqtSignal
from qgis.PyQt.QtWidgets import QAbstractSpinBox, QDoubleSpinBox, QHBoxLayout, QToolButton, QWidget

from ..i18n import fmt, tr

DEBOUNCE_MS = 250


def step_text(sign, step, decimals):
    return ("−" if sign < 0 else "+") + fmt(step, decimals)


class StepField(QWidget):
    valueChanged = pyqtSignal(float)

    def __init__(self, lo, hi, decimals, small, big, default, suffix="", parent=None):
        super().__init__(parent)
        self.lo, self.hi, self.decimals = lo, hi, decimals
        self.default = default
        self.spin = QDoubleSpinBox()
        self.spin.setRange(lo, hi)
        self.spin.setDecimals(decimals)
        self.spin.setSingleStep(small)
        self.spin.setKeyboardTracking(False)          # typed text applies on Enter or focus out
        self.spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.spin.setSuffix(suffix)
        self.spin.setMinimumWidth(90)
        self.spin.installEventFilter(self)
        self.buttons = {}
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        for delta in (-big, -small):
            lay.addWidget(self._button(delta))
        lay.addWidget(self.spin)
        for delta in (small, big):
            lay.addWidget(self._button(delta))
        self.button_reset = QToolButton()
        self.button_reset.setText("↺")
        self.button_reset.setToolTip(tr("step_reset", v=fmt(default, decimals) + suffix))
        self.button_reset.clicked.connect(lambda: self.setValue(self.default))
        lay.addWidget(self.button_reset)
        lay.addStretch()
        self.spin.valueChanged.connect(lambda _v: self.update_buttons())
        self.spin.valueChanged.connect(lambda v: self.valueChanged.emit(float(v)))
        self.update_buttons()

    def eventFilter(self, obj, event):
        """
        Enter applies the typed value and stops there. Without this, the key reached the
        wizard and pressed its default button (Next), jumping to the next step (found in 2.4.0).
        """
        if obj is self.spin and event.type() == QEvent.Type.KeyPress and \
                event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.spin.interpretText()
            self.spin.selectAll()
            return True
        return super().eventFilter(obj, event)

    def _button(self, delta):
        b = QToolButton()
        b.setText(step_text(delta, abs(delta), self.decimals))
        b.setToolTip(tr("step_button", d=step_text(delta, abs(delta), self.decimals)))
        b.setAutoRepeat(True)
        b.clicked.connect(lambda _=False, d=delta: self.add(d))
        self.buttons[delta] = b
        return b

    def add(self, delta):
        self.setValue(self.value() + delta)

    def value(self):
        return round(float(self.spin.value()), self.decimals)

    def setValue(self, value):
        self.spin.setValue(round(min(max(float(value), self.lo), self.hi), self.decimals))
        self.update_buttons()

    def setValueSilently(self, value):
        self.spin.blockSignals(True)
        self.setValue(value)
        self.spin.blockSignals(False)

    def set_special_text(self, text):
        """Text shown instead of the minimum value (for example 'automatic' or 'off')."""
        self.spin.setSpecialValueText(text)
        self.spin.setMinimumWidth(max(90, self.spin.fontMetrics().horizontalAdvance(text) + 24))

    def update_buttons(self):
        v = self.value()
        for delta, b in self.buttons.items():
            b.setEnabled(v > self.lo if delta < 0 else v < self.hi)
        self.button_reset.setEnabled(abs(v - self.default) > 10 ** -(self.decimals + 1))


class Debounce:
    """Calls ``callback`` once, ``DEBOUNCE_MS`` after the last ``trigger``."""

    def __init__(self, callback, ms=DEBOUNCE_MS):
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setInterval(ms)
        self.timer.timeout.connect(callback)
        self.callback = callback

    def trigger(self, *_args):
        self.timer.start()

    def flush(self):
        """Run now if a call is pending (used before leaving the page and by the tests)."""
        if self.timer.isActive():
            self.timer.stop()
            self.callback()
