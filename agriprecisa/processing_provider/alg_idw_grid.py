# -*- coding: utf-8 -*-
"""AgriPrecisa: Processing algorithm 'IDW vector grid'."""

import os

from qgis.PyQt.QtGui import QIcon
from qgis.core import (
    QgsProcessingParameterEnum, QgsProcessingParameterString,
    QgsProcessingAlgorithm, QgsProcessingException, QgsProcessingParameterFeatureSource,
    QgsProcessingParameterField, QgsProcessingParameterNumber,
    QgsProcessingParameterFolderDestination, QgsProcessingOutputVectorLayer,
    QgsProcessingLayerPostProcessorInterface, QgsProcessingParameterBoolean,
    QgsProcessingContext, QgsFeatureRequest,
)

from ..core.compat import SRC_POINT, SRC_POLYGON, FIELD_NUMERIC, NUMBER_DOUBLE, NUMBER_INTEGER
from ..core.pipeline import (
    IdwJob, run_idw_job, crs_in_meters, features_extent, style_graduated, boundary_geometry,
    field_cell_centres, edge_distances, extract_points, buffered,
)
from ..core.idw_math import (coverage_distances, suggest_parameters, CV_MIN_VALIDATION,
                             MIN_NEIGHBOURS, DEFAULT_MAX_NEIGHBOURS)
from ..core.paths import grid_file_name, interpolated_file_names, OUTPUT_SINGLE
from ..i18n import tr

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icon.png")
HELP_URL = "https://github.com/gdfaulin/AgriPrecisa#readme"


class _StylePostProcessor(QgsProcessingLayerPostProcessorInterface):
    """Applies the graduated style when the output is loaded into the project."""

    instance = None  # keeps a reference alive until QGIS uses it

    def __init__(self, field):
        super().__init__()
        self.field = field

    def postProcessLayer(self, layer, context, feedback):
        if layer is not None and layer.fields().indexOf(self.field) >= 0:
            style_graduated(layer, self.field)

    @staticmethod
    def create(field):
        _StylePostProcessor.instance = _StylePostProcessor(field)
        return _StylePostProcessor.instance


def typical_cell_size(source):
    """Side (sqrt of the median area) of the first cells of an existing grid; None if empty."""
    import math
    areas = []
    for f in source.getFeatures(QgsFeatureRequest().setNoAttributes().setLimit(500)):
        g = f.geometry()
        if g is not None and not g.isEmpty():
            areas.append(g.area())
    if not areas:
        return None
    areas.sort()
    return round(math.sqrt(areas[len(areas) // 2]), 2)


class IdwGridAlgorithm(QgsProcessingAlgorithm):
    BOUNDARY = "BOUNDARY"
    POINTS = "POINTS"
    FIELDS = "FIELDS"
    TOLERANCE = "TOLERANCE"
    POWER = "POWER"
    RADIUS = "RADIUS"
    MIN_NEIGHBOURS = "MIN_NEIGHBOURS"
    MAX_NEIGHBOURS = "MAX_NEIGHBOURS"
    PIXEL = "PIXEL"
    AUTO_PARAMS = "AUTO_PARAMS"
    CELL_SIZE = "CELL_SIZE"
    GRID = "GRID"
    RASTER_FOLDER = "RASTER_FOLDER"
    OUTPUT_MODE = "OUTPUT_MODE"
    OUTPUT_NAME = "OUTPUT_NAME"
    OUTPUT = "OUTPUT"
    OUTPUT_GRID = "OUTPUT_GRID"

    def createInstance(self):
        return IdwGridAlgorithm()

    def name(self):
        return "idw_vector_grid"

    def displayName(self):
        return tr("alg_name")

    def group(self):
        return tr("alg_group")

    def groupId(self):
        return "interpolation"

    def icon(self):
        return QIcon(ICON)

    def shortHelpString(self):
        return tr("alg_help")

    def helpUrl(self):
        return HELP_URL

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.BOUNDARY, tr("alg_p_boundary"), [SRC_POLYGON]))
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.POINTS, tr("alg_p_points"), [SRC_POINT]))
        self.addParameter(QgsProcessingParameterField(
            self.FIELDS, tr("alg_p_fields"), parentLayerParameterName=self.POINTS,
            type=FIELD_NUMERIC, allowMultiple=True))
        self.addParameter(QgsProcessingParameterNumber(
            self.TOLERANCE, tr("alg_p_tolerance"), NUMBER_DOUBLE, 50.0, minValue=0.0))
        self.addParameter(QgsProcessingParameterNumber(
            self.POWER, tr("alg_p_power"), NUMBER_DOUBLE, 2.0, minValue=0.1, maxValue=10.0))
        self.addParameter(QgsProcessingParameterNumber(
            self.RADIUS, tr("alg_p_radius"), NUMBER_DOUBLE, 100.0, minValue=0.0))
        self.addParameter(QgsProcessingParameterNumber(
            self.MIN_NEIGHBOURS, tr("alg_p_min_n"), NUMBER_INTEGER, MIN_NEIGHBOURS,
            minValue=1, maxValue=64))
        self.addParameter(QgsProcessingParameterNumber(
            self.MAX_NEIGHBOURS, tr("alg_p_max_n"), NUMBER_INTEGER, DEFAULT_MAX_NEIGHBOURS,
            minValue=0, maxValue=256))
        self.addParameter(QgsProcessingParameterNumber(
            self.PIXEL, tr("alg_p_pixel"), NUMBER_DOUBLE, 5.0, minValue=0.1))
        self.addParameter(QgsProcessingParameterBoolean(
            self.AUTO_PARAMS, tr("alg_p_auto"), defaultValue=False))
        self.addParameter(QgsProcessingParameterNumber(
            self.CELL_SIZE, tr("alg_p_cell"), NUMBER_DOUBLE, 5.0, minValue=0.5))
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.GRID, tr("alg_p_grid"), [SRC_POLYGON], optional=True))
        self.addParameter(QgsProcessingParameterFolderDestination(
            self.RASTER_FOLDER, tr("alg_p_folder")))
        # 2.4.0: interpolated layers in one file or one file per attribute, with a name
        self.addParameter(QgsProcessingParameterEnum(
            self.OUTPUT_MODE, tr("alg_p_out_mode"), options=[tr("p4_out_single"), tr("p4_out_each")],
            defaultValue=OUTPUT_SINGLE))
        self.addParameter(QgsProcessingParameterString(
            self.OUTPUT_NAME, tr("alg_p_out_name"), defaultValue="", optional=True))
        self.addOutput(QgsProcessingOutputVectorLayer(self.OUTPUT, tr("alg_p_output"), SRC_POLYGON))
        self.addOutput(QgsProcessingOutputVectorLayer(self.OUTPUT_GRID, tr("alg_p_output_grid"), SRC_POLYGON))

    def processAlgorithm(self, parameters, context, feedback):
        boundary = self.parameterAsSource(parameters, self.BOUNDARY, context)
        points = self.parameterAsSource(parameters, self.POINTS, context)
        if boundary is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.BOUNDARY))
        if points is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.POINTS))
        # parameterAsStrings replaces the deprecated parameterAsFields (QGIS >= 3.32)
        if hasattr(self, "parameterAsStrings"):
            fields = self.parameterAsStrings(parameters, self.FIELDS, context)
        else:
            fields = self.parameterAsFields(parameters, self.FIELDS, context)
        if not fields:
            raise QgsProcessingException(tr("p2_err_none"))

        for src in (boundary, points):
            if not crs_in_meters(src.sourceCrs()):
                raise QgsProcessingException(
                    tr("alg_err_crs", name=src.sourceName(), crs=src.sourceCrs().authid()))

        extent = features_extent(boundary.getFeatures())
        if extent is None:
            raise QgsProcessingException(tr("p1_err_empty"))

        folder = self.parameterAsString(parameters, self.RASTER_FOLDER, context)
        os.makedirs(folder, exist_ok=True)

        tolerance = self.parameterAsDouble(parameters, self.TOLERANCE, context)
        power = self.parameterAsDouble(parameters, self.POWER, context)
        radius = self.parameterAsDouble(parameters, self.RADIUS, context)
        min_n = self.parameterAsInt(parameters, self.MIN_NEIGHBOURS, context)
        max_n = self.parameterAsInt(parameters, self.MAX_NEIGHBOURS, context)
        if max_n and max_n < min_n:
            raise QgsProcessingException(tr("alg_err_neighbours", kmin=min_n, kmax=max_n))
        params = [(power, radius, max_n)] * len(fields)
        if self.parameterAsBoolean(parameters, self.AUTO_PARAMS, context):
            params = self.cross_validated_params(boundary, points, fields, extent, tolerance,
                                                 power, radius, max_n, context, feedback)

        cell = self.parameterAsDouble(parameters, self.CELL_SIZE, context)
        pixel = self.parameterAsDouble(parameters, self.PIXEL, context)
        grid_input = None
        grid_src = self.parameterAsSource(parameters, self.GRID, context)
        if grid_src is not None:
            grid_input = parameters[self.GRID]
            cell = typical_cell_size(grid_src) or cell
        elif pixel > cell:
            raise QgsProcessingException(tr("alg_err_pixel_cell", pixel=f"{pixel:g}", cell=f"{cell:g}"))
        # 2.4.0: Interpolados.shp (or [name].shp), or one file per attribute ([name]_[attribute]
        # or [attribute].shp); the Grade Padrão holds only the generated grid with its ID.
        # Existing files are replaced, as usual in the Processing Toolbox.
        mode = self.parameterAsEnum(parameters, self.OUTPUT_MODE, context)
        name = self.parameterAsString(parameters, self.OUTPUT_NAME, context)
        outputs = [os.path.join(folder, n) for n in interpolated_file_names(mode, name, fields)]
        output = outputs[0]
        grid_path = None if grid_input is not None else os.path.join(
            folder, grid_file_name(boundary.sourceName(), cell))

        job = IdwJob(
            params=params,
            cell_size=cell,
            grid_input=grid_input,
            min_neighbours=min_n,
            max_neighbours=max_n,
            boundary_input=parameters[self.BOUNDARY],
            boundary_extent=extent,
            boundary_crs=boundary.sourceCrs(),
            items=[(points, f) for f in fields],
            tolerance=tolerance,
            power=power,
            radius=radius,
            pixel=pixel,
            raster_folder=folder,
            output_path=output,
            grid_path=grid_path,
            attribute_paths=None if mode == OUTPUT_SINGLE else outputs,
        )
        result = run_idw_job(job, context, feedback)

        loaded = set()
        for info in result["layers"]:
            path = info["output"]
            if path in loaded:
                continue
            loaded.add(path)
            details = QgsProcessingContext.LayerDetails(
                os.path.splitext(os.path.basename(path))[0], context.project(), self.OUTPUT)
            details.setPostProcessor(_StylePostProcessor.create(info["mean_field"]))
            context.addLayerToLoadOnCompletion(path, details)
        if result.get("grid"):
            context.addLayerToLoadOnCompletion(result["grid"], QgsProcessingContext.LayerDetails(
                os.path.splitext(os.path.basename(result["grid"]))[0], context.project(), self.OUTPUT_GRID))

        for info in result["layers"]:
            feedback.pushInfo(tr("done_line", label=info["label"], n=info["n"]))
        return {self.OUTPUT: result["output"], self.OUTPUT_GRID: result.get("grid"),
                self.RASTER_FOLDER: folder}

    def cross_validated_params(self, boundary, points, fields, extent, tolerance,
                               power, radius, max_n, context, feedback):
        """
        (power, radius, max_neighbours) for each field chosen by its own cross-validation;
        each attribute has its own spatial dependence and variability. Falls back to the
        given values.
        """
        geom = boundary_geometry(boundary.getFeatures())
        px, py, _, _ = field_cell_centres(geom)
        rect = buffered(extent, tolerance)
        crs = boundary.sourceCrs()
        out = []
        for f in fields:
            if feedback.isCanceled():
                raise QgsProcessingException(tr("canceled"))
            label = f"{f} ({points.sourceName()})"
            feedback.pushInfo(tr("cv_all_progress", label=label))
            xs, ys, zs = extract_points(points, f, rect, crs, context.transformContext())
            typical, cover, nearest = coverage_distances(px, py, xs, ys, return_nearest=True)
            res = None
            if cover:
                res = suggest_parameters(xs, ys, zs, edge_distances(geom, xs, ys), cover, typical,
                                         pixels=(px, py))
            if res is None or res.get("error"):
                reason = (tr("cv_reason_cover") if res is None else
                          tr("cv_few", n=res["n_val"], min=CV_MIN_VALIDATION)
                          if res["error"] == "few" else tr("cv_failed"))
                feedback.reportError(tr("alg_log_auto_fail", label=label, reason=reason,
                                        p=f"{power:g}", r=f"{radius:g} m"), fatalError=False)
                out.append((power, radius, max_n))
                continue
            feedback.pushInfo(tr("alg_log_auto", label=label, p=f"{res['power']:g}",
                                 kmax=res["max_neighbours"], r=f"{res['radius']:.1f}",
                                 rmse=f"{res['best_rmse']:.4g}"))
            out.append((res["power"], res["radius"], res["max_neighbours"]))
        return out
