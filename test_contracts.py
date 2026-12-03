import copy
import pytest
from contracts import synthesize, verify, emit_tests

def test_contract():
    c = synthesize()
    assert verify(c) == 72
    compile(emit_tests(c), 'generated', 'exec')

def test_contradiction():
    c = synthesize()
    r = copy.deepcopy(c['rows'][0]); r['expected'] = {'value': 999}
    c['rows'].append(r)
    with pytest.raises(ValueError): verify(c)

def test_compatibility():
    c = synthesize()
    c['rows'][0]['expected'] = {'value': 999}
    with pytest.raises(ValueError): verify(c)
