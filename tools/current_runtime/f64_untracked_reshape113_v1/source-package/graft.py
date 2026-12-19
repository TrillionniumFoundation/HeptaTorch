#!/usr/bin/env python3
"""Apply one exact F64 untracked reshape selector change to the pinned full3836 source."""
from pathlib import Path
import argparse,hashlib,json,re
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def package():
 need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source links')
 lock=json.loads((HERE/'source-lock.json').read_bytes());files={p.relative_to(HERE).as_posix():p for p in HERE.rglob('*')if p.is_file()}
 need(set(files)=={x['path']for x in lock['files']}|{'source-lock.json'},'closed source package')
 for x in lock['files']:need(pin(files[x['path']].read_bytes())=={k:x[k]for k in('bytes','sha256')}and files[x['path']].stat().st_mode&511==420,'whole source byte and0644 '+x['path'])
 return lock
def functions(raw):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==3836,'entire original3836 function census')
 return {m[1].decode():m[0]for m in rows}
def compose(parent,output):
 package();need(parent.is_file()and not parent.is_symlink()and parent.stat().st_mode&511==420,'actual complete parent source')
 raw=parent.read_bytes();need(pin(raw)==PARENT,'exact full3836 parent source')
 old=(HERE/'before-to_command.hepta').read_bytes();new=(HERE/'to_command.hepta').read_bytes();d=json.loads((HERE/'inverse.json').read_bytes())
 need(pin(old)==d['before']and pin(new)==d['after']and d['parent']==PARENT,'whole target pins')
 before=functions(raw);need(before['to_command']==old and raw.count(old)==1,'exact current whole target')
 actual=raw.replace(old,new,1);need(actual.count(new)==1 and actual.replace(new,old,1)==raw,'entire source inverse')
 after=functions(actual);need(before.keys()==after.keys(),'same entire function namespace')
 changed=[n for n in before if before[n]!=after[n]];need(changed==['to_command'],'only declared whole function changes')
 old_calls=re.findall(rb'\{"function":"(\w+)"\}',old);new_calls=re.findall(rb'\{"function":"(\w+)"\}',new)
 need(len(new_calls)==len(old_calls)+2 and set(new_calls)<=set(n.encode()for n in after),'two existing typed metadata callees only')
 need(parent.read_bytes()==raw and parent.stat().st_mode&511==420,'full parent bytes and mode unchanged');package()
 output.mkdir(parents=True,exist_ok=False);p=output/'aggregate.hepta'
 with p.open('xb')as f:f.write(actual)
 p.chmod(0o644);need(p.read_bytes()==actual,'complete candidate source readback')
 report=dict(schema='heptatorch.f64.untracked-reshape113.whole-graft.v1',status='PASS_WHOLE_FUNCTION_GRAFT',parent=PARENT,aggregate=pin(actual),functions=3836,changed_functions=changed,unchanged_functions=3835,entire_source_inverse=True,functions_added=0,additional_call_sites=2,before=pin(old),after=pin(new),all_function_pins=[dict(name=n,**pin(b))for n,b in after.items()],full_SSA_ABI_gate_pending=True,original_projection_and_capacity_gate_pending=True,paired_native_pending=True,Torch_executed=False,native_executed=False)
 with (output/'graft-report.json').open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 return report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=compose(a.parent,a.output);print(json.dumps({k:r[k]for k in('status','parent','aggregate','functions','changed_functions','additional_call_sites')},sort_keys=True))
if __name__=='__main__':main()
