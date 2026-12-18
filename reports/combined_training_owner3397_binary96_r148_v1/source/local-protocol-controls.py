#!/usr/bin/env python3
"""Source-only checks on full recovered sources and original96 literal cases."""
import hashlib,importlib.util,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PRE=Path('/dev/shm/heptatorch-ng6-binary3397-protocol-r148-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
package=json.loads((ROOT/'consumer-package.json').read_bytes())
for name,row in package['files'].items():assert pin((ROOT/'consumer'/name).read_bytes())==row['pin']
raw=(PRE/'basis-protocol3271.py').read_bytes();assert pin(raw)==dict(bytes=10526,sha256='d83c4daa6ee01724d39e7e2edca818095cd78122427ad405954896eaebf59043')
old=load(PRE/'basis-protocol3271.py','original3271_complete_parser_local_only')
new=load(ROOT/'consumer/protocol_bridge.py','current3397_complete_source_protocol_local_only')
spec=json.loads((ROOT/'consumer/protocol-bridge.json').read_bytes())
paths={'current3368':'training3368.hepta','current3397':'aggregate3397.hepta','qualified3353':'qualified3353.hepta','training3395':'training3395.hepta','training_fma3395':'training_fma3395.hepta'}
tables={};inputs={}
sources=dict(spec['previous_sources']);sources.update(spec['new_sources'])
for label,name in paths.items():
 path=PRE/'inspection'/name;raw=old.read(path);assert pin(raw)==sources[label]['identity'];inputs[str(path)]=pin(raw);tables[label]=old.parsed(raw,sources[label]['functions'])
raw=(ROOT/'cases.json').read_bytes();assert pin(raw)==dict(bytes=86945,sha256='3429ff602aaab8279ace3adfa1906f80ddb5e5ba35a1cc632d18c2eea1a6a25d')
rows=json.loads(raw);assert isinstance(rows,list)
raw=(ROOT/'protocol-contract.json').read_bytes();assert pin(raw)==dict(bytes=1011,sha256='06d6bf8bece388925436a513b281bf61f9d6bbf9fbc3a7c0d9cc639336fab5d3');contract=json.loads(raw)
proof=new.tables_check(old,tables,contract,rows,None,spec)
controls=new.controls(old,tables,contract,rows,None,spec)
assert all(pin(old.read(path))==want for path,want in inputs.items())
result=dict(schema='heptatorch.binary96-3397.local-whole-protocol-controls.r148.v1',status='PASS_RECOVERED_WHOLE_SOURCE_PROTOCOL_AND_SIX_REAL_CORRUPTIONS_ONLY',inputs=inputs,complete_dependency_proof=proof,rejected_controls=controls,whole_original_literal96_population=True,original_physical_reference_observed_here=False,original_protocol_chain_executed_here=False,current_physical_cold_admission_executed_here=False,native_executed=False,Torch_executed=False,numerical_qualification=False)
(ROOT/'local-protocol-controls.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],cases=proof['domain']['cases'],changes=proof['changed_inherited_closure'],controls=controls,native_executed=False)))
