#!/usr/bin/env python3
"""Derive a strict3840 binding without changing any public36 comparison rule."""
from pathlib import Path
import ast,hashlib,importlib.util,json,os
ROOT=Path('/run/heptatorch-contract-saved3840-consumers-v1')
BASIS=ROOT/'source-package/inputs/comparison36'
OUT=ROOT/'comparison3840-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
original={p.relative_to(BASIS).as_posix():p.read_bytes() for p in BASIS.rglob('*') if p.is_file()}
need(len(original)==12 and pin(original['source-lock.json'])==dict(bytes=2052,sha256='0b9243056e709d3d362218118bbb94ba2196e990d61b7c895800e6bb3eae0de9'),'complete frozen12 source')
old=original['compare.py'];text=old.decode()
changes=[
 ("('basis-ad84-compare.py','compare.py','comparison-whole-inverse.json')","('basis-ad84-compare.py','basis-compare3838.py','comparison-whole-inverse.json')"),
 (" return lock\ndef flatten", """ whole_inverse((HERE/'basis-compare3838.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'saved3840-compare-inverse.json').read_bytes()))
 old_lock=(HERE/'basis-source-lock3838.json').read_bytes()
 need(pin(old_lock)==dict(bytes=2052,sha256='0b9243056e709d3d362218118bbb94ba2196e990d61b7c895800e6bb3eae0de9'),'whole original3838 pure source lock')
 for row in json.loads(old_lock)['files']:
  name='basis-compare3838.py'if row['path']=='compare.py'else row['path']
  need(pin((HERE/name).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every unchanged original pure source and whole reader inverse')
 return lock
def flatten"""),
 ("dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')and admitted['units']", "dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')and admitted['units']"),
 ("'actual3838 source and unchanged complete cold limits'", "'actual3840 source and unchanged complete cold limits'")
]
for before,after in changes:
 need(text.count(before)==1,'unique full reader edit');text=text.replace(before,after)
after=text.encode();restored=text
for before,new in reversed(changes):
 need(restored.count(new)==1,'unique reader inverse');restored=restored.replace(new,before)
need(restored.encode()==old,'whole original compare recovered')
def functions(raw):
 return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=functions(old),functions(after);preserved=[k for k in a if k not in ('source','main')]
need(set(a)==set(b)and all(a[k]==b[k]for k in preserved),'all arithmetic/reference/field/raw/negative comparison functions unchanged')
data=dict(original);data['basis-compare3838.py']=old;data['basis-source-lock3838.json']=original['source-lock.json'];data['compare.py']=after
inverse=dict(original=pin(old),derived=pin(after),changes=[dict(before=x,after=y,count=1)for x,y in changes])
data['saved3840-compare-inverse.json']=enc(inverse)
lock=json.loads(original['source-lock.json']);lock['files']=[dict(path=n,**pin(x),mode=0o644)for n,x in sorted(data.items())if n!='source-lock.json'];data['source-lock.json']=enc(lock)
need(not OUT.exists(),'fresh comparison source');OUT.mkdir();os.umask(0o022)
for n,x in data.items():
 p=OUT/n;p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('xb')as f:f.write(x)
 p.chmod(0o644);need(p.read_bytes()==x,'whole source readback')
spec=importlib.util.spec_from_file_location('strict3840_source',OUT/'compare.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.source()
report=dict(status='PASS_WHOLE_ORIGINAL_PURE36_BINDING_DERIVATION',files=len(data),changes=4,source_lock=pin(data['source-lock.json']),whole_inverse=pin(data['saved3840-compare-inverse.json']),whole_original12_sources=True,unchanged_functions=preserved,reference_reexecuted=False,native_executed=False,Torch_executed=False,comparison_rules_changed=False,numerical_qualification_granted=False)
(ROOT/'comparison3840-v2-source-report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
