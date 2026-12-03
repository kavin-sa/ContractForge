import pytest
from symbolic import compile_contract,opt_in_transform

D={'present':[False,True]}
R=[{'when':{'present':False},'outcome':'default'},{'when':{'present':True},'outcome':'value'}]

def test_compile():
    assert len(compile_contract(D,R))==2

def test_gap():
    with pytest.raises(ValueError,match='Missing'): compile_contract(D,R[:1])

def test_conflict():
    with pytest.raises(ValueError,match='Conflicting'): compile_contract(D,R+[{'when':{},'outcome':'error'}])

def test_transform():
    rows=opt_in_transform(compile_contract(D,R),{'present':True},'new')
    assert len(rows)==4
    assert sum(r['expected']!=r['baseline'] for r in rows)==1
    assert all(r['expected']==r['baseline'] for r in rows if not r['inputs']['enabled'])

def test_noop():
    with pytest.raises(ValueError,match='No behavioural'): opt_in_transform(compile_contract(D,R),{'present':True},'value')
