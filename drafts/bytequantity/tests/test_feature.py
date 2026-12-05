import click
import pytest

@pytest.mark.parametrize("raw, expected", [('0B', 0), ('2KiB', 2048), ('3MiB', 3145728)])
def test_valid(raw, expected):
    assert click.ByteQuantity().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['2KB', '2kib', '-2B', 42])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.ByteQuantity().convert(raw,None,None)
