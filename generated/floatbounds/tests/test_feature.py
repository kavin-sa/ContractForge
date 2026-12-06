import click
import pytest

@pytest.mark.parametrize("raw, expected", [('1.5,4', 2.5), ('2,2', 0.0)], ids=['0', '1'])
def test_valid(raw, expected):
    assert click.FloatBounds().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', '2,1', '1', 'nan,2', 42], ids=['0', '1', '2', '3', '4', '5'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.FloatBounds().convert(raw,None,None)
