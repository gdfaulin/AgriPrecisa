"""Default output folder of the wizard (step 1)."""
import os

from agriprecisa.core.paths import default_output_folder, prepare_output_folder, PROJECT_SUBFOLDER


def test_last_folder_has_priority(tmp_path):
    last = tmp_path / "escolhida"
    last.mkdir()
    project = tmp_path / "projeto"
    project.mkdir()
    assert default_output_folder(str(last), str(project)) == (os.path.normpath(str(last)), "last")


def test_project_subfolder_when_no_previous_choice(tmp_path):
    folder, source = default_output_folder("", str(tmp_path))
    assert source == "project"
    assert folder == os.path.join(str(tmp_path), PROJECT_SUBFOLDER)
    assert not os.path.exists(folder)               # only created when the wizard runs


def test_deleted_last_folder_falls_back_to_project(tmp_path):
    folder, source = default_output_folder(str(tmp_path / "apagada"), str(tmp_path))
    assert source == "project"


def test_unsaved_project_and_no_history():
    assert default_output_folder("", "") == ("", "none")
    assert default_output_folder(None, None) == ("", "none")


def test_prepare_creates_missing_folder(tmp_path):
    target = tmp_path / "projeto" / PROJECT_SUBFOLDER
    assert prepare_output_folder(str(target))
    assert target.is_dir()
    assert prepare_output_folder(str(target))       # already existing is fine
    assert not prepare_output_folder("")


from agriprecisa.core.paths import (
    grid_file_name, format_size, sanitize_file_name, shapefile_field_names,
)


def test_grid_file_name_uses_boundary_layer_and_cell_size():
    assert grid_file_name("Talhão 1", 5) == "Talhão 1_Grade Padrão_5x5.shp"
    assert grid_file_name("Talhao1", 2.5) == "Talhao1_Grade Padrão_2,5x2,5.shp"
    assert grid_file_name("A/B:C", 10.0) == "A_B_C_Grade Padrão_10x10.shp"


def test_format_and_sanitize():
    assert format_size(5.0) == "5" and format_size(2.25) == "2,25"
    assert sanitize_file_name('  "x"  ') == "_x_"
    assert sanitize_file_name("...") == "talhao"


def test_shapefile_field_names_limit_and_duplicates():
    names = shapefile_field_names(["SHALLOW", "DEEP", "Potássio (mg/dm³)", "argila", "argila"],
                                  existing=["id", "left"])
    assert names == ["SHALLOW", "DEEP", "Potassio_m", "argila", "argila_2"]
    assert all(len(n) <= 10 for n in names)
    assert shapefile_field_names(["id"], existing=["id"]) == ["id_2"]
    long_dup = shapefile_field_names(["condutividade", "condutividade"])
    assert long_dup == ["condutivid", "condutiv_2"]


# Regression 2.0.0: the DTM tool failed at the very end with "Deleting MDT.tif failed:
# Permission denied" when MDT.tif from a previous run was still loaded in QGIS (Windows).
from unittest import mock

from agriprecisa.core import paths as _paths


def test_free_output_path_missing_or_unlocked_file_keeps_name(tmp_path):
    p = tmp_path / "MDT.tif"
    assert _paths.free_output_path(str(p)) == str(p)
    p.write_bytes(b"x")
    assert _paths.free_output_path(str(p)) == str(p)
    assert p.read_bytes() == b"x"
    assert not any(n.endswith("lock_test") for n in os.listdir(tmp_path))


def test_free_output_path_locked_file_gets_next_free_name(tmp_path):
    p = tmp_path / "MDT.tif"
    p.write_bytes(b"x")
    (tmp_path / "MDT_2.tif").write_bytes(b"y")
    with mock.patch.object(_paths.os, "rename", side_effect=PermissionError("in use")):
        assert _paths.file_locked(str(p))
        assert _paths.free_output_path(str(p)) == str(tmp_path / "MDT_3.tif")
    assert p.read_bytes() == b"x"


# 2.4.0: names of the interpolated files and files that already exist
def test_interpolated_file_names():
    from agriprecisa.core.paths import interpolated_file_names, OUTPUT_SINGLE, OUTPUT_PER_ATTRIBUTE
    assert interpolated_file_names(OUTPUT_SINGLE, "", ["argila", "pH"]) == ["Interpolados.shp"]
    assert interpolated_file_names(OUTPUT_SINGLE, "  Area 12 ", ["argila"]) == ["Area 12.shp"]
    assert interpolated_file_names(OUTPUT_PER_ATTRIBUTE, "", ["argila", "pH"]) == ["argila.shp", "pH.shp"]
    assert interpolated_file_names(OUTPUT_PER_ATTRIBUTE, "Area12", ["argila", "pH"]) == \
        ["Area12_argila.shp", "Area12_pH.shp"]
    # the same attribute from two point layers: the second file gets _2
    assert interpolated_file_names(OUTPUT_PER_ATTRIBUTE, "", ["pH", "pH"]) == ["pH.shp", "pH_2.shp"]
    assert interpolated_file_names(OUTPUT_PER_ATTRIBUTE, "", ["a/b"]) == ["a_b.shp"]


def test_existing_files_and_next_free_suffix(tmp_path):
    from agriprecisa.core.paths import file_taken, next_free_suffix, with_suffix
    shp = str(tmp_path / "Interpolados.shp")
    assert not file_taken(shp)
    (tmp_path / "Interpolados.dbf").write_text("")          # one part of a Shapefile is enough
    assert file_taken(shp)
    assert with_suffix(shp, 2).endswith("Interpolados_2.shp")
    tif = str(tmp_path / "MDT.tif")
    assert next_free_suffix([shp, tif]) == 2
    (tmp_path / "MDT_2.tif").write_text("")
    (tmp_path / "Interpolados_3.shx").write_text("")
    assert next_free_suffix([shp, tif]) == 4                 # the same number for every file
