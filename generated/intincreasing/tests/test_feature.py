import click
import pytest

@pytest.mark.parametrize("raw, expected", [('-3..1/2,4,7..12/3', (-3, -1, 1, 4, 7, 10)), ('  +01..5/3 , 5  ', (1, 4, 5)), ('2..2', (2,)), ('-4,-1,0', (-4, -1, 0))], ids=['0', '1', '2', '3'])
def test_valid(raw, expected):
    assert click.IntIncreasing().convert(raw,None,None) == expected

@pytest.mark.parametrize("raw", ['', '1,,2', '2,1', '1..4,4', '3..1', '1..5/0', '1..5/-2', '1/2', '1..', '1..2/1.5', '0..99999999999999999999', '0,1..4096', 42], ids=['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12'])
def test_invalid(raw):
    with pytest.raises(click.BadParameter): click.IntIncreasing().convert(raw,None,None)

from click.testing import CliRunner

def test_command_option():
    @click.command()
    @click.option("--plan", type=click.IntIncreasing())
    def command(plan):
        click.echo(repr(plan))
    runner = CliRunner()
    valid = runner.invoke(command, ["--plan", "-2..4/3,7"])
    assert valid.exit_code == 0 and valid.output.strip() == "(-2, 1, 4, 7)"
    invalid = runner.invoke(command, ["--plan", "1..3,3"])
    assert invalid.exit_code == 2 and "--plan" in invalid.output

def test_exact_capacity():
    assert click.IntIncreasing().convert("1..4096", None, None) == tuple(range(1, 4097))
