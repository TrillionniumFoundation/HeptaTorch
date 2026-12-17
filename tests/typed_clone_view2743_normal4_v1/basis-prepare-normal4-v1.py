#!/usr/bin/env python3
"""Derive the complete original normal4 producer for the exact new2743 ELF."""
import ast,hashlib,json
from pathlib import Path
R=Path('/home/agent/heptatorch-native-r3-recovery-v27')
TREE=R/'normal4-basis-restored/tree'
OLD=TREE/'home/agent/heptatorch_native_gap_r3_restored/cloud-normal2732-four-v5/source'
NEW=R/'normal4-current2743-v1/source'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
NEW.mkdir(parents=True,exist_ok=False)
oldrun=(OLD/'run.py').read_bytes()
assert pin(oldrun)==dict(bytes=14979,sha256='b96d8ca3c45d7736129eeb11a84c345aebc5bc020b6de52b190cf9a955167ef8')
profile=("from pathlib import Path\nCANDIDATE=Path('/home/agent/heptatorch-native-r3-recovery-v27/local-cold2743-v3')\n"
         "BINARY=CANDIDATE/'paired/native-first/heptatorch'\n"
         "SOURCE='f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6'\n"
         "NATIVE='55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706'\n").encode()
run=oldrun.decode();edits=[]
def change(before,after):
 global run
 count=run.count(before)
 assert count>0 and after not in run
 run=run.replace(before,after)
 edits.append(dict(before=before,after=after,count=count))
change('9b968c279469f216f06c2a6e10c6dfdde8b8ca177208f053c85de1cbabd3a647',pin(profile)['sha256'])
change('PASS_TYPED_CLONE_PAIRED_COLD_BUILD_ONLY','PASS_TYPED_CLONE_OF_VIEW2743_PAIRED_COLD_BUILD_ONLY')
change('paired-v1/','paired/')
change('2732','2743')
inverse=run
for e in reversed(edits):
 assert inverse.count(e['after'])==e['count']
 inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==oldrun
def funcs(text):return{n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef)}
oldf,newf=funcs(oldrun.decode()),funcs(run)
for name in ('reference','public_gradient_roundtrip','capture'):
 assert oldf[name]==newf[name]
(NEW/'basis-complete-original-run.py').write_bytes(oldrun)
(NEW/'basis-complete-original-profile.py').write_bytes((OLD/'profile.py').read_bytes())
(NEW/'profile.py').write_bytes(profile)
(NEW/'run.py').write_text(run)
copied={}
for name in ('cloud_binding.py','typed_observer.py','basis-complete-chain-owner.py','owner-derivation.json','complete-helper-origins.json'):
 raw=(OLD/name).read_bytes();(NEW/name).write_bytes(raw);copied[name]=pin(raw)
dump(NEW/'source-inverse.json',dict(schema='heptatorch.typed-clone2743.original-normal4-producer-inverse.v1',
    original=pin(oldrun),derived=pin(run.encode()),edits=edits,complete_original_inverse=True,
    unchanged_complete_functions=['reference','public_gradient_roundtrip','capture'],
    all_numerical_Owner_and_lifetime_assertions_unchanged=True,original_source_files=copied,
    new_actual_native_execution_required=True,prior_numeric_PASS_transferred=False))
print(json.dumps(dict(source=str(NEW),original=pin(oldrun),derived=pin(run.encode()),profile=pin(profile),copied=len(copied)),sort_keys=True))
