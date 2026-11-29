# -*- coding: utf-8 -*-
"""
AgriPrecisa: Processing algorithm 'Reproject and export layers to Shapefile' (2.5.0).

Several vector layers are written as Shapefiles, all in the same CRS, in one folder, each
named "[layer name][suffix].shp" (suffix "_Proj" by default). When files already exist the
user chooses Keep both (new files with _2, _3...), Replace or Cancel. The question is asked
in prepareAlgorithm, which QGIS always runs in the main thread, so a message box can be shown.
"""

import os

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.core import (
    QgsProcessingAlgorithm, QgsProcessingException, QgsProcessingParameterMultipleLayers,
    QgsProcessingParameterCrs, QgsProcessingParameterFolderDestination,
    QgsProcessingParameterString, QgsProcessingParameterEnum, QgsProcessingParameterBoolean,
    QgsProcessingOutputMultipleLayers, QgsProcessingContext, QgsCoordinateTransform,
    QgsVectorFileWriter,
)

from ..core.compat import SRC_VECTOR_ANY, WRITER_NO_ERROR, GEOM_NULL, GEOM_UNKNOWN
from ..core.batch_export import (
    DEFAULT_SUFFIX, EXISTING_ASK, EXISTING_KEEP_BOTH, EXISTING_REPLACE,
    planned_paths, taken_paths, keep_both,
)
from ..core.paths import prepare_output_folder, file_taken
from ..i18n import tr

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icon.png")
HELP_URL = "https://github.com/gdfaulin/AgriPrecisa#readme"
CANCEL = -1


def _gui_parent():
    """Main QGIS window, or None when there is no interface (qgis_process, scripts, tests)."""
    try:
        from qgis.utils import iface
    except ImportError:
        return None
    return iface.mainWindow() if iface is not None else None


def ask_existing_exports(parent, names):
    """Keep both / Replace / Cancel, as in the file dialogs of Windows and macOS."""
    from qgis.PyQt.QtWidgets import QMessageBox
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(tr("bx_name"))
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText(tr("bx_exists", names="<br>".join(names)))
    b_keep = box.addButton(tr("mdt_w4_add_suffix"), QMessageBox.ButtonRole.AcceptRole)
    b_replace = box.addButton(tr("mdt_w4_replace"), QMessageBox.ButtonRole.DestructiveRole)
    box.addButton(tr("cancel"), QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(b_keep)
    box.exec()
    clicked = box.clickedButton()
    return EXISTING_KEEP_BOTH if clicked is b_keep else EXISTING_REPLACE if clicked is b_replace else CANCEL


class BatchShapefileAlgorithm(QgsProcessingAlgorithm):
    LAYERS = "LAYERS"
    CRS = "CRS"
    FOLDER = "FOLDER"
    SUFFIX = "SUFFIX"
    EXISTING = "EXISTING"
    LOAD = "LOAD"
    OUTPUT = "OUTPUT"

    # Replaced by the integration test to answer the question without a window.
    ask_hook = None

    def __init__(self):
        super().__init__()
        self._plan = []
        self._replace = False

    def createInstance(self):
        return BatchShapefileAlgorithm()

    def name(self):
        return "batch_export_shapefile"

    def displayName(self):
        return tr("bx_name")

    def group(self):
        return tr("bx_group")

    def groupId(self):
        return "utilities"

    def icon(self):
        return QIcon(ICON)

    def shortHelpString(self):
        return tr("bx_help")

    def helpUrl(self):
        return HELP_URL

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterMultipleLayers(
            self.LAYERS, tr("bx_p_layers"), SRC_VECTOR_ANY))
        self.addParameter(QgsProcessingParameterCrs(
            self.CRS, tr("bx_p_crs"), defaultValue="ProjectCrs"))
        self.addParameter(QgsProcessingParameterFolderDestination(
            self.FOLDER, tr("bx_p_folder")))
        self.addParameter(QgsProcessingParameterString(
            self.SUFFIX, tr("bx_p_suffix"), defaultValue=DEFAULT_SUFFIX, optional=True))
        self.addParameter(QgsProcessingParameterEnum(
            self.EXISTING, tr("bx_p_existing"),
            options=[tr("bx_ex_ask"), tr("mdt_w4_add_suffix"), tr("mdt_w4_replace")],
            defaultValue=EXISTING_ASK))
        self.addParameter(QgsProcessingParameterBoolean(
            self.LOAD, tr("bx_p_load"), defaultValue=True))
        self.addOutput(QgsProcessingOutputMultipleLayers(self.OUTPUT, tr("bx_p_output")))

    # ------------------------------------------------------------ main thread
    def prepareAlgorithm(self, parameters, context, feedback):
        layers = self.parameterAsLayerList(parameters, self.LAYERS, context)
        if not layers:
            raise QgsProcessingException(tr("bx_err_none"))
        folder = self.parameterAsString(parameters, self.FOLDER, context)
        if not prepare_output_folder(folder):
            raise QgsProcessingException(tr("bx_err_folder", folder=folder))
        suffix = self.parameterAsString(parameters, self.SUFFIX, context)
        paths = planned_paths([lyr.name() for lyr in layers], folder, suffix)

        choice = self.parameterAsEnum(parameters, self.EXISTING, context)
        taken = taken_paths(paths)
        if taken and choice == EXISTING_ASK:
            names = [os.path.basename(p) for p in taken]
            ask = BatchShapefileAlgorithm.ask_hook
            parent = _gui_parent()
            if ask is not None:
                choice = ask(names)
            elif parent is not None:
                choice = ask_existing_exports(parent, names)
            else:
                choice = EXISTING_KEEP_BOTH
                feedback.pushInfo(tr("bx_log_no_window"))
            if choice == CANCEL:
                raise QgsProcessingException(tr("canceled"))
        self._replace = bool(taken) and choice == EXISTING_REPLACE
        if taken and not self._replace:
            paths = keep_both(paths)
        self._plan = list(zip([lyr.id() for lyr in layers], paths))
        return True

    # ------------------------------------------------------------ worker thread
    def processAlgorithm(self, parameters, context, feedback):
        dest = self.parameterAsCrs(parameters, self.CRS, context)
        if not dest.isValid():
            raise QgsProcessingException(tr("bx_err_crs"))
        if dest.isGeographic():
            feedback.pushWarning(tr("bx_warn_geographic", crs=dest.authid()))
        load = self.parameterAsBoolean(parameters, self.LOAD, context)
        layers = {lyr.id(): lyr for lyr in self.parameterAsLayerList(parameters, self.LAYERS, context)}

        written, failed = [], []
        total = len(self._plan) or 1
        for i, (layer_id, path) in enumerate(self._plan):
            if feedback.isCanceled():
                raise QgsProcessingException(tr("canceled"))
            layer = layers.get(layer_id)
            if layer is None:
                continue
            name = layer.name()
            error = self._export(layer, path, dest, context, feedback)
            if error:
                failed.append(name)
                feedback.reportError(tr("bx_log_failed", name=name, error=error), fatalError=False)
            else:
                written.append(path)
                feedback.pushInfo(tr("bx_log_done", name=name, file=os.path.basename(path),
                                     n=layer.featureCount(), src=layer.crs().authid(),
                                     dst=dest.authid()))
                if load:
                    context.addLayerToLoadOnCompletion(path, QgsProcessingContext.LayerDetails(
                        os.path.splitext(os.path.basename(path))[0], context.project(), self.OUTPUT))
            feedback.setProgress(100.0 * (i + 1) / total)

        feedback.pushInfo(tr("bx_log_summary", ok=len(written), total=len(self._plan),
                             folder=os.path.dirname(self._plan[0][1]) if self._plan else ""))
        if failed and not written:
            raise QgsProcessingException(tr("bx_err_all_failed"))
        return {self.OUTPUT: written,
                self.FOLDER: self.parameterAsString(parameters, self.FOLDER, context)}

    def _export(self, layer, path, dest, context, feedback):
        """Writes one layer; returns an error message, or "" on success."""
        if layer.geometryType() in (GEOM_NULL, GEOM_UNKNOWN):
            return tr("bx_err_no_geometry")
        if not layer.crs().isValid():
            return tr("bx_err_layer_crs")
        if layer.crs() == dest:
            feedback.pushInfo(tr("bx_log_same_crs", name=layer.name(), crs=dest.authid()))
        if self._replace and file_taken(path):
            if not QgsVectorFileWriter.deleteShapeFile(path):
                return tr("bx_err_locked", file=os.path.basename(path))
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "ESRI Shapefile"
        options.fileEncoding = "UTF-8"
        options.ct = QgsCoordinateTransform(layer.crs(), dest, context.transformContext())
        result = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer, path, context.transformContext(), options)
        if result[0] != WRITER_NO_ERROR:
            return result[1] or str(result[0])
        return ""
