import click
import pytest

@pytest.mark.parametrize("raw, expected", [('a=,b=x=y', {'a': '', 'b': 'x=y'}), ('_2=v', {'_2': 'v'})])
def test_valid(raw, expected):
    assert click.KeyValueMap().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['a=1,a=2', '1x=y', 'x', 'a=b,', 42])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.KeyValueMap().convert(raw,None,None)
