# -*- coding: utf-8 -*-
"""AgriPrecisa: Processing provider (Processing Toolbox entry)."""

import os

from qgis.PyQt.QtGui import QIcon
from qgis.core import QgsProcessingProvider

from .alg_idw_grid import IdwGridAlgorithm
from .alg_dtm_rows import DtmRowCropsAlgorithm
from .alg_batch_shapefile import BatchShapefileAlgorithm

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icon.png")


class AgriPrecisaProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(IdwGridAlgorithm())
        self.addAlgorithm(DtmRowCropsAlgorithm())
        self.addAlgorithm(BatchShapefileAlgorithm())

    def id(self):
        return "agriprecisa"

    def name(self):
        return "AgriPrecisa"

    def icon(self):
        return QIcon(ICON)
