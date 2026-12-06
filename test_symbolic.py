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

def test_json_boolean_and_number_are_distinct():
    domains={'value':[True,1]}
    rules=[{'when':{'value':True},'outcome':'boolean'},
           {'when':{'value':1},'outcome':'number'}]
    rows=compile_contract(domains,rules)
    assert [row['expected'] for row in rows]==['boolean','number']

def test_conflicting_json_boolean_and_number_outcomes():
    with pytest.raises(ValueError,match='Conflicting'):
        compile_contract({'value':[0]},[
            {'when':{},'outcome':True},
            {'when':{},'outcome':1},
        ])

def test_invalid_rule_shape_is_rejected():
    with pytest.raises(ValueError,match='when and outcome'):
        compile_contract({'value':[0]},[{'when':{},'result':0}])

def test_non_finite_domain_value_is_rejected():
    with pytest.raises(ValueError,match='finite JSON'):
        compile_contract({'value':[float('nan')]},[{'when':{},'outcome':'ok'}])

def test_missing_input_does_not_match():
    from symbolic import matches
    assert not matches({'value':1},{})

def test_boolean_replacement_counts_as_change_from_number():
    rows=opt_in_transform([{'inputs':{'present':True},'expected':1}],
                          {'present':True},True)
    assert rows[1]['expected'] is True
