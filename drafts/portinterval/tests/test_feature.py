import click
import pytest

@pytest.mark.parametrize("raw, expected", [('1..65535', (1, 65535)), ('80..80', (80, 80))])
def test_valid(raw, expected):
    assert click.PortInterval().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['0..2', '4..3', '80', '1..65536', 42])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.PortInterval().convert(raw,None,None)
