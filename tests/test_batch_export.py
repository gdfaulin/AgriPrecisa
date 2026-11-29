"""Names of the files written by 'Reproject and export layers to Shapefile' (2.5.0)."""
import os

from agriprecisa.core.batch_export import (
    export_file_name, planned_paths, taken_paths, keep_both, DEFAULT_SUFFIX,
)


def _touch(path):
    open(path, "w").close()


def test_suffix_goes_after_the_layer_name():
    assert DEFAULT_SUFFIX == "_Proj"
    assert export_file_name("Talhão 1") == "Talhão 1_Proj.shp"
    assert export_file_name("pontos", "_31982") == "pontos_31982.shp"
    assert export_file_name("pontos", "") == "pontos.shp"
    assert export_file_name("a/b:c") == "a_b_c_Proj.shp"


def test_layers_with_the_same_name_do_not_overwrite_each_other(tmp_path):
    paths = planned_paths(["pontos", "talhao", "Pontos", "pontos"], str(tmp_path))
    assert [os.path.basename(p) for p in paths] == [
        "pontos_Proj.shp", "talhao_Proj.shp", "Pontos_Proj_2.shp", "pontos_Proj_3.shp"]


def test_existing_shapefile_detected_by_any_part(tmp_path):
    paths = planned_paths(["talhao", "amostras"], str(tmp_path))
    _touch(tmp_path / "amostras_Proj.dbf")          # only the table was left behind
    assert taken_paths(paths) == [paths[1]]


def test_keep_both_uses_next_free_number_without_repeating(tmp_path):
    for name in ("talhao_Proj.shp", "talhao_Proj_2.shp"):
        _touch(tmp_path / name)
    # second layer already planned as talhao_Proj_2 (same name in the run)
    paths = planned_paths(["talhao", "talhao", "solo"], str(tmp_path))
    out = [os.path.basename(p) for p in keep_both(paths)]
    assert out[2] == "solo_Proj.shp"
    assert out[0] not in ("talhao_Proj.shp", "talhao_Proj_2.shp")
    assert out[1] not in ("talhao_Proj.shp", "talhao_Proj_2.shp")
    assert len(set(out)) == 3
    assert out[:2] == ["talhao_Proj_3.shp", "talhao_Proj_2_2.shp"]
