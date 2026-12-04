"""Finite-domain contract compiler; no arbitrary code execution."""
from itertools import product
import json

MAX_COMBINATIONS = 100_000
MAX_RULE_EVALUATIONS = 5_000_000


def _canonical(value):
    def is_json_value(item):
        if item is None or isinstance(item, (str, bool, int, float)):
            return True
        if isinstance(item, list):
            return all(is_json_value(element) for element in item)
        if isinstance(item, dict):
            return all(isinstance(key, str) and is_json_value(element)
                       for key, element in item.items())
        return False

    if not is_json_value(value):
        raise ValueError('Contract values must be finite JSON values')
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError('Contract values must be finite JSON values') from exc


def _same_json(left, right):
    return _canonical(left) == _canonical(right)


def matches(condition, inputs):
    return all(k in inputs and _same_json(inputs[k], v) for k, v in condition.items())


def compile_contract(domains, rules):
    if not isinstance(domains, dict) or not domains:
        raise ValueError('Domains must be a non-empty object')
    if any(not isinstance(k, str) or not k for k in domains):
        raise ValueError('Domain names must be non-empty strings')
    if any(not isinstance(v, list) or not v for v in domains.values()):
        raise ValueError('Empty domain')

    for values in domains.values():
        serialized = [_canonical(value) for value in values]
        if len(set(serialized)) != len(serialized):
            raise ValueError('Duplicate domain values')

    size = 1
    for v in domains.values():
        size *= len(v)
    if size > MAX_COMBINATIONS:
        raise ValueError('Domain too large')

    if not isinstance(rules, list) or not rules:
        raise ValueError('Rules must be a non-empty list')
    if size * len(rules) > MAX_RULE_EVALUATIONS:
        raise ValueError('Contract evaluation too large')

    for rule in rules:
        if not isinstance(rule, dict) or set(rule) != {'when', 'outcome'}:
            raise ValueError('Each rule must contain only when and outcome')
        if not isinstance(rule['when'], dict):
            raise ValueError('Rule predicates must be objects')
        _canonical(rule['outcome'])
        for k, value in rule['when'].items():
            if not isinstance(k, str) or k not in domains:
                raise ValueError('Invalid predicate')
            if not any(_same_json(value, domain_value) for domain_value in domains[k]):
                raise ValueError('Invalid predicate')

    rows, reached = [], set()
    for values in product(*domains.values()):
        x = dict(zip(domains, values))
        hits = [(i,r['outcome']) for i,r in enumerate(rules) if matches(r['when'], x)]
        if not hits:
            raise ValueError(f'Missing outcome: {x}')
        if any(not _same_json(y, hits[0][1]) for _,y in hits):
            raise ValueError(f'Conflicting outcomes: {x}')
        reached.update(i for i,_ in hits)
        rows.append({'inputs':x,'expected':hits[0][1]})
    if len(reached) != len(rules):
        raise ValueError('Unreachable rule')
    return rows


def opt_in_transform(rows, condition, replacement, flag='enabled'):
    if not isinstance(flag, str) or not flag:
        raise ValueError('Flag must be a non-empty string')
    if not rows or any(flag in r['inputs'] for r in rows):
        raise ValueError('Invalid baseline or flag collision')
    if not isinstance(condition, dict) or not condition or any(k not in r['inputs'] for r in rows for k in condition):
        raise ValueError('Invalid transformation predicate')
    _canonical(replacement)
    output = []
    for row in rows:
        for enabled in (False, True):
            baseline = row['expected']
            expected = replacement if enabled and matches(condition, row['inputs']) else baseline
            output.append(dict(inputs={**row['inputs'],flag:enabled},baseline=baseline,expected=expected))
    if not any(not _same_json(r['baseline'], r['expected']) for r in output):
        raise ValueError('No behavioural change')
    return output
