import click
import pytest

@pytest.mark.parametrize("raw, expected", [('0s', 0), ('02m', 120), ('3h', 10800)])
def test_valid(raw, expected):
    assert click.DurationSeconds().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['2', '-1s', '1.2m', 42])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.DurationSeconds().convert(raw,None,None)
