"""Finite-domain contract compiler; no arbitrary code execution."""
from itertools import product
import json


def matches(condition, inputs):
    return all(inputs[k] == v for k, v in condition.items())


def compile_contract(domains, rules):
    if not domains or any(not isinstance(v, list) or not v for v in domains.values()):
        raise ValueError('Empty domain')
    if any(len({json.dumps(x, sort_keys=True) for x in v}) != len(v) for v in domains.values()):
        raise ValueError('Duplicate domain values')
    size = 1
    for v in domains.values():
        size *= len(v)
    if size > 100000:
        raise ValueError('Domain too large')
    for rule in rules:
        for k,v in rule['when'].items():
            if k not in domains or v not in domains[k]:
                raise ValueError('Invalid predicate')
    rows, reached = [], set()
    for values in product(*domains.values()):
        x = dict(zip(domains, values))
        hits = [(i,r['outcome']) for i,r in enumerate(rules) if matches(r['when'], x)]
        if not hits:
            raise ValueError(f'Missing outcome: {x}')
        if any(y != hits[0][1] for _,y in hits):
            raise ValueError(f'Conflicting outcomes: {x}')
        reached.update(i for i,_ in hits)
        rows.append({'inputs':x,'expected':hits[0][1]})
    if len(reached) != len(rules):
        raise ValueError('Unreachable rule')
    return rows


def opt_in_transform(rows, condition, replacement, flag='enabled'):
    if not rows or any(flag in r['inputs'] for r in rows):
        raise ValueError('Invalid baseline or flag collision')
    if not condition or any(k not in r['inputs'] for r in rows for k in condition):
        raise ValueError('Invalid transformation predicate')
    output = []
    for row in rows:
        for enabled in (False, True):
            baseline = row['expected']
            expected = replacement if enabled and matches(condition,row['inputs']) else baseline
            output.append(dict(inputs={**row['inputs'],flag:enabled},baseline=baseline,expected=expected))
    if not any(r['baseline'] != r['expected'] for r in output):
        raise ValueError('No behavioural change')
    return output
