# 2026-12-12	ralcraft	Tests for standard element colours and weight-scaled sizes
from plumb.structure import elements


def test_standard_colours():
    assert elements.colour("C") == "black"
    assert elements.colour("o") == "#ff0d0d"
    assert elements.colour("N") == "#3050f8"
    assert elements.colour("S") == "#ffff30"
    assert elements.colour("H") == "white"
    assert elements.colour("XX") == elements.OTHER


def test_sizes_grow_a_little_with_weight():
    sizes = [elements.size(e) for e in ["H", "C", "N", "O", "S", "FE"]]
    assert sizes == sorted(sizes)
    assert elements.size("C") == 3.0
    assert 2 < elements.size("H") < 3 < elements.size("S") < 4
