#!/usr/bin/env python3
"""Reuse a verified free tail when calculating pool-growth requirements.

The complete Owner trial/commit/rollback implementation is unchanged. A malformed
extent table conservatively keeps the original requested growth. This is not a
promise that every release succeeds under arbitrary memory pressure.
"""
import argparse, hashlib, json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=12608599, sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
TARGET = 'storage_capacity'
HELPER = 'storagegrowth3845_increment'
BEFORE = '  v114:u64 = call(v102) {"function":"so_align16"}\n'
AFTER = ('  aligned114:u64 = call(v102) {"function":"so_align16"}\n'
         '  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n')
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v): return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def functions(b):
    matches=list(re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',b,re.M|re.S))
    result={m[1].decode():m[0] for m in matches}
    need(len(result)==len(matches)==b.count(b'\nfn '),'complete function census')
    return result
def derive(parent):
    need(pin(parent)==PARENT,'complete immutable3844 parent')
    old=functions(parent);need(len(old)==3844 and HELPER not in old,'original population')
    before=old[TARGET];need(before.count(BEFORE.encode())==1,'unique allocation growth calculation')
    after=before.replace(BEFORE.encode(),AFTER.encode(),1)
    need(after.count(AFTER.encode())==1 and after.replace(AFTER.encode(),BEFORE.encode(),1)==before,'whole original function inverse')
    helper=(HERE/'tail_increment.hepta').read_bytes()
    need(helper.startswith(('fn '+HELPER+'(').encode()) and helper.endswith(b'end\n'),'one whole helper')
    candidate=parent.replace(before,after,1)+helper
    current=functions(candidate)
    need(len(current)==3845 and set(current)==set(old)|{HELPER},'exact successor census')
    need(all(current[n]==b for n,b in old.items() if n!=TARGET),'all3843 other original bodies unchanged')
    need(candidate[:-len(helper)].replace(after,before,1)==parent,'entire original source inverse')
    return candidate,old,current
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,'whole written bytes')
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();need(not a.output.exists(),'fresh output');parent=a.parent.read_bytes();new,old,current=derive(parent)
    save(a.output/'aggregate.hepta',new)
    for name in (TARGET,HELPER):save(a.output/'functions'/(name+'.hepta'),current[name])
    save(a.output/'originals'/(TARGET+'.hepta'),old[TARGET])
    report=dict(schema='heptatorch.storage-growth-tail3845.source.v1',status='SOURCE_DERIVED_NOT_QUALIFIED',parent=PARENT,
      source=pin(new),functions=3845,changed_functions=[TARGET],added_functions=[HELPER],unchanged_functions=3843,
      whole_parent_inverse=True,whole_function_inverse=True,edits=[dict(before=BEFORE,after=AFTER)],
      original_pool_limit_bytes=1<<30,original_growth_factor=2,Owner_transaction_implementation_unchanged=True,
      malformed_extent_table_behavior='original_full_request_growth',native_executed=False,Torch_executed=False,
      resource_regression_passed=False,whole_runtime_qualification_granted=False)
    save(a.output/'preparation.json',encode(report));need(a.parent.read_bytes()==parent,'parent unchanged')
    print(json.dumps({k:v for k,v in report.items() if k!='edits'},sort_keys=True))
if __name__=='__main__':main()
