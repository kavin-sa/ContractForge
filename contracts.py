"""Finite-domain contract synthesis from observed Click range behaviour."""
import argparse
import itertools
import json
from pathlib import Path
import click


def observe(cls, lo, hi, value, clamp):
    try:
        return {'value': cls(lo, hi, clamp=clamp).convert(value, None, None)}
    except click.BadParameter:
        return {'error': 'BadParameter'}


def synthesize():
    # A reusable policy transformation: replace a rejected out-of-range value
    # with an opt-in fallback, retaining baseline behaviour otherwise.
    rows = []
    for lo, hi in [(0, 3), (-3, 2)]:
        for value, clamp, enabled in itertools.product(range(lo-2, hi+3), [False, True], [False, True]):
            baseline = observe(click.IntRange, lo, hi, value, clamp)
            expected = {'value': lo} if enabled and 'error' in baseline else baseline
            rows.append(dict(inputs=dict(lo=lo, hi=hi, value=value, clamp=clamp, enabled=enabled), baseline=baseline, expected=expected))
    return dict(capability='click.IntRange.convert', transformation='opt-in rejection fallback', rows=rows)


def verify(contract):
    seen = {}
    for row in contract['rows']:
        key = tuple(sorted(row['inputs'].items()))
        if key in seen and seen[key] != row['expected']:
            raise ValueError('Contradictory outcomes')
        seen[key] = row['expected']
        if not row['inputs']['enabled'] and row['expected'] != row['baseline']:
            raise ValueError('Compatibility violation')
    if not any(r['expected'] != r['baseline'] for r in contract['rows']):
        raise ValueError('No behavioural change')
    return len(seen)


def emit_tests(contract):
    # Proposed API only; no claim that it is absent upstream.
    return '''import pytest\nimport click\n\nROWS = ''' + repr(contract['rows']) + '''\n\n@pytest.mark.parametrize("row", ROWS)\ndef test_contract(row):\n    x = row["inputs"]\n    kwargs = {"clamp": x["clamp"]}\n    if x["enabled"]:\n        kwargs["fallback_to_min"] = True\n    obj = click.IntRange(x["lo"], x["hi"], **kwargs)\n    if "error" in row["expected"]:\n        with pytest.raises(click.BadParameter):\n            obj.convert(x["value"], None, None)\n    else:\n        assert obj.convert(x["value"], None, None) == row["expected"]["value"]\n'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, default=Path('prototype_output'))
    a = p.parse_args()
    c = synthesize()
    n = verify(c)
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output/'contract.json').write_text(json.dumps(c, indent=2))
    (a.output/'test_feature.py').write_text(emit_tests(c))
    (a.output/'instruction.md').write_text('Add an opt-in fallback_to_min keyword to click.IntRange. For closed integer ranges with both bounds supplied, when enabled and an otherwise valid integer is rejected solely for being outside the range, return the minimum. Preserve existing clamping and default behaviour. Other configurations are not covered by this prototype contract.\n')
    print(f'{n} finite-domain cases verified; {sum(r["expected"] != r["baseline"] for r in c["rows"])} changed outcomes')

if __name__ == '__main__':
    main()
