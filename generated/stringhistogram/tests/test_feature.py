import click
import pytest

@pytest.mark.parametrize("raw, expected", [('b,a,b', {'b': 2, 'a': 1}), ('a', {'a': 1}), ('a,A', {'a': 1, 'A': 1})], ids=['0', '1', '2'])
def test_valid(raw, expected):
    assert click.StringHistogram().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', 42], ids=['0', '1', '2'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.StringHistogram().convert(raw,None,None)
