import click
import pytest

@pytest.mark.parametrize("raw, expected", [('a,b', ('a', 'b')), ('a\\,b,,', ('a,b', '', '')), ('', ('',)), ('a\\\\b', ('a\\b',))])
def test_valid(raw, expected):
    assert click.EscapedList().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['a\\', 'x\\q', 42])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.EscapedList().convert(raw,None,None)
