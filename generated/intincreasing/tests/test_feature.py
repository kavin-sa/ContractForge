import click
import pytest

@pytest.mark.parametrize("raw, expected", [('1,2,4', (1, 2, 4))], ids=['0'])
def test_valid(raw, expected):
    assert click.IntIncreasing().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', '3,3', '2,1', 42], ids=['0', '1', '2', '3', '4'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.IntIncreasing().convert(raw,None,None)
