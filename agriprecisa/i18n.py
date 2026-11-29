# -*- coding: utf-8 -*-
"""
AgriPrecisa: interface texts in Portuguese, English and Spanish.

The language follows the QGIS interface locale: pt* -> Portuguese,
es* -> Spanish, anything else -> English.

To add or change a text, edit the STRINGS dictionary. Every key must have
the three languages (checked by tests/test_i18n.py).
"""

_LANG = None

# Last plugin version for which every Help text (help_page*, *_more, alg_help) was reviewed.
# Must be updated together with "version=" in metadata.txt (checked by tests/test_package.py).
HELP_REVIEWED_VERSION = "2.5.0"


def current_language():
    global _LANG
    if _LANG is not None:
        return _LANG
    locale = ""
    try:
        from qgis.core import QgsApplication
        locale = QgsApplication.locale() or ""
    except Exception:
        locale = ""
    if not locale:
        try:
            from qgis.PyQt.QtCore import QLocale
            locale = QLocale.system().name()
        except Exception:
            locale = "en"
    locale = locale.lower()
    _LANG = "pt" if locale.startswith("pt") else "es" if locale.startswith("es") else "en"
    return _LANG


def set_language(lang):
    """Force a language ('pt', 'en' or 'es'); used by tests."""
    global _LANG
    _LANG = lang


def tr(key, **kwargs):
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(current_language()) or entry["en"]
    return text.format(**kwargs) if kwargs else text


def fmt(value, decimals=0):
    """Number in the interface language: 4.969 / 39,8 (pt, es) or 4,969 / 39.8 (en)."""
    if value is None:
        return "-"
    text = f"{value:,.{decimals}f}"  # 4,969.8
    if current_language() in ("pt", "es"):
        text = text.replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    return text


STRINGS = {
    # ---------------------------------------------------------------- general
    "help": {"pt": "Ajuda", "en": "Help", "es": "Ayuda"},
    "next": {"pt": "Próximo >", "en": "Next >", "es": "Siguiente >"},
    "back": {"pt": "< Voltar", "en": "< Back", "es": "< Atrás"},
    "run": {"pt": "Executar", "en": "Run", "es": "Ejecutar"},
    "cancel": {"pt": "Cancelar", "en": "Cancel", "es": "Cancelar"},
    "browse": {"pt": "Procurar...", "en": "Browse...", "es": "Examinar..."},
    "ok": {"pt": "OK", "en": "OK", "es": "OK"},
    "not_meters": {"pt": "NÃO está em metros", "en": "NOT in metres", "es": "NO está en metros"},
    "no_limit": {"pt": "Sem limite", "en": "No limit", "es": "Sin límite"},
    "starting": {"pt": "Iniciando...", "en": "Starting...", "es": "Iniciando..."},
    "canceled": {"pt": "Processamento cancelado pelo usuário.",
                 "en": "Processing canceled by the user.",
                 "es": "Procesamiento cancelado por el usuario."},
    "error_title": {"pt": "Erro no processamento", "en": "Processing error",
                    "es": "Error en el procesamiento"},
    "warnings": {"pt": "Avisos:", "en": "Warnings:", "es": "Avisos:"},
    "group_name": {"pt": "Interpolados", "en": "Interpolated", "es": "Interpolados"},
    "selected_features": {"pt": "feições selecionadas", "en": "selected features",
                          "es": "entidades seleccionadas"},
    "project_layer_title": {"pt": "Reprojete a camada", "en": "Reproject the layer",
                            "es": "Reproyecte la capa"},
    "project_title": {"pt": "SRC do projeto", "en": "Project CRS", "es": "SRC del proyecto"},

    # ---------------------------------------------------------------- plugin
    "action_idw": {"pt": "IDW em grade vetorial...", "en": "IDW vector grid...",
                   "es": "IDW en cuadrícula vectorial..."},
    "action_idw_tip": {
        "pt": "Interpolação IDW, grade vetorial do tamanho do pixel e mapas graduados",
        "en": "IDW interpolation, pixel-sized vector grid and graduated maps",
        "es": "Interpolación IDW, cuadrícula vectorial del tamaño del píxel y mapas graduados"},
    "action_help": {"pt": "Documentação do AgriPrecisa", "en": "AgriPrecisa documentation",
                    "es": "Documentación de AgriPrecisa"},
    "wizard_title": {"pt": "AgriPrecisa | IDW em grade vetorial",
                     "en": "AgriPrecisa | IDW vector grid",
                     "es": "AgriPrecisa | IDW en cuadrícula vectorial"},

    # ---------------------------------------------------------------- page 1
    "p1_title": {"pt": "Etapa 1 de 4: Contorno da área, grade vetorial e pasta de saída",
                 "en": "Step 1 of 4: Field boundary, vector grid and output folder",
                 "es": "Paso 1 de 4: Contorno del área, cuadrícula vectorial y carpeta de salida"},
    "p1_subtitle": {"pt": "Escolha o polígono do talhão, a grade vetorial e onde os resultados serão salvos.",
                    "en": "Choose the field polygon, the vector grid and where results will be saved.",
                    "es": "Elija el polígono del lote, la cuadrícula vectorial y dónde se guardarán los resultados."},
    "p1_boundary": {"pt": "Camada de contorno (polígono):", "en": "Boundary layer (polygon):",
                    "es": "Capa de contorno (polígono):"},
    "p1_selected_only": {"pt": "Usar apenas as feições selecionadas",
                         "en": "Use selected features only",
                         "es": "Usar solo las entidades seleccionadas"},
    "p1_tolerance": {"pt": "Tolerância além do contorno:", "en": "Tolerance beyond boundary:",
                     "es": "Tolerancia más allá del contorno:"},
    "p1_folder": {"pt": "Pasta de saída:", "en": "Output folder:", "es": "Carpeta de salida:"},
    "p1_grid_group": {"pt": "Grade vetorial", "en": "Vector grid", "es": "Cuadrícula vectorial"},
    "p1_grid_new": {"pt": "Gerar grade nova", "en": "Create a new grid", "es": "Crear cuadrícula nueva"},
    "p1_cell_size": {"pt": "Tamanho da célula:", "en": "Cell size:", "es": "Tamaño de la celda:"},
    "p1_grid_existing": {"pt": "Usar grade existente:", "en": "Use an existing grid:",
                         "es": "Usar cuadrícula existente:"},
    "p1_grid_new_hint": {
        "pt": "A grade será salva como \"{name}\": só a grade, com as células recortadas pelo talhão e o ID (1, 2, 3...). As médias interpoladas vão para os arquivos escolhidos na Etapa 4.",
        "en": "The grid will be saved as \"{name}\": only the grid, with the cells clipped by the field and the ID (1, 2, 3...). The interpolated means go to the files chosen in step 4.",
        "es": "La cuadrícula se guardará como \"{name}\": solo la cuadrícula, con las celdas recortadas por el lote y el ID (1, 2, 3...). Las medias interpoladas van a los archivos elegidos en el paso 4.",
    },
    "p1_grid_existing_hint": {
        "pt": "Serão usadas apenas as células que tocam o talhão, com as colunas da própria grade. Nenhuma Grade Padrão é criada; as médias vão para os arquivos escolhidos na Etapa 4.",
        "en": "Only the cells touching the field are used, with the grid's own columns. No Grade Padrão is created; the means go to the files chosen in step 4.",
        "es": "Solo se usan las celdas que tocan el lote, con las columnas de la propia cuadrícula. No se crea la Grade Padrão; las medias van a los archivos elegidos en el paso 4.",
    },
    "p1_grid_err_choose": {"pt": "Escolha a camada da grade existente.", "en": "Choose the existing grid layer.",
                           "es": "Elija la capa de la cuadrícula existente."},
    "p1_grid_err_outside": {"pt": "Nenhuma célula da grade escolhida toca o talhão.",
                            "en": "No cell of the chosen grid touches the field.",
                            "es": "Ninguna celda de la cuadrícula elegida toca el lote."},
    "p3_pixel_tip": {"pt": "O pixel da interpolação não pode ser maior que a célula da grade ({cell} m): cada célula precisa conter pixels para calcular a média.",
                     "en": "The interpolation pixel cannot be larger than the grid cell ({cell} m): each cell must contain pixels to compute the mean.",
                     "es": "El píxel de la interpolación no puede ser mayor que la celda de la cuadrícula ({cell} m): cada celda debe contener píxeles para calcular la media."},
    "p4_grid_new": {
        "pt": "nova, salva sozinha como {name}",
        "en": "new, saved alone as {name}",
        "es": "nueva, guardada sola como {name}",
    },
    "p4_grid_existing": {"pt": "existente: {name} (células de cerca de {cell} m)",
                         "en": "existing: {name} (cells of about {cell} m)",
                         "es": "existente: {name} (celdas de unos {cell} m)"},
    "log_grid_existing": {"pt": "Usando a grade existente (células que tocam o talhão)...",
                          "en": "Using the existing grid (cells touching the field)...",
                          "es": "Usando la cuadrícula existente (celdas que tocan el lote)..."},
    "log_grid_saved": {
        "pt": "Grade Padrão salva: {path}",
        "en": "Standard grid saved: {path}",
        "es": "Cuadrícula estándar guardada: {path}"},
    "alg_p_cell": {"pt": "Tamanho da célula da grade (m)", "en": "Grid cell size (m)",
                   "es": "Tamaño de la celda de la cuadrícula (m)"},
    "alg_p_grid": {"pt": "Grade existente (opcional; substitui o tamanho da célula)",
                   "en": "Existing grid (optional; replaces the cell size)",
                   "es": "Cuadrícula existente (opcional; reemplaza el tamaño de la celda)"},
    "alg_err_pixel_cell": {"pt": "O pixel ({pixel} m) não pode ser maior que a célula da grade ({cell} m).",
                           "en": "The pixel ({pixel} m) cannot be larger than the grid cell ({cell} m).",
                           "es": "El píxel ({pixel} m) no puede ser mayor que la celda ({cell} m)."},
    "p1_folder_from_last": {"pt": "Última pasta usada.", "en": "Last folder used.",
                            "es": "Última carpeta usada."},
    "p1_folder_from_project": {
        "pt": "Subpasta AgriPrecisa dentro da pasta do projeto (será criada se não existir).",
        "en": "AgriPrecisa subfolder inside the project folder (created if it does not exist).",
        "es": "Subcarpeta AgriPrecisa dentro de la carpeta del proyecto (se creará si no existe)."},
    "p1_folder_none": {
        "pt": "Salve o projeto do QGIS para usar a pasta dele, ou escolha uma pasta.",
        "en": "Save the QGIS project to use its folder, or choose a folder.",
        "es": "Guarde el proyecto de QGIS para usar su carpeta, o elija una carpeta."},
    "p1_folder_dialog": {"pt": "Pasta para salvar os mapas interpolados",
                         "en": "Folder to save the interpolated maps",
                         "es": "Carpeta para guardar los mapas interpolados"},
    "p1_no_polygons": {"pt": "Nenhuma camada de polígonos encontrada no projeto.",
                       "en": "No polygon layer found in the project.",
                       "es": "No se encontró ninguna capa de polígonos en el proyecto."},
    "p1_crs_info": {"pt": "SRC do contorno: {layer_crs} ({ok_l})<br>SRC do projeto: {project_crs} ({ok_p})",
                    "en": "Boundary CRS: {layer_crs} ({ok_l})<br>Project CRS: {project_crs} ({ok_p})",
                    "es": "SRC del contorno: {layer_crs} ({ok_l})<br>SRC del proyecto: {project_crs} ({ok_p})"},
    "p1_err_choose": {"pt": "Escolha uma camada de polígonos para o contorno.",
                      "en": "Choose a polygon layer for the boundary.",
                      "es": "Elija una capa de polígonos para el contorno."},
    "p1_err_empty": {"pt": "A camada de contorno não possui feições com geometria.",
                     "en": "The boundary layer has no features with geometry.",
                     "es": "La capa de contorno no tiene entidades con geometría."},
    "p1_err_crs": {
        "pt": "A camada '{name}' está em {crs}, que não é um sistema projetado em metros.\n\n"
              "Reprojete a camada (Vetor > Gerenciar dados > Reprojetar camada), por exemplo "
              "para SIRGAS 2000 / UTM 22S (EPSG:31982), e execute novamente.",
        "en": "Layer '{name}' is in {crs}, which is not a projected system in metres.\n\n"
              "Reproject the layer (Vector > Data Management Tools > Reproject Layer) to a "
              "projected CRS such as UTM and run again.",
        "es": "La capa '{name}' está en {crs}, que no es un sistema proyectado en metros.\n\n"
              "Reproyecte la capa (Vectorial > Herramientas de gestión de datos > Reproyectar capa) "
              "a un SRC proyectado, por ejemplo UTM, y ejecute de nuevo."},
    "p1_ask_project_crs": {
        "pt": "O projeto está em {crs}, que não é um sistema projetado em metros.\n\n"
              "Recomenda-se ajustar em Projeto > Propriedades > SRC. Os cálculos usam o SRC "
              "do contorno, então é possível continuar.\n\nDeseja continuar mesmo assim?",
        "en": "The project is in {crs}, which is not a projected system in metres.\n\n"
              "It is recommended to change it in Project > Properties > CRS. Calculations use "
              "the boundary CRS, so you may continue.\n\nContinue anyway?",
        "es": "El proyecto está en {crs}, que no es un sistema proyectado en metros.\n\n"
              "Se recomienda ajustarlo en Proyecto > Propiedades > SRC. Los cálculos usan el SRC "
              "del contorno, así que es posible continuar.\n\n¿Desea continuar de todos modos?"},
    "p1_err_folder": {"pt": "Escolha uma pasta de saída. Não foi possível criar ou gravar na pasta informada.",
                      "en": "Choose an output folder. The folder could not be created or written to.",
                      "es": "Elija una carpeta de salida. No se pudo crear ni escribir en la carpeta indicada."},
    "help_page1": {
        "pt": "<b>Etapa 1: por que delimitar a área e escolher a grade</b><br><br>O que cada campo faz está no painel à direita. Aqui está o conceito por trás da etapa.<br><br><b>Área de interesse:</b> a interpolação só faz sentido onde há amostras. O contorno do talhão limita o cálculo e evita estimar valores em áreas sem dados, onde o IDW apenas repetiria as amostras da borda.<br><br><b>Efeito de borda:</b> perto do limite do talhão o pixel tem vizinhas só de um lado, e a estimativa fica menos confiável. Por isso a tolerância aceita amostras um pouco fora do contorno e a interpolação cobre o talhão com 100 m de margem: os pixels da borda ganham vizinhas dos dois lados.<br><br><b>Da superfície contínua para a célula de manejo:</b> o raster interpolado é uma superfície contínua, mas a máquina aplica insumos por área. A grade vetorial transforma a superfície em células de tamanho fixo, cada uma com a média dos pixels que contém (estatística zonal). O tamanho da célula deve combinar com a largura de trabalho da máquina (por exemplo, a faixa do distribuidor) e com a densidade amostral: células muito menores que a distância entre amostras não acrescentam informação real ao mapa.<br><br><b>Sistema em metros:</b> distâncias, áreas, raio e tamanho da célula são medidos em metros. Em graus (EPSG:4326) o tamanho de um grau de longitude muda com a latitude, e os cálculos ficariam distorcidos.",
        "en": "<b>Step 1: why delimit the area and choose the grid</b><br><br>What each field does is in the panel on the right. Here is the concept behind this step.<br><br><b>Area of interest:</b> interpolation only makes sense where there are samples. The field boundary limits the computation and avoids estimating values where there are no data, where IDW would only repeat the border samples.<br><br><b>Edge effect:</b> near the field limit a pixel has neighbours on one side only, and the estimate is less reliable. That is why the tolerance accepts samples slightly outside the boundary and the interpolation covers the field with a 100 m margin: border pixels get neighbours on both sides.<br><br><b>From a continuous surface to a management cell:</b> the interpolated raster is a continuous surface, but machines apply inputs by area. The vector grid turns the surface into cells of fixed size, each holding the mean of its pixels (zonal statistics). The cell size should match the working width of the machine (for example, the spreader swath) and the sampling density: cells much smaller than the distance between samples add no real information to the map.<br><br><b>CRS in metres:</b> distances, areas, radius and cell size are measured in metres. In degrees (EPSG:4326) the length of a degree of longitude changes with latitude, and the computations would be distorted.",
        "es": "<b>Paso 1: por qué delimitar el área y elegir la cuadrícula</b><br><br>Lo que hace cada campo está en el panel de la derecha. Aquí está el concepto detrás del paso.<br><br><b>Área de interés:</b> la interpolación solo tiene sentido donde hay muestras. El contorno del lote limita el cálculo y evita estimar valores en áreas sin datos, donde el IDW solo repetiría las muestras del borde.<br><br><b>Efecto de borde:</b> cerca del límite del lote el píxel tiene vecinas de un solo lado, y la estimación es menos confiable. Por eso la tolerancia acepta muestras algo fuera del contorno y la interpolación cubre el lote con 100 m de margen: los píxeles del borde reciben vecinas de ambos lados.<br><br><b>De la superficie continua a la celda de manejo:</b> el ráster interpolado es una superficie continua, pero la máquina aplica insumos por área. La cuadrícula vectorial transforma la superficie en celdas de tamaño fijo, cada una con la media de sus píxeles (estadística zonal). El tamaño de la celda debe combinar con el ancho de trabajo de la máquina (por ejemplo, la franja de la abonadora) y con la densidad de muestreo: celdas mucho menores que la distancia entre muestras no agregan información real al mapa.<br><br><b>Sistema en metros:</b> distancias, áreas, radio y tamaño de celda se miden en metros. En grados (EPSG:4326) el largo de un grado de longitud cambia con la latitud, y los cálculos quedarían distorsionados."},

    # ---------------------------------------------------------------- page 2
    "p2_title": {"pt": "Etapa 2 de 4: Pontos e atributos a interpolar",
                 "en": "Step 2 of 4: Points and fields to interpolate",
                 "es": "Paso 2 de 4: Puntos y atributos a interpolar"},
    "p2_subtitle": {"pt": "Expanda as camadas pelas setas e marque os atributos desejados.",
                    "en": "Expand the layers with the arrows and tick the fields you want.",
                    "es": "Expanda las capas con las flechas y marque los atributos deseados."},
    "p2_subtitle_area": {
        "pt": "Talhão: {area} ha. Expanda as camadas pelas setas e marque os atributos desejados.",
        "en": "Field: {area} ha. Expand the layers with the arrows and tick the fields you want.",
        "es": "Lote: {area} ha. Expanda las capas con las flechas y marque los atributos deseados."},
    "p2_count": {"pt": "{n} ({density} amostras/ha)", "en": "{n} ({density} samples/ha)",
                 "es": "{n} ({density} muestras/ha)"},
    "p2_tip_count": {
        "pt": "{inside} amostras dentro do talhão ({density} amostras/ha). Na interpolação "
              "serão usadas {used}, incluindo as que estão até {tol} m fora do contorno.",
        "en": "{inside} samples inside the field ({density} samples/ha). Interpolation "
              "will use {used}, including those up to {tol} m outside the boundary.",
        "es": "{inside} muestras dentro del lote ({density} muestras/ha). En la interpolación "
              "se usarán {used}, incluidas las que están hasta {tol} m fuera del contorno."},
    "p2_col_layer": {"pt": "Camada / atributo", "en": "Layer / field", "es": "Capa / atributo"},
    "p2_no_crs": {"pt": "sem SRC", "en": "no CRS", "es": "sin SRC"},
    "p2_tip_ok": {"pt": "{crs}: sistema projetado em metros, pronto para interpolar.",
                  "en": "{crs}: projected system in metres, ready to interpolate.",
                  "es": "{crs}: sistema proyectado en metros, listo para interpolar."},
    "p2_tip_geographic": {
        "pt": "{crs} é um sistema geográfico (graus). O sistema de coordenadas deverá ser projetado "
              "para um sistema em metros, por exemplo SIRGAS 2000 / UTM 22S (EPSG:31982). "
              "Use Vetor > Gerenciar dados > Reprojetar camada.",
        "en": "{crs} is a geographic system (degrees). The coordinate system must be projected to a "
              "system in metres, for example a UTM zone. Use Vector > Data Management Tools > "
              "Reproject Layer.",
        "es": "{crs} es un sistema geográfico (grados). El sistema de coordenadas deberá proyectarse "
              "a un sistema en metros, por ejemplo una zona UTM. Use Vectorial > Herramientas de "
              "gestión de datos > Reproyectar capa."},
    "p2_tip_not_meters": {
        "pt": "{crs} é projetado, mas a unidade não é o metro. O sistema de coordenadas deverá ser "
              "projetado para um sistema em metros, por exemplo SIRGAS 2000 / UTM 22S (EPSG:31982).",
        "en": "{crs} is projected but its unit is not the metre. The coordinate system must be "
              "projected to a system in metres, for example a UTM zone.",
        "es": "{crs} es proyectado, pero su unidad no es el metro. El sistema de coordenadas deberá "
              "proyectarse a un sistema en metros, por ejemplo una zona UTM."},
    "p2_tip_invalid": {
        "pt": "A camada não tem sistema de coordenadas definido. Defina o SRC correto e projete para "
              "um sistema em metros, por exemplo SIRGAS 2000 / UTM 22S (EPSG:31982).",
        "en": "The layer has no coordinate system. Set the correct CRS and project it to a system in "
              "metres, for example a UTM zone.",
        "es": "La capa no tiene sistema de coordenadas. Defina el SRC correcto y proyéctelo a un "
              "sistema en metros, por ejemplo una zona UTM."},
    "p2_col_points": {"pt": "Amostras no talhão (densidade)", "en": "Samples in field (density)",
                      "es": "Muestras en el lote (densidad)"},
    "expand_all": {"pt": "Expandir tudo", "en": "Expand all", "es": "Expandir todo"},
    "collapse_all": {"pt": "Recolher tudo", "en": "Collapse all", "es": "Contraer todo"},
    "check_all": {"pt": "Marcar tudo", "en": "Check all", "es": "Marcar todo"},
    "uncheck_all": {"pt": "Desmarcar tudo", "en": "Uncheck all", "es": "Desmarcar todo"},
    "p2_none": {"pt": "Nenhuma camada de pontos com atributos numéricos foi encontrada na área. "
                      "Volte e aumente a tolerância ou carregue as camadas de pontos no projeto.",
                "en": "No point layer with numeric fields was found in the area. Go back and "
                      "increase the tolerance or load the point layers into the project.",
                "es": "No se encontró ninguna capa de puntos con atributos numéricos en el área. "
                      "Vuelva y aumente la tolerancia o cargue las capas de puntos en el proyecto."},
    "p2_found": {"pt": "{n} camada(s) de pontos encontrada(s) na área.",
                 "en": "{n} point layer(s) found in the area.",
                 "es": "{n} capa(s) de puntos encontrada(s) en el área."},
    "p2_err_none": {"pt": "Marque pelo menos um atributo para interpolar.",
                    "en": "Tick at least one field to interpolate.",
                    "es": "Marque al menos un atributo para interpolar."},
    "p2_err_crs": {"pt": "As camadas abaixo não estão em um sistema projetado em metros:\n\n{layers}"
                         "\n\nReprojete-as e execute novamente.",
                   "en": "The layers below are not in a projected system in metres:\n\n{layers}"
                         "\n\nReproject them and run again.",
                   "es": "Las capas siguientes no están en un sistema proyectado en metros:\n\n{layers}"
                         "\n\nReproyéctelas y ejecute de nuevo."},
    "help_page2": {
        "pt": "<b>Etapa 2: amostragem e variabilidade espacial</b><br><br>O que cada campo faz está no painel à direita. Aqui está o conceito por trás da etapa.<br><br><b>Densidade amostral:</b> número de amostras por hectare. Ela define o menor detalhe que o mapa consegue mostrar: com 1 amostra/ha (grade de 100 m), manchas menores que algumas dezenas de metros não aparecem, por mais fino que seja o pixel. Sensores em passadas (como a condutividade elétrica) têm centenas de pontos por hectare, mas concentrados nas linhas, com vãos entre elas.<br><br><b>Um atributo, um mapa:</b> cada atributo (argila, pH, CE, produtividade) tem sua própria dependência espacial, isto é, a distância até a qual valores próximos se parecem. Por isso cada um é interpolado separadamente e, na Etapa 3, recebe seus próprios parâmetros.<br><br><b>Amostras fora do talhão:</b> pontos até a distância da tolerância entram na interpolação para melhorar a borda, mas a densidade considera só os que estão dentro do talhão.",
        "en": "<b>Step 2: sampling and spatial variability</b><br><br>What each field does is in the panel on the right. Here is the concept behind this step.<br><br><b>Sampling density:</b> samples per hectare. It sets the smallest detail the map can show: with 1 sample/ha (100 m grid), patches smaller than a few tens of metres do not appear, however fine the pixel. Sensors on passes (such as electrical conductivity) have hundreds of points per hectare, but concentrated on the lines, with gaps between them.<br><br><b>One attribute, one map:</b> each attribute (clay, pH, EC, yield) has its own spatial dependence, that is, the distance up to which nearby values are alike. So each one is interpolated separately and, in step 3, gets its own parameters.<br><br><b>Samples outside the field:</b> points within the tolerance enter the interpolation to improve the border, but the density counts only those inside the field.",
        "es": "<b>Paso 2: muestreo y variabilidad espacial</b><br><br>Lo que hace cada campo está en el panel de la derecha. Aquí está el concepto detrás del paso.<br><br><b>Densidad de muestreo:</b> muestras por hectárea. Define el menor detalle que el mapa puede mostrar: con 1 muestra/ha (grilla de 100 m), manchas menores que algunas decenas de metros no aparecen, por más fino que sea el píxel. Los sensores en pasadas (como la conductividad eléctrica) tienen cientos de puntos por hectárea, pero concentrados en las líneas, con huecos entre ellas.<br><br><b>Un atributo, un mapa:</b> cada atributo (arcilla, pH, CE, rendimiento) tiene su propia dependencia espacial, es decir, la distancia hasta la cual los valores cercanos se parecen. Por eso cada uno se interpola por separado y, en el paso 3, recibe sus propios parámetros.<br><br><b>Muestras fuera del lote:</b> los puntos dentro de la tolerancia entran en la interpolación para mejorar el borde, pero la densidad cuenta solo los que están dentro del lote."},
    "p1_panel": {
        "pt": "<b>Opções desta etapa</b><br><br><b>Camada de contorno:</b> polígono que delimita o talhão. O retângulo envolvente dele, acrescido de 100 m de margem, define a área da interpolação, e o contorno recorta a grade final depois do cálculo das médias. Se houver feições selecionadas, é possível usar apenas elas (por exemplo, um talhão de uma camada com vários).<br><br><b>Tolerância:</b> distância, em metros, além do contorno em que os pontos ainda são aceitos. Inclui amostras que ficaram um pouco fora do limite, por exemplo em manobras. Também define quais camadas de pontos aparecem na próxima etapa.<br><br><b>Grade vetorial:</b> gere uma grade nova escolhendo o tamanho da célula (por exemplo, 10 × 10 m) ou use uma grade criada antes. A grade gerada fica só com a coluna ID, numerada de 1 em 1 a partir de 1 (os atributos criados automaticamente são removidos). A interpolação cobre o retângulo do talhão com 100 m de margem; a média é calculada em cada célula inteira e só depois a grade é recortada pelo contorno, para nenhuma célula da borda ficar sem valor.<br><br><b>Pasta de saída:</b> onde ficam os rasters interpolados (GeoTIFF) , as camadas interpoladas (em um arquivo ou um por atributo, escolhidos na Etapa 4) e, quando a grade é gerada aqui, <i>[contorno]_Grade Padrão_[célula]x[célula].shp</i>, só com a grade recortada pelo talhão e o ID numerado de 1 em 1 a partir de 1. <i>Exemplo:</i> talhão Area12 e célula de 10 m geram Area12_Grade Padrão_10x10.shp. Vem preenchida com a última pasta usada ou, na primeira vez, com a subpasta AgriPrecisa dentro da pasta do projeto, criada automaticamente.<br><br><b>Sistema de coordenadas:</b> o contorno e os pontos precisam estar em um sistema projetado em metros, como SIRGAS 2000 / UTM 22S (EPSG:31982).",
        "en": "<b>Options of this step</b><br><br><b>Boundary layer:</b> polygon delimiting the field. Its bounding box, plus a 100 m margin, defines the interpolation area, and the boundary clips the final grid after the means are computed. If features are selected, you can use only them (e.g. one field from a layer with many).<br><br><b>Tolerance:</b> distance, in metres, beyond the boundary within which points are still accepted. It keeps samples slightly outside the limit, e.g. from machine turns. It also defines which point layers are listed in the next step.<br><br><b>Vector grid:</b> create a new grid choosing the cell size (e.g. 10 × 10 m) or use a grid created before. The created grid keeps only the ID column, numbered 1, 2, 3... (the columns created automatically are removed). Interpolation covers the field rectangle plus a 100 m margin; the mean is computed in each whole cell and only then the grid is clipped by the boundary, so no border cell is left without value.<br><br><b>Output folder:</b> where the interpolated rasters (GeoTIFF) , the interpolated layers (in one file or one per attribute, chosen in step 4) and, when the grid is created here, <i>[boundary]_Grade Padrão_[cell]x[cell].shp</i>, with only the grid clipped by the field and the ID numbered 1, 2, 3..., are saved. <i>Example:</i> field Area12 and 10 m cells give Area12_Grade Padrão_10x10.shp. It is filled with the last folder used or, the first time, with the AgriPrecisa subfolder inside the project folder, created automatically.<br><br><b>Coordinate system:</b> boundary and points must be in a projected CRS in metres, such as a UTM zone.",
        "es": "<b>Opciones de este paso</b><br><br><b>Capa de contorno:</b> polígono que delimita el lote. Su rectángulo envolvente, más 100 m de margen, define el área de interpolación, y el contorno recorta la cuadrícula final después del cálculo de las medias. Si hay entidades seleccionadas, se pueden usar solo ellas (por ejemplo, un lote de una capa con varios).<br><br><b>Tolerancia:</b> distancia, en metros, más allá del contorno dentro de la cual los puntos aún se aceptan. Incluye muestras algo fuera del límite, por ejemplo en maniobras. También define qué capas de puntos aparecen en el siguiente paso.<br><br><b>Cuadrícula vectorial:</b> cree una cuadrícula nueva eligiendo el tamaño de la celda (por ejemplo, 10 × 10 m) o use una creada antes. La cuadrícula generada queda solo con la columna ID, numerada de 1 en 1 desde 1 (las columnas creadas automáticamente se eliminan). La interpolación cubre el rectángulo del lote con 100 m de margen; la media se calcula en cada celda entera y solo después la cuadrícula se recorta por el contorno, para que ninguna celda del borde quede sin valor.<br><br><b>Carpeta de salida:</b> donde se guardan los ráster interpolados (GeoTIFF) , las capas interpoladas (en un archivo o uno por atributo, elegidos en el paso 4) y, cuando la cuadrícula se genera aquí, <i>[contorno]_Grade Padrão_[celda]x[celda].shp</i>, solo con la cuadrícula recortada por el lote y el ID numerado de 1 en 1 desde 1. <i>Ejemplo:</i> lote Area12 y celda de 10 m generan Area12_Grade Padrão_10x10.shp. Viene con la última carpeta usada o, la primera vez, con la subcarpeta AgriPrecisa dentro de la carpeta del proyecto, creada automáticamente.<br><br><b>Sistema de coordenadas:</b> el contorno y los puntos deben estar en un SRC proyectado en metros, como una zona UTM.",
    },
    "p2_panel": {
        "pt": "<b>Opções desta etapa</b><br><br>Aparecem apenas as camadas de pontos com amostras dentro do contorno ampliado pela tolerância. O cabeçalho mostra a área do talhão em hectares.<br><br><b>Amostras no talhão (densidade):</b> na linha de cada camada, o número de pontos dentro do talhão. Entre parênteses está a densidade amostral (amostras/ha), que indica o quanto a amostragem consegue captar a variabilidade espacial: quanto menor a densidade, maior a distância entre amostras e mais suavizado tende a ficar o mapa. Passe o cursor sobre o número para ver quantas amostras serão usadas na interpolação, incluindo a tolerância.<br><br>O código EPSG aparece entre colchetes após o nome de cada camada. O ícone de alerta à direita indica que a camada não está em um sistema projetado em metros; passe o cursor sobre ele para ver como corrigir.<br><br>Clique na <b>seta</b> de cada camada para expandir ou recolher os atributos numéricos e marque os que deseja interpolar. Marcar a camada seleciona todos os atributos dela.<br><br>Cada atributo marcado gera um raster interpolado e uma coluna nas camadas interpoladas.",
        "en": "<b>Options of this step</b><br><br>Only point layers with samples inside the boundary enlarged by the tolerance are listed. The header shows the field area in hectares.<br><br><b>Samples in field (density):</b> on each layer row, the number of points inside the field. In brackets is the sampling density (samples/ha), which indicates how well the sampling captures spatial variability: the lower the density, the larger the distance between samples and the smoother the map tends to be. Hover over the number to see how many samples interpolation will use, including the tolerance.<br><br>The EPSG code is shown in brackets after each layer name. The warning icon on the right means the layer is not in a projected system in metres; hover over it to see how to fix it.<br><br>Click the <b>arrow</b> of each layer to expand or collapse its numeric fields and tick the ones to interpolate. Ticking a layer selects all of its fields.<br><br>Each ticked field produces an interpolated raster and a column in the interpolated layers.",
        "es": "<b>Opciones de este paso</b><br><br>Solo aparecen las capas de puntos con muestras dentro del contorno ampliado por la tolerancia. El encabezado muestra el área del lote en hectáreas.<br><br><b>Muestras en el lote (densidad):</b> en la fila de cada capa, el número de puntos dentro del lote. Entre paréntesis está la densidad de muestreo (muestras/ha), que indica cuánto capta el muestreo la variabilidad espacial: cuanto menor la densidad, mayor la distancia entre muestras y más suavizado tiende a quedar el mapa. Pase el cursor sobre el número para ver cuántas muestras usará la interpolación, incluida la tolerancia.<br><br>El código EPSG aparece entre corchetes tras el nombre de cada capa. El icono de alerta a la derecha indica que la capa no está en un sistema proyectado en metros; pase el cursor sobre él para ver cómo corregirlo.<br><br>Haga clic en la <b>flecha</b> de cada capa para expandir o contraer sus atributos numéricos y marque los que desea interpolar. Marcar la capa selecciona todos sus atributos.<br><br>Cada atributo marcado genera un ráster interpolado y una columna en las capas interpoladas.",
    },
    "p3_neigh_link": {
        "pt": "Saiba mais sobre mínimo e máximo de vizinhas",
        "en": "Learn more about minimum and maximum of neighbours",
        "es": "Saber más sobre mínimo y máximo de vecinas"},

    # ---------------------------------------------------------------- page 3
    "p3_title": {"pt": "Etapa 3 de 4: Parâmetros da interpolação IDW",
                 "en": "Step 3 of 4: IDW interpolation parameters",
                 "es": "Paso 3 de 4: Parámetros de la interpolación IDW"},
    "p3_subtitle": {
        "pt": "Ajuste a potência e o tamanho do pixel; o ajuste automático escolhe também o número de vizinhas.",
        "en": "Set the power and the pixel size; the auto-fit also chooses the number of neighbours.",
        "es": "Ajuste la potencia y el tamaño del píxel; el ajuste automático elige también el número de vecinas."},
    "p3_power": {"pt": "Potência (P):", "en": "Power (P):", "es": "Potencia (P):"},
    "p3_radius": {"pt": "Raio de busca:", "en": "Search radius:", "es": "Radio de búsqueda:"},
    "p3_pixel": {"pt": "Tamanho do pixel:", "en": "Pixel size:", "es": "Tamaño del píxel:"},
    "p3_estimate": {"pt": "Raster estimado: {ncol} colunas x {nrow} linhas = {total} pixels por atributo.",
                    "en": "Estimated raster: {ncol} columns x {nrow} rows = {total} pixels per field.",
                    "es": "Ráster estimado: {ncol} columnas x {nrow} filas = {total} píxeles por atributo."},
    "p3_big": {"pt": "<b>Atenção:</b> grade muito grande; o processamento pode demorar bastante.",
               "en": "<b>Warning:</b> very large grid; processing may take a long time.",
               "es": "<b>Atención:</b> cuadrícula muy grande; el procesamiento puede tardar bastante."},
    "help_page3": {
        "pt": "<b>Etapa 3: Parâmetros do IDW</b><br><br>O IDW (inverso da distância ponderada) estima cada pixel pela média das amostras vizinhas, dando mais peso às mais próximas.<br><br><b>Cada atributo tem seus próprios parâmetros</b>, porque a dependência espacial e a variabilidade mudam de um atributo para outro. Escolha o atributo no topo; os controles e a prévia passam a valer para ele. A tabela mostra os parâmetros de todos e a origem de cada um (padrão, automático ou manual).<br><br><b>Potência P</b> (barra de 0,5 a 5,0): quanto maior, mais rápido o peso cai com a distância e mais o pixel se parece com a amostra mais próxima.<br><b>Vizinhas por pixel:</b> cada pixel usa no mínimo 4 e no máximo 16 amostras (padrão), sempre as mais próximas. O <b>Ajuste automático</b> escolhe o máximo de cada atributo, entre 4 e 32, junto com o P. O máximo de cada atributo aparece na coluna <b>Vizinhas</b> da tabela.<br><b>Avançado: raio de busca</b> (recolhido; clique no título para abrir). O raio só economiza cálculo em amostragens muito densas. No fim do quadro há um link que explica a regra das vizinhas. Se o raio alcançar menos de 4 amostras, as 4 mais próximas são usadas mesmo fora dele, e um aviso em laranja mostra em quantos % do talhão isso acontece; se alcançar mais que o máximo, só as mais próximas entram. É dado em múltiplos da distância de cobertura (1× a 10×), e começa no valor que alcança o máximo de vizinhas em 95% do talhão e o mínimo em todo ele (o ajuste automático recalcula do mesmo modo). Mover a barra não muda o mapa enquanto o raio não limitar a busca.<br><b>Ajuste automático / para todos:</b> a validação cruzada testa combinações de P e máximo de vizinhas e indica, para cada atributo, a de menor erro.<br><b>Prévia do mapa:</b> ocupa a coluna da direita e muda a cada ajuste. <b>Mostrar amostras</b> liga ou desliga os pontos.<br><b>Tamanho do pixel:</b> lado de cada pixel da interpolação. Começa igual ao tamanho da célula da grade escolhido na Etapa 1 e não pode ser maior que ele, porque cada célula precisa conter pixels para o cálculo da média. Pixels menores deixam a média de cada célula mais representativa, mas o cálculo fica mais lento.",
        "en": "<b>Step 3: IDW parameters</b><br><br>IDW (Inverse Distance Weighting) estimates each pixel as the average of nearby samples, giving more weight to the closest ones.<br><br><b>Each attribute has its own parameters</b>, because spatial dependence and variability change from one attribute to another. Choose the attribute at the top; the controls and the preview then apply to it. The table shows the parameters of all attributes and where each came from (default, auto-fit or manual).<br><br><b>Power P</b> (slider from 0.5 to 5.0): the higher it is, the faster the weight falls with distance and the more the pixel resembles the nearest sample.<br><b>Neighbours per pixel:</b> each pixel uses at least 4 and at most 16 samples (default), always the nearest ones. <b>Auto-fit</b> chooses the maximum of each attribute, between 4 and 32, together with P. The maximum of each attribute is shown in the <b>Neighbours</b> column of the table.<br><b>Advanced: search radius</b> (collapsed; click the title to open). The radius only saves computation in very dense sampling. At the end of the box a link explains the neighbour rule. If the radius reaches fewer than 4 samples, the 4 nearest are used even beyond it, and an orange warning shows in what % of the field this happens; if it reaches more than the maximum, only the nearest ones are used. It is given in multiples of the coverage distance (1× to 10×), and it starts at the value that reaches the maximum of neighbours in 95% of the field and the minimum in all of it (the auto-fit recomputes it the same way). Moving the slider does not change the map while the radius does not limit the search.<br><b>Auto-fit / Auto-fit all:</b> cross-validation tests combinations of P and maximum of neighbours and points out, for each attribute, the one with the lowest error.<br><b>Map preview:</b> fills the right column and changes with every adjustment. <b>Show samples</b> turns the points on or off.<br><b>Pixel size:</b> side of each interpolation pixel. It starts equal to the grid cell size chosen in step 1 and cannot be larger, because each cell must contain pixels to compute the mean. Smaller pixels make each cell's mean more representative, but processing is slower.",
        "es": "<b>Paso 3: Parámetros del IDW</b><br><br>El IDW (inverso de la distancia ponderada) estima cada píxel como el promedio de las muestras vecinas, dando más peso a las más cercanas.<br><br><b>Cada atributo tiene sus propios parámetros</b>, porque la dependencia espacial y la variabilidad cambian de un atributo a otro. Elija el atributo arriba; los controles y la vista previa pasan a valer para él. La tabla muestra los parámetros de todos y el origen de cada uno (por defecto, automático o manual).<br><br><b>Potencia P</b> (barra de 0,5 a 5,0): cuanto mayor, más rápido cae el peso con la distancia y más se parece el píxel a la muestra más cercana.<br><b>Vecinas por píxel:</b> cada píxel usa como mínimo 4 y como máximo 16 muestras (por defecto), siempre las más cercanas. El <b>Ajuste automático</b> elige el máximo de cada atributo, entre 4 y 32, junto con P. El máximo de cada atributo aparece en la columna <b>Vecinas</b> de la tabla.<br><b>Avanzado: radio de búsqueda</b> (plegado; haga clic en el título para abrirlo). El radio solo ahorra cálculo en muestreos muy densos. Al final del cuadro un enlace explica la regla de las vecinas. Si el radio alcanza menos de 4 muestras, se usan las 4 más cercanas aunque estén fuera de él, y un aviso en naranja muestra en qué % del lote ocurre; si alcanza más que el máximo, solo entran las más cercanas. Se da en múltiplos de la distancia de cobertura (1× a 10×), y empieza en el valor que alcanza el máximo de vecinas en el 95% del lote y el mínimo en todo él (el ajuste automático lo recalcula igual). Mover la barra no cambia el mapa mientras el radio no limite la búsqueda.<br><b>Ajuste automático / para todos:</b> la validación cruzada prueba combinaciones de P y máximo de vecinas e indica, para cada atributo, la de menor error.<br><b>Vista previa del mapa:</b> ocupa la columna derecha y cambia con cada ajuste. <b>Mostrar muestras</b> enciende o apaga los puntos.<br><b>Tamaño del píxel:</b> lado de cada píxel de la interpolación. Empieza igual al tamaño de la celda elegido en el paso 1 y no puede ser mayor, porque cada celda debe contener píxeles para calcular la media. Píxeles menores hacen la media de cada celda más representativa, pero el cálculo es más lento."},
    "learn_more": {"pt": "Saiba mais", "en": "Learn more", "es": "Saber más"},
    "p3_power_group": {"pt": "Potência (P)", "en": "Power (P)", "es": "Potencia (P)"},
    "p3_power_value": {"pt": "P = {p}", "en": "P = {p}", "es": "P = {p}"},
    "p3_power_low": {
        "pt": "P baixo: suaviza o mapa, porque amostras mais distantes também influenciam cada "
              "pixel. Geralmente usado quando a variável muda pouco no talhão (variabilidade menor).",
        "en": "Low P: smooths the map, because more distant samples also influence each pixel. "
              "Usually used when the variable changes little across the field (lower variability).",
        "es": "P bajo: suaviza el mapa, porque las muestras más lejanas también influyen en cada "
              "píxel. Se usa generalmente cuando la variable cambia poco en el lote (menor variabilidad)."},
    "p3_power_mid": {
        "pt": "P intermediário: equilíbrio entre suavizar e respeitar cada amostra. O valor 2 é o "
              "mais usado e é um bom ponto de partida.",
        "en": "Intermediate P: balance between smoothing and honouring each sample. P = 2 is the "
              "most common choice and a good starting point.",
        "es": "P intermedio: equilibrio entre suavizar y respetar cada muestra. P = 2 es el más "
              "usado y un buen punto de partida."},
    "p3_power_high": {
        "pt": "P alto: dá mais peso às amostras próximas. Geralmente usado quando a variável muda "
              "muito em curtas distâncias (variabilidade maior). Valores altos criam 'ilhas' em volta "
              "das amostras.",
        "en": "High P: gives more weight to nearby samples. Usually used when the variable changes a "
              "lot over short distances (higher variability). High values create 'islands' around the "
              "samples.",
        "es": "P alto: da más peso a las muestras cercanas. Se usa generalmente cuando la variable "
              "cambia mucho en distancias cortas (mayor variabilidad). Valores altos crean 'islas' "
              "alrededor de las muestras."},
    "p3_power_more": {
        "pt": "<b>Potência P do IDW</b><br><br>O valor de cada pixel é a média ponderada das amostras "
              "vizinhas, com peso 1/d<sup>P</sup> (d = distância até a amostra).<ul>"
              "<li><b>P baixo (perto de 1):</b> o peso cai devagar com a distância e amostras mais "
              "distantes também influenciam. O mapa fica suave e mostra a tendência geral da área. "
              "Combina com variáveis de baixa variabilidade ou com dependência espacial de longo "
              "alcance.</li>"
              "<li><b>P = 2:</b> o valor mais usado na literatura e nos programas de agricultura de "
              "precisão; equilibra suavização e fidelidade às amostras.</li>"
              "<li><b>P alto (perto de 3 ou mais):</b> o peso cai rápido e cada pixel fica parecido "
              "com a amostra mais próxima. Realça variações locais, mas cria o efeito 'olho de boi' "
              "(manchas circulares em volta das amostras). Combina com variáveis de alta "
              "variabilidade em curtas distâncias e amostragem densa.</li></ul>"
              "Para escolher com critério, compare os mapas na prévia. Em pesquisa, use a validação "
              "cruzada: retire cada amostra, estime-a pelas demais e compare o erro entre valores "
              "de P. Quando a dependência espacial é bem descrita por um semivariograma, a krigagem "
              "costuma ser preferível ao IDW.",
        "en": "<b>IDW power P</b><br><br>Each pixel is the weighted average of nearby samples, with "
              "weight 1/d<sup>P</sup> (d = distance to the sample).<ul>"
              "<li><b>Low P (near 1):</b> the weight falls slowly with distance and more distant "
              "samples also count. The map is smooth and shows the general trend. Suits variables "
              "with low variability or long-range spatial dependence.</li>"
              "<li><b>P = 2:</b> the most common value in the literature and in precision agriculture "
              "software; balances smoothing and fidelity to the samples.</li>"
              "<li><b>High P (near 3 or more):</b> the weight falls quickly and each pixel resembles "
              "the nearest sample. Highlights local variation but creates the 'bull's-eye' effect "
              "(circular spots around samples). Suits variables with high short-range variability "
              "and dense sampling.</li></ul>"
              "To choose with criteria, compare the maps in the preview. In research, use "
              "cross-validation: remove each sample, estimate it from the others and compare the "
              "error between P values. When spatial dependence is well described by a "
              "semivariogram, kriging is usually preferable to IDW.",
        "es": "<b>Potencia P del IDW</b><br><br>Cada píxel es el promedio ponderado de las muestras "
              "vecinas, con peso 1/d<sup>P</sup> (d = distancia a la muestra).<ul>"
              "<li><b>P bajo (cerca de 1):</b> el peso cae lentamente con la distancia y las muestras "
              "más lejanas también influyen. El mapa queda suave y muestra la tendencia general. "
              "Adecuado para variables de baja variabilidad o dependencia espacial de largo "
              "alcance.</li>"
              "<li><b>P = 2:</b> el valor más usado en la literatura y en los programas de agricultura "
              "de precisión; equilibra suavizado y fidelidad a las muestras.</li>"
              "<li><b>P alto (cerca de 3 o más):</b> el peso cae rápido y cada píxel se parece a la "
              "muestra más cercana. Resalta variaciones locales, pero crea el efecto 'ojo de buey' "
              "(manchas circulares alrededor de las muestras). Adecuado para variables de alta "
              "variabilidad en distancias cortas y muestreo denso.</li></ul>"
              "Para elegir con criterio, compare los mapas en la vista previa. En investigación, use "
              "la validación cruzada: retire cada muestra, estímela con las demás y compare el error "
              "entre valores de P. Cuando la dependencia espacial está bien descrita por un "
              "semivariograma, el kriging suele ser preferible al IDW."},
    "p3_spacing": {
        "pt": "Distância de cobertura: 95% do talhão fica a até {spacing} m de uma amostra "
              "({density} amostras/ha).",
        "en": "Coverage distance: 95% of the field is within {spacing} m of a sample "
              "({density} samples/ha).",
        "es": "Distancia de cobertura: el 95% del lote está a menos de {spacing} m de una muestra "
              "({density} muestras/ha)."},
    "p3_spacing_none": {
        "pt": "Não foi possível medir a distância de cobertura deste atributo; o raio fica fixo em 100 m. "
              "Verifique se há amostras dentro do talhão.",
        "en": "The coverage distance of this attribute could not be measured; the radius stays at 100 m. Check that there are samples inside the field.",
        "es": "No se pudo medir la distancia de cobertura de este atributo; el radio queda en 100 m. "
              "Verifique que haya muestras dentro del lote."},
    "p3_radius_value": {"pt": "Raio = {mult} × {spacing} m = {radius} m",
                        "en": "Radius = {mult} × {spacing} m = {radius} m",
                        "es": "Radio = {mult} × {spacing} m = {radius} m"},
    "p3_radius_gap": {
        "pt": "Em {pct}% do talhão este raio alcança menos de {k} amostras (vãos entre passadas ou amostras). Nesses pontos são usadas as {k} mais próximas, mesmo fora do raio, para o mapa não ficar com falhas.",
        "en": "In {pct}% of the field this radius reaches fewer than {k} samples (gaps between passes or samples). There the {k} nearest are used, even beyond the radius, so the map has no gaps.",
        "es": "En el {pct}% del lote este radio alcanza menos de {k} muestras (huecos entre pasadas o muestras). Allí se usan las {k} más cercanas, aunque estén fuera del radio, para que el mapa no tenga huecos."},
    "p3_radius_short": {
        "pt": "Raio curto: em parte do talhão ele não alcança o mínimo de {kmin} amostras, e a busca continua além dele até completar o mínimo.",
        "en": "Short radius: in part of the field it does not reach the minimum of {kmin} samples, and the search goes beyond it until the minimum is met.",
        "es": "Radio corto: en parte del lote no alcanza el mínimo de {kmin} muestras, y la búsqueda sigue más allá hasta completar el mínimo."},
    "p3_radius_ok": {
        "pt": "O raio não limita: quem decide quantas amostras entram é o máximo de {kmax} vizinhas. O raio só economiza cálculo em amostragens muito densas.",
        "en": "The radius does not limit: the maximum of {kmax} neighbours decides how many samples are used. The radius only saves computation in very dense sampling.",
        "es": "El radio no limita: quien decide cuántas muestras entran es el máximo de {kmax} vecinas. El radio solo ahorra cálculo en muestreos muy densos."},
    "p3_radius_more": {
        "pt": "<b>Raio de busca</b><br><br>O raio é um recurso para diminuir o cálculo quando a amostragem é muito densa: o programa só olha as amostras dentro dele. Quem decide quantas amostras entram em cada pixel são o <b>mínimo</b> e o <b>máximo de vizinhas</b>: se o raio alcançar menos que o mínimo, a busca continua além dele; se alcançar mais que o máximo, só as mais próximas entram.<br><br>A barra usa a <b>distância de cobertura</b>: mede-se, para os pixels do talhão, a distância até a amostra mais próxima, e 95% deles ficam a até essa distância. Ela funciona tanto para amostragem em grade quanto para sensores em passadas (como a CE), em que os pontos ficam muito próximos na linha e distantes entre as linhas.<br><br>O <b>Ajuste automático</b> calcula o raio para que ele alcance o máximo de vizinhas em 95% do talhão. Um aviso em laranja mostra em quantos % do talhão o raio não alcança o mínimo. Em pesquisa, o alcance do semivariograma é uma boa referência para o raio.",
        "en": "<b>Search radius</b><br><br>The radius is a way to reduce computation when sampling is very dense: the program only looks at samples inside it. How many samples each pixel uses is decided by the <b>minimum</b> and <b>maximum of neighbours</b>: if the radius reaches fewer than the minimum, the search goes beyond it; if it reaches more than the maximum, only the nearest ones are used.<br><br>The slider uses the <b>coverage distance</b>: for the field pixels, the distance to the nearest sample is measured, and 95% of them are within this distance. It works both for grid sampling and for sensor passes (such as EC), where points are very close along the line and far apart between lines.<br><br><b>Auto-fit</b> sets the radius so it reaches the maximum of neighbours in 95% of the field. An orange warning shows in what % of the field the radius does not reach the minimum. In research, the semivariogram range is a good reference for the radius.",
        "es": "<b>Radio de búsqueda</b><br><br>El radio es un recurso para reducir el cálculo cuando el muestreo es muy denso: el programa solo mira las muestras dentro de él. Cuántas muestras usa cada píxel lo deciden el <b>mínimo</b> y el <b>máximo de vecinas</b>: si el radio alcanza menos que el mínimo, la búsqueda sigue más allá; si alcanza más que el máximo, solo entran las más cercanas.<br><br>La barra usa la <b>distancia de cobertura</b>: se mide, para los píxeles del lote, la distancia a la muestra más cercana, y el 95% de ellos está a menos de esa distancia. Funciona tanto para muestreo en grilla como para sensores en pasadas (como la CE), donde los puntos están muy cerca en la línea y lejos entre líneas.<br><br>El <b>Ajuste automático</b> calcula el radio para que alcance el máximo de vecinas en el 95% del lote. Un aviso en naranja muestra en qué % del lote el radio no alcanza el mínimo. En investigación, el alcance del semivariograma es una buena referencia para el radio."},
    "p3_preview_group": {"pt": "Prévia do mapa", "en": "Map preview", "es": "Vista previa del mapa"},
    "p3_neigh_more": {
        "pt": "<b>Mínimo e máximo de vizinhas</b><br><br>Os interpoladores dos programas de SIG não usam todas as amostras em cada pixel: escolhem as vizinhas por três regras, aplicadas nesta ordem.<ul><li><b>Raio de busca:</b> entram as amostras dentro dele. Serve para economizar cálculo quando a amostragem é muito densa (milhares de pontos de sensor).</li><li><b>Mínimo de vizinhas:</b> se o raio alcançar menos amostras que o mínimo, as mais próximas são buscadas mesmo fora dele. Assim nenhum pixel fica sem valor, por exemplo num vão maior entre passadas.</li><li><b>Máximo de vizinhas:</b> se o raio alcançar mais amostras que o máximo, só as mais próximas entram. O máximo limita o raio.</li></ul><b>Como o máximo muda o mapa:</b> poucas vizinhas deixam o mapa mais local, com mais detalhe e mais ruído; muitas vizinhas suavizam, porque cada pixel passa a ser uma média de uma área maior. O <b>Ajuste automático</b> testa máximos de 4 a 32 junto com o P e escolhe a combinação de menor erro para cada atributo. O mínimo fica em 4.<br><br>O máximo escolhido para cada atributo aparece na coluna <b>Vizinhas</b> da tabela.",
        "en": "<b>Minimum and maximum of neighbours</b><br><br>GIS interpolators do not use every sample at each pixel: they pick the neighbours with three rules, applied in this order.<ul><li><b>Search radius:</b> samples inside it are taken. It saves computation when sampling is very dense (thousands of sensor points).</li><li><b>Minimum of neighbours:</b> if the radius reaches fewer samples than the minimum, the nearest ones are taken even beyond it. So no pixel is left without value, for example in a wider gap between passes.</li><li><b>Maximum of neighbours:</b> if the radius reaches more samples than the maximum, only the nearest ones are used. The maximum limits the radius.</li></ul><b>How the maximum changes the map:</b> few neighbours make the map more local, with more detail and more noise; many neighbours smooth it, because each pixel becomes the mean of a larger area. <b>Auto-fit</b> tests maxima from 4 to 32 together with P and chooses the combination with the lowest error for each attribute. The minimum stays at 4.<br><br>The maximum chosen for each attribute is shown in the <b>Neighbours</b> column of the table.",
        "es": "<b>Mínimo y máximo de vecinas</b><br><br>Los interpoladores de los programas de SIG no usan todas las muestras en cada píxel: eligen las vecinas con tres reglas, aplicadas en este orden.<ul><li><b>Radio de búsqueda:</b> entran las muestras dentro de él. Sirve para ahorrar cálculo cuando el muestreo es muy denso (miles de puntos de sensor).</li><li><b>Mínimo de vecinas:</b> si el radio alcanza menos muestras que el mínimo, se buscan las más cercanas aunque estén fuera de él. Así ningún píxel queda sin valor, por ejemplo en un hueco mayor entre pasadas.</li><li><b>Máximo de vecinas:</b> si el radio alcanza más muestras que el máximo, solo entran las más cercanas. El máximo limita el radio.</li></ul><b>Cómo el máximo cambia el mapa:</b> pocas vecinas dejan el mapa más local, con más detalle y más ruido; muchas vecinas lo suavizan, porque cada píxel pasa a ser un promedio de un área mayor. El <b>Ajuste automático</b> prueba máximos de 4 a 32 junto con P y elige la combinación de menor error para cada atributo. El mínimo queda en 4.<br><br>El máximo elegido para cada atributo aparece en la columna <b>Vecinas</b> de la tabla."},
    "p3_advanced_group": {
        "pt": "Avançado: raio de busca",
        "en": "Advanced: search radius",
        "es": "Avanzado: radio de búsqueda"},
    "p3_radius_limits": {
        "pt": "O raio está limitando a busca: em {pct}% do talhão ele alcança menos de {kmax} amostras, e esses pixels usam só as que estão dentro dele (no mínimo {kmin}).",
        "en": "The radius is limiting the search: in {pct}% of the field it reaches fewer than {kmax} samples, and those pixels use only the ones inside it (at least {kmin}).",
        "es": "El radio está limitando la búsqueda: en el {pct}% del lote alcanza menos de {kmax} muestras, y esos píxeles usan solo las que están dentro de él (como mínimo {kmin})."},
    "sum_col_n": {
        "pt": "Vizinhas",
        "en": "Neighbours",
        "es": "Vecinas"},
    "sum_n_value": {
        "pt": "{kmin} a {kmax}",
        "en": "{kmin} to {kmax}",
        "es": "{kmin} a {kmax}"},
    "layer_neigh": {
        "pt": "V={kmin}-{kmax}",
        "en": "N={kmin}-{kmax}",
        "es": "V={kmin}-{kmax}"},
    "alg_p_min_n": {
        "pt": "Mínimo de vizinhas (usadas mesmo fora do raio)",
        "en": "Minimum of neighbours (used even beyond the radius)",
        "es": "Mínimo de vecinas (usadas aunque estén fuera del radio)"},
    "alg_p_max_n": {
        "pt": "Máximo de vizinhas (0 = sem limite)",
        "en": "Maximum of neighbours (0 = no limit)",
        "es": "Máximo de vecinas (0 = sin límite)"},
    "alg_err_neighbours": {
        "pt": "O máximo de vizinhas ({kmax}) não pode ser menor que o mínimo ({kmin}).",
        "en": "The maximum of neighbours ({kmax}) cannot be smaller than the minimum ({kmin}).",
        "es": "El máximo de vecinas ({kmax}) no puede ser menor que el mínimo ({kmin})."},
    "p3_preview_attr": {"pt": "Atributo:", "en": "Attribute:", "es": "Atributo:"},
    "p3_attribute": {"pt": "Atributo:", "en": "Attribute:", "es": "Atributo:"},
    "p3_summary_group": {"pt": "Parâmetros por atributo", "en": "Parameters per attribute",
                         "es": "Parámetros por atributo"},
    "sum_col_attr": {"pt": "Atributo", "en": "Attribute", "es": "Atributo"},
    "sum_col_p": {"pt": "P", "en": "P", "es": "P"},
    "sum_col_r": {"pt": "Raio", "en": "Radius", "es": "Radio"},
    "sum_col_origin": {"pt": "Origem", "en": "Origin", "es": "Origen"},
    "origin_default": {"pt": "padrão", "en": "default", "es": "por defecto"},
    "origin_cv": {"pt": "automático", "en": "auto-fit", "es": "automático"},
    "origin_manual": {"pt": "manual", "en": "manual", "es": "manual"},
    "origin_default_tip": {
        "pt": "Valor inicial: P = 2, de 4 a 16 vizinhas e raio calculado para alcançar as 16 vizinhas em 95% do talhão (e as 4 em todo ele).",
        "en": "Initial value: P = 2, 4 to 16 neighbours and a radius computed to reach the 16 neighbours in 95% of the field (and the 4 in all of it).",
        "es": "Valor inicial: P = 2, de 4 a 16 vecinas y radio calculado para alcanzar las 16 vecinas en el 95% del lote (y las 4 en todo él)."},
    "origin_cv_tip": {"pt": "Obtido pelo ajuste automático (validação cruzada deste atributo).",
                      "en": "Obtained by auto-fit (cross-validation of this attribute).",
                      "es": "Obtenido por el ajuste automático (validación cruzada de este atributo)."},
    "origin_manual_tip": {"pt": "Ajustado pelo usuário.", "en": "Set by the user.",
                          "es": "Ajustado por el usuario."},
    "cv_this": {"pt": "Ajuste automático", "en": "Auto-fit", "es": "Ajuste automático"},
    "cv_this_tip": {
        "pt": "Validação cruzada do atributo selecionado, com a tabela de erro por P e máximo de vizinhas.",
        "en": "Cross-validation of the selected attribute, with the error table by P and maximum of neighbours.",
        "es": "Validación cruzada del atributo seleccionado, con la tabla de error por P y máximo de vecinas."},
    "cv_all": {"pt": "Ajuste automático para todos", "en": "Auto-fit all", "es": "Ajuste automático para todos"},
    "cv_all_tip": {
        "pt": "Faz a validação cruzada de cada atributo e aplica P e máximo de vizinhas próprios a cada um.",
        "en": "Cross-validates each attribute and applies its own P and maximum of neighbours to each one.",
        "es": "Valida cada atributo y aplica a cada uno su propio P y máximo de vecinas."},
    "cv_all_progress": {"pt": "Validação cruzada: {label}...", "en": "Cross-validation: {label}...",
                        "es": "Validación cruzada: {label}..."},
    "cv_all_done": {"pt": "Parâmetros sugeridos e aplicados a cada atributo:\n\n{lines}",
                    "en": "Parameters suggested and applied to each attribute:\n\n{lines}",
                    "es": "Parámetros sugeridos y aplicados a cada atributo:\n\n{lines}"},
    "cv_all_line": {
        "pt": "{label}: P = {p}, até {kmax} vizinhas (raio {radius} m), RMSE = {rmse}",
        "en": "{label}: P = {p}, up to {kmax} neighbours (radius {radius} m), RMSE = {rmse}",
        "es": "{label}: P = {p}, hasta {kmax} vecinas (radio {radius} m), RMSE = {rmse}"},
    "cv_all_fail_line": {"pt": "{label}: não aplicado. {reason}", "en": "{label}: not applied. {reason}",
                         "es": "{label}: no aplicado. {reason}"},
    "cv_reason_cover": {"pt": "Não foi possível medir a distância de cobertura deste atributo.",
                        "en": "The coverage distance of this attribute could not be measured.",
                        "es": "No se pudo medir la distancia de cobertura de este atributo."},
    "p4_item": {
        "pt": "<li>{layer}: <b>{field}</b> · P = {p} · vizinhas {kmin} a {kmax} · raio = {r} ({origin})</li>",
        "en": "<li>{layer}: <b>{field}</b> · P = {p} · neighbours {kmin} to {kmax} · radius = {r} ({origin})</li>",
        "es": "<li>{layer}: <b>{field}</b> · P = {p} · vecinas {kmin} a {kmax} · radio = {r} ({origin})</li>"},
    "alg_p_auto": {
        "pt": "Escolher P e máximo de vizinhas de cada atributo por validação cruzada; o raio é calculado para não cortar o máximo (substitui os valores acima)",
        "en": "Choose P and maximum of neighbours of each attribute by cross-validation; the radius is computed so it does not cut the maximum (replaces the values above)",
        "es": "Elegir P y máximo de vecinas de cada atributo por validación cruzada; el radio se calcula para no cortar el máximo (reemplaza los valores de arriba)"},
    "alg_log_auto": {
        "pt": "{label}: P = {p}, até {kmax} vizinhas, raio = {r} m (validação cruzada, RMSE = {rmse})",
        "en": "{label}: P = {p}, up to {kmax} neighbours, radius = {r} m (cross-validation, RMSE = {rmse})",
        "es": "{label}: P = {p}, hasta {kmax} vecinas, radio = {r} m (validación cruzada, RMSE = {rmse})"},
    "alg_log_auto_fail": {
        "pt": "{label}: validação cruzada não foi possível ({reason}); usando P = {p} e raio = {r}.",
        "en": "{label}: cross-validation not possible ({reason}); using P = {p} and radius = {r}.",
        "es": "{label}: validación cruzada no posible ({reason}); usando P = {p} y radio = {r}."},
    "p3_show_samples": {"pt": "Mostrar amostras", "en": "Show samples", "es": "Mostrar muestras"},
    "cv_title": {"pt": "Validação cruzada do IDW", "en": "IDW cross-validation",
                 "es": "Validación cruzada del IDW"},
    "cv_few": {"pt": "Só {n} amostras atendem aos critérios de validação (mínimo {min}). Aumente a "
                     "quantidade de amostras ou use outro atributo.",
               "en": "Only {n} samples meet the validation criteria (minimum {min}). Use more samples "
                     "or another attribute.",
               "es": "Solo {n} muestras cumplen los criterios de validación (mínimo {min}). Use más "
                     "muestras u otro atributo."},
    "cv_failed": {"pt": "Nenhuma combinação conseguiu estimar as amostras de validação. Verifique os dados.",
                  "en": "No combination could estimate the validation samples. Check the data.",
                  "es": "Ninguna combinación pudo estimar las muestras de validación. Verifique los datos."},
    "cv_header": {
        "pt": "<b>Atributo:</b> {attribute}<br><b>{n} amostras de validação</b>, espalhadas pelo talhão, longe da borda e sem valores discrepantes. Ao validar cada uma, as amostras a menos de {exclusion} m foram ignoradas (zona de exclusão). Mínimo de {kmin} vizinhas. Distância de cobertura: {spacing} m.",
        "en": "<b>Attribute:</b> {attribute}<br><b>{n} validation samples</b>, spread over the field, away from the border and without outliers. When validating each one, samples closer than {exclusion} m were ignored (exclusion zone). Minimum of {kmin} neighbours. Coverage distance: {spacing} m.",
        "es": "<b>Atributo:</b> {attribute}<br><b>{n} muestras de validación</b>, distribuidas en el lote, lejos del borde y sin valores atípicos. Al validar cada una, se ignoraron las muestras a menos de {exclusion} m (zona de exclusión). Mínimo de {kmin} vecinas. Distancia de cobertura: {spacing} m."},
    "cv_col": {
        "pt": "até {k}\nvizinhas",
        "en": "up to {k}\nneighbours",
        "es": "hasta {k}\nvecinas"},
    "cv_axes": {
        "pt": "Linhas: potência P  ·  Colunas: máximo de vizinhas (o mínimo fica em 4)",
        "en": "Rows: power P  ·  Columns: maximum of neighbours (the minimum stays at 4)",
        "es": "Filas: potencia P  ·  Columnas: máximo de vecinas (el mínimo queda en 4)"},
    "cv_na": {"pt": "n/d", "en": "n/a", "es": "n/d"},
    "cv_na_tip": {
        "pt": "Nenhuma amostra vizinha para estimar.",
        "en": "No neighbouring sample to estimate from.",
        "es": "Ninguna muestra vecina para estimar."},
    "cv_cell_tip": {"pt": "{cov}% das amostras de validação foram estimadas (em cinza quando abaixo de 95%).",
                    "en": "{cov}% of the validation samples were estimated (grey when below 95%).",
                    "es": "{cov}% de las muestras de validación fueron estimadas (en gris por debajo de 95%)."},
    "cv_best": {
        "pt": "<b>Melhor combinação: P = {p} e até {kmax} vizinhas.</b> Erro médio (RMSE) = {rmse}, cerca de {pct}% da média. O P foi refinado em passos de 0,1 para esse máximo. O raio de busca fica em {radius} m, para não cortar as {kmax} vizinhas em 95% do talhão.",
        "en": "<b>Best combination: P = {p} and up to {kmax} neighbours.</b> Mean error (RMSE) = {rmse}, about {pct}% of the mean. P was refined in 0.1 steps for this maximum. The search radius is set to {radius} m, so it does not cut the {kmax} neighbours in 95% of the field.",
        "es": "<b>Mejor combinación: P = {p} y hasta {kmax} vecinas.</b> Error medio (RMSE) = {rmse}, cerca del {pct}% de la media. P se refinó en pasos de 0,1 para ese máximo. El radio de búsqueda queda en {radius} m, para no cortar las {kmax} vecinas en el 95% del lote."},
    "cv_explain": {
        "pt": "Cada número da tabela é o erro médio ao estimar as amostras de validação como se elas não existissem. Quanto menor, melhor o mapa representa os dados. Compare as linhas (P) e as colunas (máximo de vizinhas): poucas vizinhas deixam o mapa mais local; muitas, mais suave.",
        "en": "Each number in the table is the average error when estimating the validation samples as if they did not exist. The lower, the better the map represents the data. Compare rows (P) and columns (maximum of neighbours): few neighbours make the map more local; many, smoother.",
        "es": "Cada número de la tabla es el error medio al estimar las muestras de validación como si no existieran. Cuanto menor, mejor representa el mapa los datos. Compare filas (P) y columnas (máximo de vecinas): pocas vecinas dejan el mapa más local; muchas, más suave."},
    "cv_apply": {"pt": "Aplicar", "en": "Apply", "es": "Aplicar"},
    "cv_close": {"pt": "Fechar", "en": "Close", "es": "Cerrar"},
    "cv_more": {
        "pt": "<b>Validação cruzada</b><br><br>Algumas amostras são retiradas uma de cada vez e estimadas pelas demais, com cada combinação de P e máximo de vizinhas. O erro (RMSE, raiz do erro quadrático médio) mostra qual combinação reproduz melhor os valores reais.<br><br><b>Escolha das amostras de validação</b> (até 60, sorteio reprodutível):<ul><li>espalhadas por todo o talhão (o talhão é dividido em blocos);</li><li>longe da borda, onde o IDW tem menos vizinhos;</li><li>sem valores discrepantes (fora de ±3 desvios padrão), que distorceriam o erro;</li><li>equilibradas entre valores baixos, médios e altos, para que o ajuste valha para toda a variabilidade, e não só para os valores próximos da média.</li></ul><b>Zona de exclusão:</b> dados de sensores (como a CE) têm pontos a 1 ou 2 m na mesma passada, quase iguais entre si. Se esses vizinhos fossem usados, o erro pareceria pequeno demais e o método escolheria sempre P alto e poucas vizinhas (Roberts et al., 2017, <i>Ecography</i> 40: 913-929). Por isso, ao validar cada amostra, as vizinhas mais próximas que a distância típica entre um pixel e a amostra mais próxima são ignoradas.<br><br>Para referência, Mueller et al. (2004, <i>Soil Science</i> 169: 841-851) obtiveram o melhor resultado com IDW de potência 1,7 em mapas de condutividade elétrica do solo.",
        "en": "<b>Cross-validation</b><br><br>Some samples are removed one at a time and estimated from the others with each combination of P and maximum of neighbours. The error (RMSE, root mean square error) shows which combination best reproduces the real values.<br><br><b>Choice of validation samples</b> (up to 60, reproducible draw):<ul><li>spread over the whole field (the field is split into blocks);</li><li>away from the border, where IDW has fewer neighbours;</li><li>without outliers (beyond ±3 standard deviations), which would distort the error;</li><li>balanced among low, medium and high values, so the fit holds for all the variability, not only for values near the mean.</li></ul><b>Exclusion zone:</b> sensor data (such as EC) have points 1 or 2 m apart on the same pass, almost identical. If those neighbours were used, the error would look too small and the method would always choose high P and few neighbours (Roberts et al., 2017, <i>Ecography</i> 40: 913-929). So, when validating each sample, neighbours closer than the typical distance between a pixel and its nearest sample are ignored.<br><br>For reference, Mueller et al. (2004, <i>Soil Science</i> 169: 841-851) obtained the best results with IDW power 1.7 for soil electrical conductivity maps.",
        "es": "<b>Validación cruzada</b><br><br>Algunas muestras se retiran una a una y se estiman con las demás, con cada combinación de P y máximo de vecinas. El error (RMSE, raíz del error cuadrático medio) muestra qué combinación reproduce mejor los valores reales.<br><br><b>Elección de las muestras de validación</b> (hasta 60, sorteo reproducible):<ul><li>distribuidas por todo el lote (el lote se divide en bloques);</li><li>lejos del borde, donde el IDW tiene menos vecinas;</li><li>sin valores atípicos (fuera de ±3 desviaciones estándar), que distorsionarían el error;</li><li>equilibradas entre valores bajos, medios y altos, para que el ajuste valga para toda la variabilidad y no solo para los valores cercanos a la media.</li></ul><b>Zona de exclusión:</b> los datos de sensores (como la CE) tienen puntos a 1 o 2 m en la misma pasada, casi iguales. Si se usaran esas vecinas, el error parecería demasiado pequeño y el método elegiría siempre P alto y pocas vecinas (Roberts et al., 2017, <i>Ecography</i> 40: 913-929). Por eso, al validar cada muestra, se ignoran las vecinas más cercanas que la distancia típica entre un píxel y su muestra más próxima.<br><br>Como referencia, Mueller et al. (2004, <i>Soil Science</i> 169: 841-851) obtuvieron el mejor resultado con IDW de potencia 1,7 en mapas de conductividad eléctrica del suelo."},
    "p3_preview_n": {"pt": "{n} amostras", "en": "{n} samples", "es": "{n} muestras"},
    "p3_preview_note": {
        "pt": "Prévia em baixa resolução, só para comparar parâmetros. Vermelho = valores baixos, "
              "verde = valores altos. Pontos pretos = amostras.",
        "en": "Low-resolution preview, only to compare parameters. Red = low values, green = high "
              "values. Black dots = samples.",
        "es": "Vista previa de baja resolución, solo para comparar parámetros. Rojo = valores bajos, "
              "verde = valores altos. Puntos negros = muestras."},
    "p3_preview_empty": {"pt": "Sem amostras para a prévia.", "en": "No samples for the preview.",
                         "es": "Sin muestras para la vista previa."},

    # ---------------------------------------------------------------- page 4
    "p4_title": {"pt": "Etapa 4 de 4: Resumo", "en": "Step 4 of 4: Summary", "es": "Paso 4 de 4: Resumen"},
    "p4_subtitle": {"pt": "Confira as escolhas e clique em Executar.",
                    "en": "Check your choices and click Run.",
                    "es": "Revise sus elecciones y haga clic en Ejecutar."},
    "p4_summary": {
        "pt": "<b>Contorno:</b> {boundary} ({crs}), {area} ha<br><b>Tolerância:</b> {tol} m<br>"
              "<b>Pasta de saída:</b> {folder}<br><br><b>Atributos e parâmetros do IDW ({n}):</b><ul>{items}</ul>"
              "<b>Pixel:</b> {pixel} m<br><b>Grade vetorial:</b> {grid}<br>"
              "<b>Estilo:</b> graduado, {classes} classes, quebras naturais (Jenks), {ramp}",
        "en": "<b>Boundary:</b> {boundary} ({crs}), {area} ha<br><b>Tolerance:</b> {tol} m<br>"
              "<b>Output folder:</b> {folder}<br><br><b>Attributes and IDW parameters ({n}):</b><ul>{items}</ul>"
              "<b>Pixel:</b> {pixel} m<br><b>Vector grid:</b> {grid}<br>"
              "<b>Style:</b> graduated, {classes} classes, natural breaks (Jenks), {ramp}",
        "es": "<b>Contorno:</b> {boundary} ({crs}), {area} ha<br><b>Tolerancia:</b> {tol} m<br>"
              "<b>Carpeta de salida:</b> {folder}<br><br><b>Atributos y parámetros del IDW ({n}):</b><ul>{items}</ul>"
              "<b>Píxel:</b> {pixel} m<br><b>Cuadrícula vectorial:</b> {grid}<br>"
              "<b>Estilo:</b> graduado, {classes} clases, cortes naturales (Jenks), {ramp}"},
    "help_page4": {
        "pt": "<b>Etapa 4: Resumo e arquivos de saída</b><br><br><b>Camadas interpoladas:</b> escolha <b>todos os atributos em um único arquivo</b> (uma coluna por atributo) ou <b>um arquivo para cada atributo</b>. O nome é opcional. <i>Exemplos:</i> em branco, um único arquivo se chama Interpolados.shp e, um por atributo, argila.shp e pH.shp; com o nome Area12, ficam Area12.shp ou Area12_argila.shp e Area12_pH.shp. As camadas entram no projeto com o nome do arquivo seguido do atributo e dos parâmetros do IDW.<br><br>Se já existirem arquivos com esses nomes na pasta, um aviso pergunta se você quer substituir, manter ambos (os novos recebem _2, _3...) ou voltar.<br><br>Ao clicar em <b>Executar</b>:<br>1. cada atributo é interpolado por IDW e salvo como GeoTIFF;<br>2. é criada a grade com as células inteiras que tocam o talhão, só com o ID, numerado de 1 em 1 a partir de 1;<br>3. calcula-se a média dos pixels de cada atributo em cada célula inteira (estatística zonal);<br>4. a grade é recortada pelo contorno; as médias são salvas nos arquivos escolhidos e, se a grade foi gerada na Etapa 1, ela é salva sozinha como <i>[contorno]_Grade Padrão_[célula]x[célula].shp</i>.<br><br>Use <b>Voltar</b> para corrigir.",
        "en": "<b>Step 4: Summary and output files</b><br><br><b>Interpolated layers:</b> choose <b>every attribute in a single file</b> (one column per attribute) or <b>one file per attribute</b>. The name is optional. <i>Examples:</i> blank, a single file is called Interpolados.shp and, one per attribute, clay.shp and pH.shp; with the name Area12, they are Area12.shp or Area12_clay.shp and Area12_pH.shp. The layers are loaded named after the file followed by the attribute and the IDW parameters.<br><br>If files with these names already exist in the folder, a message asks whether to replace them, keep both (the new ones get _2, _3...) or go back.<br><br>When you click <b>Run</b>:<br>1. each field is interpolated by IDW and saved as GeoTIFF;<br>2. the grid with the whole cells touching the field is created, with only the ID, numbered 1, 2, 3...;<br>3. the mean of each field's pixels is computed per whole cell (zonal statistics);<br>4. the grid is clipped by the boundary; the means are saved in the chosen files and, if the grid was created in step 1, it is saved alone as <i>[boundary]_Grade Padrão_[cell]x[cell].shp</i>.<br><br>Use <b>Back</b> to make changes.",
        "es": "<b>Paso 4: Resumen y archivos de salida</b><br><br><b>Capas interpoladas:</b> elija <b>todos los atributos en un único archivo</b> (una columna por atributo) o <b>un archivo por atributo</b>. El nombre es opcional. <i>Ejemplos:</i> en blanco, un único archivo se llama Interpolados.shp y, uno por atributo, arcilla.shp y pH.shp; con el nombre Area12, quedan Area12.shp o Area12_arcilla.shp y Area12_pH.shp. Las capas entran al proyecto con el nombre del archivo seguido del atributo y de los parámetros del IDW.<br><br>Si ya existen archivos con esos nombres en la carpeta, un aviso pregunta si desea reemplazarlos, conservar ambos (los nuevos reciben _2, _3...) o volver.<br><br>Al hacer clic en <b>Ejecutar</b>:<br>1. cada atributo se interpola por IDW y se guarda como GeoTIFF;<br>2. se crea la cuadrícula con las celdas enteras que tocan el lote, solo con el ID, numerado de 1 en 1 desde 1;<br>3. se calcula el promedio de los píxeles de cada atributo en cada celda entera (estadística zonal);<br>4. la cuadrícula se recorta por el contorno; las medias se guardan en los archivos elegidos y, si la cuadrícula se generó en el paso 1, se guarda sola como <i>[contorno]_Grade Padrão_[celda]x[celda].shp</i>.<br><br>Use <b>Atrás</b> para corregir.",
    },

    # ---------------------------------------------------------------- pipeline
    "log_interpolating": {"pt": "Interpolando {label}...", "en": "Interpolating {label}...",
                          "es": "Interpolando {label}..."},
    "log_params": {
        "pt": "  {label}: P = {p}, vizinhas {kmin} a {kmax}, raio = {r}",
        "en": "  {label}: P = {p}, neighbours {kmin} to {kmax}, radius = {r}",
        "es": "  {label}: P = {p}, vecinas {kmin} a {kmax}, radio = {r}"},
    "log_fixing": {"pt": "Corrigindo geometrias do contorno...", "en": "Fixing boundary geometries...",
                   "es": "Corrigiendo geometrías del contorno..."},
    "log_grid": {"pt": "Criando a grade de polígonos...", "en": "Creating the polygon grid...",
                 "es": "Creando la cuadrícula de polígonos..."},
    "log_grid_ids": {
        "pt": "Grade com {n} células: atributos automáticos removidos, ID numerado de 1 a {n}.",
        "en": "Grid with {n} cells: automatic columns removed, ID numbered 1 to {n}.",
        "es": "Cuadrícula con {n} celdas: columnas automáticas eliminadas, ID numerado de 1 a {n}."},
    "err_grid_locked": {
        "pt": "Não foi possível regravar {path}. Feche esse arquivo em outros programas (ou remova as camadas dele do QGIS) e tente de novo.",
        "en": "Could not rewrite {path}. Close this file in other programs (or remove its layers from QGIS) and try again.",
        "es": "No se pudo volver a grabar {path}. Cierre este archivo en otros programas (o quite sus capas de QGIS) e intente de nuevo."},
    "log_clip": {"pt": "Recortando a grade pelo contorno...", "en": "Clipping the grid by the boundary...",
                 "es": "Recortando la cuadrícula por el contorno..."},
    "log_zonal": {"pt": "Estatística zonal: {label}...", "en": "Zonal statistics: {label}...",
                  "es": "Estadística zonal: {label}..."},
    "warn_no_values": {"pt": "{label}: nenhum valor válido na área, atributo ignorado.",
                       "en": "{label}: no valid value in the area, field skipped.",
                       "es": "{label}: ningún valor válido en el área, atributo omitido."},
    "warn_fallback": {
        "pt": "{label}: em {pct}% do talhão o raio de busca alcançou menos de {k} amostras; nesses pontos foram usadas as {k} mais próximas, mesmo fora do raio (mínimo de vizinhas).",
        "en": "{label}: in {pct}% of the field the search radius reached fewer than {k} samples; there the {k} nearest were used, even beyond the radius (minimum of neighbours).",
        "es": "{label}: en el {pct}% del lote el radio de búsqueda alcanzó menos de {k} muestras; allí se usaron las {k} más cercanas, aunque estuvieran fuera del radio (mínimo de vecinas)."},
    "warn_load": {"pt": "Não foi possível carregar a camada de {label}.",
                  "en": "Could not load the layer for {label}.",
                  "es": "No se pudo cargar la capa de {label}."},
    "err_nothing_interpolated": {"pt": "Nenhum atributo pôde ser interpolado.",
                                 "en": "No field could be interpolated.",
                                 "es": "Ningún atributo pudo ser interpolado."},
    "err_empty_grid": {"pt": "A grade recortada ficou vazia. Verifique o contorno.",
                       "en": "The clipped grid is empty. Check the boundary.",
                       "es": "La cuadrícula recortada quedó vacía. Verifique el contorno."},
    "err_create_file": {"pt": "Não foi possível criar o arquivo {path}",
                        "en": "Could not create file {path}",
                        "es": "No se pudo crear el archivo {path}"},
    "done_line": {"pt": "  {label}: {n} pontos usados", "en": "  {label}: {n} points used",
                  "es": "  {label}: {n} puntos usados"},
    "done_msg": {
        "pt": "Processamento concluído.\n\nAtributos interpolados:\n{summary}\n\nArquivos salvos em:\n{folder}\n\nArquivos: {output}",
        "en": "Processing finished.\n\nInterpolated fields:\n{summary}\n\nFiles saved in:\n{folder}\n\nFiles: {output}",
        "es": "Procesamiento finalizado.\n\nAtributos interpolados:\n{summary}\n\nArchivos guardados en:\n{folder}\n\nArchivos: {output}",
    },

    # ---------------------------------------------------------------- processing
    "alg_name": {"pt": "IDW em grade vetorial", "en": "IDW vector grid",
                 "es": "IDW en cuadrícula vectorial"},
    "alg_group": {"pt": "Interpolação", "en": "Interpolation", "es": "Interpolación"},
    "alg_p_boundary": {"pt": "Contorno da área (polígono)", "en": "Field boundary (polygon)",
                       "es": "Contorno del área (polígono)"},
    "alg_p_points": {"pt": "Camada de pontos", "en": "Point layer", "es": "Capa de puntos"},
    "alg_p_fields": {"pt": "Atributos a interpolar", "en": "Fields to interpolate",
                     "es": "Atributos a interpolar"},
    "alg_p_tolerance": {"pt": "Tolerância além do contorno (m)", "en": "Tolerance beyond boundary (m)",
                        "es": "Tolerancia más allá del contorno (m)"},
    "alg_p_power": {"pt": "Potência P do IDW", "en": "IDW power P", "es": "Potencia P del IDW"},
    "alg_p_radius": {
        "pt": "Raio de busca (m, 0 = sem raio; só economiza cálculo)",
        "en": "Search radius (m, 0 = no radius; only saves computation)",
        "es": "Radio de búsqueda (m, 0 = sin radio; solo ahorra cálculo)"},
    "alg_p_pixel": {"pt": "Tamanho do pixel (m)", "en": "Pixel size (m)", "es": "Tamaño del píxel (m)"},
    "alg_p_folder": {
        "pt": "Pasta de saída (rasters, camadas interpoladas e Grade Padrão)",
        "en": "Output folder (rasters, interpolated layers and standard grid)",
        "es": "Carpeta de salida (ráster, capas interpoladas y cuadrícula estándar)",
    },
    "alg_p_output": {
        "pt": "Camadas interpoladas (médias por célula)",
        "en": "Interpolated layers (means per cell)",
        "es": "Capas interpoladas (medias por celda)",
    },
    "alg_err_crs": {"pt": "A camada '{name}' está em {crs}. Reprojete para um sistema projetado em metros.",
                    "en": "Layer '{name}' is in {crs}. Reproject it to a projected CRS in metres.",
                    "es": "La capa '{name}' está en {crs}. Reproyéctela a un SRC proyectado en metros."},
    "alg_help": {
        "pt": "Interpola por IDW os atributos escolhidos de uma camada de pontos e calcula, por estatística zonal, a média de cada atributo em cada célula de uma grade vetorial (gerada com o tamanho de célula informado ou uma grade existente).\n\nA interpolação cobre o retângulo do contorno com 100 m de margem, sem recorte. A média é calculada nas células inteiras que tocam o talhão e só depois a grade é recortada pelo contorno. A grade gerada fica só com o ID, numerado de 1 em 1 a partir de 1. As médias vão para um único arquivo com uma coluna por atributo (nome do atributo, até 10 caracteres), chamado Interpolados.shp ou com o nome informado, ou para um arquivo por atributo, chamado com o nome do atributo ou [nome]_[atributo].shp. Quando a grade é gerada, ela também é salva sozinha, só com o ID, como [contorno]_Grade Padrão_[célula]x[célula].shp. Arquivos existentes são substituídos.\n\nEXEMPLO: atributos argila e pH, um arquivo por atributo e nome Area12 geram Area12_argila.shp e Area12_pH.shp; em branco, argila.shp e pH.shp.\n\nA tolerância aceita pontos um pouco fora do contorno.\n\nVizinhas: cada pixel usa no mínimo [mínimo] e no máximo [máximo] amostras, as mais próximas (padrão 4 e 16; máximo 0 = sem limite). O raio de busca só economiza cálculo: se alcançar menos que o mínimo, as mais próximas são usadas mesmo fora dele; se alcançar mais que o máximo, só as mais próximas entram. Raio 0 = sem raio.\n\nOpção: escolher P e máximo de vizinhas de cada atributo por validação cruzada; o raio é calculado para não cortar o máximo.\n\nAs camadas devem estar em um sistema projetado em metros. A saída é carregada com estilo graduado (5 classes, Jenks, RdYlGn) do primeiro atributo. Para uma camada estilizada por atributo, use o assistente em Vetor > AgriPrecisa.",
        "en": "Interpolates the chosen fields of a point layer by IDW and computes, by zonal statistics, the mean of each field in each cell of a vector grid (created with the given cell size or an existing grid).\n\nInterpolation covers the boundary rectangle plus a 100 m margin, without clipping. The mean is computed in the whole cells touching the field and only then the grid is clipped by the boundary. The created grid keeps only the ID, numbered 1, 2, 3... The means go to a single file with one column per attribute (attribute name, up to 10 characters), named Interpolados.shp or with the name given, or to one file per attribute, named after the attribute or [name]_[attribute].shp. When the grid is created, it is also saved alone, with only the ID, as [boundary]_Grade Padrão_[cell]x[cell].shp. Existing files are replaced.\n\nEXAMPLE: fields clay and pH, one file per attribute and name Area12 give Area12_clay.shp and Area12_pH.shp; blank, clay.shp and pH.shp.\n\nThe tolerance accepts points slightly outside the boundary.\n\nNeighbours: each pixel uses at least [minimum] and at most [maximum] samples, the nearest ones (default 4 and 16; maximum 0 = no limit). The search radius only saves computation: if it reaches fewer than the minimum, the nearest ones are used even beyond it; if it reaches more than the maximum, only the nearest ones are used. Radius 0 = no radius.\n\nOption: choose P and maximum of neighbours of each attribute by cross-validation; the radius is computed so it does not cut the maximum.\n\nLayers must be in a projected CRS in metres. The output is loaded with a graduated style (5 classes, Jenks, RdYlGn) on the first field. For one styled layer per field, use the wizard in Vector > AgriPrecisa.",
        "es": "Interpola por IDW los atributos elegidos de una capa de puntos y calcula, por estadística zonal, el promedio de cada atributo en cada celda de una cuadrícula vectorial (creada con el tamaño de celda indicado o una existente).\n\nLa interpolación cubre el rectángulo del contorno con 100 m de margen, sin recorte. La media se calcula en las celdas enteras que tocan el lote y solo después se recorta por el contorno. La cuadrícula generada queda solo con el ID, numerado de 1 en 1 desde 1. Las medias van a un único archivo con una columna por atributo (nombre del atributo, hasta 10 caracteres), llamado Interpolados.shp o con el nombre informado, o a un archivo por atributo, con el nombre del atributo o [nombre]_[atributo].shp. Cuando la cuadrícula se genera, también se guarda sola, solo con el ID, como [contorno]_Grade Padrão_[celda]x[celda].shp. Los archivos existentes se reemplazan.\n\nEJEMPLO: atributos arcilla y pH, un archivo por atributo y nombre Area12 generan Area12_arcilla.shp y Area12_pH.shp; en blanco, arcilla.shp y pH.shp.\n\nLa tolerancia acepta puntos algo fuera del contorno.\n\nVecinas: cada píxel usa como mínimo [mínimo] y como máximo [máximo] muestras, las más cercanas (por defecto 4 y 16; máximo 0 = sin límite). El radio de búsqueda solo ahorra cálculo: si alcanza menos que el mínimo, se usan las más cercanas aunque estén fuera de él; si alcanza más que el máximo, solo entran las más cercanas. Radio 0 = sin radio.\n\nOpción: elegir P y máximo de vecinas de cada atributo por validación cruzada; el radio se calcula para no cortar el máximo.\n\nLas capas deben estar en un SRC proyectado en metros. La salida se carga con estilo graduado (5 clases, Jenks, RdYlGn) del primer atributo. Para una capa con estilo por atributo, use el asistente en Vectorial > AgriPrecisa.",
    },
    # ---------------- DTM and plant height in row crops (2.0.0) ----------------
    "action_mdt": {"pt": "MDT e altura de plantas...", "en": "DTM and plant height...",
                   "es": "MDT y altura de plantas..."},
    "action_mdt_tip": {
        "pt": "Assistente: gera o modelo do terreno (só o solo), a altura das plantas e estatísticas por linha e por planta a partir do MDS do drone, em culturas plantadas em linhas",
        "en": "Wizard: builds the terrain model (soil only), the plant height and statistics per row and per plant from the drone DSM, in crops planted in rows",
        "es": "Asistente: genera el modelo del terreno (solo el suelo), la altura de las plantas y estadísticas por hilera y por planta a partir del MDS del dron, en cultivos en hileras"},
    "mdt_alg_name": {"pt": "MDT e altura de plantas em culturas em linhas (a partir do MDS)",
                     "en": "DTM and plant height in row crops (from the DSM)",
                     "es": "MDT y altura de plantas en cultivos en hileras (a partir del MDS)"},
    "mdt_alg_group": {"pt": "Modelos de elevação", "en": "Elevation models", "es": "Modelos de elevación"},
    "mdt_tags": {"pt": "mdt,mds,altura,plantas,drone,entrelinha,café,citros,milho,soja,cana,videira,eucalipto",
                 "en": "dtm,dsm,height,plants,drone,inter-row,coffee,citrus,maize,soybean,sugarcane,grapevine,eucalyptus",
                 "es": "mdt,mds,altura,plantas,dron,entrehilera,café,cítricos,maíz,soja,caña,vid,eucalipto"},
    "mdt_p_input": {"pt": "MDS de entrada (superfície: solo mais plantas)",
                    "en": "Input DSM (surface: soil plus plants)",
                    "es": "MDS de entrada (superficie: suelo más plantas)"},
    "mdt_p_crop": {"pt": "Cultura (preenche os valores sugeridos)", "en": "Crop (fills in the suggested values)",
                   "es": "Cultivo (completa los valores sugeridos)"},
    "mdt_crop_coffee": {"pt": "Café", "en": "Coffee", "es": "Café"},
    "mdt_crop_citrus": {"pt": "Citros", "en": "Citrus", "es": "Cítricos"},
    "mdt_crop_maize": {"pt": "Milho", "en": "Maize", "es": "Maíz"},
    "mdt_crop_soybean": {"pt": "Soja", "en": "Soybean", "es": "Soja"},
    "mdt_crop_sugarcane": {"pt": "Cana-de-açúcar", "en": "Sugarcane", "es": "Caña de azúcar"},
    "mdt_crop_grapevine": {"pt": "Videira", "en": "Grapevine", "es": "Vid"},
    "mdt_crop_eucalyptus": {"pt": "Eucalipto", "en": "Eucalyptus", "es": "Eucalipto"},
    "mdt_crop_custom": {"pt": "Personalizada", "en": "Custom", "es": "Personalizado"},
    "mdt_p_spacing": {"pt": "Espaçamento entre linhas (m) [0 = valor da cultura]",
                      "en": "Row spacing (m) [0 = crop value]",
                      "es": "Espaciamiento entre hileras (m) [0 = valor del cultivo]"},
    "mdt_p_factor": {"pt": "Fator da janela (x espaçamento)", "en": "Window factor (x spacing)",
                     "es": "Factor de la ventana (x espaciamiento)"},
    "mdt_p_resolution": {"pt": "Resolução de trabalho (m) [0 = valor da cultura]",
                         "en": "Working resolution (m) [0 = crop value]",
                         "es": "Resolución de trabajo (m) [0 = valor del cultivo]"},
    "mdt_p_tolerance": {"pt": "Tolerância de solo (m) [0 = valor da cultura]",
                        "en": "Soil tolerance (m) [0 = crop value]",
                        "es": "Tolerancia de suelo (m) [0 = valor del cultivo]"},
    "mdt_p_zero": {"pt": "Considerar valor 0 como sem dados", "en": "Treat value 0 as no data",
                   "es": "Considerar el valor 0 como sin datos"},
    "mdt_p_out_dtm": {"pt": "MDT de saída", "en": "Output DTM", "es": "MDT de salida"},
    "mdt_p_out_height": {"pt": "Altura das plantas", "en": "Plant height", "es": "Altura de las plantas"},
    "mdt_p_out_mask": {"pt": "Máscara de planta (1 = planta, 0 = solo)", "en": "Plant mask (1 = plant, 0 = soil)",
                       "es": "Máscara de planta (1 = planta, 0 = suelo)"},
    "mdt_class_plants": {"pt": "Plantas", "en": "Plants", "es": "Plantas"},
    "mdt_class_soil": {"pt": "Solo", "en": "Soil", "es": "Suelo"},
    "mdt_err_scipy": {"pt": "A biblioteca scipy não foi encontrada nesta instalação do QGIS.",
                      "en": "The scipy library was not found in this QGIS installation.",
                      "es": "No se encontró la biblioteca scipy en esta instalación de QGIS."},
    "mdt_err_input": {"pt": "Escolha o MDS de entrada.", "en": "Choose the input DSM.",
                      "es": "Elija el MDS de entrada."},
    "mdt_err_geographic": {
        "pt": "O MDS está em coordenadas geográficas ({crs}, graus). Reprojete para um sistema em metros, como UTM, antes de continuar.",
        "en": "The DSM is in geographic coordinates ({crs}, degrees). Reproject it to a CRS in metres, such as UTM, first.",
        "es": "El MDS está en coordenadas geográficas ({crs}, grados). Reproyéctelo a un sistema en metros, como UTM, antes de continuar."},
    "mdt_err_custom_spacing": {
        "pt": "Na cultura Personalizada, informe o espaçamento entre linhas (maior que 0).",
        "en": "For the Custom crop, enter the row spacing (greater than 0).",
        "es": "En el cultivo Personalizado, indique el espaciamiento entre hileras (mayor que 0)."},
    "mdt_err_open": {"pt": "Não foi possível abrir o MDS com o GDAL.", "en": "GDAL could not open the DSM.",
                     "es": "GDAL no pudo abrir el MDS."},
    "mdt_err_empty": {"pt": "O MDS não possui pixels válidos.", "en": "The DSM has no valid pixels.",
                      "es": "El MDS no tiene píxeles válidos."},
    "mdt_err_window": {
        "pt": "A janela de busca do solo ficou com apenas {n} pixel(s), pequena demais para enxergar a entrelinha. Use resolução de {rec} m ou menor, ou aumente o fator da janela.",
        "en": "The soil search window has only {n} pixel(s), too small to see the inter-row. Use a resolution of {rec} m or finer, or increase the window factor.",
        "es": "La ventana de búsqueda del suelo quedó con solo {n} píxel(es), demasiado pequeña para ver la entrehilera. Use una resolución de {rec} m o menor, o aumente el factor de la ventana."},
    "mdt_err_write": {"pt": "Não foi possível gravar {path}.", "en": "Could not write {path}.",
                      "es": "No se pudo escribir {path}."},
    "mdt_log_params": {
        "pt": "Cultura: {crop} | espaçamento {spacing} m | resolução {res} m | tolerância {tol} m | fator {factor}",
        "en": "Crop: {crop} | spacing {spacing} m | resolution {res} m | tolerance {tol} m | factor {factor}",
        "es": "Cultivo: {crop} | espaciamiento {spacing} m | resolución {res} m | tolerancia {tol} m | factor {factor}"},
    "mdt_warn_resolution": {
        "pt": "   Atenção: resolução de {res} m é grossa para espaçamento de {spacing} m. Recomenda-se {rec} m ou menos, para a entrelinha ter ao menos 4 pixels.",
        "en": "   Warning: a resolution of {res} m is coarse for a spacing of {spacing} m. Use {rec} m or finer, so the inter-row has at least 4 pixels.",
        "es": "   Atención: una resolución de {res} m es gruesa para un espaciamiento de {spacing} m. Se recomienda {rec} m o menos, para que la entrehilera tenga al menos 4 píxeles."},
    "mdt_log_finer": {
        "pt": "   Observação: a resolução pedida ({res} m) é mais fina que a do MDS ({native} m). Não há ganho de detalhe, só mais tempo de processamento.",
        "en": "   Note: the requested resolution ({res} m) is finer than the DSM ({native} m). No extra detail, only longer processing.",
        "es": "   Observación: la resolución pedida ({res} m) es más fina que la del MDS ({native} m). No hay más detalle, solo más tiempo de procesamiento."},
    "mdt_warn_locked": {
        "pt": "   Atenção: o arquivo de {label} '{old}' está aberto no QGIS e não pode ser substituído. O resultado será salvo como '{new}'. Para manter o nome, remova a camada antiga do painel Camadas antes de rodar.",
        "en": "   Warning: the {label} file '{old}' is open in QGIS and cannot be replaced. The result will be saved as '{new}'. To keep the name, remove the old layer from the Layers panel before running.",
        "es": "   Atención: el archivo de {label} '{old}' está abierto en QGIS y no puede reemplazarse. El resultado se guardará como '{new}'. Para mantener el nombre, quite la capa antigua del panel Capas antes de ejecutar."},
    "mdt_step1": {"pt": "1/7 Reamostrando o MDS (guardando o ponto mais baixo)...",
                  "en": "1/7 Resampling the DSM (keeping the lowest point)...",
                  "es": "1/7 Remuestreando el MDS (guardando el punto más bajo)..."},
    "mdt_step2": {"pt": "2/7 Criando a superfície base sob as plantas (abertura morfológica)...",
                  "en": "2/7 Building the base surface under the plants (morphological opening)...",
                  "es": "2/7 Creando la superficie base bajo las plantas (apertura morfológica)..."},
    "mdt_step3": {"pt": "3/7 Classificando os pixels de solo...", "en": "3/7 Classifying soil pixels...",
                  "es": "3/7 Clasificando los píxeles de suelo..."},
    "mdt_step4": {"pt": "4/7 Interpolando o terreno sob as plantas...",
                  "en": "4/7 Interpolating the terrain under the plants...",
                  "es": "4/7 Interpolando el terreno bajo las plantas..."},
    "mdt_step5": {"pt": "5/7 Suavizando o MDT...", "en": "5/7 Smoothing the DTM...", "es": "5/7 Suavizando el MDT..."},
    "mdt_step6": {"pt": "6/7 Máscara de planta e gravação das camadas...", "en": "6/7 Plant mask and saving the layers...",
                  "es": "6/7 Máscara de planta y guardado de las capas..."},
    "mdt_log_window": {"pt": "   Pixel: {pixel} m | Janela: {n} px ({size} m)",
                       "en": "   Pixel: {pixel} m | Window: {n} px ({size} m)",
                       "es": "   Píxel: {pixel} m | Ventana: {n} px ({size} m)"},
    "mdt_log_soil": {"pt": "   Pixels classificados como solo: {pct}%", "en": "   Pixels classified as soil: {pct}%",
                     "es": "   Píxeles clasificados como suelo: {pct}%"},
    "mdt_warn_low_soil": {
        "pt": "   Atenção: menos de 10% de solo. Aumente a tolerância ou verifique se o dossel já fechou as entrelinhas.",
        "en": "   Warning: less than 10% soil. Increase the tolerance or check whether the canopy has closed the inter-rows.",
        "es": "   Atención: menos del 10% de suelo. Aumente la tolerancia o verifique si el dosel ya cerró las entrehileras."},
    "mdt_warn_high_soil": {
        "pt": "   Atenção: mais de 85% de solo. A tolerância pode estar alta para o porte da cultura, e parte das plantas está sendo tratada como solo.",
        "en": "   Warning: more than 85% soil. The tolerance may be too high for the crop size, and part of the plants is being taken as soil.",
        "es": "   Atención: más del 85% de suelo. La tolerancia puede ser alta para el porte del cultivo, y parte de las plantas se toma como suelo."},
    "mdt_log_dtm_range": {"pt": "MDT: {vmin} a {vmax} m", "en": "DTM: {vmin} to {vmax} m",
                          "es": "MDT: {vmin} a {vmax} m"},
    "mdt_log_height": {
        "pt": "Altura das plantas (pixels com {hmin} m ou mais, {plants}% da área): média {mean} m, percentil 95 {p95} m, máxima {max} m",
        "en": "Plant height (pixels of {hmin} m or more, {plants}% of the area): mean {mean} m, 95th percentile {p95} m, maximum {max} m",
        "es": "Altura de las plantas (píxeles de {hmin} m o más, {plants}% del área): media {mean} m, percentil 95 {p95} m, máxima {max} m"},
    "mdt_log_no_plants": {
        "pt": "   Atenção: nenhum pixel atingiu a altura mínima de planta. Reduza a altura mínima.",
        "en": "   Warning: no pixel reached the minimum plant height. Reduce the minimum height.",
        "es": "   Atención: ningún píxel alcanzó la altura mínima de planta. Reduzca la altura mínima."},
    "mdt_help": {
        "pt": "Gera o Modelo Digital do Terreno (MDT, só o solo) a partir do Modelo Digital de Superfície (MDS, solo mais plantas) obtido por drone em culturas plantadas em linhas, a altura das plantas (MDS menos MDT), a máscara de planta e os polígonos de planta. Para um passo a passo com medição do espaçamento e prévias, use o assistente em Raster > AgriPrecisa.\n\nQUANDO FUNCIONA: o solo precisa estar visível nas entrelinhas (perenes com entrelinha aberta e anuais antes do fechamento do dossel).\n\nCOMO FUNCIONA: 1) o MDS é reamostrado guardando o ponto mais baixo de cada pixel; 2) uma janela um pouco maior que a entrelinha sempre contém solo, e a abertura morfológica (mínimo seguido de máximo nessa janela) cria uma superfície que passa por baixo das plantas; 3) pixels até a tolerância (mais a correção de declividade) acima dessa superfície são solo; 4) o terreno sob as plantas é interpolado a partir do solo; 5) uma média móvel suaviza o MDT, que nunca fica acima do MDS; 6) a máscara de planta marca 1 onde a altura é igual ou maior que a altura mínima de planta; 7) a máscara é poligonizada.\n\nCULTURA: preenche espaçamento, resolução e tolerância sugeridos (espaçamento | resolução | tolerância): café 3,6 | 0,25 | 0,25 m; citros 6,5 | 0,25 | 0,30 m; milho 0,8 | 0,10 | 0,15 m; soja 0,5 | 0,10 | 0,10 m; cana 1,5 | 0,15 | 0,20 m; videira 2,5 | 0,20 | 0,20 m; eucalipto 3,0 | 0,25 | 0,30 m. Ao escolher a cultura, os campos são preenchidos e podem ser ajustados; em Personalizada, informe ao menos o espaçamento. No lote e no Modelador, 0 num campo usa o valor da cultura.\n\nESPAÇAMENTO ENTRE LINHAS: de centro a centro de duas linhas vizinhas (no assistente, é medido na imagem ou detectado automaticamente).\n\nFATOR DA JANELA: multiplica o espaçamento para definir a janela de busca do solo. Padrão 1,5. Aumente se as linhas aparecerem no MDT; reduza em relevo movimentado.\n\nRESOLUÇÃO DE TRABALHO: pixel do processamento e das saídas. Use ao menos 4 pixels por entrelinha.\n\nTOLERÂNCIA DE SOLO: diferença máxima de altura acima da abertura para um pixel ser solo. Bem menor que a altura das plantas.\n\nDECLIVIDADE (%): em cristas, bordas de terraço e mudanças de inclinação a abertura corta o terreno; a tolerância é aumentada em declividade x meia janela (filtro morfológico progressivo, Zhang e colaboradores, 2003). 0 = automática, estimada pixel a pixel pela maior declividade dentro da janela; um valor fixo vale para todo o talhão.\n\nMÉTODO DO MDT: abertura morfológica (padrão) ou filtro por declividade (Vosselman, 2000; o mesmo do DTM filter (slope-based) do QGIS e do SAGA), em que um pixel é solo se nenhum vizinho dentro do raio (meia janela) estiver mais baixo que a distância vezes a declividade máxima (o parâmetro Declividade; 0 = 30%), mais a tolerância.\n\nREMOÇÃO DE SULCOS: suavização gaussiana do MDT com sigma = fração x espaçamento (0 = desligada; 0,5 recomendado). Remove do MDT o microrrelevo do preparo do solo (sulcos, lombos, quebra-lombo), que aparece como linhas; a altura passa a ser medida a partir do nível médio do solo e o fundo dos sulcos fica com altura 0.\n\nALTURA MÍNIMA DE PLANTA: pixels com altura igual ou maior recebem 1 na máscara de planta (padrão 0,30 m). Aumente se mato e palha entrarem como planta.\n\nVALOR 0 COMO SEM DADOS: mantenha marcado quando o MDS foi recortado e a área fora do talhão ficou com 0.\n\nSAÍDAS (todas opcionais e ativadas por padrão, na pasta do projeto): MDT; altura das plantas; máscara de planta (1 = planta, 0 = solo); polígonos de planta (Shapefile, um polígono por mancha contínua da máscara, com id, area_m2, alt_media e alt_max). As camadas são carregadas com cores. Se um arquivo de saída estiver aberto no QGIS, o resultado é salvo com outro nome (por exemplo, MDT_2.tif) e o Log avisa.\n\nCOMO AVALIAR: na altura, as plantas devem ter valores coerentes com o campo e as entrelinhas devem ficar perto de zero. O Log informa o percentual de solo, a declividade usada, a altura média, o percentil 95 e a máxima das plantas e o número de polígonos.\n\nEXEMPLO (café): espaçamento 3,5 m, fator 1,5 (janela de 5,25 m), resolução 0,25 m (14 pixels por entrelinha), tolerância 0,25 m, declividade 0 (automática), remoção de sulcos 0,5 e altura mínima 0,30 m. Com esses valores, um mato de 0,20 m na entrelinha fica como solo na máscara e uma planta de 2,20 m vira planta; num terreno a 8% a tolerância sobe 0,21 m nas bordas da janela.\n\nO MDS deve estar em um sistema projetado em metros (por exemplo, UTM).",
        "en": "Builds the Digital Terrain Model (DTM, soil only) from the Digital Surface Model (DSM, soil plus plants) taken by drone over crops planted in rows, the plant height (DSM minus DTM), the plant mask and the plant polygons. For a step-by-step tool with spacing measurement and previews, use the wizard in Raster > AgriPrecisa.\n\nWHEN IT WORKS: the soil must be visible in the inter-rows (perennials with open inter-rows and annual crops before canopy closure).\n\nHOW IT WORKS: 1) the DSM is resampled keeping the lowest point of each pixel; 2) a window a little wider than the inter-row always contains soil, and the morphological opening (minimum then maximum over that window) builds a surface that passes under the plants; 3) pixels up to the tolerance (plus the slope correction) above that surface are soil; 4) the terrain under the plants is interpolated from the soil; 5) a moving average smooths the DTM, which is never above the DSM; 6) the plant mask marks 1 where the height reaches the minimum plant height; 7) the mask is polygonized.\n\nCROP: fills in the suggested spacing, resolution and tolerance (spacing | resolution | tolerance): coffee 3.6 | 0.25 | 0.25 m; citrus 6.5 | 0.25 | 0.30 m; maize 0.8 | 0.10 | 0.15 m; soybean 0.5 | 0.10 | 0.10 m; sugarcane 1.5 | 0.15 | 0.20 m; grapevine 2.5 | 0.20 | 0.20 m; eucalyptus 3.0 | 0.25 | 0.30 m. Choosing a crop fills in the fields, which can be adjusted; with Custom, enter at least the spacing. In batch mode and in the Model Designer, 0 in a field uses the crop value.\n\nROW SPACING: from the centre of one row to the centre of the next (the wizard measures it on the image or detects it automatically).\n\nWINDOW FACTOR: multiplies the spacing to set the soil search window. Default 1.5. Increase it if the rows show up in the DTM; reduce it on rugged relief.\n\nWORKING RESOLUTION: pixel of the processing and of the outputs. Keep at least 4 pixels per inter-row.\n\nSOIL TOLERANCE: maximum height above the opening for a pixel to be soil. Well below the plant height.\n\nSLOPE (%): on crests, terrace edges and changes of slope the opening cuts the terrain; the tolerance is raised by slope x half window (progressive morphological filter, Zhang et al., 2003). 0 = automatic, estimated pixel by pixel from the steepest slope within the window; a fixed value applies to the whole field.\n\nDTM METHOD: morphological opening (default) or slope-based filter (Vosselman, 2000; the same as the DTM filter (slope-based) of QGIS and SAGA), where a pixel is soil if no neighbour within the radius (half the window) is lower than the distance times the maximum slope (the Slope parameter; 0 = 30%), plus the tolerance.\n\nFURROW REMOVAL: Gaussian smoothing of the DTM with sigma = fraction x spacing (0 = off; 0.5 recommended). It removes from the DTM the micro-relief of soil preparation (furrows, ridges), which shows up as lines; the height is then measured from the mean soil level and the bottom of the furrows gets height 0.\n\nMINIMUM PLANT HEIGHT: pixels at least this high get 1 in the plant mask (default 0.30 m). Increase it if weeds and straw count as plant.\n\nVALUE 0 AS NO DATA: keep it checked when the DSM was clipped and the area outside the field became 0.\n\nOUTPUTS (all optional and on by default, in the project folder): DTM; plant height; plant mask (1 = plant, 0 = soil); plant polygons (Shapefile, one polygon per continuous patch of the mask, with id, area_m2, alt_media and alt_max). Layers are loaded with colours. If an output file is open in QGIS, the result is saved under another name (for example, MDT_2.tif) and the Log says so.\n\nHOW TO CHECK: in the height layer, plants should match the field and the inter-rows should be close to zero. The Log reports the soil percentage, the slope used, the mean, 95th percentile and maximum plant height and the number of polygons.\n\nEXAMPLE (coffee): spacing 3.5 m, factor 1.5 (5.25 m window), resolution 0.25 m (14 pixels per inter-row), tolerance 0.25 m, slope 0 (automatic), furrow removal 0.5 and minimum height 0.30 m. With these values a 0.20 m weed in the inter-row stays soil in the mask and a 2.20 m plant becomes plant; on 8% terrain the tolerance grows by 0.21 m towards the edges of the window.\n\nThe DSM must be in a projected CRS in metres (for example, UTM).",
        "es": "Genera el Modelo Digital del Terreno (MDT, solo el suelo) a partir del Modelo Digital de Superficie (MDS, suelo más plantas) obtenido con dron en cultivos plantados en hileras, la altura de las plantas (MDS menos MDT), la máscara de planta y los polígonos de planta. Para un paso a paso con medición del espaciamiento y vistas previas, use el asistente en Ráster > AgriPrecisa.\n\nCUÁNDO FUNCIONA: el suelo debe verse en las entrehileras (perennes con entrehilera abierta y anuales antes del cierre del dosel).\n\nCÓMO FUNCIONA: 1) el MDS se remuestrea guardando el punto más bajo de cada píxel; 2) una ventana algo mayor que la entrehilera siempre contiene suelo, y la apertura morfológica (mínimo y luego máximo en esa ventana) crea una superficie que pasa por debajo de las plantas; 3) los píxeles hasta la tolerancia (más la corrección de pendiente) por encima de esa superficie son suelo; 4) el terreno bajo las plantas se interpola a partir del suelo; 5) una media móvil suaviza el MDT, que nunca queda por encima del MDS; 6) la máscara de planta marca 1 donde la altura alcanza la altura mínima de planta; 7) la máscara se poligoniza.\n\nCULTIVO: completa el espaciamiento, la resolución y la tolerancia sugeridos (espaciamiento | resolución | tolerancia): café 3,6 | 0,25 | 0,25 m; cítricos 6,5 | 0,25 | 0,30 m; maíz 0,8 | 0,10 | 0,15 m; soja 0,5 | 0,10 | 0,10 m; caña 1,5 | 0,15 | 0,20 m; vid 2,5 | 0,20 | 0,20 m; eucalipto 3,0 | 0,25 | 0,30 m. Al elegir el cultivo se completan los campos, que pueden ajustarse; en Personalizado, indique al menos el espaciamiento. En lote y en el Modelador, 0 en un campo usa el valor del cultivo.\n\nESPACIAMIENTO ENTRE HILERAS: del centro de una hilera al centro de la siguiente (en el asistente se mide en la imagen o se detecta automáticamente).\n\nFACTOR DE LA VENTANA: multiplica el espaciamiento para definir la ventana de búsqueda del suelo. Por defecto 1,5. Auméntelo si las hileras aparecen en el MDT; redúzcalo en relieve accidentado.\n\nRESOLUCIÓN DE TRABAJO: píxel del procesamiento y de las salidas. Mantenga al menos 4 píxeles por entrehilera.\n\nTOLERANCIA DE SUELO: diferencia máxima de altura sobre la apertura para que un píxel sea suelo. Bastante menor que la altura de las plantas.\n\nPENDIENTE (%): en crestas, bordes de terraza y cambios de inclinación la apertura corta el terreno; la tolerancia aumenta en pendiente x media ventana (filtro morfológico progresivo, Zhang y colaboradores, 2003). 0 = automática, estimada píxel a píxel por la mayor pendiente dentro de la ventana; un valor fijo vale para todo el lote.\n\nMÉTODO DEL MDT: apertura morfológica (por defecto) o filtro por pendiente (Vosselman, 2000; el mismo del DTM filter (slope-based) de QGIS y SAGA), en el que un píxel es suelo si ningún vecino dentro del radio (media ventana) está más bajo que la distancia por la pendiente máxima (el parámetro Pendiente; 0 = 30%), más la tolerancia.\n\nREMOCIÓN DE SURCOS: suavizado gaussiano del MDT con sigma = fracción x espaciamiento (0 = desactivada; 0,5 recomendado). Quita del MDT el microrrelieve de la preparación del suelo (surcos, lomos), que aparece como líneas; la altura pasa a medirse desde el nivel medio del suelo y el fondo de los surcos queda con altura 0.\n\nALTURA MÍNIMA DE PLANTA: los píxeles con altura igual o mayor reciben 1 en la máscara de planta (por defecto 0,30 m). Auméntela si malezas y paja cuentan como planta.\n\nVALOR 0 COMO SIN DATOS: manténgalo marcado cuando el MDS fue recortado y el área fuera del lote quedó en 0.\n\nSALIDAS (todas opcionales y activas por defecto, en la carpeta del proyecto): MDT; altura de las plantas; máscara de planta (1 = planta, 0 = suelo); polígonos de planta (Shapefile, un polígono por mancha continua de la máscara, con id, area_m2, alt_media y alt_max). Las capas se cargan con colores. Si un archivo de salida está abierto en QGIS, el resultado se guarda con otro nombre (por ejemplo, MDT_2.tif) y el Registro lo avisa.\n\nCÓMO EVALUAR: en la altura, las plantas deben tener valores coherentes con el campo y las entrehileras deben quedar cerca de cero. El Registro informa el porcentaje de suelo, la pendiente usada, la altura media, el percentil 95 y la máxima de las plantas y el número de polígonos.\n\nEJEMPLO (café): espaciamiento 3,5 m, factor 1,5 (ventana de 5,25 m), resolución 0,25 m (14 píxeles por entrehilera), tolerancia 0,25 m, pendiente 0 (automática), remoción de surcos 0,5 y altura mínima 0,30 m. Con estos valores, una maleza de 0,20 m en la entrehilera queda como suelo en la máscara y una planta de 2,20 m pasa a planta; en un terreno al 8% la tolerancia sube 0,21 m hacia los bordes de la ventana.\n\nEl MDS debe estar en un SRC proyectado en metros (por ejemplo, UTM).",
    },
    # ---------------- 2.2.0: DTM wizard ----------------
    "mdt_wizard_title": {"pt": "AgriPrecisa | MDT e altura de plantas", "en": "AgriPrecisa | DTM and plant height",
                         "es": "AgriPrecisa | MDT y altura de plantas"},
    "mdt_group_name": {"pt": "MDT e altura de plantas", "en": "DTM and plant height", "es": "MDT y altura de plantas"},
    "mdt_done": {"pt": "Pronto. Os resultados foram salvos em {folder} e carregados no grupo MDT e altura de plantas.",
                 "en": "Done. The results were saved in {folder} and loaded in the DTM and plant height group.",
                 "es": "Listo. Los resultados se guardaron en {folder} y se cargaron en el grupo MDT y altura de plantas."},
    "mdt_p_slope": {"pt": "Declividade (%) [abertura: 0 = automática; filtro por declividade: 0 = 30%]", "en": "Slope (%) [opening: 0 = automatic; slope-based filter: 0 = 30%]",
                    "es": "Pendiente (%) [apertura: 0 = automática; filtro por pendiente: 0 = 30%]"},
    "mdt_p_plant_height": {"pt": "Altura mínima de planta para a máscara (m)", "en": "Minimum plant height for the mask (m)",
                           "es": "Altura mínima de planta para la máscara (m)"},
    "mdt_p_out_polygons": {"pt": "Polígonos de planta", "en": "Plant polygons", "es": "Polígonos de planta"},
    "mdt_step7": {"pt": "7/7 Poligonizando a máscara de planta...", "en": "7/7 Polygonizing the plant mask...",
                  "es": "7/7 Poligonizando la máscara de planta..."},
    "mdt_log_slope_auto": {"pt": "   Declividade automática: mediana de {slope}% (correção calculada pixel a pixel)",
                           "en": "   Automatic slope: median {slope}% (correction computed pixel by pixel)",
                           "es": "   Pendiente automática: mediana de {slope}% (corrección calculada píxel a píxel)"},
    "mdt_log_slope_manual": {"pt": "   Declividade informada: {slope}%", "en": "   Slope given: {slope}%",
                             "es": "   Pendiente informada: {slope}%"},
    "mdt_log_polygons": {"pt": "Polígonos de planta: {n} polígonos, {area} m² de plantas",
                         "en": "Plant polygons: {n} polygons, {area} m² of plants",
                         "es": "Polígonos de planta: {n} polígonos, {area} m² de plantas"},
    "mdt_w_overview": {"pt": "MDS inteiro", "en": "Whole DSM", "es": "MDS completo"},
    "mdt_w_click_overview": {"pt": "Clique na miniatura para mover o quadro vermelho. Use + e \u2212 (ou a roda do mouse sobre a imagem) para aproximar e arraste a imagem para deslocar o recorte.",
                             "en": "Click the miniature to move the red square. Use + and \u2212 (or the mouse wheel over the image) to zoom and drag the image to move the window.",
                             "es": "Haga clic en la miniatura para mover el cuadro rojo. Use + y \u2212 (o la rueda del ratón sobre la imagen) para acercar y arrastre la imagen para desplazar el recorte."},
    "mdt_w_zoom": {"pt": "Zoom:", "en": "Zoom:", "es": "Zoom:"},
    "mdt_w_zoom_in": {"pt": "Aproximar (recorte menor, mais detalhe)", "en": "Zoom in (smaller window, more detail)",
                      "es": "Acercar (recorte menor, más detalle)"},
    "mdt_w_zoom_out": {"pt": "Afastar (recorte maior)", "en": "Zoom out (larger window)", "es": "Alejar (recorte mayor)"},
    "mdt_w_zoom_side": {"pt": "recorte de {side} x {side} m", "en": "window of {side} x {side} m",
                        "es": "recorte de {side} x {side} m"},
    # step 1
    "mdt_w1_title": {"pt": "Etapa 1 de 4: MDS, imagem e espaçamento entre linhas",
                     "en": "Step 1 of 4: DSM, image and row spacing", "es": "Paso 1 de 4: MDS, imagen y espaciamiento entre hileras"},
    "mdt_w1_subtitle": {"pt": "Escolha o MDS e, se tiver, a imagem RGB. Meça o espaçamento entre linhas no recorte ou detecte automaticamente.",
                        "en": "Choose the DSM and, if you have it, the RGB image. Measure the row spacing on the window or detect it automatically.",
                        "es": "Elija el MDS y, si la tiene, la imagen RGB. Mida el espaciamiento entre hileras en el recorte o detéctelo automáticamente."},
    "mdt_w1_dsm": {"pt": "MDS (superfície):", "en": "DSM (surface):", "es": "MDS (superficie):"},
    "mdt_w1_rgb": {"pt": "Imagem RGB (opcional):", "en": "RGB image (optional):", "es": "Imagen RGB (opcional):"},
    "mdt_w1_res": {"pt": "Resolução de trabalho:", "en": "Working resolution:", "es": "Resolución de trabajo:"},
    "mdt_w1_spacing": {"pt": "Espaçamento entre linhas:", "en": "Row spacing:", "es": "Espaciamiento entre hileras:"},
    "mdt_w1_not_measured": {"pt": "meça na imagem", "en": "measure on the image", "es": "mida en la imagen"},
    "mdt_w1_measure_box": {"pt": "Medir o espaçamento", "en": "Measure the spacing", "es": "Medir el espaciamiento"},
    "mdt_w1_n": {"pt": "Entrelinhas entre os dois cliques:", "en": "Inter-rows between the two clicks:",
                 "es": "Entrehileras entre los dos clics:"},
    "mdt_w1_detect": {"pt": "Detectar automaticamente", "en": "Detect automatically", "es": "Detectar automáticamente"},
    "mdt_w1_clear": {"pt": "Limpar medição", "en": "Clear measurement", "es": "Borrar medición"},
    "mdt_w1_measure_hint": {
        "pt": "Na imagem à direita, clique no centro de uma linha e depois no centro de outra linha algumas linhas adiante, na direção perpendicular às linhas. Informe acima quantas entrelinhas há entre os dois cliques: o espaçamento é a distância dividida por esse número.",
        "en": "On the image on the right, click the centre of one row and then the centre of another row a few rows away, across the rows. Enter above how many inter-rows lie between the two clicks: the spacing is the distance divided by that number.",
        "es": "En la imagen de la derecha, haga clic en el centro de una hilera y luego en el centro de otra hilera algunas hileras más allá, en dirección perpendicular a las hileras. Indique arriba cuántas entrehileras hay entre los dos clics: el espaciamiento es la distancia dividida por ese número."},
    "mdt_w1_measured": {"pt": "Distância medida: {d} m ÷ {n} entrelinhas = <b>{s} m</b>",
                        "en": "Measured distance: {d} m ÷ {n} inter-rows = <b>{s} m</b>",
                        "es": "Distancia medida: {d} m ÷ {n} entrehileras = <b>{s} m</b>"},
    "mdt_w1_detected": {"pt": "Detectado: <b>{s} m</b> entre linhas, linhas a {az}° do norte. Confira se as linhas tracejadas em amarelo caem sobre as linhas de plantas.",
                        "en": "Detected: <b>{s} m</b> between rows, rows at {az}° from north. Check that the dashed yellow lines fall on the plant rows.",
                        "es": "Detectado: <b>{s} m</b> entre hileras, hileras a {az}° del norte. Verifique que las líneas discontinuas amarillas caigan sobre las hileras de plantas."},
    "mdt_w1_detect_fail": {"pt": "Não foi possível detectar um padrão regular de linhas neste recorte. Mova o quadro para uma área com linhas bem visíveis ou meça com cliques.",
                           "en": "No regular pattern of rows was found in this window. Move the square to an area with clearly visible rows or measure with clicks.",
                           "es": "No se encontró un patrón regular de hileras en este recorte. Mueva el cuadro a un área con hileras bien visibles o mida con clics."},
    "mdt_w1_overview": {"pt": "MDS inteiro", "en": "Whole DSM", "es": "MDS completo"},
    "mdt_w1_view": {"pt": "Recorte (RGB ou MDS)", "en": "Window (RGB or DSM)", "es": "Recorte (RGB o MDS)"},
    "mdt_w1_no_dsm": {"pt": "Nenhuma camada raster no projeto. Adicione o MDS do drone.",
                      "en": "No raster layer in the project. Add the drone DSM.",
                      "es": "No hay capas ráster en el proyecto. Agregue el MDS del dron."},
    "mdt_w1_crs": {"pt": "SRC do MDS: {crs} ({ok})", "en": "DSM CRS: {crs} ({ok})", "es": "SRC del MDS: {crs} ({ok})"},
    "mdt_w1_crs_ok": {"pt": "em metros", "en": "in metres", "es": "en metros"},
    "mdt_w1_crs_bad": {"pt": "<b>em graus: reprojete para UTM</b>", "en": "<b>in degrees: reproject to UTM</b>",
                       "es": "<b>en grados: reproyecte a UTM</b>"},
    "mdt_w1_native": {"pt": "Pixel do MDS: {native} m | Retângulo do MDS: {area} ha",
                      "en": "DSM pixel: {native} m | DSM rectangle: {area} ha",
                      "es": "Píxel del MDS: {native} m | Rectángulo del MDS: {area} ha"},
    "mdt_w1_size": {"pt": "Pixels a processar com esta resolução: cerca de {n}",
                    "en": "Pixels to process at this resolution: about {n}",
                    "es": "Píxeles a procesar con esta resolución: cerca de {n}"},
    "mdt_w1_size_big": {"pt": "<b>Muitos pixels: o processamento pode ficar lento ou faltar memória. Aumente a resolução de trabalho (pixel maior), mantendo ao menos 4 pixels por entrelinha.</b>",
                        "en": "<b>Many pixels: processing may be slow or run out of memory. Increase the working resolution (larger pixel), keeping at least 4 pixels per inter-row.</b>",
                        "es": "<b>Muchos píxeles: el procesamiento puede ser lento o quedarse sin memoria. Aumente la resolución de trabajo (píxel mayor), manteniendo al menos 4 píxeles por entrehilera.</b>"},
    "mdt_w1_rec": {"pt": "Resolução recomendada: até {rec} m (4 pixels por entrelinha) | Janela de busca do solo com fator 1,5: {n} pixels ({size} m)",
                   "en": "Recommended resolution: up to {rec} m (4 pixels per inter-row) | Soil search window with factor 1.5: {n} pixels ({size} m)",
                   "es": "Resolución recomendada: hasta {rec} m (4 píxeles por entrehilera) | Ventana de búsqueda del suelo con factor 1,5: {n} píxeles ({size} m)"},
    "mdt_w1_res_coarse": {"pt": "<b>A resolução está grossa para este espaçamento: a entrelinha terá menos de 4 pixels.</b>",
                          "en": "<b>The resolution is coarse for this spacing: the inter-row will have fewer than 4 pixels.</b>",
                          "es": "<b>La resolución es gruesa para este espaciamiento: la entrehilera tendrá menos de 4 píxeles.</b>"},
    "mdt_w1_res_fine": {"pt": "A resolução é mais fina que o pixel do MDS ({native} m): não há ganho de detalhe, só mais tempo de processamento.",
                        "en": "The resolution is finer than the DSM pixel ({native} m): no extra detail, only longer processing.",
                        "es": "La resolución es más fina que el píxel del MDS ({native} m): no hay más detalle, solo más tiempo de procesamiento."},
    "mdt_w1_err_spacing": {"pt": "Informe o espaçamento entre linhas: meça na imagem, use Detectar automaticamente ou digite o valor.",
                           "en": "Enter the row spacing: measure it on the image, use Detect automatically or type the value.",
                           "es": "Indique el espaciamiento entre hileras: mídalo en la imagen, use Detectar automáticamente o escriba el valor."},
    # step 2
    "mdt_w2_title": {"pt": "Etapa 2 de 4: Ajuste do MDT", "en": "Step 2 of 4: DTM adjustment", "es": "Paso 2 de 4: Ajuste del MDT"},
    "mdt_w2_subtitle": {
        "pt": "Compare o MDS com a prévia do MDT e o perfil entre as linhas; ajuste os valores até o MDT passar por baixo das plantas acompanhando o solo.",
        "en": "Compare the DSM with the DTM preview and the profile across the rows; adjust the values until the DTM passes under the plants following the soil.",
        "es": "Compare el MDS con la vista previa del MDT y el perfil entre las hileras; ajuste los valores hasta que el MDT pase por debajo de las plantas siguiendo el suelo.",
    },
    "mdt_w2_view_dsm": {"pt": "MDS do recorte (claro = mais alto)", "en": "DSM of the window (light = higher)",
                        "es": "MDS del recorte (claro = más alto)"},
    "mdt_w2_view_dtm": {"pt": "Prévia do MDT (mesma escala de cinza)", "en": "DTM preview (same grey scale)",
                        "es": "Vista previa del MDT (misma escala de gris)"},
    "mdt_w2_profile": {"pt": "Perfil pelo centro do recorte, atravessando as linhas", "en": "Profile through the window centre, across the rows",
                       "es": "Perfil por el centro del recorte, atravesando las hileras"},
    "mdt_w2_profile_dsm": {"pt": "MDS (superfície)", "en": "DSM (surface)", "es": "MDS (superficie)"},
    "mdt_w2_profile_dtm": {"pt": "MDT (terreno)", "en": "DTM (terrain)", "es": "MDT (terreno)"},
    "mdt_w2_controls": {"pt": "Ajustes", "en": "Settings", "es": "Ajustes"},
    "mdt_w2_factor": {"pt": "Fator da janela:", "en": "Window factor:", "es": "Factor de la ventana:"},
    "mdt_w2_tol": {"pt": "Tolerância de solo:", "en": "Soil tolerance:", "es": "Tolerancia de suelo:"},
    "mdt_w2_slope": {"pt": "Declividade:", "en": "Slope:", "es": "Pendiente:"},
    "mdt_w2_slope_auto_short": {"pt": "automática", "en": "automatic", "es": "automática"},
    "mdt_w2_slope_auto": {
        "pt": "<b>Declividade automática</b> (valor 0): estimada pixel a pixel pelo próprio terreno; mediana de {s}% neste recorte. Em declive, a superfície que passa por baixo das plantas fica abaixo do solo nas bordas da janela, principalmente em cristas e bordas de terraço; a tolerância é aumentada em declividade x meia janela para não perder esse solo.",
        "en": "<b>Automatic slope</b> (value 0): estimated pixel by pixel from the terrain itself; median {s}% in this window. On a slope the surface that passes under the plants lies below the soil towards the edges of the window, mainly on crests and terrace edges; the tolerance is raised by slope x half window so this soil is not lost.",
        "es": "<b>Pendiente automática</b> (valor 0): estimada píxel a píxel por el propio terreno; mediana de {s}% en este recorte. En pendiente, la superficie que pasa por debajo de las plantas queda por debajo del suelo en los bordes de la ventana, sobre todo en crestas y bordes de terraza; la tolerancia aumenta en pendiente x media ventana para no perder ese suelo.",
    },
    "mdt_w2_slope_manual": {
        "pt": "<b>Declividade informada: {s}%</b>, usada em todo o talhão. Use quando conhecer a declividade máxima da área; valores altos demais fazem a saia das copas e o mato virarem solo.",
        "en": "<b>Slope given: {s}%</b>, used over the whole field. Use it when you know the maximum slope of the area; too high values turn the lower part of the crowns and weeds into soil.",
        "es": "<b>Pendiente informada: {s}%</b>, usada en todo el lote. Úsela cuando conozca la pendiente máxima del área; valores demasiado altos hacen que la parte baja de las copas y las malezas pasen a ser suelo."},
    "mdt_w2_tol_low": {
        "pt": "<b>Tolerância baixa:</b> só o solo mais limpo e plano é usado como referência. O MDT fica mais preso aos pontos mais baixos; solo irregular pode ser tratado como planta.",
        "en": "<b>Low tolerance:</b> only the cleanest, flattest soil is used as reference. The DTM sticks to the lowest points; rough soil may be taken as plant.",
        "es": "<b>Tolerancia baja:</b> solo el suelo más limpio y plano se usa como referencia. El MDT queda pegado a los puntos más bajos; el suelo irregular puede tomarse como planta."},
    "mdt_w2_tol_mid": {
        "pt": "<b>Tolerância intermediária:</b> aceita pequenas irregularidades do solo e ainda separa bem as plantas. No perfil, a linha do MDT deve passar pelo solo das entrelinhas e por baixo das copas.",
        "en": "<b>Intermediate tolerance:</b> accepts small soil irregularities and still separates the plants well. In the profile, the DTM line should follow the inter-row soil and pass under the crowns.",
        "es": "<b>Tolerancia intermedia:</b> acepta pequeñas irregularidades del suelo y aún separa bien las plantas. En el perfil, la línea del MDT debe seguir el suelo de las entrehileras y pasar por debajo de las copas."},
    "mdt_w2_tol_high": {
        "pt": "<b>Tolerância alta:</b> plantas baixas, a saia das copas e o mato passam a servir de referência de solo. O MDT sobe nas linhas (no perfil, a linha do MDT sobe sob as copas) e a altura das plantas diminui.",
        "en": "<b>High tolerance:</b> low plants, the lower part of the crowns and weeds become soil reference. The DTM rises on the rows (in the profile, the DTM line rises under the crowns) and the plant height drops.",
        "es": "<b>Tolerancia alta:</b> las plantas bajas, la parte baja de las copas y las malezas pasan a ser referencia de suelo. El MDT sube en las hileras (en el perfil, la línea del MDT sube bajo las copas) y la altura de las plantas disminuye."},
    "mdt_w2_factor_low": {
        "pt": "<b>Janela estreita:</b> acompanha melhor o relevo, mas se a janela não alcançar a entrelinha, o topo das copas entra no MDT (no perfil, o MDT sobe nas linhas).",
        "en": "<b>Narrow window:</b> follows the relief better, but if the window does not reach the inter-row, the crown tops enter the DTM (in the profile, the DTM rises on the rows).",
        "es": "<b>Ventana estrecha:</b> sigue mejor el relieve, pero si la ventana no alcanza la entrehilera, la cima de las copas entra en el MDT (en el perfil, el MDT sube en las hileras)."},
    "mdt_w2_factor_mid": {
        "pt": "<b>Janela um pouco maior que a entrelinha:</b> o equilíbrio recomendado. Sempre há solo dentro da janela e o relevo é preservado.",
        "en": "<b>Window a little wider than the inter-row:</b> the recommended balance. There is always soil inside the window and the relief is kept.",
        "es": "<b>Ventana algo mayor que la entrehilera:</b> el equilibrio recomendado. Siempre hay suelo dentro de la ventana y el relieve se conserva."},
    "mdt_w2_factor_high": {
        "pt": "<b>Janela larga:</b> garante solo dentro da janela mesmo com copas que quase se tocam, mas achata o relevo: em cristas e grotas o MDT se afasta do terreno.",
        "en": "<b>Wide window:</b> guarantees soil inside the window even when crowns almost touch, but flattens the relief: on crests and gullies the DTM departs from the terrain.",
        "es": "<b>Ventana ancha:</b> garantiza suelo dentro de la ventana aun con copas que casi se tocan, pero aplana el relieve: en crestas y quebradas el MDT se aleja del terreno."},
    "mdt_w2_numbers": {
        "pt": "No recorte: <b>{soil}%</b> dos pixels usados como solo | janela de busca: {n} pixels ({size} m) | altura aproximada das plantas (percentil 95): {h} m",
        "en": "In the window: <b>{soil}%</b> of the pixels used as soil | search window: {n} pixels ({size} m) | approximate plant height (95th percentile): {h} m",
        "es": "En el recorte: <b>{soil}%</b> de los píxeles usados como suelo | ventana de búsqueda: {n} píxeles ({size} m) | altura aproximada de las plantas (percentil 95): {h} m"},
    "mdt_w2_warn_low": {"pt": "<b>Pouco solo no recorte:</b> aumente a tolerância ou verifique se as copas já fecharam as entrelinhas.",
                        "en": "<b>Little soil in the window:</b> increase the tolerance or check whether the crowns have closed the inter-rows.",
                        "es": "<b>Poco suelo en el recorte:</b> aumente la tolerancia o verifique si las copas ya cerraron las entrehileras."},
    "mdt_w2_warn_high": {"pt": "<b>Solo demais no recorte:</b> parte das plantas está servindo de referência de solo; reduza a tolerância.",
                         "en": "<b>Too much soil in the window:</b> part of the plants is used as soil reference; reduce the tolerance.",
                         "es": "<b>Demasiado suelo en el recorte:</b> parte de las plantas sirve de referencia de suelo; reduzca la tolerancia."},
    # step 3
    "mdt_w3_title": {"pt": "Etapa 3 de 4: Máscara de planta", "en": "Step 3 of 4: Plant mask", "es": "Paso 3 de 4: Máscara de planta"},
    "mdt_w3_subtitle": {
        "pt": "Ajuste a altura mínima de planta observando a máscara sobre a imagem; mude a transparência para conferir as bordas.",
        "en": "Adjust the minimum plant height watching the mask over the image; change the transparency to check the edges.",
        "es": "Ajuste la altura mínima de planta observando la máscara sobre la imagen; cambie la transparencia para revisar los bordes.",
    },
    "mdt_w3_view": {"pt": "Máscara de planta sobre a imagem do recorte", "en": "Plant mask over the image of the window",
                    "es": "Máscara de planta sobre la imagen del recorte"},
    "mdt_w3_legend": {
        "pt": "<b>Verde</b> = planta (valor 1 na máscara); onde não há verde, o pixel é solo (valor 0).",
        "en": "<b>Green</b> = plant (value 1 in the mask); where there is no green, the pixel is soil (value 0).",
        "es": "<b>Verde</b> = planta (valor 1 en la máscara); donde no hay verde, el píxel es suelo (valor 0).",
    },
    "mdt_w3_height": {"pt": "Altura mínima de planta:", "en": "Minimum plant height:", "es": "Altura mínima de planta:"},
    "mdt_w3_alpha": {"pt": "Transparência da máscara:", "en": "Mask transparency:", "es": "Transparencia de la máscara:"},
    "mdt_w3_height_low": {
        "pt": "<b>Altura mínima baixa:</b> mato, palha e pequenas irregularidades do solo entram como planta (manchas verdes nas entrelinhas).",
        "en": "<b>Low minimum height:</b> weeds, straw and small soil irregularities count as plant (green patches in the inter-rows).",
        "es": "<b>Altura mínima baja:</b> malezas, paja y pequeñas irregularidades del suelo cuentan como planta (manchas verdes en las entrehileras)."},
    "mdt_w3_height_mid": {
        "pt": "<b>Altura mínima intermediária:</b> as copas aparecem inteiras e as entrelinhas limpas. Compare as bordas verdes com as copas na imagem.",
        "en": "<b>Intermediate minimum height:</b> crowns appear whole and inter-rows clean. Compare the green edges with the crowns in the image.",
        "es": "<b>Altura mínima intermedia:</b> las copas aparecen enteras y las entrehileras limpias. Compare los bordes verdes con las copas en la imagen."},
    "mdt_w3_height_high": {
        "pt": "<b>Altura mínima alta:</b> só a parte mais alta das copas vira planta; plantas menores, replantas e a saia das copas ficam de fora.",
        "en": "<b>High minimum height:</b> only the highest part of the crowns becomes plant; smaller plants, replants and the lower crown edges are left out.",
        "es": "<b>Altura mínima alta:</b> solo la parte más alta de las copas pasa a ser planta; las plantas menores, replantes y la parte baja de las copas quedan fuera."},
    "mdt_w3_numbers": {
        "pt": "No recorte: cobertura de plantas <b>{cover}%</b> | {n} polígonos de planta | altura média dos pixels de planta {h} m",
        "en": "In the window: plant cover <b>{cover}%</b> | {n} plant polygons | mean height of plant pixels {h} m",
        "es": "En el recorte: cobertura de plantas <b>{cover}%</b> | {n} polígonos de planta | altura media de los píxeles de planta {h} m"},
    # step 4
    "mdt_w4_title": {"pt": "Etapa 4 de 4: Camadas de saída", "en": "Step 4 of 4: Output layers", "es": "Paso 4 de 4: Capas de salida"},
    "mdt_w4_subtitle": {
        "pt": "Escolha a pasta e o prefixo dos arquivos, marque as camadas que deseja gerar e, se quiser, mude o nome de cada arquivo.",
        "en": "Choose the folder and the file prefix, tick the layers you want and, if you wish, change the name of each file.",
        "es": "Elija la carpeta y el prefijo de los archivos, marque las capas que desea generar y, si quiere, cambie el nombre de cada archivo.",
    },
    "mdt_w4_outputs": {"pt": "Camadas de saída", "en": "Output layers", "es": "Capas de salida"},
    "mdt_w4_from_project": {
        "pt": "Pasta sugerida: pasta do projeto do QGIS (primeira vez que a ferramenta é usada).",
        "en": "Suggested folder: QGIS project folder (first time the tool is used).",
        "es": "Carpeta sugerida: carpeta del proyecto de QGIS (primera vez que se usa la herramienta).",
    },
    "mdt_w4_from_last": {
        "pt": "Pasta sugerida: a última pasta usada nesta ferramenta.",
        "en": "Suggested folder: the last folder used in this tool.",
        "es": "Carpeta sugerida: la última carpeta usada en esta herramienta.",
    },
    "mdt_w4_no_folder": {
        "pt": "Escolha a pasta de saída, ou salve o projeto do QGIS para usar a pasta dele.",
        "en": "Choose the output folder, or save the QGIS project to use its folder.",
        "es": "Elija la carpeta de salida, o guarde el proyecto de QGIS para usar su carpeta.",
    },
    "mdt_w4_summary_title": {"pt": "Resumo das escolhas:", "en": "Summary of your choices:", "es": "Resumen de las opciones:"},
    "mdt_w4_no_rgb": {"pt": "não informada (o MDS foi usado como fundo)", "en": "not given (the DSM was used as background)",
                      "es": "no informada (se usó el MDS como fondo)"},
    "mdt_w4_summary": {
        "pt": "<b>MDS:</b> {dsm} ({crs}) | <b>Imagem RGB:</b> {rgb}<br><b>Resolução:</b> {res} m | <b>Espaçamento:</b> {spacing} m<br><b>MDT:</b> {method}; fator da janela {factor} (janela de {window} m), tolerância de solo {tol} m, declividade {slope}, remoção de sulcos {furrows}<br><b>Máscara de planta:</b> altura mínima {h} m",
        "en": "<b>DSM:</b> {dsm} ({crs}) | <b>RGB image:</b> {rgb}<br><b>Resolution:</b> {res} m | <b>Spacing:</b> {spacing} m<br><b>DTM:</b> {method}; window factor {factor} (window of {window} m), soil tolerance {tol} m, slope {slope}, furrow removal {furrows}<br><b>Plant mask:</b> minimum height {h} m",
        "es": "<b>MDS:</b> {dsm} ({crs}) | <b>Imagen RGB:</b> {rgb}<br><b>Resolución:</b> {res} m | <b>Espaciamiento:</b> {spacing} m<br><b>MDT:</b> {method}; factor de la ventana {factor} (ventana de {window} m), tolerancia de suelo {tol} m, pendiente {slope}, remoción de surcos {furrows}<br><b>Máscara de planta:</b> altura mínima {h} m"},
    "mdt_w4_err_none": {"pt": "Marque ao menos uma camada de saída.", "en": "Tick at least one output layer.",
                        "es": "Marque al menos una capa de salida."},
    "mdt_w4_err_path": {"pt": "Informe o caminho e o nome do arquivo de cada camada marcada.",
                        "en": "Enter the path and file name of every ticked layer.",
                        "es": "Indique la ruta y el nombre del archivo de cada capa marcada."},
    "mdt_w4_err_folder": {"pt": "Não foi possível criar ou gravar na pasta de {path}.", "en": "Could not create or write the folder of {path}.",
                          "es": "No se pudo crear o escribir en la carpeta de {path}."},
    # help of each step
    "mdt_help_page1": {
        "pt": "<h3>Etapa 1: MDS, imagem e espaçamento</h3><b>Por que separar solo e plantas?</b><br>O MDS do drone registra a primeira superfície que a câmera enxerga: o topo das plantas onde elas existem e o solo nas entrelinhas. Subtraindo o terreno (MDT) da superfície (MDS), obtemos a altura das plantas. <i>Exemplo:</i> num ponto da copa, MDS = 612,40 m e MDT = 610,15 m, então a planta tem 2,25 m.<br><br><b>Imagem RGB:</b> opcional, serve só para enxergar melhor as linhas ao medir e para conferir a máscara de planta. Sem ela, o próprio MDS é mostrado em tons de cinza (claro = alto, escuro = baixo).<br><br><b>Resolução de trabalho:</b> vem igual ao pixel do MDS. Pixels maiores deixam o cálculo mais rápido; mantenha ao menos 4 pixels por entrelinha. <i>Exemplo:</i> café com 3,5 m e pixel de 0,25 m dá 14 pixels por entrelinha (folga de sobra); milho com 0,8 m pede pixel de no máximo 0,20 m.<br><br><b>Espaçamento entre linhas:</b> é o parâmetro mais importante, porque define a janela que procura o solo entre as plantas. Medir de uma linha até outra várias linhas adiante e dividir pelo número de entrelinhas reduz o erro de cada clique.<br><img src=\"mdt_fig_spacing.png\"><br><i>Exemplo:</i> clique no centro de uma linha e no centro da quinta linha adiante. A distância é 14,0 m e há 4 entrelinhas entre os cliques, então o espaçamento é 14,0 ÷ 4 = 3,5 m. Um erro de 0,20 m num clique vira só 0,05 m no espaçamento.<br><br><b>Dicas:</b><ul><li>Use o zoom (+ e −, ou a roda do mouse) e clique no centro da copa, não na borda. Arraste a imagem para deslocar o recorte.</li><li>Prefira medir de 4 a 10 entrelinhas numa parte do talhão sem falhas.</li><li><b>Detectar automaticamente</b> procura o padrão que se repete no relevo do MDS e desenha as linhas encontradas em amarelo tracejado. Confira se elas caem sobre as linhas da imagem; em plantio em nível (curvas), linhas duplas, dossel fechado ou plantas muito pequenas, meça à mão.</li></ul>",
        "en": "<h3>Step 1: DSM, image and spacing</h3><b>Why separate soil and plants?</b><br>The drone DSM records the first surface the camera sees: the top of the plants where there are plants and the soil in the inter-rows. Subtracting the terrain (DTM) from the surface (DSM) gives the plant height. <i>Example:</i> at a point on a crown, DSM = 612.40 m and DTM = 610.15 m, so the plant is 2.25 m tall.<br><br><b>RGB image:</b> optional, only used to see the rows better while measuring and to check the plant mask. Without it, the DSM itself is shown in grey (light = high, dark = low).<br><br><b>Working resolution:</b> starts at the DSM pixel. Larger pixels make the computation faster; keep at least 4 pixels per inter-row. <i>Example:</i> coffee at 3.5 m with a 0.25 m pixel gives 14 pixels per inter-row (plenty); maize at 0.8 m needs a pixel of at most 0.20 m.<br><br><b>Row spacing:</b> the most important parameter, because it sets the window that looks for soil between the plants. Measuring from one row to another several rows away and dividing by the number of inter-rows reduces the error of each click.<br><img src=\"mdt_fig_spacing.png\"><br><i>Example:</i> click the centre of a row and the centre of the fifth row further on. The distance is 14.0 m and there are 4 inter-rows between the clicks, so the spacing is 14.0 ÷ 4 = 3.5 m. An error of 0.20 m in one click becomes only 0.05 m in the spacing.<br><br><b>Tips:</b><ul><li>Use the zoom (+ and −, or the mouse wheel) and click the centre of the crown, not its edge. Drag the image to move the window.</li><li>Prefer measuring across 4 to 10 inter-rows in a part of the field without gaps.</li><li><b>Detect automatically</b> looks for the repeating pattern in the DSM relief and draws the rows found as dashed yellow lines. Check that they fall on the rows of the image; with contour planting (curves), double rows, closed canopy or very small plants, measure by hand.</li></ul>",
        "es": "<h3>Paso 1: MDS, imagen y espaciamiento</h3><b>¿Por qué separar suelo y plantas?</b><br>El MDS del dron registra la primera superficie que ve la cámara: la copa de las plantas donde existen y el suelo en las entrehileras. Restando el terreno (MDT) de la superficie (MDS) se obtiene la altura de las plantas. <i>Ejemplo:</i> en un punto de la copa, MDS = 612,40 m y MDT = 610,15 m, entonces la planta mide 2,25 m.<br><br><b>Imagen RGB:</b> opcional, solo sirve para ver mejor las hileras al medir y para revisar la máscara de planta. Sin ella, el propio MDS se muestra en grises (claro = alto, oscuro = bajo).<br><br><b>Resolución de trabajo:</b> inicia igual al píxel del MDS. Píxeles mayores aceleran el cálculo; mantenga al menos 4 píxeles por entrehilera. <i>Ejemplo:</i> café a 3,5 m con píxel de 0,25 m da 14 píxeles por entrehilera (de sobra); maíz a 0,8 m pide píxel de como máximo 0,20 m.<br><br><b>Espaciamiento entre hileras:</b> es el parámetro más importante, porque define la ventana que busca el suelo entre las plantas. Medir de una hilera a otra varias hileras más allá y dividir por el número de entrehileras reduce el error de cada clic.<br><img src=\"mdt_fig_spacing.png\"><br><i>Ejemplo:</i> haga clic en el centro de una hilera y en el centro de la quinta hilera más allá. La distancia es 14,0 m y hay 4 entrehileras entre los clics, entonces el espaciamiento es 14,0 ÷ 4 = 3,5 m. Un error de 0,20 m en un clic se convierte en solo 0,05 m en el espaciamiento.<br><br><b>Consejos:</b><ul><li>Use el zoom (+ y −, o la rueda del ratón) y haga clic en el centro de la copa, no en su borde. Arrastre la imagen para mover el recorte.</li><li>Prefiera medir entre 4 y 10 entrehileras en una parte del lote sin fallas.</li><li><b>Detectar automáticamente</b> busca el patrón que se repite en el relieve del MDS y dibuja las hileras encontradas en amarillo discontinuo. Verifique que caigan sobre las hileras de la imagen; en plantación en curvas de nivel, hileras dobles, dosel cerrado o plantas muy pequeñas, mida a mano.</li></ul>",
    },
    "mdt_help_page2": {
        "pt": "<h3>Etapa 2: Ajuste do MDT</h3><b>Como o MDT é obtido?</b><br>Uma janela um pouco maior que a entrelinha sempre contém um pedaço de solo visível. Pegando o ponto mais baixo dentro dessa janela (e depois o mais alto entre esses mínimos), criamos uma superfície que passa por baixo das plantas: a abertura morfológica. Os pixels até a tolerância acima dela são solo; o terreno sob as plantas é interpolado a partir deles e suavizado.<br><img src=\"mdt_fig_window.png\"><br><b>Fator da janela.</b> <i>Exemplo:</i> café com 3,5 m e fator 1,5 dá janela de 5,25 m, que sempre alcança uma entrelinha inteira. Com fator 1,0 (3,5 m), uma janela sobre copas largas pode não ver solo e o MDT sobe nas plantas; com 3,0 (10,5 m), o MDT fica rígido e corta cristas e bordas de terraço.<br><br><b>Tolerância de solo.</b> Diferença máxima acima da superfície de abertura para o pixel ainda ser solo.<br><img src=\"mdt_fig_tolerance.png\"><br><i>Exemplo:</i> com 0,25 m, um torrão ou palha 0,10 m acima da superfície é solo; a saia de uma planta a 0,60 m é planta. Use um valor bem menor que a altura das plantas: para soja de 0,40 m, comece em 0,10 m.<br><br><b>Declividade:</b> em cristas, bordas de terraço e mudanças de inclinação, a abertura corta o terreno. A tolerância é aumentada em declividade x meia janela (filtro morfológico progressivo, Zhang e colaboradores, 2003). Com o valor 0, a declividade é estimada pixel a pixel. <i>Exemplo:</i> terreno a 8% e janela de 5,25 m: a tolerância aumenta 0,08 x 2,625 = 0,21 m.<br><br><b>Filtro por declividade (Vosselman, 2000):</b> método alternativo, o mesmo do DTM filter (slope-based) do QGIS e do SAGA. Um pixel é solo se nenhum vizinho dentro do raio estiver mais baixo que a distância vezes a declividade máxima, mais a tolerância; aqui o campo de declividade é essa declividade máxima (0 = 30%).<br><br><b>Remoção de sulcos:</b> sem ela, o MDT desce até o solo visível em cada ponto e copia o microrrelevo do preparo do solo (sulcos, lombos, quebra-lombo na cana), que aparece como linhas no MDT e soma o lombo à altura das plantas. A remoção suaviza o MDT na escala do espaçamento (0,5 x o espaçamento elimina mais de 99% do sulco). <i>Exemplo:</i> cana com 1,5 m e remoção 0,50 suaviza com sigma de 0,75 m.<br><br><b>Como conferir:</b> no perfil, a linha do MDT deve seguir o solo das entrelinhas e passar por baixo das copas, sem subir nelas. Teste recortes com declive antes de seguir. A prévia usa uma interpolação simplificada só no recorte; o cálculo final usa o MDS inteiro.<br><br><b>Dicas:</b><ul><li>Os desenhos ficam fixos à esquerda e os ajustes num painel à direita, que rola sozinho; arraste a divisa entre os dois para dar mais espaço a um lado.</li><li>Mude um valor por vez e observe o perfil. Os botões somam ou subtraem um passo fino e um grosso (por exemplo, 0,01 e 0,10 m); também é possível digitar o valor e apertar Enter.</li><li>O botão ↺ volta ao valor recomendado.</li><li>Passe o mouse sobre as imagens para ler o MDS, o MDT e a altura no ponto. Numa entrelinha a altura deve ficar perto de 0.</li><li>À esquerda, o MDS inteiro e o MDT do talhão inteiro aparecem lado a lado, com a mesma escala de cores. Em <b>Cores</b>, escolha tons de cinza ou RdYlGn (vermelho = mais baixo, verde = mais alto). <i>Exemplo:</i> se o MDS do talhão vai de 600 a 612 m, uma faixa verde no MDS que fica amarela no MDT é a altura das plantas que foi retirada; se o MDT ainda mostrar listras na direção das linhas, ele está subindo nas plantas: aumente o fator da janela ou reduza a tolerância. O MDT do talhão usa pixels grandes (cerca de 320 na maior dimensão), então serve para ver o relevo geral; o detalhe fica no recorte.</li></ul>",
        "en": "<h3>Step 2: DTM adjustment</h3><b>How is the DTM obtained?</b><br>A window a little wider than the inter-row always contains some visible soil. Taking the lowest point in that window (and then the highest of those minima) builds a surface that passes under the plants: the morphological opening. Pixels up to the tolerance above it are soil; the terrain under the plants is interpolated from them and smoothed.<br><img src=\"mdt_fig_window.png\"><br><b>Window factor.</b> <i>Example:</i> coffee at 3.5 m with factor 1.5 gives a 5.25 m window, which always reaches a whole inter-row. With factor 1.0 (3.5 m) a window over wide crowns may see no soil and the DTM climbs onto the plants; with 3.0 (10.5 m) the DTM becomes stiff and cuts crests and terrace edges.<br><br><b>Soil tolerance.</b> Maximum difference above the opening surface for a pixel to still be soil.<br><img src=\"mdt_fig_tolerance.png\"><br><i>Example:</i> with 0.25 m, a clod or straw 0.10 m above the surface is soil; the lower part of a plant at 0.60 m is plant. Use a value much smaller than the plant height: for 0.40 m soybean, start at 0.10 m.<br><br><b>Slope:</b> on crests, terrace edges and slope breaks the opening cuts the terrain. The tolerance is raised by slope x half window (progressive morphological filter, Zhang et al., 2003). With the value 0, the slope is estimated pixel by pixel. <i>Example:</i> 8% terrain and a 5.25 m window: the tolerance grows by 0.08 x 2.625 = 0.21 m.<br><br><b>Slope-based filter (Vosselman, 2000):</b> alternative method, the same as the QGIS and SAGA DTM filter (slope-based). A pixel is soil when no neighbour within the radius is lower than distance times the maximum slope, plus the tolerance; here the slope field is that maximum slope (0 = 30%).<br><br><b>Furrow removal:</b> without it the DTM goes down to the visible soil at every point and copies the micro-relief of soil preparation (furrows, ridges), which shows as lines in the DTM and adds the ridge to the plant height. Removal smooths the DTM at the scale of the spacing (0.5 x the spacing removes more than 99% of the furrow). <i>Example:</i> sugarcane at 1.5 m with removal 0.50 smooths with a sigma of 0.75 m.<br><br><b>How to check:</b> in the profile, the DTM line should follow the soil of the inter-rows and pass under the crowns, without climbing onto them. Test windows on slopes before going on. The preview uses a simplified interpolation of the window only; the final run uses the whole DSM.<br><br><b>Tips:</b><ul><li>The drawings stay fixed on the left and the settings are in a panel on the right that scrolls on its own; drag the divider between them to give one side more room.</li><li>Change one value at a time and watch the profile. The buttons add or subtract a fine and a coarse step (for example 0.01 and 0.10 m); you can also type the value and press Enter.</li><li>The ↺ button restores the recommended value.</li><li>Move the mouse over the images to read the DSM, the DTM and the height at that point. In an inter-row the height should be close to 0.</li><li>On the left, the whole DSM and the DTM of the whole field are shown side by side with the same colour scale. In <b>Colours</b>, choose greys or RdYlGn (red = lowest, green = highest). <i>Example:</i> if the field DSM goes from 600 to 612 m, a green band in the DSM that turns yellow in the DTM is the plant height that was removed; if the DTM still shows stripes along the rows, it is climbing onto the plants: raise the window factor or lower the tolerance. The field DTM uses large pixels (about 320 along the longest side), so it shows the general relief; the detail is in the window.</li></ul>",
        "es": "<h3>Paso 2: Ajuste del MDT</h3><b>¿Cómo se obtiene el MDT?</b><br>Una ventana algo mayor que la entrehilera siempre contiene un trozo de suelo visible. Tomando el punto más bajo en esa ventana (y luego el más alto entre esos mínimos) se crea una superficie que pasa por debajo de las plantas: la apertura morfológica. Los píxeles hasta la tolerancia por encima de ella son suelo; el terreno bajo las plantas se interpola a partir de ellos y se suaviza.<br><img src=\"mdt_fig_window.png\"><br><b>Factor de la ventana.</b> <i>Ejemplo:</i> café a 3,5 m con factor 1,5 da una ventana de 5,25 m, que siempre alcanza una entrehilera entera. Con factor 1,0 (3,5 m), una ventana sobre copas anchas puede no ver suelo y el MDT sube a las plantas; con 3,0 (10,5 m), el MDT queda rígido y corta crestas y bordes de terraza.<br><br><b>Tolerancia de suelo.</b> Diferencia máxima por encima de la superficie de apertura para que el píxel siga siendo suelo.<br><img src=\"mdt_fig_tolerance.png\"><br><i>Ejemplo:</i> con 0,25 m, un terrón o paja 0,10 m sobre la superficie es suelo; la parte baja de una planta a 0,60 m es planta. Use un valor mucho menor que la altura de las plantas: para soja de 0,40 m, comience en 0,10 m.<br><br><b>Pendiente:</b> en crestas, bordes de terraza y cambios de inclinación, la apertura corta el terreno. La tolerancia aumenta en pendiente x media ventana (filtro morfológico progresivo, Zhang y colaboradores, 2003). Con el valor 0, la pendiente se estima píxel a píxel. <i>Ejemplo:</i> terreno al 8% y ventana de 5,25 m: la tolerancia aumenta 0,08 x 2,625 = 0,21 m.<br><br><b>Filtro por pendiente (Vosselman, 2000):</b> método alternativo, el mismo del DTM filter (slope-based) de QGIS y SAGA. Un píxel es suelo si ningún vecino dentro del radio está más bajo que la distancia por la pendiente máxima, más la tolerancia; aquí el campo de pendiente es esa pendiente máxima (0 = 30%).<br><br><b>Remoción de surcos:</b> sin ella, el MDT baja hasta el suelo visible en cada punto y copia el microrrelieve de la preparación del suelo (surcos, lomos), que aparece como líneas en el MDT y suma el lomo a la altura de las plantas. La remoción suaviza el MDT a la escala del espaciamiento (0,5 x el espaciamiento elimina más del 99% del surco). <i>Ejemplo:</i> caña a 1,5 m con remoción 0,50 suaviza con sigma de 0,75 m.<br><br><b>Cómo revisar:</b> en el perfil, la línea del MDT debe seguir el suelo de las entrehileras y pasar por debajo de las copas, sin subir a ellas. Pruebe recortes en pendiente antes de seguir. La vista previa usa una interpolación simplificada solo en el recorte; el cálculo final usa el MDS completo.<br><br><b>Consejos:</b><ul><li>Los dibujos quedan fijos a la izquierda y los ajustes en un panel a la derecha que se desplaza solo; arrastre la división entre ambos para dar más espacio a un lado.</li><li>Cambie un valor a la vez y observe el perfil. Los botones suman o restan un paso fino y uno grueso (por ejemplo, 0,01 y 0,10 m); también puede escribir el valor y pulsar Enter.</li><li>El botón ↺ vuelve al valor recomendado.</li><li>Pase el ratón sobre las imágenes para leer el MDS, el MDT y la altura en el punto. En una entrehilera la altura debe quedar cerca de 0.</li><li>A la izquierda, el MDS completo y el MDT de todo el lote aparecen lado a lado, con la misma escala de colores. En <b>Colores</b>, elija tonos de gris o RdYlGn (rojo = más bajo, verde = más alto). <i>Ejemplo:</i> si el MDS del lote va de 600 a 612 m, una franja verde en el MDS que queda amarilla en el MDT es la altura de las plantas que se quitó; si el MDT aún muestra franjas en la dirección de las hileras, está subiendo a las plantas: aumente el factor de la ventana o reduzca la tolerancia. El MDT del lote usa píxeles grandes (unos 320 en la mayor dimensión), así que sirve para ver el relieve general; el detalle está en el recorte.</li></ul>",
    },
    "mdt_help_page3": {
        "pt": "<h3>Etapa 3: Máscara de planta</h3><b>O que é a máscara de planta?</b><br>Depois de obter o MDT, a altura de cada pixel acima do terreno é conhecida. A máscara marca como planta (valor 1) os pixels com altura igual ou maior que a altura mínima, e como solo (valor 0) os demais. Ela é a base dos polígonos de planta e permite calcular a cobertura de plantas de qualquer área (a média da máscara).<br><img src=\"mdt_fig_height.png\"><br><i>Exemplo:</i> com altura mínima de 0,30 m, um mato de 0,20 m na entrelinha fica como solo, e um café de 2,20 m vira planta. Se o recorte tem 900 m² e 360 m² ficaram verdes, a cobertura de plantas é 40%.<br><br><b>Dicas:</b><ul><li>Os desenhos ficam fixos à esquerda e os ajustes num painel à direita, que rola sozinho; arraste a divisa entre os dois para dar mais espaço a um lado.</li><li>Se aparecerem manchas verdes nas entrelinhas (mato, palha), aumente a altura mínima; se partes das copas ou plantas menores ficarem sem verde, reduza.</li><li>Passe o mouse sobre a imagem: o texto abaixo dela mostra a altura do ponto e se ele virou planta ou solo.</li><li>Aproxime com o zoom (recortes de 30, 15, 7,5 e 3,75 m, relidos na resolução original) e aumente a transparência para comparar as bordas da máscara com as copas.</li></ul>",
        "en": "<h3>Step 3: Plant mask</h3><b>What is the plant mask?</b><br>Once the DTM is known, the height of every pixel above the terrain is known too. The mask marks as plant (value 1) the pixels at least as high as the minimum height, and as soil (value 0) the others. It is the basis of the plant polygons and gives the plant cover of any area (the mean of the mask).<br><img src=\"mdt_fig_height.png\"><br><i>Example:</i> with a minimum height of 0.30 m, a 0.20 m weed in the inter-row stays soil and a 2.20 m coffee plant becomes plant. If the window has 900 m² and 360 m² are green, the plant cover is 40%.<br><br><b>Tips:</b><ul><li>The drawings stay fixed on the left and the settings are in a panel on the right that scrolls on its own; drag the divider between them to give one side more room.</li><li>If green patches appear in the inter-rows (weeds, straw), raise the minimum height; if parts of the crowns or smaller plants are not green, lower it.</li><li>Move the mouse over the image: the text below it shows the height of the point and whether it became plant or soil.</li><li>Zoom in (windows of 30, 15, 7.5 and 3.75 m, read again at the original resolution) and raise the transparency to compare the edges of the mask with the crowns.</li></ul>",
        "es": "<h3>Paso 3: Máscara de planta</h3><b>¿Qué es la máscara de planta?</b><br>Una vez obtenido el MDT, se conoce la altura de cada píxel sobre el terreno. La máscara marca como planta (valor 1) los píxeles con altura igual o mayor que la altura mínima, y como suelo (valor 0) los demás. Es la base de los polígonos de planta y permite calcular la cobertura de plantas de cualquier área (el promedio de la máscara).<br><img src=\"mdt_fig_height.png\"><br><i>Ejemplo:</i> con altura mínima de 0,30 m, una maleza de 0,20 m en la entrehilera queda como suelo y un café de 2,20 m pasa a planta. Si el recorte tiene 900 m² y 360 m² quedaron verdes, la cobertura de plantas es 40%.<br><br><b>Consejos:</b><ul><li>Los dibujos quedan fijos a la izquierda y los ajustes en un panel a la derecha que se desplaza solo; arrastre la división entre ambos para dar más espacio a un lado.</li><li>Si aparecen manchas verdes en las entrehileras (maleza, paja), aumente la altura mínima; si partes de las copas o plantas menores quedan sin verde, redúzcala.</li><li>Pase el ratón sobre la imagen: el texto debajo muestra la altura del punto y si pasó a planta o suelo.</li><li>Acérquese con el zoom (recortes de 30, 15, 7,5 y 3,75 m, leídos de nuevo en la resolución original) y aumente la transparencia para comparar los bordes de la máscara con las copas.</li></ul>",
    },
    "mdt_help_page4": {
        "pt": "<h3>Etapa 4: Camadas de saída</h3><b>Camadas:</b> MDT (só o solo), altura das plantas (MDS menos MDT), máscara de planta (1 = planta, 0 = solo) e polígonos de planta (Shapefile, um polígono para cada mancha contínua da máscara, com área em m², altura média e altura máxima). Todas vêm marcadas; desmarque as que não quiser.<br><br><b>Pasta e prefixo:</b> a pasta sugerida é a última usada nesta ferramenta; na primeira vez, é a pasta do projeto. O prefixo começa vazio, e então os arquivos ficam só com o sufixo (MDT.tif, Altura.tif, Mascara_planta.tif e Poligonos_planta.shp). Ao mudar a pasta ou o prefixo, todos os nomes são refeitos; depois, cada arquivo ainda pode ser renomeado no botão da sua linha.<br><i>Exemplo:</i> pasta [Aulas]/Talhao12 e prefixo Cafe_voo_marco geram Cafe_voo_marco_MDT.tif, Cafe_voo_marco_Altura.tif, Cafe_voo_marco_Mascara_planta.tif e Cafe_voo_marco_Poligonos_planta.shp.<br><br><b>Dicas:</b><ul><li>Para comparar voos do mesmo talhão, use um prefixo por data (por exemplo, Talhao12_marco e Talhao12_junho) na mesma pasta.</li><li>Se já existirem arquivos com os mesmos nomes na pasta, um aviso pergunta se você quer <b>substituir</b>, <b>manter ambos</b>, salvando os novos com sufixo (por exemplo, MDT_2.tif, Altura_2.tif, com o mesmo número para todas as camadas) ou <b>voltar</b> para mudar os nomes. Ao substituir, as camadas abertas no projeto que usam esses arquivos são removidas antes.</li><li>Confira o resumo abaixo: ele lista todos os valores escolhidos nas etapas anteriores, útil para o relatório da aula.</li></ul>Ao executar, o MDS inteiro é processado e as camadas entram com cores e com o nome do arquivo (por exemplo, Talhao12_MDT) no grupo MDT e altura de plantas. O mesmo cálculo está na Caixa de Ferramentas, em AgriPrecisa > Modelos de elevação.",
        "en": "<h3>Step 4: Output layers</h3><b>Layers:</b> DTM (soil only), plant height (DSM minus DTM), plant mask (1 = plant, 0 = soil) and plant polygons (Shapefile, one polygon for each continuous patch of the mask, with area in m², mean height and maximum height). All are ticked; untick the ones you do not want.<br><br><b>Folder and prefix:</b> the suggested folder is the last one used in this tool; the first time, it is the project folder. The prefix starts empty, and then the files keep only the suffix (MDT.tif, Altura.tif, Mascara_planta.tif and Poligonos_planta.shp). When the folder or the prefix changes, every name is rebuilt; afterwards, each file can still be renamed with the button on its line.<br><i>Example:</i> folder [Classes]/Field12 and prefix Coffee_flight_march give Coffee_flight_march_MDT.tif, Coffee_flight_march_Altura.tif, Coffee_flight_march_Mascara_planta.tif and Coffee_flight_march_Poligonos_planta.shp.<br><br><b>Tips:</b><ul><li>To compare flights over the same field, use one prefix per date (for example Field12_march and Field12_june) in the same folder.</li><li>If files with the same names already exist in the folder, a message asks whether to <b>replace</b> them, <b>keep both</b>, saving the new ones with a suffix (for example MDT_2.tif, Altura_2.tif, with the same number for every layer) or <b>go back</b> to change the names. When replacing, the project layers that read those files are removed first.</li><li>Check the summary below: it lists every value chosen in the previous steps, useful for a class report.</li></ul>When you run, the whole DSM is processed and the layers are added, styled and named after their files (for example Field12_MDT), to the DTM and plant height group. The same computation is in the Processing Toolbox, under AgriPrecisa > Elevation models.",
        "es": "<h3>Paso 4: Capas de salida</h3><b>Capas:</b> MDT (solo el suelo), altura de las plantas (MDS menos MDT), máscara de planta (1 = planta, 0 = suelo) y polígonos de planta (Shapefile, un polígono por cada mancha continua de la máscara, con área en m², altura media y altura máxima). Todas vienen marcadas; desmarque las que no quiera.<br><br><b>Carpeta y prefijo:</b> la carpeta sugerida es la última usada en esta herramienta; la primera vez, es la carpeta del proyecto. El prefijo empieza vacío, y entonces los archivos quedan solo con el sufijo (MDT.tif, Altura.tif, Mascara_planta.tif y Poligonos_planta.shp). Al cambiar la carpeta o el prefijo, todos los nombres se rehacen; después, cada archivo aún puede renombrarse con el botón de su línea.<br><i>Ejemplo:</i> carpeta [Clases]/Lote12 y prefijo Cafe_vuelo_marzo generan Cafe_vuelo_marzo_MDT.tif, Cafe_vuelo_marzo_Altura.tif, Cafe_vuelo_marzo_Mascara_planta.tif y Cafe_vuelo_marzo_Poligonos_planta.shp.<br><br><b>Consejos:</b><ul><li>Para comparar vuelos del mismo lote, use un prefijo por fecha (por ejemplo, Lote12_marzo y Lote12_junio) en la misma carpeta.</li><li>Si ya existen archivos con los mismos nombres en la carpeta, un aviso pregunta si desea <b>reemplazarlos</b>, <b>conservar ambos</b>, guardando los nuevos con sufijo (por ejemplo, MDT_2.tif, Altura_2.tif, con el mismo número para todas las capas) o <b>volver</b> para cambiar los nombres. Al reemplazar, las capas abiertas en el proyecto que usan esos archivos se quitan antes.</li><li>Revise el resumen de abajo: lista todos los valores elegidos en los pasos anteriores, útil para el informe de la clase.</li></ul>Al ejecutar, se procesa el MDS completo y las capas entran con colores y con el nombre del archivo (por ejemplo, Lote12_MDT) en el grupo MDT y altura de plantas. El mismo cálculo está en la Caja de Herramientas, en AgriPrecisa > Modelos de elevación.",
    },
    # ---------------- 2.3.0: slope-based filter and furrow removal ----------------
    "mdt_p_method": {"pt": "Método do MDT", "en": "DTM method", "es": "Método del MDT"},
    "mdt_method_opening": {"pt": "Abertura morfológica", "en": "Morphological opening", "es": "Apertura morfológica"},
    "mdt_method_slope": {"pt": "Filtro por declividade (Vosselman)", "en": "Slope-based filter (Vosselman)",
                         "es": "Filtro por pendiente (Vosselman)"},
    "mdt_p_furrows": {"pt": "Remoção de sulcos (fração do espaçamento) [0 = desligada]",
                      "en": "Furrow removal (fraction of the spacing) [0 = off]",
                      "es": "Remoción de surcos (fracción del espaciamiento) [0 = desactivada]"},
    "mdt_step2_slope": {"pt": "2/7 Filtro por declividade: comparando cada pixel com os vizinhos...",
                        "en": "2/7 Slope-based filter: comparing every pixel with its neighbours...",
                        "es": "2/7 Filtro por pendiente: comparando cada píxel con sus vecinos..."},
    "mdt_log_slope_filter": {"pt": "   Filtro por declividade: declividade máxima {slope}%, raio {radius} m",
                             "en": "   Slope-based filter: maximum slope {slope}%, radius {radius} m",
                             "es": "   Filtro por pendiente: pendiente máxima {slope}%, radio {radius} m"},
    "mdt_log_furrows": {"pt": "   Remoção de sulcos: suavização gaussiana de {sigma} m ({f} x o espaçamento); MDT no nível médio do solo",
                        "en": "   Furrow removal: Gaussian smoothing of {sigma} m ({f} x the spacing); DTM at the mean soil level",
                        "es": "   Remoción de surcos: suavizado gaussiano de {sigma} m ({f} x el espaciamiento); MDT en el nivel medio del suelo"},
    "mdt_w2_method": {"pt": "Método do MDT:", "en": "DTM method:", "es": "Método del MDT:"},
    "mdt_w2_method_opening_text": {
        "pt": "<b>Abertura morfológica:</b> procura o ponto mais baixo numa janela um pouco maior que a entrelinha e cria uma superfície que passa por baixo das plantas.",
        "en": "<b>Morphological opening:</b> looks for the lowest point in a window a little wider than the inter-row and builds a surface that passes under the plants.",
        "es": "<b>Apertura morfológica:</b> busca el punto más bajo en una ventana algo mayor que la entrehilera y crea una superficie que pasa por debajo de las plantas."},
    "mdt_w2_method_slope_text": {
        "pt": "<b>Filtro por declividade (Vosselman, 2000):</b> o mesmo princípio do DTM filter (slope-based) do QGIS e do SAGA. Um pixel é solo quando nenhum vizinho dentro do raio (meia janela) está mais baixo que a distância vezes a declividade máxima, mais a tolerância. Sulcos e lombos suaves continuam sendo solo; plantas, que sobem de repente, não.",
        "en": "<b>Slope-based filter (Vosselman, 2000):</b> the same principle as the DTM filter (slope-based) of QGIS and SAGA. A pixel is soil when no neighbour within the radius (half the window) is lower than the distance times the maximum slope, plus the tolerance. Gentle furrows and ridges remain soil; plants, which rise abruptly, do not.",
        "es": "<b>Filtro por pendiente (Vosselman, 2000):</b> el mismo principio del DTM filter (slope-based) de QGIS y SAGA. Un píxel es suelo cuando ningún vecino dentro del radio (media ventana) está más bajo que la distancia por la pendiente máxima, más la tolerancia. Surcos y lomos suaves siguen siendo suelo; las plantas, que suben de golpe, no."},
    "mdt_w2_slope_default_short": {"pt": "30% (padrão)", "en": "30% (default)", "es": "30% (por defecto)"},
    "mdt_w2_slope_filter": {
        "pt": "<b>Declividade máxima {s}%</b> (0 = 30%, como no QGIS e no SAGA), raio de {r} m. Valores maiores aceitam como solo sulcos, lombos e terreno mais inclinado, mas também a saia das plantas; valores menores são mais rigorosos e podem tratar lombos como planta.",
        "en": "<b>Maximum slope {s}%</b> (0 = 30%, as in QGIS and SAGA), radius {r} m. Larger values accept furrows, ridges and steeper ground as soil, but also the lower part of the plants; smaller values are stricter and may take ridges as plant.",
        "es": "<b>Pendiente máxima {s}%</b> (0 = 30%, como en QGIS y SAGA), radio de {r} m. Valores mayores aceptan como suelo surcos, lomos y terreno más inclinado, pero también la parte baja de las plantas; valores menores son más estrictos y pueden tomar los lomos como planta.",
    },
    "mdt_w2_furrows": {"pt": "Remoção de sulcos:", "en": "Furrow removal:", "es": "Remoción de surcos:"},
    "mdt_w2_furrows_off": {"pt": "desligada", "en": "off", "es": "desactivada"},
    "mdt_w2_furrows_text_off": {
        "pt": "<b>Remoção de sulcos desligada:</b> o MDT desce até o solo visível em cada ponto e copia o microrrelevo do preparo (sulcos, lombos, quebra-lombo), que aparece como linhas no MDT. Ligue quando as linhas de plantio aparecerem no MDT ou no perfil.",
        "en": "<b>Furrow removal off:</b> the DTM goes down to the visible soil at every point and copies the micro-relief of soil preparation (furrows, ridges), which shows up as lines in the DTM. Turn it on when the planting rows show up in the DTM or in the profile.",
        "es": "<b>Remoción de surcos desactivada:</b> el MDT baja hasta el suelo visible en cada punto y copia el microrrelieve de la preparación (surcos, lomos), que aparece como líneas en el MDT. Actívela cuando las hileras aparezcan en el MDT o en el perfil."},
    "mdt_w2_furrows_text_low": {
        "pt": "<b>Remoção leve ({sigma} m):</b> atenua o microrrelevo entre linhas, mas parte dos sulcos ainda aparece no MDT.",
        "en": "<b>Light removal ({sigma} m):</b> softens the micro-relief between rows, but part of the furrows still shows in the DTM.",
        "es": "<b>Remoción leve ({sigma} m):</b> atenúa el microrrelieve entre hileras, pero parte de los surcos aún aparece en el MDT."},
    "mdt_w2_furrows_text_mid": {
        "pt": "<b>Remoção recomendada ({sigma} m):</b> o MDT passa pelo nível médio do solo entre sulco e lombo e as linhas somem do MDT. A altura das plantas é medida a partir desse nível; o solo no fundo dos sulcos fica com altura 0.",
        "en": "<b>Recommended removal ({sigma} m):</b> the DTM follows the mean soil level between furrow and ridge and the rows disappear from the DTM. Plant height is measured from that level; the soil at the bottom of the furrows gets height 0.",
        "es": "<b>Remoción recomendada ({sigma} m):</b> el MDT pasa por el nivel medio del suelo entre surco y lomo y las hileras desaparecen del MDT. La altura de las plantas se mide desde ese nivel; el suelo en el fondo de los surcos queda con altura 0."},
    "mdt_w2_furrows_text_high": {
        "pt": "<b>Remoção forte ({sigma} m):</b> o MDT fica muito suave e começa a achatar o relevo real, como terraços, cristas e grotas. Prefira valores próximos de 0,5 x o espaçamento.",
        "en": "<b>Strong removal ({sigma} m):</b> the DTM becomes very smooth and starts to flatten the real relief, such as terraces, crests and gullies. Prefer values close to 0.5 x the spacing.",
        "es": "<b>Remoción fuerte ({sigma} m):</b> el MDT queda muy suave y empieza a aplanar el relieve real, como terrazas, crestas y quebradas. Prefiera valores cercanos a 0,5 x el espaciamiento."},
    "mdt_w4_furrows_on": {"pt": "{f} x o espaçamento ({sigma} m)", "en": "{f} x the spacing ({sigma} m)",
                          "es": "{f} x el espaciamiento ({sigma} m)"},
    # ---- 2.4.0
    "step_reset": {
        "pt": "Voltar ao valor recomendado ({v})",
        "en": "Back to the recommended value ({v})",
        "es": "Volver al valor recomendado ({v})",
    },
    "step_button": {
        "pt": "Alterar o valor em {d}",
        "en": "Change the value by {d}",
        "es": "Cambiar el valor en {d}",
    },
    "mdt_w_cursor_hint": {
        "pt": "Passe o mouse sobre a imagem para ler o MDS, o MDT e a altura em cada ponto.",
        "en": "Move the mouse over the image to read the DSM, the DTM and the height at each point.",
        "es": "Pase el ratón sobre la imagen para leer el MDS, el MDT y la altura en cada punto.",
    },
    "mdt_w_cursor": {
        "pt": "No cursor: MDS {dsm} m | MDT {dtm} m | altura {h} m",
        "en": "At the cursor: DSM {dsm} m | DTM {dtm} m | height {h} m",
        "es": "En el cursor: MDS {dsm} m | MDT {dtm} m | altura {h} m",
    },
    "mdt_w_cursor_plant": {
        "pt": "(planta)",
        "en": "(plant)",
        "es": "(planta)",
    },
    "mdt_w_cursor_soil": {
        "pt": "(solo)",
        "en": "(soil)",
        "es": "(suelo)",
    },
    "mdt_w4_place": {
        "pt": "Pasta e nome dos arquivos",
        "en": "Folder and file names",
        "es": "Carpeta y nombre de los archivos",
    },
    "mdt_w4_folder": {
        "pt": "Pasta de saída:",
        "en": "Output folder:",
        "es": "Carpeta de salida:",
    },
    "mdt_w4_prefix": {
        "pt": "Prefixo dos arquivos:",
        "en": "File prefix:",
        "es": "Prefijo de los archivos:",
    },
    "mdt_w4_prefix_hint": {
        "pt": "vazio = só o sufixo (MDT.tif)",
        "en": "empty = suffix only (MDT.tif)",
        "es": "vacío = solo el sufijo (MDT.tif)",
    },
    "mdt_w4_prefix_example": {
        "pt": "Exemplo de nome gerado: {name}",
        "en": "Example of a generated name: {name}",
        "es": "Ejemplo de nombre generado: {name}",
    },
    "mdt_w2_overview_dtm": {
        "pt": "MDT do talhão",
        "en": "Field DTM",
        "es": "MDT del lote",
    },
    "mdt_w2_colors": {
        "pt": "Cores:",
        "en": "Colours:",
        "es": "Colores:",
    },
    "mdt_w2_colors_gray": {
        "pt": "Tons de cinza",
        "en": "Greys",
        "es": "Tonos de gris",
    },
    "mdt_w2_colors_rdylgn": {
        "pt": "Vermelho, amarelo e verde (RdYlGn)",
        "en": "Red, yellow and green (RdYlGn)",
        "es": "Rojo, amarillo y verde (RdYlGn)",
    },
    "mdt_w2_scale_gray": {
        "pt": "Mesma escala nas duas miniaturas: escuro = {lo} m, claro = {hi} m. MDT do talhão aproximado, com pixel de {px} m.",
        "en": "Same scale in both miniatures: dark = {lo} m, light = {hi} m. Approximate field DTM, with a {px} m pixel.",
        "es": "Misma escala en las dos miniaturas: oscuro = {lo} m, claro = {hi} m. MDT del lote aproximado, con píxel de {px} m.",
    },
    "mdt_w2_scale_rdylgn": {
        "pt": "Mesma escala nas duas miniaturas: vermelho = {lo} m, amarelo = meio, verde = {hi} m. MDT do talhão aproximado, com pixel de {px} m.",
        "en": "Same scale in both miniatures: red = {lo} m, yellow = middle, green = {hi} m. Approximate field DTM, with a {px} m pixel.",
        "es": "Misma escala en las dos miniaturas: rojo = {lo} m, amarillo = medio, verde = {hi} m. MDT del lote aproximado, con píxel de {px} m.",
    },
    "mdt_w4_exists": {
        "pt": "Já existem na pasta arquivos com estes nomes:<br><b>{names}</b><br><br><b>Substituir</b> apaga os arquivos antigos e grava os novos no lugar.<br><b>Manter ambos</b> guarda os antigos e salva os novos com _{n} no fim do nome (por exemplo, MDT_{n}.tif).<br><b>Voltar</b> deixa você mudar os nomes.",
        "en": "Files with these names already exist in the folder:<br><b>{names}</b><br><br><b>Replace</b> deletes the old files and writes the new ones in their place.<br><b>Keep both</b> keeps the old files and saves the new ones with _{n} at the end of the name (for example, MDT_{n}.tif).<br><b>Go back</b> lets you change the names.",
        "es": "Ya existen en la carpeta archivos con estos nombres:<br><b>{names}</b><br><br><b>Reemplazar</b> borra los archivos antiguos y graba los nuevos en su lugar.<br><b>Conservar ambos</b> mantiene los antiguos y guarda los nuevos con _{n} al final del nombre (por ejemplo, MDT_{n}.tif).<br><b>Volver</b> le permite cambiar los nombres.",
    },
    "mdt_w4_replace": {
        "pt": "Substituir",
        "en": "Replace",
        "es": "Reemplazar",
    },
    "mdt_w4_add_suffix": {
        "pt": "Manter ambos",
        "en": "Keep both",
        "es": "Conservar ambos",
    },
    "mdt_w4_go_back": {
        "pt": "Voltar",
        "en": "Go back",
        "es": "Volver",
    },
    "p4_out_group": {
        "pt": "Camadas interpoladas",
        "en": "Interpolated layers",
        "es": "Capas interpoladas",
    },
    "p4_out_single": {
        "pt": "Todos os atributos em um único arquivo",
        "en": "Every attribute in a single file",
        "es": "Todos los atributos en un único archivo",
    },
    "p4_out_each": {
        "pt": "Um arquivo para cada atributo",
        "en": "One file per attribute",
        "es": "Un archivo por atributo",
    },
    "p4_out_name": {
        "pt": "Nome do arquivo:",
        "en": "File name:",
        "es": "Nombre del archivo:",
    },
    "p4_out_name_single": {
        "pt": "em branco = Interpolados",
        "en": "blank = Interpolados",
        "es": "en blanco = Interpolados",
    },
    "p4_out_name_each": {
        "pt": "em branco = nome de cada atributo",
        "en": "blank = name of each attribute",
        "es": "en blanco = nombre de cada atributo",
    },
    "p4_out_files": {
        "pt": "Arquivos que serão criados: {files}",
        "en": "Files to be created: {files}",
        "es": "Archivos que se crearán: {files}",
    },
    "p4_out_grid": {
        "pt": "Grade Padrão (só a grade): {name}",
        "en": "Standard grid (grid only): {name}",
        "es": "Cuadrícula estándar (solo la cuadrícula): {name}",
    },
    "log_output_saved": {
        "pt": "Camadas interpoladas salvas: {path}",
        "en": "Interpolated layers saved: {path}",
        "es": "Capas interpoladas guardadas: {path}",
    },
    "alg_p_out_mode": {
        "pt": "Camadas interpoladas",
        "en": "Interpolated layers",
        "es": "Capas interpoladas",
    },
    "alg_p_out_name": {
        "pt": "Nome do arquivo (em branco = Interpolados ou nome de cada atributo)",
        "en": "File name (blank = Interpolados or the name of each attribute)",
        "es": "Nombre del archivo (en blanco = Interpolados o el nombre de cada atributo)",
    },
    "alg_p_output_grid": {
        "pt": "Grade Padrão (só a grade, com ID)",
        "en": "Standard grid (grid only, with ID)",
        "es": "Cuadrícula estándar (solo la cuadrícula, con ID)",
    },
    "warn_centre_value": {
        "pt": "{n} célula(s) pequena(s) demais para conter o centro de um pixel receberam o valor do pixel no seu centro, em vez da média.",
        "en": "{n} cell(s) too small to hold a pixel centre took the value of the pixel at their centre instead of the mean.",
        "es": "{n} celda(s) demasiado pequeña(s) para contener el centro de un píxel recibieron el valor del píxel en su centro, en lugar de la media.",
    },
    # ---------------- Reproject and export layers to Shapefile (2.5.0) ----------------
    "bx_name": {
        "pt": "Reprojetar e exportar camadas para shapefile (em lote)",
        "en": "Reproject and export layers to Shapefile (batch)",
        "es": "Reproyectar y exportar capas a shapefile (por lotes)",
    },
    "bx_group": {"pt": "Utilidades", "en": "Utilities", "es": "Utilidades"},
    "bx_p_layers": {
        "pt": "Camadas vetoriais a exportar",
        "en": "Vector layers to export",
        "es": "Capas vectoriales a exportar",
    },
    "bx_p_crs": {
        "pt": "SRC de destino (o mesmo para todas as camadas)",
        "en": "Target CRS (the same for every layer)",
        "es": "SRC de destino (el mismo para todas las capas)",
    },
    "bx_p_folder": {"pt": "Pasta de saída", "en": "Output folder", "es": "Carpeta de salida"},
    "bx_p_suffix": {
        "pt": "Sufixo acrescentado ao nome de cada camada",
        "en": "Suffix added to the name of each layer",
        "es": "Sufijo agregado al nombre de cada capa",
    },
    "bx_p_existing": {
        "pt": "Se o arquivo já existir na pasta",
        "en": "If the file already exists in the folder",
        "es": "Si el archivo ya existe en la carpeta",
    },
    "bx_ex_ask": {
        "pt": "Perguntar (Manter ambos, Substituir ou Cancelar)",
        "en": "Ask (Keep both, Replace or Cancel)",
        "es": "Preguntar (Conservar ambos, Reemplazar o Cancelar)",
    },
    "bx_p_load": {
        "pt": "Adicionar as camadas exportadas ao projeto",
        "en": "Add the exported layers to the project",
        "es": "Agregar las capas exportadas al proyecto",
    },
    "bx_p_output": {"pt": "Camadas exportadas", "en": "Exported layers", "es": "Capas exportadas"},
    "bx_err_none": {
        "pt": "Escolha ao menos uma camada vetorial.",
        "en": "Choose at least one vector layer.",
        "es": "Elija al menos una capa vectorial.",
    },
    "bx_err_folder": {
        "pt": "Não foi possível criar ou gravar na pasta '{folder}'.",
        "en": "The folder '{folder}' could not be created or written.",
        "es": "No fue posible crear o escribir en la carpeta '{folder}'.",
    },
    "bx_err_crs": {
        "pt": "Escolha um SRC de destino válido.",
        "en": "Choose a valid target CRS.",
        "es": "Elija un SRC de destino válido.",
    },
    "bx_exists": {
        "pt": "Já existem na pasta arquivos com estes nomes:<br><b>{names}</b><br><br><b>Manter ambos</b> mantém os arquivos antigos e salva os novos com _2, _3... no fim do nome (por exemplo, talhao_Proj_2.shp).<br><b>Substituir</b> apaga os arquivos antigos e grava os novos no lugar.<br><b>Cancelar</b> não exporta nada, para você trocar a pasta ou o sufixo.",
        "en": "Files with these names already exist in the folder:<br><b>{names}</b><br><br><b>Keep both</b> keeps the old files and saves the new ones with _2, _3... at the end of the name (for example, field_Proj_2.shp).<br><b>Replace</b> deletes the old files and writes the new ones in their place.<br><b>Cancel</b> exports nothing, so you can change the folder or the suffix.",
        "es": "Ya existen en la carpeta archivos con estos nombres:<br><b>{names}</b><br><br><b>Conservar ambos</b> mantiene los archivos antiguos y guarda los nuevos con _2, _3... al final del nombre (por ejemplo, lote_Proj_2.shp).<br><b>Reemplazar</b> borra los archivos antiguos y graba los nuevos en su lugar.<br><b>Cancelar</b> no exporta nada, para que usted cambie la carpeta o el sufijo.",
    },
    "bx_log_no_window": {
        "pt": "Já existem arquivos com esses nomes e não há janela para perguntar: os novos foram salvos com _2, _3... (Manter ambos).",
        "en": "Files with these names already exist and there is no window to ask: the new ones were saved with _2, _3... (Keep both).",
        "es": "Ya existen archivos con esos nombres y no hay ventana para preguntar: los nuevos se guardaron con _2, _3... (Conservar ambos).",
    },
    "bx_warn_geographic": {
        "pt": "Atenção: {crs} é um SRC geográfico (graus). Para medir áreas e distâncias ou interpolar, prefira um SRC projetado em metros, por exemplo SIRGAS 2000 / UTM.",
        "en": "Warning: {crs} is a geographic CRS (degrees). To measure areas and distances or to interpolate, prefer a projected CRS in metres, for example SIRGAS 2000 / UTM.",
        "es": "Atención: {crs} es un SRC geográfico (grados). Para medir áreas y distancias o interpolar, prefiera un SRC proyectado en metros, por ejemplo SIRGAS 2000 / UTM.",
    },
    "bx_log_done": {
        "pt": "{name}: {n} feições, {src} > {dst}, salvo em {file}",
        "en": "{name}: {n} features, {src} > {dst}, saved as {file}",
        "es": "{name}: {n} entidades, {src} > {dst}, guardado en {file}",
    },
    "bx_log_same_crs": {
        "pt": "{name} já estava em {crs}: apenas copiada, sem reprojetar.",
        "en": "{name} was already in {crs}: only copied, not reprojected.",
        "es": "{name} ya estaba en {crs}: solo copiada, sin reproyectar.",
    },
    "bx_log_failed": {
        "pt": "{name} não foi exportada: {error}",
        "en": "{name} was not exported: {error}",
        "es": "{name} no fue exportada: {error}",
    },
    "bx_log_summary": {
        "pt": "{ok} de {total} camada(s) exportada(s) para {folder}",
        "en": "{ok} of {total} layer(s) exported to {folder}",
        "es": "{ok} de {total} capa(s) exportada(s) a {folder}",
    },
    "bx_err_all_failed": {
        "pt": "Nenhuma camada foi exportada. Veja os motivos no registro acima.",
        "en": "No layer was exported. See the reasons in the log above.",
        "es": "Ninguna capa fue exportada. Vea los motivos en el registro arriba.",
    },
    "bx_err_no_geometry": {
        "pt": "a camada não tem geometria (é só uma tabela).",
        "en": "the layer has no geometry (it is only a table).",
        "es": "la capa no tiene geometría (es solo una tabla).",
    },
    "bx_err_layer_crs": {
        "pt": "a camada não tem SRC definido. Defina o SRC de origem em Propriedades da camada > Fonte e rode de novo.",
        "en": "the layer has no CRS. Set its source CRS in Layer Properties > Source and run again.",
        "es": "la capa no tiene SRC definido. Defina el SRC de origen en Propiedades de la capa > Fuente y ejecute de nuevo.",
    },
    "bx_err_locked": {
        "pt": "não foi possível substituir {file}; ele pode estar aberto no projeto ou em outro programa.",
        "en": "{file} could not be replaced; it may be open in the project or in another program.",
        "es": "no fue posible reemplazar {file}; puede estar abierto en el proyecto o en otro programa.",
    },
    "bx_help": {
        "pt": "Exporta de uma só vez várias camadas vetoriais para shapefile, todas no mesmo SRC (Sistema de Referência de Coordenadas) e na mesma pasta. Cada arquivo recebe o nome da camada seguido do sufixo, por padrão <b>_Proj</b>.<br><br><b>Por que reprojetar?</b> Pontos de GPS e limites baixados da internet costumam vir em WGS 84 (graus). Para medir áreas, distâncias e interpolar, todas as camadas do talhão precisam estar num SRC projetado em metros, por exemplo SIRGAS 2000 / UTM.<br><br><b>Exemplo:</b> as camadas talhao, amostras_solo e colheita, em WGS 84 (EPSG:4326), com SRC de destino SIRGAS 2000 / UTM zona 22S (EPSG:31982) e a pasta D:/Aula3, viram:<ul><li>D:/Aula3/talhao_Proj.shp</li><li>D:/Aula3/amostras_solo_Proj.shp</li><li>D:/Aula3/colheita_Proj.shp</li></ul>Um ponto em longitude -50,40° e latitude -21,95° passa a ter coordenadas em metros, E = 561.955 m e N = 7.572.586 m.<br><br><b>Dicas</b><ul><li>O SRC de destino começa com o SRC do projeto.</li><li>Uma camada que já está no SRC escolhido é só copiada.</li><li>Duas camadas com o mesmo nome viram [nome]_Proj.shp e [nome]_Proj_2.shp.</li><li>Se o arquivo já existir, a ferramenta pergunta: <b>Manter ambos</b> (o novo ganha _2, _3...), <b>Substituir</b> ou <b>Cancelar</b>. No processo em lote ou no Modelador, escolha a opção fixa no campo correspondente.</li><li>Uma camada sem SRC definido não é exportada: defina o SRC de origem antes, em Propriedades da camada > Fonte.</li><li>O shapefile aceita nomes de coluna com até 10 caracteres; nomes maiores são encurtados.</li></ul>",
        "en": "Exports several vector layers to Shapefile at once, all in the same CRS (Coordinate Reference System) and in the same folder. Each file takes the name of the layer followed by the suffix, <b>_Proj</b> by default.<br><br><b>Why reproject?</b> GPS points and boundaries downloaded from the internet usually come in WGS 84 (degrees). To measure areas and distances and to interpolate, every layer of the field must be in a projected CRS in metres, for example SIRGAS 2000 / UTM.<br><br><b>Example:</b> the layers field, soil_samples and yield, in WGS 84 (EPSG:4326), with target CRS SIRGAS 2000 / UTM zone 22S (EPSG:31982) and the folder D:/Class3, become:<ul><li>D:/Class3/field_Proj.shp</li><li>D:/Class3/soil_samples_Proj.shp</li><li>D:/Class3/yield_Proj.shp</li></ul>A point at longitude -50.40° and latitude -21.95° gets coordinates in metres, E = 561,955 m and N = 7,572,586 m.<br><br><b>Tips</b><ul><li>The target CRS starts with the project CRS.</li><li>A layer already in the chosen CRS is only copied.</li><li>Two layers with the same name become [name]_Proj.shp and [name]_Proj_2.shp.</li><li>When the file already exists, the tool asks: <b>Keep both</b> (the new one gets _2, _3...), <b>Replace</b> or <b>Cancel</b>. In batch processing or in the Modeler, choose the fixed option in the matching field.</li><li>A layer without a CRS is not exported: set its source CRS first, in Layer Properties > Source.</li><li>Shapefile column names have at most 10 characters; longer names are shortened.</li></ul>",
        "es": "Exporta de una sola vez varias capas vectoriales a shapefile, todas en el mismo SRC (Sistema de Referencia de Coordenadas) y en la misma carpeta. Cada archivo recibe el nombre de la capa seguido del sufijo, por defecto <b>_Proj</b>.<br><br><b>¿Por qué reproyectar?</b> Los puntos de GPS y los límites descargados de internet suelen venir en WGS 84 (grados). Para medir áreas, distancias e interpolar, todas las capas del lote deben estar en un SRC proyectado en metros, por ejemplo SIRGAS 2000 / UTM.<br><br><b>Ejemplo:</b> las capas lote, muestras_suelo y cosecha, en WGS 84 (EPSG:4326), con SRC de destino SIRGAS 2000 / UTM zona 22S (EPSG:31982) y la carpeta D:/Clase3, se convierten en:<ul><li>D:/Clase3/lote_Proj.shp</li><li>D:/Clase3/muestras_suelo_Proj.shp</li><li>D:/Clase3/cosecha_Proj.shp</li></ul>Un punto en longitud -50,40° y latitud -21,95° pasa a tener coordenadas en metros, E = 561.955 m y N = 7.572.586 m.<br><br><b>Consejos</b><ul><li>El SRC de destino empieza con el SRC del proyecto.</li><li>Una capa que ya está en el SRC elegido solo se copia.</li><li>Dos capas con el mismo nombre se convierten en [nombre]_Proj.shp y [nombre]_Proj_2.shp.</li><li>Si el archivo ya existe, la herramienta pregunta: <b>Conservar ambos</b> (el nuevo recibe _2, _3...), <b>Reemplazar</b> o <b>Cancelar</b>. En el proceso por lotes o en el Modelador, elija la opción fija en el campo correspondiente.</li><li>Una capa sin SRC definido no se exporta: defina antes el SRC de origen, en Propiedades de la capa > Fuente.</li><li>El shapefile acepta nombres de columna de hasta 10 caracteres; los nombres más largos se acortan.</li></ul>",
    },
}
