"""Placed symbols must survive editing without the project's libraries installed."""

from pathlib import Path

import pytest
import sexpdata

import kicad_sch_api as ksa

REFERENCE = (
    Path(__file__).parent
    / "reference_tests/reference_kicad_projects/single_resistor/single_resistor.kicad_sch"
)


@pytest.mark.parametrize("lib_id", ["ProjectLocal:R", "Device:R"])
def test_save_preserves_embedded_definition(tmp_path, lib_id):
    path = tmp_path / "local.kicad_sch"
    source = REFERENCE.read_text().replace("Device:R", lib_id)
    # Also cover a definition that differs from the installed version of the same symbol.
    source = source.replace('(property "Value" "R"', '(property "Value" "LocalR"', 1)
    path.write_text(source)

    sch = ksa.load_schematic(path)
    sch.save()

    def definitions(text):
        return next(item for item in sexpdata.loads(text)[1:] if str(item[0]) == "lib_symbols")

    assert definitions(path.read_text()) == definitions(source)


@pytest.mark.parametrize("axis", ["x", "y"])
def test_placed_symbol_keeps_its_mirror_axis(tmp_path, axis):
    path = tmp_path / "mirrored.kicad_sch"
    source = REFERENCE.read_text().replace("(unit 1)", f"(mirror {axis}) (unit 1)", 1)
    path.write_text(source)

    sch = ksa.load_schematic(path)
    sch.save()

    placed = next(item for item in sexpdata.loads(path.read_text())[1:] if str(item[0]) == "symbol")
    assert [sexpdata.Symbol("mirror"), sexpdata.Symbol(axis)] in placed
