"""All285 original F64 recipes, seven actions, and explicit inherited constructor boundaries."""
import hashlib
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
CASE_SHA = '4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656'
ACTION = {1:'neg',2:'abs',3:'sign',4:'trunc',5:'floor',6:'ceil',12:'exp',13:'log',14:'sigmoid',15:'tanh'}
HISTORICAL_BOUNDARIES = tuple('f64-huge-empty%d' % i for i in range(3))
BOUNDARIES = ()

def json_bytes(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def basis():
    path=HERE/'basis-cases.py';raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==CASE_SHA, 'complete original570 input producer'
    spec=importlib.util.spec_from_file_location('rankn_math_original_cases',path)
    module=importlib.util.module_from_spec(spec);exec(compile(raw,str(path),'exec'),module.__dict__)
    return module

def make():
    original=basis();all_rows=original.cases();rows=[]
    assert len(all_rows)==570
    for saved in all_rows:
        if saved['input']['dtype']!=4:continue
        row=json.loads(json.dumps(saved))
        row['original_case_sha256']=original.digest(saved)
        row['historical_constructor_boundary']=row['id'] in HISTORICAL_BOUNDARIES
        row['constructor_boundary']=False
        snapshot=original.snapshot(row['input'])
        for action in (4,5,6,12,13,14,15):
            row['expected'][str(action)]={key:snapshot[key] for key in ('dtype','width','shape','numel')}
        rows.append(row)
    assert len(rows)==285 and sum(x['constructor_boundary'] for x in rows)==0
    assert {len(x['input']['shape']) for x in rows}==set(range(65))
    return dict(schema='heptatorch.rankn-f64-math285-rounding-successor.population.v3',cases=rows,
        actions={str(k):v for k,v in ACTION.items()},original_reference_cases=570,actual_reference_cases=285,
        native_math_cases=285,constructor_boundaries=list(BOUNDARIES),
        new_math_output_oracles_computed=False,legacy_integer_class_oracles_unchanged=True)

def summary(value):
    raw=json_bytes(value)
    return dict(schema=value['schema'],population_sha256=hashlib.sha256(raw).hexdigest(),
        population_bytes=len(raw),cases=len(value['cases']),native_math_cases=285,
        actual_reference_calls=2850,native_math_calls=2850,new_math_calls=1140,legacy_calls=855,rounding_calls=855,
        rank_min=0,rank_max=64,constructor_boundaries=value['constructor_boundaries'],
        logical_elements=sum(x['expected']['1']['numel'] for x in value['cases']),
        new_math_output_oracles_computed=False)

def fixtures():
    old=basis()
    return type('RanknMathFixtures',(),dict(ACTIONS=ACTION,digest=staticmethod(old.digest),
        snapshot=staticmethod(old.snapshot)))
