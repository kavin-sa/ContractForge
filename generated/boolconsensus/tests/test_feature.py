import click
import pytest

@pytest.mark.parametrize("raw, expected", [('yes,1', True), ('off,no', False)], ids=['0', '1'])
def test_valid(raw, expected):
    assert click.BoolConsensus().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', 'on,off', 42], ids=['0', '1', '2', '3'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.BoolConsensus().convert(raw,None,None)
