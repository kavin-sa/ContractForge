import click
import pytest

@pytest.mark.parametrize("raw, expected", [('1,01,2,1', ((1, 2), (2, 1), (1, 1))), ('3', ((3, 1),)), ('2,2', ((2, 2),))], ids=['0', '1', '2'])
def test_valid(raw, expected):
    assert click.IntRuns().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', 42], ids=['0', '1', '2'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.IntRuns().convert(raw,None,None)
