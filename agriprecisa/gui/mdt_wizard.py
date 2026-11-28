# -*- coding: utf-8 -*-
"""
AgriPrecisa: step-by-step wizard for "DTM and plant height in row crops".

1. DSM, optional RGB image, working resolution and row spacing, measured on a 30 m window
   (clicks on several rows, or automatic detection drawn over the image).
2. DTM adjustment: DSM of the window, DTM preview and a profile across the rows, with
   numeric fields and step buttons (2.4.0) for the window factor, the soil tolerance, the
   slope (0 = automatic) and the furrow removal.
3. Plant mask: translucent mask over the RGB (or the DSM) of the window, with the minimum
   plant height, the transparency and a histogram of the heights (2.4.0).
4. Outputs: output folder and file prefix (2.4.0); each layer can be turned off, with its
   own path and file name.

Steps 2 and 3 show the DSM, DTM and plant height under the mouse cursor (2.4.0).

Previews use only a window of the DSM, so they stay fast on large fields. The Processing
algorithm agriprecisa:dtm_row_crops does the final work on the whole DSM.
"""

import math
import os
import traceback

import numpy as np
from qgis.PyQt.QtCore import Qt, QCoreApplication, QPointF, QRectF, pyqtSignal
from qgis.PyQt.QtGui import QColor, QImage, QPainter, QPen, QPainterPath
from qgis.PyQt.QtWidgets import (
    QDialog, QWizard, QWizardPage, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout, QLabel,
    QPushButton, QDoubleSpinBox, QSpinBox, QCheckBox, QMessageBox, QProgressDialog,
    QTextBrowser, QGroupBox, QWidget, QSizePolicy, QScrollArea, QFrame, QToolButton,
    QComboBox, QLineEdit, QDialogButtonBox, QSplitter, QApplication,
)
from qgis.core import (
    QgsSettings, QgsProject, QgsRasterLayer, QgsVectorLayer, QgsProcessingContext,
    QgsProcessingFeedback, QgsProcessingException,
)
from qgis.gui import QgsMapLayerComboBox, QgsFileWidget

from ..core import mdt_math as mm
from ..core.compat import LAYER_FILTER_RASTER
from ..i18n import tr, fmt, current_language
from .step_field import StepField, Debounce
from ..processing_provider.alg_dtm_rows import (
    style_pseudocolor, style_plant_mask, style_plant_polygons,
)

LAST_FOLDER_KEY = "AgriPrecisa/mdt_last_output_folder"
WINDOW_SIDE = 30.0            # metres, side of the preview window without zoom
ZOOM_SIDES = (30.0, 15.0, 7.5, 3.75)   # sides of the window for each zoom level (2.2.1)
DISPLAY_PIXELS = 700          # at most this many pixels across the shown window
OVERVIEW_PIXELS = 320         # longest side of the field miniature
FACTOR_RANGE = (1.0, 3.0)
TOL_RANGE = (0.02, 1.00)
SLOPE_RANGE = (0, 100)        # percent; 0 = automatic (opening) or 30 percent (slope-based filter)
FURROW_RANGE = (0.0, 1.0)     # furrow removal: sigma as a fraction of the row spacing; 0 = off
PLANT_RANGE = (0.05, 3.00)
DEFAULT_TOLERANCE = 0.25
DEFAULT_ALPHA = 50            # percent of transparency of the mask
# numeric fields of steps 2 and 3 (2.4.0): minimum, maximum, decimals, fine step, coarse step,
# recommended value (restore button), suffix
FIELDS = {
    "factor": (FACTOR_RANGE[0], FACTOR_RANGE[1], 1, 0.1, 0.5, mm.DEFAULT_FACTOR, " x"),
    "tol": (TOL_RANGE[0], TOL_RANGE[1], 2, 0.01, 0.10, DEFAULT_TOLERANCE, " m"),
    "slope": (SLOPE_RANGE[0], SLOPE_RANGE[1], 0, 1, 5, 0.0, " %"),
    "furrows": (FURROW_RANGE[0], FURROW_RANGE[1], 2, 0.01, 0.10, 0.0, " x"),
    "height": (PLANT_RANGE[0], PLANT_RANGE[1], 2, 0.01, 0.10, mm.DEFAULT_PLANT_HEIGHT, " m"),
    "alpha": (0, 90, 0, 1, 10, DEFAULT_ALPHA, " %"),
}
HIST_BINS = 60
PLANT_RGBA = (30, 200, 60)
NODATA_RGB = (225, 225, 225)
OUTPUTS = [  # key, label key, file suffix, file filter
    ("OUT_DTM", "mdt_p_out_dtm", "_MDT.tif", "GeoTIFF (*.tif *.TIF)"),
    ("OUT_HEIGHT", "mdt_p_out_height", "_Altura.tif", "GeoTIFF (*.tif *.TIF)"),
    ("OUT_MASK", "mdt_p_out_mask", "_Mascara_planta.tif", "GeoTIFF (*.tif *.TIF)"),
    ("OUT_POLYGONS", "mdt_p_out_polygons", "_Poligonos_planta.shp", "ESRI Shapefile (*.shp *.SHP)"),
]


def make_field(key):
    return StepField(*FIELDS[key])


def safe_name(name):
    """Layer name usable in a file name on any system."""
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name).strip("_") or "MDS"


def default_outputs(prefix, folder):
    """Output paths from the folder and the file prefix (the DSM name by default)."""
    base = safe_name(prefix)
    return {key: os.path.join(folder, base + suffix) if folder else ""
            for key, _label, suffix, _f in OUTPUTS}


def default_folder(last, home):
    """
    Output folder suggested in step 4 (2.4.0): the last folder used; the first time, the
    project folder. Returns (folder, text key of the hint).
    """
    if last and os.path.isdir(last):
        return last, "mdt_w4_from_last"
    if home and os.path.isdir(home):
        return home, "mdt_w4_from_project"
    return "", "mdt_w4_no_folder"


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------
def rgb_image(rgb):
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    h, w, _ = rgb.shape
    return QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()


def rgba_image(rgba):
    rgba = np.ascontiguousarray(rgba, dtype=np.uint8)
    h, w, _ = rgba.shape
    return QImage(rgba.data, w, h, 4 * w, QImage.Format.Format_RGBA8888).copy()


def gray_relief(values, valid, lohi=None):
    """Grey from low (dark) to high (light); ``lohi`` fixes the stretch (to compare images)."""
    out = np.empty(values.shape + (3,), np.uint8)
    out[:] = NODATA_RGB
    if valid.any():
        lo, hi = lohi if lohi is not None else np.percentile(values[valid], (2, 98))
        t = np.clip((values - lo) / (hi - lo if hi > lo else 1.0), 0, 1)
        g = (30 + 215 * np.nan_to_num(t)).astype(np.uint8)
        out[valid] = np.stack([g[valid]] * 3, axis=-1)
    return out


# ColorBrewer RdYlGn, 11 classes: red = low, yellow = middle, green = high (2.4.0)
RDYLGN = np.array([(165, 0, 38), (215, 48, 39), (244, 109, 67), (253, 174, 97), (254, 224, 139),
                   (255, 255, 191), (217, 239, 139), (166, 217, 106), (102, 189, 99), (26, 152, 80),
                   (0, 104, 55)], dtype=np.float64)
COLOR_GRAY, COLOR_RDYLGN = 0, 1


def color_relief(values, valid, lohi, mode=COLOR_GRAY):
    """Grey relief, or the RdYlGn ramp (red = low, green = high) with the same stretch."""
    if mode != COLOR_RDYLGN:
        return gray_relief(values, valid, lohi)
    out = np.empty(values.shape + (3,), np.uint8)
    out[:] = NODATA_RGB
    if valid.any():
        lo, hi = lohi if lohi is not None else np.percentile(values[valid], (2, 98))
        t = np.clip((np.nan_to_num(values[valid]) - lo) / (hi - lo if hi > lo else 1.0), 0, 1)
        pos = t * (len(RDYLGN) - 1)
        i = np.minimum(pos.astype(int), len(RDYLGN) - 2)
        f = (pos - i)[:, None]
        out[valid] = (RDYLGN[i] * (1 - f) + RDYLGN[i + 1] * f).round().astype(np.uint8)
    return out


def stretch_rgb(bands, valid):
    """
    uint8 RGB from 3 bands. 8-bit images keep their colours; other data types get one common
    2 to 98 percentile stretch for the three bands (a stretch per band would change the colours).
    """
    out = np.empty(bands[0].shape + (3,), np.uint8)
    out[:] = NODATA_RGB
    if not valid.any():
        return out
    stack = np.stack([b.astype("float64") for b in bands[:3]], axis=-1)
    if all(b.dtype == np.uint8 for b in bands[:3]):
        scaled = stack
    else:
        lo, hi = np.percentile(stack[valid], (2, 98))
        scaled = np.clip((stack - lo) / (hi - lo if hi > lo else 1.0), 0, 1) * 255
    out[valid] = scaled[valid].astype(np.uint8)
    return out


def display_res(native, side):
    """Pixel used to show a window of ``side`` metres: the native one, unless it is too fine."""
    return max(native, side / DISPLAY_PIXELS)


def mask_overlay(plants, valid, alpha_percent):
    """
    Plant mask over the image as a translucent fill (the outline option of 2.2.1 was removed
    in 2.4.0). Soil and no data are fully transparent.
    """
    rgba = np.zeros(plants.shape + (4,), np.uint8)
    shown = plants & valid
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = PLANT_RGBA
    rgba[..., 3] = np.where(shown, int(round(255 * (100 - alpha_percent) / 100.0)), 0)
    return rgba


# ---------------------------------------------------------------------------
# Data: DSM and RGB windows read on demand
# ---------------------------------------------------------------------------
class WindowSource:
    """Reads the field miniature and windows of the DSM (and of the RGB, if any) with GDAL."""

    def __init__(self, dsm_layer, rgb_layer, zero_nodata):
        from osgeo import gdal
        self.dsm = gdal.Open(dsm_layer.source())
        if self.dsm is None:
            raise QgsProcessingException(tr("mdt_err_open"))
        self.rgb = gdal.Open(rgb_layer.source()) if rgb_layer is not None else None
        self.wkt = self.dsm.GetProjection()
        self.zero = zero_nodata
        nd = self.dsm.GetRasterBand(1).GetNoDataValue()
        self.nd = 0 if nd is None and zero_nodata else nd
        gt = self.dsm.GetGeoTransform()
        self.native = abs(gt[1])
        xmin, ymax = gt[0], gt[3]
        self.extent = (xmin, ymax + self.dsm.RasterYSize * gt[5], xmin + self.dsm.RasterXSize * gt[1], ymax)
        self._overview = None

    def _clean(self, arr):
        arr = arr.astype("float64")
        arr[arr == -9999] = np.nan
        if self.zero:
            arr[arr == 0] = np.nan
        return arr

    def overview(self):
        """(rgb uint8 of the DSM in grey, extent, centre of the data); computed once."""
        if self._overview is not None:
            return self._overview
        from osgeo import gdal
        xmin, ymin, xmax, ymax = self.extent
        step = max(xmax - xmin, ymax - ymin) / OVERVIEW_PIXELS
        ds = gdal.Warp("", self.dsm, format="MEM", xRes=step, yRes=step, resampleAlg="average",
                       srcNodata=self.nd, dstNodata=-9999)
        arr = self._clean(ds.GetRasterBand(1).ReadAsArray())
        valid = np.isfinite(arr)
        # 2.4.0: values kept for the whole-field DTM of step 2; the lowest value of each
        # miniature pixel keeps the soil seen between the plants
        g0 = ds.GetGeoTransform()
        bounds = (g0[0], g0[3] + arr.shape[0] * g0[5], g0[0] + arr.shape[1] * g0[1], g0[3])
        low = gdal.Warp("", self.dsm, format="MEM", width=arr.shape[1], height=arr.shape[0],
                        outputBounds=bounds, resampleAlg="min", srcNodata=self.nd, dstNodata=-9999)
        self.field_mean = arr
        self.field_low = self._clean(low.GetRasterBand(1).ReadAsArray())
        self.field_pixel = step
        gt = ds.GetGeoTransform()
        ext = (gt[0], gt[3] + arr.shape[0] * gt[5], gt[0] + arr.shape[1] * gt[1], gt[3])
        if valid.any():
            r, c = np.argwhere(valid).mean(axis=0)
            centre = (gt[0] + (c + 0.5) * gt[1], gt[3] + (r + 0.5) * gt[5])
        else:
            centre = ((ext[0] + ext[2]) / 2, (ext[1] + ext[3]) / 2)
        self._overview = (gray_relief(arr, valid), ext, centre)
        return self._overview

    def dsm_window(self, bounds, res, resample="min"):
        """DSM (NaN = no data) over bounds (xmin, ymin, xmax, ymax) at ``res``."""
        from osgeo import gdal
        ds = gdal.Warp("", self.dsm, format="MEM", xRes=res, yRes=res, resampleAlg=resample,
                       srcNodata=self.nd, dstNodata=-9999, outputBounds=bounds)
        return self._clean(ds.GetRasterBand(1).ReadAsArray())

    def background(self, bounds, width, height):
        """RGB image of the window (the RGB layer, or the DSM in grey when there is none)."""
        from osgeo import gdal
        if self.rgb is not None:
            ds = gdal.Warp("", self.rgb, format="MEM", width=width, height=height,
                           outputBounds=bounds, dstSRS=self.wkt, resampleAlg="average")
            n = ds.RasterCount
            bands = [ds.GetRasterBand(min(i, n)).ReadAsArray() for i in (1, 2, 3)]
            valid = np.ones(bands[0].shape, bool)
            if n >= 4:                                   # alpha band
                valid = ds.GetRasterBand(4).ReadAsArray() > 0
            nd = ds.GetRasterBand(1).GetNoDataValue()
            if nd is not None:
                valid &= bands[0] != nd
            return stretch_rgb(bands, valid)
        ds = gdal.Warp("", self.dsm, format="MEM", width=width, height=height, outputBounds=bounds,
                       resampleAlg="average", srcNodata=self.nd, dstNodata=-9999)
        arr = self._clean(ds.GetRasterBand(1).ReadAsArray())
        return gray_relief(arr, np.isfinite(arr))


def window_bounds(centre, side=WINDOW_SIDE, margin=0.0):
    cx, cy = centre
    h = side / 2 + margin
    return (cx - h, cy - h, cx + h, cy + h)


class Preview:
    """DTM of the current window with the current settings (cached per window and settings)."""

    def __init__(self):
        self.key = None
        self.dsm_key = None

    def compute(self, wizard):
        w = wizard
        dsm_key = (w.centre, w.resolution, w.spacing, id(w.source), w.window_side)
        if dsm_key != self.dsm_key:
            self.dsm_key = dsm_key
            # regression 2.2.1: the margin and the window are whole pixels, so the cropped
            # preview has exactly side / resolution pixels and lines up with the image
            res = w.resolution
            self.margin_px = int(math.ceil((w.spacing * FACTOR_RANGE[1] / 2) / res)) + 1
            n = max(int(round(w.window_side / res)), 1)
            half = n * res / 2 + self.margin_px * res
            cx, cy = w.centre
            self.dsm = w.source.dsm_window((cx - half, cy - half, cx + half, cy + half), res)
            self.opening_key = None
            self.key = None
        key = (dsm_key, w.method, w.factor, w.tolerance, w.slope, w.furrows)
        if key == self.key:
            return self
        self.key = key
        valid = np.isfinite(self.dsm)
        window = max(mm.window_pixels(w.spacing, w.factor, w.resolution), 3)
        opening = None
        if w.method == mm.METHOD_OPENING:
            if self.opening_key != (dsm_key, w.factor):
                self.opening_key = (dsm_key, w.factor)
                self.opening = mm.ground_surface(self.dsm, valid, window)
            opening = self.opening
        soil, self.slope_used, _op = mm.classify_ground(self.dsm, valid, w.resolution, window, w.tolerance,
                                                        w.slope, w.method, opening=opening)
        filled = mm.fill_nearest(np.where(soil, self.dsm, np.nan))
        dtm = mm.smooth_dtm(filled, self.dsm, valid, window)
        dtm, height = mm.apply_furrows(dtm, self.dsm, valid, w.resolution, w.spacing, w.furrows)
        m = self.margin_px
        crop = (slice(m, -m or None), slice(m, -m or None))
        self.window_px = window
        self.c_dsm, self.c_dtm = self.dsm[crop], dtm[crop]
        self.c_valid, self.c_soil = valid[crop], soil[crop]
        self.c_height = height[crop]
        self.soil_pct = mm.soil_percent(self.c_soil, self.c_valid)
        return self

    def field(self, wizard):
        """
        Approximate DTM of the whole field with the current settings (2.4.0), computed on the
        miniature pixels (about 320 across), so it follows each change in well under a second.
        The window keeps at least 3 pixels; at this coarse pixel it is only a preview.
        """
        w = wizard
        src = w.source
        if src is None or getattr(src, "field_low", None) is None:
            return None
        key = (id(src), w.spacing, w.method, w.factor, w.tolerance, w.slope, w.furrows)
        if key == getattr(self, "field_key", None):
            return self.field_dtm
        self.field_key = key
        dsm, pixel = src.field_low, src.field_pixel
        valid = np.isfinite(dsm)
        if valid.sum() < 9:
            self.field_dtm = np.full(dsm.shape, np.nan)
            return self.field_dtm
        window = max(mm.window_pixels(w.spacing, w.factor, pixel), 3)
        soil, _s, _o = mm.classify_ground(dsm, valid, pixel, window, w.tolerance, w.slope, w.method)
        filled = mm.fill_nearest(np.where(soil, dsm, np.nan))
        dtm = mm.smooth_dtm(filled, dsm, valid, window)
        dtm, _h = mm.apply_furrows(dtm, dsm, valid, pixel, w.spacing, w.furrows)
        self.field_dtm = np.where(valid, dtm, np.nan)
        return self.field_dtm


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------
class ImageView(QWidget):
    """Image scaled to fit (aspect kept), optional overlay on the same rectangle, title above."""

    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        self.image = None
        self.overlay = None
        self.setMinimumSize(160, 160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_image(self, image, overlay=None):
        self.image, self.overlay = image, overlay
        self.update()

    def image_rect(self):
        top = self.fontMetrics().height() + 4
        if self.image is None:
            return QRectF(0, top, self.width(), max(self.height() - top, 1))
        w, h = self.image.width(), self.image.height()
        scale = min(self.width() / w, (self.height() - top) / h)
        dw, dh = w * scale, h * scale
        return QRectF((self.width() - dw) / 2, top + (self.height() - top - dh) / 2, dw, dh)

    def paintEvent(self, event):
        p = QPainter(self)
        fm = self.fontMetrics()                 # long titles end in "..." instead of being cut
        p.drawText(0, fm.ascent(), fm.elidedText(self.title, Qt.TextElideMode.ElideRight, self.width()))
        if self.image is not None:
            r = self.image_rect()
            p.drawImage(r, self.image)
            if self.overlay is not None:
                p.drawImage(r, self.overlay)
        self.paint_extra(p)
        p.end()

    def paint_extra(self, painter):
        pass


class MapView(ImageView):
    """
    ImageView in map coordinates: ``extent`` maps the image. A click emits its map
    coordinates; a drag emits the map offset (pan); the mouse wheel emits +1 or -1 (zoom).
    """

    clicked = pyqtSignal(float, float)
    panned = pyqtSignal(float, float)
    wheeled = pyqtSignal(int)
    hovered = pyqtSignal(float, float)      # map coordinates under the cursor (2.4.0)
    left = pyqtSignal()
    DRAG_PIXELS = 5

    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.extent = None
        self._press = None
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setMouseTracking(True)

    def to_widget(self, x, y):
        r = self.image_rect()
        xmin, ymin, xmax, ymax = self.extent
        return QPointF(r.left() + (x - xmin) / (xmax - xmin) * r.width(),
                       r.top() + (ymax - y) / (ymax - ymin) * r.height())

    @staticmethod
    def _pos(event):
        return event.position() if hasattr(event, "position") else event.localPos()

    def to_map(self, pos):
        r = self.image_rect()
        xmin, ymin, xmax, ymax = self.extent
        return (xmin + (pos.x() - r.left()) / r.width() * (xmax - xmin),
                ymax - (pos.y() - r.top()) / r.height() * (ymax - ymin))

    def mousePressEvent(self, event):
        if self.image is None or self.extent is None:
            return
        pos = self._pos(event)
        self._press = QPointF(pos) if self.image_rect().contains(pos) else None

    def mouseMoveEvent(self, event):
        if self._press is not None:
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return
        if self.image is None or self.extent is None:
            return
        pos = self._pos(event)
        if self.image_rect().contains(pos):
            self.hovered.emit(*self.to_map(pos))
        else:
            self.left.emit()

    def leaveEvent(self, event):
        self.left.emit()
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event):
        start, self._press = self._press, None
        self.setCursor(Qt.CursorShape.CrossCursor)
        if start is None or self.extent is None:
            return
        end = self._pos(event)
        if (end - start).manhattanLength() <= self.DRAG_PIXELS:
            self.clicked.emit(*self.to_map(start))
        else:
            (x0, y0), (x1, y1) = self.to_map(start), self.to_map(end)
            self.panned.emit(x1 - x0, y1 - y0)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta:
            self.wheeled.emit(1 if delta > 0 else -1)


class OverviewMap(MapView):
    """Miniature of the whole DSM with the window as a red square."""

    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.window = None
        self.setMinimumSize(140, 140)

    def paint_extra(self, p):
        if self.image is None or self.extent is None or self.window is None:
            return
        p.setPen(QPen(QColor(220, 30, 30), 2))
        a = self.to_widget(self.window[0], self.window[3])
        b = self.to_widget(self.window[2], self.window[1])
        p.drawRect(QRectF(a, b))


class MeasureView(MapView):
    """Window image where two clicks measure a distance; detected rows drawn as lines."""

    measured = pyqtSignal(float)

    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.points = []
        self.rows = []          # [((x0, y0), (x1, y1))] in map coordinates
        self.clicked.connect(self.add_point)

    def clear(self):
        self.points, self.rows = [], []
        self.update()

    def add_point(self, x, y):
        if len(self.points) >= 2:
            self.points = []
        self.points.append((x, y))
        self.update()
        if len(self.points) == 2:
            (x0, y0), (x1, y1) = self.points
            self.measured.emit(math.hypot(x1 - x0, y1 - y0))

    def paint_extra(self, p):
        if self.image is None or self.extent is None:
            return
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setClipRect(self.image_rect())
        p.setPen(QPen(QColor(255, 200, 0), 1.5, Qt.PenStyle.DashLine))
        for a, b in self.rows:
            p.drawLine(self.to_widget(*a), self.to_widget(*b))
        p.setPen(QPen(QColor(230, 20, 20), 2))
        pts = [self.to_widget(x, y) for x, y in self.points]
        if len(pts) == 2:
            p.drawLine(pts[0], pts[1])
        for q in pts:
            p.drawEllipse(q, 4, 4)


class ProfileView(QWidget):
    """DSM and DTM along a line across the rows: shows how the DTM passes under the plants."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dsm = self.dtm = None
        self.setMinimumHeight(110)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

    def set_profile(self, distance, dsm, dtm):
        self.distance, self.dsm, self.dtm = distance, dsm, dtm
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fm = self.fontMetrics()
        p.drawText(0, fm.ascent(), tr("mdt_w2_profile"))
        ok = None if self.dsm is None else np.isfinite(self.dsm) & np.isfinite(self.dtm)
        if ok is None or ok.sum() < 2:
            p.end()
            return
        top, left, bottom = fm.height() + 4, 46, self.height() - fm.height() - 4
        right = self.width() - 8
        lo = float(np.nanmin(self.dtm[ok])) - 0.1
        hi = float(np.nanmax(self.dsm[ok])) + 0.1
        d = self.distance

        def pt(i, v):
            return QPointF(left + (d[i] - d[0]) / (d[-1] - d[0]) * (right - left),
                           bottom - (v - lo) / (hi - lo) * (bottom - top))

        p.setPen(QPen(QColor(150, 150, 150), 1))
        p.drawLine(QPointF(left, bottom), QPointF(right, bottom))
        p.drawText(0, int(top + fm.ascent()), fmt(hi, 1))
        p.drawText(0, int(bottom), fmt(lo, 1))
        length = f"{fmt(d[-1] - d[0], 0)} m"
        p.drawText(int(right - fm.horizontalAdvance(length)), int(self.height() - 2), length)
        x = left + 10
        for values, color, label in ((self.dsm, QColor(40, 120, 40), tr("mdt_w2_profile_dsm")),
                                     (self.dtm, QColor(150, 90, 40), tr("mdt_w2_profile_dtm"))):
            path = QPainterPath()
            started = False
            for i in range(len(values)):
                if not ok[i]:
                    started = False
                    continue
                q = pt(i, values[i])
                if started:
                    path.lineTo(q)
                else:
                    path.moveTo(q)
                    started = True
            p.setPen(QPen(color, 2))
            p.drawPath(path)
            p.drawLine(QPointF(x, top + 6), QPointF(x + 18, top + 6))
            p.drawText(int(x + 22), int(top + 6 + fm.ascent() / 2), label)
            x += 40 + fm.horizontalAdvance(label)
        p.end()


class HeightHistogram(QWidget):
    """
    Histogram of the plant heights in the window (2.4.0). Bars below the minimum height are
    grey (soil in the mask), the others green (plant); the red line is the minimum height.
    A click on the chart sets the minimum height there.
    """

    clicked = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.counts = self.edges = None
        self.threshold = 0.0
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tr("mdt_w3_hist_tip"))

    def set_data(self, heights, threshold):
        self.threshold = threshold
        heights = heights[np.isfinite(heights)]
        if heights.size < 10:
            self.counts = self.edges = None
        else:
            top = max(float(np.percentile(heights, 99.5)), threshold * 1.2, 0.2)
            self.counts, self.edges = np.histogram(np.clip(heights, 0.0, top), HIST_BINS, (0.0, top))
        self.update()

    def _frame(self):
        fm = self.fontMetrics()
        return fm.height() + 4, 8, self.height() - fm.height() - 4, self.width() - 8

    def _x(self, value):
        top, left, bottom, right = self._frame()
        e0, e1 = float(self.edges[0]), float(self.edges[-1])
        return left + (value - e0) / (e1 - e0) * (right - left)

    def paintEvent(self, event):
        p = QPainter(self)
        fm = self.fontMetrics()
        p.drawText(0, fm.ascent(), tr("mdt_w3_hist_title"))
        if self.counts is None:
            p.end()
            return
        top, left, bottom, right = self._frame()
        peak = max(int(self.counts.max()), 1)
        for i, c in enumerate(self.counts):
            x0, x1 = self._x(self.edges[i]), self._x(self.edges[i + 1])
            h = (bottom - top) * c / peak
            plant = self.edges[i] >= self.threshold - 1e-9
            p.fillRect(QRectF(x0, bottom - h, max(x1 - x0 - 1, 1), h),
                       QColor(*PLANT_RGBA) if plant else QColor(160, 140, 110))
        p.setPen(QPen(QColor(150, 150, 150), 1))
        p.drawLine(QPointF(left, bottom), QPointF(right, bottom))
        p.drawText(int(left), int(self.height() - 2), "0 m")
        end = f"{fmt(float(self.edges[-1]), 2)} m"
        p.drawText(int(right - fm.horizontalAdvance(end)), int(self.height() - 2), end)
        xt = self._x(self.threshold)
        p.setPen(QPen(QColor(220, 30, 30), 2))
        p.drawLine(QPointF(xt, top), QPointF(xt, bottom))
        label = tr("mdt_w3_hist_line", h=fmt(self.threshold, 2))
        tx = xt + 4 if xt + 4 + fm.horizontalAdvance(label) < right else xt - 4 - fm.horizontalAdvance(label)
        p.drawText(int(tx), int(top + fm.ascent()), label)
        p.end()

    def mouseReleaseEvent(self, event):
        if self.counts is None:
            return
        pos = MapView._pos(event)
        top, left, bottom, right = self._frame()
        e0, e1 = float(self.edges[0]), float(self.edges[-1])
        self.clicked.emit(e0 + (min(max(pos.x(), left), right) - left) / (right - left) * (e1 - e0))


def point_values(pv, extent, x, y):
    """DSM, DTM and plant height of the preview pixel under map point (x, y), or None (2.4.0)."""
    if pv is None or extent is None or getattr(pv, "c_dsm", None) is None:
        return None
    xmin, ymin, xmax, ymax = extent
    n_r, n_c = pv.c_dsm.shape
    col = int((x - xmin) / (xmax - xmin) * n_c)
    row = int((ymax - y) / (ymax - ymin) * n_r)
    if not (0 <= row < n_r and 0 <= col < n_c) or not pv.c_valid[row, col]:
        return None
    return float(pv.c_dsm[row, col]), float(pv.c_dtm[row, col]), float(pv.c_height[row, col])


def cursor_samples():
    return [tr("mdt_w_cursor_hint")] + sample_texts(
        "mdt_w_cursor", extra=("", " " + tr("mdt_w_cursor_plant"), " " + tr("mdt_w_cursor_soil")))


def suggest_samples():
    extra = ("", "<br>" + tr("mdt_w2_suggest_stripes", r="88"))
    return ([tr("mdt_w2_suggest_hint"), tr("mdt_w2_suggest_fail")] +
            [tr("mdt_w2_suggested", tol="8,88", level="8,888", noise="8,888", f="8,8", fmin="8,8",
                furrows=tr(k, relief="88,8")) + e
             for k in ("mdt_w2_suggest_furrows_on", "mdt_w2_suggest_furrows_off") for e in extra])


def suggest_text(sug):
    text = tr("mdt_w2_suggested", tol=fmt(sug["tolerance"], 2), level=fmt(sug["level"], 3),
              noise=fmt(sug["noise"], 3), f=fmt(sug["factor"], 1), fmin=fmt(sug["smallest_factor"], 1),
              furrows=tr("mdt_w2_suggest_furrows_on" if sug["furrows"] > 0 else "mdt_w2_suggest_furrows_off",
                         relief=fmt(100 * sug["furrow_relief"], 1)))
    if not sug["stripes_ok"]:
        text += "<br>" + tr("mdt_w2_suggest_stripes", r=fmt(100 * sug["stripe_ratio"], 0))
    return text


def cursor_text(values, plant_height=None):
    if values is None:
        return tr("mdt_w_cursor_hint")
    dsm, dtm, h = values
    text = tr("mdt_w_cursor", dsm=fmt(dsm, 2), dtm=fmt(dtm, 2), h=fmt(h, 2))
    if plant_height is not None:
        text += " " + tr("mdt_w_cursor_plant" if h >= plant_height else "mdt_w_cursor_soil")
    return text


class ZoomBar(QWidget):
    """Zoom buttons (+ and -) with the current window side (2.2.1)."""

    zoom = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.button_out = QToolButton()
        self.button_out.setText("\u2212")
        self.button_out.setToolTip(tr("mdt_w_zoom_out"))
        self.button_in = QToolButton()
        self.button_in.setText("+")
        self.button_in.setToolTip(tr("mdt_w_zoom_in"))
        self.label = QLabel()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(QLabel(tr("mdt_w_zoom")))
        lay.addWidget(self.button_out)
        lay.addWidget(self.button_in)
        lay.addWidget(self.label)
        lay.addStretch()
        self.button_in.clicked.connect(lambda: self.zoom.emit(1))
        self.button_out.clicked.connect(lambda: self.zoom.emit(-1))

    def set_level(self, level):
        self.button_out.setEnabled(level > 0)
        self.button_in.setEnabled(level < len(ZOOM_SIDES) - 1)
        self.label.setText(tr("mdt_w_zoom_side", side=fmt(ZOOM_SIDES[level], 2 if level == 3 else 1 if level == 2 else 0)))


class ZoomMixin:
    """Zoom (buttons and wheel) and pan (drag) shared by steps 1 to 3 (2.2.1)."""

    def connect_zoom(self, views):
        self.zoom_bar.zoom.connect(self.on_zoom)
        for v in views:
            v.wheeled.connect(self.on_zoom)
            v.panned.connect(self.on_pan)

    def on_zoom(self, delta):
        w = self.wizard()
        level = min(max(w.zoom + delta, 0), len(ZOOM_SIDES) - 1)
        self.zoom_bar.set_level(level)
        if level != w.zoom and w.source is not None:
            w.zoom = level
            self.move_window(*w.centre)

    def on_pan(self, dx, dy):
        w = self.wizard()
        if w.source is not None:
            self.move_window(w.centre[0] - dx, w.centre[1] - dy)


def wrap_label(text=""):
    lab = QLabel(text)
    lab.setWordWrap(True)
    lab.setTextFormat(Qt.TextFormat.RichText)
    return lab


def scrollable(page, layout):
    """
    Put the page content in a scroll area. Regression 2.2.0: the content imposed a large
    minimum height, so on a small or second monitor the wizard could not shrink and the
    Back, Next and Cancel buttons were pushed off the window.
    """
    inner = QWidget()
    inner.setLayout(layout)
    area = QScrollArea()
    area.setWidget(inner)
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.addWidget(area)
    page.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    page.scroll_area = area
    return area


def sample_texts(*keys, extra=("",)):
    """
    Every text a label can show, with long sample numbers in the placeholders, so the label
    can reserve the height of the longest one (2.4.0).
    """
    import string
    out = []
    for key in keys:
        names = {f for _, f, _, _ in string.Formatter().parse(tr(key)) if f}
        base = tr(key, **{n: "8.888,88" for n in names})
        out += [base + e for e in extra]
    return out


class StableLabel(QLabel):
    """
    Explanation that changes with the values (2.4.0). Its height is the height of the
    longest text it can show, at the current width, so the options below it never move up
    or down when a three-line text becomes a two-line one.
    """

    def __init__(self, candidates=(), text=""):
        super().__init__(text)
        self.setWordWrap(True)
        self.setTextFormat(Qt.TextFormat.RichText)
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.candidates = list(candidates)
        self._cache = {}
        self._probe = QLabel()
        self._probe.setWordWrap(True)
        self._probe.setTextFormat(Qt.TextFormat.RichText)
        self._width = None

    def heightForWidth(self, width):
        return max(super().heightForWidth(width), self.reserved_height(width))

    def reserved_height(self, width):
        key = (width, self.text())
        if key in self._cache:
            return self._cache[key]
        self._probe.setFont(self.font())
        heights = [0]
        for text in self.candidates + [self.text()]:
            self._probe.setText(text)
            heights.append(self._probe.heightForWidth(width))
        self._cache[key] = max(heights)
        return self._cache[key]

    def fit(self):
        width = self.contentsRect().width()
        if width < 40:
            return
        self._width = width
        h = self.reserved_height(width)
        if h > 0 and h != self.minimumHeight():
            self.setMinimumHeight(h)

    def setText(self, text):
        super().setText(text)
        if text not in self.candidates:          # unexpected longer text: grow, never shrink
            h = self.reserved_height(self._width) if self._width else 0
            if h > self.minimumHeight():
                self.setMinimumHeight(h)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.contentsRect().width() != self._width:
            self.fit()


def _scroll(layout):
    inner = QWidget()
    inner.setLayout(layout)
    area = QScrollArea()
    area.setWidget(inner)
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    return area


def split_visual(page, visual, panel):
    """
    Steps 2 and 3 (2.4.0): the drawings (miniatures, window, profile, histogram) stay on the
    left and the adjustment fields with their explanations go to a panel on the right, with
    its own scroll bar, so scrolling through the options never hides the images being
    adjusted. The sides are in a splitter and can be resized. The left side scrolls only
    when the window is very small (keeps regression 2.2.0 of ``scrollable`` fixed).
    """
    left, right = _scroll(visual), _scroll(panel)
    # every widget of the panel keeps its own height: free space goes to the stretch at the
    # end, never into the rows, so nothing moves when a text above changes
    for child in right.widget().findChildren(QWidget):
        if isinstance(child, (QLabel, StepField, QGroupBox, QPushButton, QComboBox)):
            sp = child.sizePolicy()
            sp.setVerticalPolicy(QSizePolicy.Policy.Fixed)
            child.setSizePolicy(sp)
    right.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    # the scroll bar is always there: if it came and went, the panel would change width, the
    # texts would wrap again and the options would move
    right.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
    right.setMinimumWidth(right.widget().minimumSizeHint().width() + 24)
    splitter = QSplitter(Qt.Orientation.Horizontal)
    splitter.addWidget(left)
    splitter.addWidget(right)
    splitter.setChildrenCollapsible(False)
    splitter.setStretchFactor(0, 3)
    splitter.setStretchFactor(1, 2)
    splitter.setSizes([700, 420])
    outer = QVBoxLayout(page)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.addWidget(splitter)
    page.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    page.scroll_area, page.visual_area, page.splitter = right, left, splitter
    return splitter


def click_hint():
    return wrap_label(tr("mdt_w_click_overview"))


def show_overview(view, wizard):
    img, ext, _c = wizard.source.overview()
    view.extent = ext
    view.set_image(rgb_image(img))


# ---------------------------------------------------------------------------
# Step 1: DSM, RGB, resolution and row spacing
# ---------------------------------------------------------------------------
class DsmPage(ZoomMixin, QWizardPage):
    help_key = "mdt_help_page1"

    def __init__(self):
        super().__init__()
        self.setTitle(tr("mdt_w1_title"))
        self.setSubTitle(tr("mdt_w1_subtitle"))
        self.combo_dsm = QgsMapLayerComboBox()
        self.combo_dsm.setFilters(LAYER_FILTER_RASTER)
        self.combo_rgb = QgsMapLayerComboBox()
        self.combo_rgb.setFilters(LAYER_FILTER_RASTER)
        self.combo_rgb.setAllowEmptyLayer(True)
        self.combo_rgb.setLayer(None)
        self.spin_res = QDoubleSpinBox()
        self.spin_res.setRange(0.005, 5.0)
        self.spin_res.setDecimals(3)
        self.spin_res.setSingleStep(0.01)
        self.spin_res.setSuffix(" m")
        self.check_zero = QCheckBox(tr("mdt_p_zero"))
        self.check_zero.setChecked(True)
        self.spin_spacing = QDoubleSpinBox()
        self.spin_spacing.setRange(0.0, 20.0)
        self.spin_spacing.setDecimals(2)
        self.spin_spacing.setSingleStep(0.05)
        self.spin_spacing.setSuffix(" m")
        self.spin_spacing.setSpecialValueText(tr("mdt_w1_not_measured"))
        self.spin_n = QSpinBox()
        self.spin_n.setRange(1, 50)
        self.spin_n.setValue(5)
        self.button_detect = QPushButton(tr("mdt_w1_detect"))
        self.button_clear = QPushButton(tr("mdt_w1_clear"))
        self.label_measure = wrap_label(tr("mdt_w1_measure_hint"))
        self.label_info = wrap_label()
        self.overview = OverviewMap(tr("mdt_w1_overview"))
        self.view = MeasureView(tr("mdt_w1_view"))
        self.view.setMinimumSize(240, 240)
        self.zoom_bar = ZoomBar()

        form = QFormLayout()
        form.addRow(tr("mdt_w1_dsm"), self.combo_dsm)
        form.addRow(tr("mdt_w1_rgb"), self.combo_rgb)
        form.addRow(tr("mdt_w1_res"), self.spin_res)
        form.addRow("", self.check_zero)
        form.addRow(tr("mdt_w1_spacing"), self.spin_spacing)
        box = QGroupBox(tr("mdt_w1_measure_box"))
        g = QGridLayout(box)
        g.addWidget(QLabel(tr("mdt_w1_n")), 0, 0)
        g.addWidget(self.spin_n, 0, 1)
        g.addWidget(self.button_detect, 1, 0)
        g.addWidget(self.button_clear, 1, 1)
        g.addWidget(self.label_measure, 2, 0, 1, 2)
        left = QVBoxLayout()
        left.addLayout(form)
        left.addWidget(box)
        left.addWidget(self.label_info)
        left.addWidget(self.overview, 1)
        left.addWidget(click_hint())
        right = QVBoxLayout()
        right.addWidget(self.zoom_bar)
        right.addWidget(self.view, 1)
        row = QHBoxLayout()
        row.addLayout(left, 2)
        row.addLayout(right, 3)
        scrollable(self, row)
        self.connect_zoom([self.view])

        self.combo_dsm.layerChanged.connect(self.on_dsm)
        self.combo_rgb.layerChanged.connect(self.on_rgb)
        self.check_zero.toggled.connect(self.on_dsm)
        self.spin_res.valueChanged.connect(self.update_info)
        self.spin_spacing.valueChanged.connect(self.update_info)
        self.spin_n.valueChanged.connect(self.on_n)
        self.view.measured.connect(self.on_measured)
        self.overview.clicked.connect(self.move_window)
        self.button_detect.clicked.connect(self.detect)
        self.button_clear.clicked.connect(self.clear_measure)
        self.distance = None

    def initializePage(self):
        self.zoom_bar.set_level(self.wizard().zoom)
        if self.wizard().source is None:
            self.on_dsm()

    # ---- data
    def on_dsm(self, *_args):
        w = self.wizard()
        if w is None:
            return
        layer = self.combo_dsm.currentLayer()
        self.view.clear()
        self.distance = None
        w.row_theta = None
        if layer is None or layer.crs().isGeographic():
            w.source = None
            self.overview.set_image(None)
            self.view.set_image(None)
            self.update_info()
            return
        self.spin_res.blockSignals(True)
        self.spin_res.setValue(round(layer.rasterUnitsPerPixelX(), 3))
        self.spin_res.blockSignals(False)
        try:
            w.source = WindowSource(layer, self.combo_rgb.currentLayer(), self.check_zero.isChecked())
        except QgsProcessingException as e:
            w.source = None
            self.label_info.setText(str(e))
            return
        show_overview(self.overview, w)
        self.move_window(*w.source.overview()[2])

    def on_rgb(self, *_args):
        w = self.wizard()
        if w is None or w.source is None:
            return
        centre = w.centre
        w.source = WindowSource(self.combo_dsm.currentLayer(), self.combo_rgb.currentLayer(),
                                self.check_zero.isChecked())
        show_overview(self.overview, w)
        self.move_window(*centre)

    def move_window(self, x, y):
        w = self.wizard()
        if w.source is None:
            return
        w.centre = (x, y)
        bounds = window_bounds(w.centre, w.window_side)
        self.overview.window = bounds
        self.overview.update()
        n = int(round(w.window_side / display_res(w.source.native, w.window_side)))
        self.view.extent = bounds
        self.view.clear()
        self.distance = None
        self.view.set_image(rgb_image(w.source.background(bounds, n, n)))
        self.update_info()

    # ---- measuring
    def on_measured(self, distance):
        self.distance = distance
        self.on_n()

    def on_n(self, *_args):
        if self.distance is None:
            return
        n = self.spin_n.value()
        self.spin_spacing.setValue(round(self.distance / n, 2))
        self.label_measure.setText(tr("mdt_w1_measured", d=fmt(self.distance, 2), n=n,
                                      s=fmt(self.distance / n, 2)))

    def clear_measure(self):
        self.distance = None
        self.view.clear()
        self.label_measure.setText(tr("mdt_w1_measure_hint"))

    def detect(self):
        w = self.wizard()
        if w.source is None:
            return
        res = max(w.source.native, 0.05)
        bounds = window_bounds(w.centre, WINDOW_SIDE)     # 30 m: several rows, whatever the zoom
        dsm = w.source.dsm_window(bounds, res, resample="average")
        gt = (bounds[0], res, 0.0, bounds[3], 0.0, -res)
        spacing, theta, score, phi = mm.detect_spacing(dsm, np.isfinite(dsm), gt)
        if spacing is None or score < 0.05:
            self.label_measure.setText(tr("mdt_w1_detect_fail"))
            return
        w.row_theta = theta
        self.distance = None
        self.view.points = []
        self.spin_spacing.setValue(round(spacing, 2))
        # row centres: u = phi + k s, with x' = x - xmin and y' = y - ymax (local coordinates)
        c, s = math.cos(theta), math.sin(theta)
        side = bounds[2] - bounds[0]
        lines = []
        for k in range(-int(2 * side / spacing) - 2, int(2 * side / spacing) + 3):
            u = phi + k * spacing
            pts = []
            for v in (-2 * side, 2 * side):          # along the row: direction (-sin, cos)
                pts.append((bounds[0] + u * c - v * s, bounds[3] + u * s + v * c))
            lines.append(tuple(pts))
        self.view.rows = lines
        self.view.update()
        az = round(math.degrees(math.atan2(-s, c))) % 180       # 179.6 shows as 0, not 180
        self.label_measure.setText(tr("mdt_w1_detected", s=fmt(spacing, 2), az=fmt(az, 0)))

    # ---- texts and validation
    def update_info(self, *_args):
        layer = self.combo_dsm.currentLayer()
        if layer is None:
            self.label_info.setText(tr("mdt_w1_no_dsm"))
            return
        crs = layer.crs()
        geo = crs.isGeographic()
        lines = [tr("mdt_w1_crs", crs=crs.authid() or "?",
                    ok=tr("mdt_w1_crs_bad") if geo else tr("mdt_w1_crs_ok"))]
        if not geo:
            ext = layer.extent()
            native = layer.rasterUnitsPerPixelX()
            res = self.spin_res.value()
            lines.append(tr("mdt_w1_native", native=fmt(native, 3),
                            area=fmt(ext.width() * ext.height() / 1e4, 2)))
            megapixels = ext.width() * ext.height() / (res * res) / 1e6
            lines.append(tr("mdt_w1_size", n=fmt(megapixels * 1e6, 0)))
            if megapixels > 150:
                lines.append(tr("mdt_w1_size_big"))
            spacing = self.spin_spacing.value()
            if spacing > 0:
                rec = mm.recommended_resolution(spacing)
                n = mm.window_pixels(spacing, mm.DEFAULT_FACTOR, res)
                lines.append(tr("mdt_w1_rec", rec=fmt(rec, 2), n=n, size=fmt(n * res, 2)))
                if res > rec:
                    lines.append(tr("mdt_w1_res_coarse"))
            if res < native * 0.99:
                lines.append(tr("mdt_w1_res_fine", native=fmt(native, 3)))
        self.label_info.setText("<br>".join(lines))

    def validatePage(self):
        w = self.wizard()
        layer = self.combo_dsm.currentLayer()
        if layer is None:
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_err_input"))
            return False
        if layer.crs().isGeographic():
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_err_geographic", crs=layer.crs().authid()))
            return False
        spacing, res = self.spin_spacing.value(), self.spin_res.value()
        if spacing <= 0:
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_w1_err_spacing"))
            return False
        n = mm.window_pixels(spacing, FACTOR_RANGE[1], res)
        if n < mm.MIN_WINDOW:
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr(
                "mdt_err_window", n=n, rec=fmt(mm.recommended_resolution(spacing), 2)))
            return False
        if w.source is None:
            return False
        w.dsm, w.rgb = layer, self.combo_rgb.currentLayer()
        w.spacing, w.resolution = spacing, res
        w.zero_nodata = self.check_zero.isChecked()
        return True


# ---------------------------------------------------------------------------
# Step 2: DTM adjustment
# ---------------------------------------------------------------------------
class DtmPage(ZoomMixin, QWizardPage):
    help_key = "mdt_help_page2"

    def __init__(self):
        super().__init__()
        self.setTitle(tr("mdt_w2_title"))
        self.setSubTitle(tr("mdt_w2_subtitle"))
        self.overview = OverviewMap(tr("mdt_w_overview"))
        self.overview_dtm = OverviewMap(tr("mdt_w2_overview_dtm"))       # 2.4.0
        self.combo_colors = QComboBox()
        self.combo_colors.addItem(tr("mdt_w2_colors_gray"), COLOR_GRAY)
        self.combo_colors.addItem(tr("mdt_w2_colors_rdylgn"), COLOR_RDYLGN)
        self.label_scale = StableLabel(sample_texts("mdt_w2_scale_gray", "mdt_w2_scale_rdylgn"))
        self.view_dsm = MapView(tr("mdt_w2_view_dsm"))
        self.view_dtm = MapView(tr("mdt_w2_view_dtm"))
        self.zoom_bar = ZoomBar()
        self.profile = ProfileView()
        self.fields = {k: make_field(k) for k in ("factor", "tol", "slope", "furrows")}
        self.fields["furrows"].set_special_text(tr("mdt_w2_furrows_off"))
        self.label_cursor = StableLabel(cursor_samples(), tr("mdt_w_cursor_hint"))
        self.debounce = Debounce(self.compute)
        self.button_suggest = QPushButton(tr("mdt_suggest"))
        self.button_suggest.setToolTip(tr("mdt_w2_suggest_tip"))
        self.text_suggest = StableLabel(suggest_samples(), tr("mdt_w2_suggest_hint"))
        self.combo_method = QComboBox()
        self.combo_method.addItem(tr("mdt_method_opening"), mm.METHOD_OPENING)
        self.combo_method.addItem(tr("mdt_method_slope"), mm.METHOD_SLOPE)
        self.text_method = StableLabel(sample_texts("mdt_w2_method_slope_text", "mdt_w2_method_opening_text"))
        self.texts = {
            "factor": StableLabel(sample_texts("mdt_w2_factor_low", "mdt_w2_factor_mid", "mdt_w2_factor_high")),
            "tol": StableLabel(sample_texts("mdt_w2_tol_low", "mdt_w2_tol_mid", "mdt_w2_tol_high")),
            "slope": StableLabel(sample_texts("mdt_w2_slope_filter", "mdt_w2_slope_auto", "mdt_w2_slope_manual")),
            "furrows": StableLabel(sample_texts("mdt_w2_furrows_text_off", "mdt_w2_furrows_text_low",
                                                "mdt_w2_furrows_text_mid", "mdt_w2_furrows_text_high")),
        }
        self.label_numbers = StableLabel(sample_texts(
            "mdt_w2_numbers", extra=("", "<br>" + tr("mdt_w2_warn_low"), "<br>" + tr("mdt_w2_warn_high"))))

        # whole field (top) and the window being adjusted (below), all on the left (2.4.0)
        field = QHBoxLayout()
        field.addWidget(self.overview, 2)
        field.addWidget(self.overview_dtm, 2)
        legend = QVBoxLayout()
        legend.addWidget(QLabel(tr("mdt_w2_colors")))
        legend.addWidget(self.combo_colors)
        legend.addWidget(self.label_scale)
        legend.addStretch()
        field.addLayout(legend, 1)
        pair = QHBoxLayout()
        pair.addWidget(self.view_dsm)
        pair.addWidget(self.view_dtm)
        images = QVBoxLayout()
        images.addLayout(field, 2)
        images.addWidget(self.zoom_bar)
        images.addLayout(pair, 3)
        images.addWidget(self.label_cursor)
        box = QGroupBox(tr("mdt_w2_controls"))
        g = QVBoxLayout(box)                       # name, field and explanation stacked (2.4.0)
        g.addWidget(QLabel(tr("mdt_w2_method")))
        g.addWidget(self.combo_method)
        g.addWidget(self.text_method)
        for key in ("factor", "tol", "slope", "furrows"):
            g.addSpacing(6)
            g.addWidget(QLabel("<b>" + tr(f"mdt_w2_{key}") + "</b>"))
            g.addWidget(self.fields[key])
            g.addWidget(self.texts[key])
        # last, so the room kept for its longest text never pushes the options down
        g.addSpacing(10)
        g.addWidget(self.button_suggest)
        g.addWidget(self.text_suggest)
        visual = QVBoxLayout()
        visual.addLayout(images, 3)
        visual.addWidget(self.profile, 1)
        visual.addWidget(self.label_numbers)
        panel = QVBoxLayout()
        panel.addWidget(click_hint())
        panel.addWidget(box)
        panel.addStretch()
        split_visual(self, visual, panel)
        self.connect_zoom([self.view_dsm, self.view_dtm])
        self.overview.clicked.connect(self.move_window)
        self.overview_dtm.clicked.connect(self.move_window)
        self.overview_dtm.wheeled.connect(self.on_zoom)
        self.combo_colors.currentIndexChanged.connect(self.update_field)
        self.button_suggest.clicked.connect(self.suggest)
        for field in self.fields.values():
            field.valueChanged.connect(self.debounce.trigger)
        self.combo_method.currentIndexChanged.connect(self.on_method)
        for view in (self.view_dsm, self.view_dtm):
            view.hovered.connect(self.on_hover)
            view.left.connect(lambda: self.label_cursor.setText(tr("mdt_w_cursor_hint")))

    def suggest(self):
        """
        "Suggest values" (2.4.0): tolerance from the soil noise, smallest window factor
        without rows in the DTM plus a margin, and furrow removal, measured in this window
        (see mdt_math.suggest_parameters). The slope and the method are kept.
        """
        w = self.wizard()
        self.debounce.flush()
        pv = w.preview
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            sug = mm.suggest_parameters(pv.dsm, np.isfinite(pv.dsm), w.resolution, w.spacing,
                                        w.row_theta, w.slope, w.method)
        finally:
            QApplication.restoreOverrideCursor()
        self.last_suggestion = sug
        if not sug.get("ok"):
            self.text_suggest.setText(tr("mdt_w2_suggest_fail"))
            return
        if w.row_theta is None:
            w.row_theta = sug["theta"]
        for key, value in (("factor", sug["factor"]), ("tol", sug["tolerance"]), ("furrows", sug["furrows"])):
            self.fields[key].setValueSilently(value)
        self.text_suggest.setText(suggest_text(sug))
        self.compute()

    def on_method(self, *_args):
        self.update_slope_special()
        self.compute()

    def update_slope_special(self):
        slope_method = self.combo_method.currentData() == mm.METHOD_SLOPE
        self.fields["slope"].set_special_text(tr("mdt_w2_slope_default_short") if slope_method
                                              else tr("mdt_w2_slope_auto_short"))

    def on_hover(self, x, y):
        w = self.wizard()
        self.label_cursor.setText(cursor_text(point_values(w.preview, self.view_dsm.extent, x, y)))

    def initializePage(self):
        w = self.wizard()
        for key, value in (("factor", w.factor), ("tol", w.tolerance), ("slope", w.slope),
                           ("furrows", w.furrows)):
            self.fields[key].setValueSilently(value)
        self.combo_method.blockSignals(True)
        self.combo_method.setCurrentIndex(self.combo_method.findData(w.method))
        self.combo_method.blockSignals(False)
        self.update_slope_special()
        self.combo_colors.blockSignals(True)
        self.combo_colors.setCurrentIndex(self.combo_colors.findData(w.field_colors))
        self.combo_colors.blockSignals(False)
        self.zoom_bar.set_level(w.zoom)
        show_overview(self.overview, w)
        _img, ext, _c = w.source.overview()
        self.overview_dtm.extent = ext
        self.move_window(*w.centre)

    def read_fields(self):
        w = self.wizard()
        w.factor = self.fields["factor"].value()
        w.tolerance = self.fields["tol"].value()
        w.slope = float(self.fields["slope"].value())
        w.furrows = self.fields["furrows"].value()
        w.method = self.combo_method.currentData()

    def move_window(self, x, y):
        w = self.wizard()
        w.centre = (x, y)
        bounds = window_bounds(w.centre, w.window_side)
        self.overview.window = self.overview_dtm.window = bounds
        self.view_dsm.extent = self.view_dtm.extent = bounds
        self.overview.update()
        self.overview_dtm.update()
        self.compute()

    def compute(self, *_args):
        self.debounce.timer.stop()
        w = self.wizard()
        self.read_fields()
        pv = w.preview.compute(w)
        valid = pv.c_valid
        lohi = None
        if valid.any():
            hi = float(np.percentile(pv.c_dsm[valid], 98))
            lo = float(np.nanpercentile(pv.c_dtm, 2)) if np.isfinite(pv.c_dtm).any() else hi - 1
            lohi = (lo, hi)
        self.view_dsm.set_image(rgb_image(gray_relief(pv.c_dsm, valid, lohi)))
        self.view_dtm.set_image(rgb_image(gray_relief(pv.c_dtm, np.isfinite(pv.c_dtm), lohi)))
        self.update_profile(pv)
        self.update_texts(pv)
        self.update_field()

    def update_field(self, *_args):
        """
        Whole field (2.4.0): DSM and approximate DTM side by side, in grey or RdYlGn, with
        one stretch for both (from the low end of the DTM to the high end of the DSM), so the
        same colour means the same elevation in the two miniatures.
        """
        w = self.wizard()
        w.field_colors = self.combo_colors.currentData()
        src = w.source
        dtm = w.preview.field(w)
        if dtm is None:
            return
        dsm = src.field_mean
        ok_s, ok_t = np.isfinite(dsm), np.isfinite(dtm)
        if not ok_s.any():
            return
        hi = float(np.percentile(dsm[ok_s], 98))
        lo = float(np.percentile(dtm[ok_t], 2)) if ok_t.any() else float(np.percentile(dsm[ok_s], 2))
        lohi = (lo, hi if hi > lo else lo + 1.0)
        self.overview.set_image(rgb_image(color_relief(dsm, ok_s, lohi, w.field_colors)))
        self.overview_dtm.set_image(rgb_image(color_relief(dtm, ok_t, lohi, w.field_colors)))
        self.label_scale.setText(tr("mdt_w2_scale_rdylgn" if w.field_colors == COLOR_RDYLGN
                                    else "mdt_w2_scale_gray", lo=fmt(lohi[0], 1), hi=fmt(lohi[1], 1),
                                    px=fmt(src.field_pixel, 2)))

    def update_profile(self, pv):
        """Profile through the window centre, across the rows (or west to east if unknown)."""
        w = self.wizard()
        theta = w.row_theta if w.row_theta is not None else 0.0
        n = pv.c_dsm.shape[0]
        res = w.resolution
        half = n * res / 2
        t = np.arange(-half, half, res / 2)
        cols = np.clip(((half + t * math.cos(theta)) / res).astype(int), 0, n - 1)
        rows = np.clip(((half - t * math.sin(theta)) / res).astype(int), 0, n - 1)
        self.profile.set_profile(t + half, pv.c_dsm[rows, cols], pv.c_dtm[rows, cols])

    def update_texts(self, pv):
        w = self.wizard()
        slope_method = w.method == mm.METHOD_SLOPE
        self.text_method.setText(tr("mdt_w2_method_slope_text" if slope_method else "mdt_w2_method_opening_text"))
        if w.furrows <= 0:
            self.texts["furrows"].setText(tr("mdt_w2_furrows_text_off"))
        else:
            self.texts["furrows"].setText(tr("mdt_w2_furrows_text_low" if w.furrows < 0.35 else
                                             "mdt_w2_furrows_text_mid" if w.furrows <= 0.7 else
                                             "mdt_w2_furrows_text_high",
                                             sigma=fmt(w.furrows * w.spacing, 2)))
        self.texts["factor"].setText(tr("mdt_w2_factor_low" if w.factor < 1.3 else
                                        "mdt_w2_factor_high" if w.factor > 2.0 else "mdt_w2_factor_mid"))
        self.texts["tol"].setText(tr("mdt_w2_tol_low" if w.tolerance < 0.12 else
                                     "mdt_w2_tol_high" if w.tolerance > 0.45 else "mdt_w2_tol_mid"))
        if slope_method:
            self.texts["slope"].setText(tr("mdt_w2_slope_filter", s=fmt(pv.slope_used, 0),
                                           r=fmt(pv.window_px // 2 * w.resolution, 2)))
        else:
            self.texts["slope"].setText(tr("mdt_w2_slope_auto", s=fmt(pv.slope_used, 0)) if w.slope <= 0
                                        else tr("mdt_w2_slope_manual", s=fmt(w.slope, 0)))
        h = pv.c_height[pv.c_valid & ~pv.c_soil & np.isfinite(pv.c_height)]
        text = tr("mdt_w2_numbers", soil=fmt(pv.soil_pct, 1), n=pv.window_px,
                  size=fmt(pv.window_px * w.resolution, 2),
                  h=fmt(float(np.percentile(h, 95)), 2) if h.size > 20 else "-")
        if pv.soil_pct < mm.LOW_SOIL_PERCENT:
            text += "<br>" + tr("mdt_w2_warn_low")
        elif pv.soil_pct > mm.HIGH_SOIL_PERCENT:
            text += "<br>" + tr("mdt_w2_warn_high")
        self.label_numbers.setText(text)

    def validatePage(self):
        w = self.wizard()
        self.debounce.flush()
        self.read_fields()
        n = mm.window_pixels(w.spacing, w.factor, w.resolution)
        if n < mm.MIN_WINDOW:
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr(
                "mdt_err_window", n=n, rec=fmt(mm.recommended_resolution(w.spacing), 2)))
            return False
        return True


# ---------------------------------------------------------------------------
# Step 3: plant mask over the image
# ---------------------------------------------------------------------------
class MaskPage(ZoomMixin, QWizardPage):
    help_key = "mdt_help_page3"

    def __init__(self):
        super().__init__()
        self.setTitle(tr("mdt_w3_title"))
        self.setSubTitle(tr("mdt_w3_subtitle"))
        self.overview = OverviewMap(tr("mdt_w_overview"))
        self.view = MapView(tr("mdt_w3_view"))
        self.view.setMinimumSize(240, 240)
        self.zoom_bar = ZoomBar()
        self.field_h = make_field("height")
        self.field_alpha = make_field("alpha")
        self.text_h = StableLabel(sample_texts("mdt_w3_height_low", "mdt_w3_height_mid", "mdt_w3_height_high"))
        self.label_numbers = StableLabel(sample_texts("mdt_w3_numbers"))
        self.label_cursor = StableLabel(cursor_samples(), tr("mdt_w_cursor_hint"))
        self.button_suggest = QPushButton(tr("mdt_suggest"))
        self.button_suggest.setToolTip(tr("mdt_w3_suggest_tip"))
        self.text_suggest = StableLabel(sample_texts("mdt_w3_suggest_text", "mdt_w3_suggest_weak",
                                                     "mdt_w3_suggest_hint", "mdt_w3_suggest_fail"),
                                        tr("mdt_w3_suggest_hint"))
        self.histogram = HeightHistogram()
        self.debounce = Debounce(self.update_mask)

        images = QHBoxLayout()
        left = QVBoxLayout()
        left.addWidget(self.overview, 1)
        images.addLayout(left, 2)
        right = QVBoxLayout()
        right.addWidget(self.zoom_bar)
        right.addWidget(self.view, 1)
        right.addWidget(self.label_cursor)
        images.addLayout(right, 5)
        box = QGroupBox(tr("mdt_w2_controls"))
        g = QVBoxLayout(box)
        g.addWidget(QLabel("<b>" + tr("mdt_w3_height") + "</b>"))
        g.addWidget(self.field_h)
        g.addWidget(self.text_h)
        g.addSpacing(6)
        g.addWidget(QLabel("<b>" + tr("mdt_w3_alpha") + "</b>"))
        g.addWidget(self.field_alpha)
        g.addSpacing(10)
        g.addWidget(self.button_suggest)
        g.addWidget(self.text_suggest)
        visual = QVBoxLayout()
        visual.addLayout(images, 1)
        visual.addWidget(self.label_numbers)
        visual.addWidget(self.histogram)
        panel = QVBoxLayout()
        panel.addWidget(click_hint())
        panel.addWidget(wrap_label(tr("mdt_w3_legend")))
        panel.addWidget(box)
        panel.addStretch()
        split_visual(self, visual, panel)
        self.connect_zoom([self.view])
        self.overview.clicked.connect(self.move_window)
        self.field_h.valueChanged.connect(self.debounce.trigger)
        self.field_alpha.valueChanged.connect(self.debounce.trigger)
        self.histogram.clicked.connect(self.field_h.setValue)
        self.button_suggest.clicked.connect(self.suggest)
        self.view.hovered.connect(self.on_hover)
        self.view.left.connect(lambda: self.label_cursor.setText(tr("mdt_w_cursor_hint")))
        self._bg_key = None

    def initializePage(self):
        w = self.wizard()
        self.field_h.setValueSilently(w.plant_height)
        self.field_alpha.setValueSilently(w.alpha)
        self.zoom_bar.set_level(w.zoom)
        show_overview(self.overview, w)
        self.move_window(*w.centre)

    def on_hover(self, x, y):
        w = self.wizard()
        self.label_cursor.setText(cursor_text(point_values(w.preview, self.view.extent, x, y),
                                              self.field_h.value()))

    def suggest(self):
        """Minimum plant height by Otsu (1979) on the heights of the window (2.4.0)."""
        w = self.wizard()
        self.debounce.flush()
        pv = w.preview
        h = pv.c_height[pv.c_valid & np.isfinite(pv.c_height)]
        top = float(np.percentile(h, 99.5)) if h.size else 0.0
        thr, sep = mm.otsu_threshold(np.clip(h, 0.0, top)) if h.size else (None, 0.0)
        if thr is None:
            self.text_suggest.setText(tr("mdt_w3_suggest_fail"))
            return
        value = round(float(np.clip(thr, PLANT_RANGE[0], PLANT_RANGE[1])), 2)
        self.field_h.setValueSilently(value)
        self.text_suggest.setText(tr("mdt_w3_suggest_text" if sep >= 0.6 else "mdt_w3_suggest_weak",
                                     h=fmt(value, 2), sep=fmt(100 * sep, 0)))
        self.update_mask()

    def move_window(self, x, y):
        w = self.wizard()
        w.centre = (x, y)
        self.overview.window = self.view.extent = window_bounds(w.centre, w.window_side)
        self.overview.update()
        self.update_mask()

    def validatePage(self):
        self.debounce.flush()
        return True

    def update_mask(self, *_args):
        self.debounce.timer.stop()
        w = self.wizard()
        w.plant_height = self.field_h.value()
        w.alpha = int(self.field_alpha.value())
        pv = w.preview.compute(w)
        key = (w.centre, id(w.source), w.window_side)
        if key != self._bg_key:
            self._bg_key = key
            n = int(round(w.window_side / display_res(w.source.native, w.window_side)))
            self.background = rgb_image(w.source.background(window_bounds(w.centre, w.window_side), n, n))
        plants = mm.plant_mask(pv.c_height, pv.c_valid, w.plant_height)
        self.view.set_image(self.background, rgba_image(mask_overlay(plants, pv.c_valid, w.alpha)))
        heights = pv.c_height[pv.c_valid & np.isfinite(pv.c_height)]
        self.histogram.set_data(heights, w.plant_height)
        top = float(np.percentile(heights, 99)) if heights.size else 0.0
        self.text_h.setText(tr("mdt_w3_height_low" if w.plant_height < 0.15 else
                               "mdt_w3_height_high" if w.plant_height > 0.6 * max(top, 0.1) else
                               "mdt_w3_height_mid"))
        _labels, patches = mm.plant_patches(plants, pv.c_height, w.resolution)
        cover = 100.0 * plants.sum() / max(int(pv.c_valid.sum()), 1)
        hp = pv.c_height[plants]
        self.label_numbers.setText(tr(
            "mdt_w3_numbers", cover=fmt(cover, 1), n=fmt(len(patches)),
            h=fmt(float(hp.mean()), 2) if hp.size else "-"))


# ---------------------------------------------------------------------------
# Step 4: outputs
# ---------------------------------------------------------------------------
class OutputPage(QWizardPage):
    help_key = "mdt_help_page4"

    def __init__(self):
        super().__init__()
        self.setTitle(tr("mdt_w4_title"))
        self.setSubTitle(tr("mdt_w4_subtitle"))
        self.checks, self.files = {}, {}
        place = QGroupBox(tr("mdt_w4_place"))
        f = QFormLayout(place)
        self.folder = QgsFileWidget()
        self.folder.setStorageMode(QgsFileWidget.StorageMode.GetDirectory)
        self.folder.setDialogTitle(tr("mdt_w4_folder"))
        self.prefix = QLineEdit()
        self.prefix.setPlaceholderText(tr("mdt_w4_prefix_hint"))
        self.label_example = wrap_label()
        self.label_example.setEnabled(False)
        f.addRow(tr("mdt_w4_folder"), self.folder)
        f.addRow(tr("mdt_w4_prefix"), self.prefix)
        f.addRow("", self.label_example)
        box = QGroupBox(tr("mdt_w4_outputs"))
        g = QGridLayout(box)
        for i, (key, label, _suffix, filt) in enumerate(OUTPUTS):
            check = QCheckBox(tr(label))
            check.setChecked(True)
            fw = QgsFileWidget()
            fw.setStorageMode(QgsFileWidget.StorageMode.SaveFile)
            fw.setFilter(filt)
            fw.setDialogTitle(tr(label))
            check.toggled.connect(fw.setEnabled)
            g.addWidget(check, i, 0)
            g.addWidget(fw, i, 1)
            self.checks[key], self.files[key] = check, fw
        g.setColumnStretch(1, 1)
        self.label_folder = wrap_label()
        self.label_folder.setEnabled(False)
        self.summary = QTextBrowser()
        self.summary.setMinimumHeight(120)
        layout = QVBoxLayout()
        layout.addWidget(place)
        layout.addWidget(self.label_folder)
        layout.addWidget(box)
        layout.addWidget(QLabel(tr("mdt_w4_summary_title")))
        layout.addWidget(self.summary, 1)
        scrollable(self, layout)
        self.setFinalPage(True)
        self._dsm_id = None
        self.folder.fileChanged.connect(self.update_paths)
        self.prefix.textEdited.connect(self.update_paths)

    def update_paths(self, *_args):
        """Folder or prefix changed: rebuild every file name (each one can still be edited)."""
        folder = self.folder.filePath().strip()
        prefix = self.prefix.text().strip() or self.wizard().dsm.name()
        for key, path in default_outputs(prefix, folder).items():
            self.files[key].setFilePath(path)
        self.label_example.setText(tr("mdt_w4_prefix_example", name=safe_name(prefix) + OUTPUTS[0][2]))

    def initializePage(self):
        w = self.wizard()
        if w.dsm.id() != self._dsm_id:
            self._dsm_id = w.dsm.id()
            folder, hint = default_folder(QgsSettings().value(LAST_FOLDER_KEY, ""),
                                          QgsProject.instance().homePath())
            self.label_folder.setText(tr(hint))
            self.prefix.setText(safe_name(w.dsm.name()))
            self.folder.blockSignals(True)
            self.folder.setFilePath(folder)
            self.folder.blockSignals(False)
            self.update_paths()
        rgb = w.rgb.name() if w.rgb is not None else tr("mdt_w4_no_rgb")
        self.summary.setHtml(tr(
            "mdt_w4_summary", dsm=w.dsm.name(), crs=w.dsm.crs().authid(), rgb=rgb,
            res=fmt(w.resolution, 3), spacing=fmt(w.spacing, 2), factor=fmt(w.factor, 1),
            window=fmt(mm.window_pixels(w.spacing, w.factor, w.resolution) * w.resolution, 2),
            tol=fmt(w.tolerance, 2),
            slope=(f"{fmt(w.slope, 0)}%" if w.slope > 0 else
                   tr("mdt_w2_slope_default_short") if w.method == mm.METHOD_SLOPE else tr("mdt_w2_slope_auto_short")),
            method=tr("mdt_method_slope" if w.method == mm.METHOD_SLOPE else "mdt_method_opening"),
            furrows=tr("mdt_w2_furrows_off") if w.furrows <= 0 else
            tr("mdt_w4_furrows_on", f=fmt(w.furrows, 2), sigma=fmt(w.furrows * w.spacing, 2)),
            h=fmt(w.plant_height, 2)))

    def chosen(self):
        return {key: self.files[key].filePath().strip() for key, *_ in OUTPUTS
                if self.checks[key].isChecked()}

    def validatePage(self):
        chosen = self.chosen()
        if not chosen:
            QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_w4_err_none"))
            return False
        for key in list(chosen):
            path = chosen[key]
            if not path:
                QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_w4_err_path"))
                return False
            ext = ".shp" if key == "OUT_POLYGONS" else ".tif"
            if not path.lower().endswith(ext):
                path += ext
                chosen[key] = path
            folder = os.path.dirname(path)
            try:
                os.makedirs(folder, exist_ok=True)
            except OSError:
                folder = ""
            if not folder or not os.access(folder, os.W_OK):
                QMessageBox.warning(self, tr("mdt_wizard_title"), tr("mdt_w4_err_folder", path=path))
                return False
        w = self.wizard()
        w.outputs = chosen
        folder = self.folder.filePath().strip()
        if not folder or not os.path.isdir(folder):
            folder = os.path.dirname(next(iter(chosen.values())))
        QgsSettings().setValue(LAST_FOLDER_KEY, folder)
        return True


# ---------------------------------------------------------------------------
# Wizard and run
# ---------------------------------------------------------------------------
HELP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "help")


def help_image_dir():
    """Folder of the Help figures for the interface language (help/pt, help/en, help/es)."""
    return os.path.join(HELP_DIR, current_language())


class HelpDialog(QDialog):
    """
    Help of a step (2.4.0): explanation, tips, examples with numbers and figures. Replaces the
    message box of earlier versions, which could not scroll nor show images. Not modal, so it
    can stay open beside the wizard while the values are changed.
    """

    def __init__(self, html, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("help"))
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setSearchPaths([help_image_dir()])
        self.browser.setHtml(html)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        lay = QVBoxLayout(self)
        lay.addWidget(self.browser)
        lay.addWidget(buttons)
        self.resize(720, 640)


class MdtWizard(QWizard):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("mdt_wizard_title"))
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        self.setOption(QWizard.WizardOption.HaveHelpButton, True)
        self.setButtonText(QWizard.WizardButton.HelpButton, tr("help"))
        self.setButtonText(QWizard.WizardButton.NextButton, tr("next"))
        self.setButtonText(QWizard.WizardButton.BackButton, tr("back"))
        self.setButtonText(QWizard.WizardButton.FinishButton, tr("run"))
        self.setButtonText(QWizard.WizardButton.CancelButton, tr("cancel"))
        self.setMinimumSize(560, 420)
        self.resize(1140, 860)
        self.source = None
        self.preview = Preview()
        self.dsm = self.rgb = None
        self.centre = (0.0, 0.0)
        self.row_theta = None
        self.spacing = 0.0
        self.resolution = 0.25
        self.zero_nodata = True
        self.factor = mm.DEFAULT_FACTOR
        self.tolerance = DEFAULT_TOLERANCE
        self.slope = 0.0
        self.method = mm.METHOD_OPENING
        self.furrows = 0.0
        self.plant_height = mm.DEFAULT_PLANT_HEIGHT
        self.alpha = DEFAULT_ALPHA
        self.field_colors = COLOR_GRAY          # step 2 miniatures: grey or RdYlGn (2.4.0)
        self.zoom = 0                   # index in ZOOM_SIDES (2.2.1)
        self.outputs = {}
        for page in (DsmPage(), DtmPage(), MaskPage(), OutputPage()):
            self.addPage(page)
        self.helpRequested.connect(self.show_help)
        self._fitted = False

    @property
    def window_side(self):
        return ZOOM_SIDES[self.zoom]

    def fit_to_screen(self):
        """Size the window to the screen it is on (regression 2.2.0, see ``scrollable``)."""
        screen = self.screen() if hasattr(self, "screen") else None
        if screen is None:
            return
        avail = screen.availableGeometry()
        width = min(self.width(), int(avail.width() * 0.95))
        height = min(self.height(), int(avail.height() * 0.92))
        self.resize(max(width, self.minimumWidth()), max(height, self.minimumHeight()))
        geo = self.frameGeometry()
        geo.moveCenter(avail.center())
        self.move(geo.topLeft())

    def showEvent(self, event):
        super().showEvent(event)
        if not self._fitted:
            self._fitted = True
            self.fit_to_screen()

    def show_help(self):
        key = getattr(self.currentPage(), "help_key", "mdt_help_page1")
        self.help_dialog = HelpDialog(tr(key), self)
        self.help_dialog.show()

    def parameters(self):
        params = {
            "INPUT": self.dsm, "CROP": mm.CUSTOM, "SPACING": self.spacing, "FACTOR": self.factor,
            "RESOLUTION": self.resolution, "TOLERANCE": self.tolerance, "SLOPE": self.slope,
            "METHOD": self.method, "FURROWS": self.furrows,
            "PLANT_HEIGHT": self.plant_height, "ZERO_NODATA": self.zero_nodata,
        }
        for key, *_ in OUTPUTS:
            params[key] = self.outputs.get(key)
        return params


class _LogFeedback(QgsProcessingFeedback):
    """Feedback that drives a progress dialog and keeps the log lines for the final message."""

    def __init__(self, dialog=None):
        super().__init__()
        self.dialog = dialog
        self.lines = []
        self.warnings = []
        self.progressChanged.connect(self._on_progress)

    def _on_progress(self, value):
        if self.dialog is not None:
            self.dialog.setValue(int(value))
            QCoreApplication.processEvents()
            if self.dialog.wasCanceled():
                self.cancel()

    def pushInfo(self, info):
        super().pushInfo(info)
        self.lines.append(info.strip())
        if self.dialog is not None:
            self.dialog.setLabelText(info.strip())
            QCoreApplication.processEvents()

    def reportError(self, error, fatalError=False):
        super().reportError(error, fatalError)
        self.warnings.append(error.strip())


def release_outputs(paths):
    """Remove from the project the layers that read these files (they would stay locked)."""
    targets = {os.path.normcase(os.path.abspath(p)) for p in paths if p}
    ids = [lyr.id() for lyr in QgsProject.instance().mapLayers().values()
           if os.path.normcase(os.path.abspath(lyr.source().split("|")[0])) in targets]
    if ids:
        QgsProject.instance().removeMapLayers(ids)


def load_mdt_results(result, wizard):
    """Load the outputs, styled, into the 'DTM and plant height' group."""
    project = QgsProject.instance()
    root = project.layerTreeRoot()
    name = tr("mdt_group_name")
    group = root.findGroup(name) or root.insertGroup(0, name)
    base = wizard.dsm.name()
    for key, label in (("OUT_POLYGONS", "mdt_p_out_polygons"), ("OUT_MASK", "mdt_p_out_mask"),
                       ("OUT_HEIGHT", "mdt_p_out_height"), ("OUT_DTM", "mdt_p_out_dtm")):
        path = result.get(key)
        if not path:
            continue
        title = f"{base} | {tr(label)}"
        if key == "OUT_POLYGONS":
            layer = QgsVectorLayer(path, title, "ogr")
            style_plant_polygons(layer)
        else:
            layer = QgsRasterLayer(path, title)
            if not layer.isValid():
                continue
            st = layer.dataProvider().bandStatistics(1)
            if key == "OUT_MASK":
                style_plant_mask(layer)
            elif key == "OUT_HEIGHT":
                style_pseudocolor(layer, 0.0, max(min(st.maximumValue, st.mean + 2 * st.stdDev), 0.1), "Viridis")
            else:
                style_pseudocolor(layer, st.minimumValue, st.maximumValue, "Spectral", invert=True)
        if not layer.isValid():
            continue
        project.addMapLayer(layer, False)
        node = group.addLayer(layer)
        node.setItemVisibilityChecked(key in ("OUT_HEIGHT", "OUT_POLYGONS"))
    group.setExpanded(True)


def run_mdt_job(wizard, feedback):
    """Run the algorithm with the wizard choices and load the results. Returns the result dict."""
    from qgis import processing
    params = wizard.parameters()
    release_outputs([v for k, v in params.items() if k.startswith("OUT_") and v])
    context = QgsProcessingContext()
    context.setProject(QgsProject.instance())
    result = processing.run("agriprecisa:dtm_row_crops", params, context=context, feedback=feedback)
    load_mdt_results(result, wizard)
    return result


def run_wizard(iface):
    wizard = MdtWizard(iface.mainWindow())
    if wizard.exec() != QDialog.DialogCode.Accepted:
        return
    progress = QProgressDialog(tr("starting"), tr("cancel"), 0, 100, iface.mainWindow())
    progress.setWindowTitle(tr("mdt_wizard_title"))
    progress.setWindowModality(Qt.WindowModality.WindowModal)
    progress.setMinimumDuration(0)
    feedback = _LogFeedback(progress)
    try:
        run_mdt_job(wizard, feedback)
    except QgsProcessingException as e:
        progress.close()
        if not feedback.isCanceled():
            QMessageBox.warning(iface.mainWindow(), tr("mdt_wizard_title"), str(e))
        return
    except Exception:
        progress.close()
        QMessageBox.critical(iface.mainWindow(), tr("error_title"), traceback.format_exc())
        return
    progress.close()
    iface.mapCanvas().refresh()
    folders = sorted({os.path.dirname(p) for p in wizard.outputs.values()})
    msg = tr("mdt_done", folder=", ".join(folders)) + "\n\n" + "\n".join(
        ln for ln in feedback.lines if not ln[:1].isdigit())
    if feedback.warnings:
        msg += "\n\n" + tr("warnings") + "\n" + "\n".join(feedback.warnings)
    QMessageBox.information(iface.mainWindow(), tr("mdt_wizard_title"), msg)
