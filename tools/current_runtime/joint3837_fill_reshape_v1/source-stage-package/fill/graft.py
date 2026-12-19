#!/usr/bin/env python3
"""One complete fill-admission replacement plus one private metadata validator."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
TARGET='f64elementaryfill3132_previous_u1524_rankn_fill_admit'
HELPER='f32savedfill3836_metadata'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(raw,count):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==count,'complete unique function census')
 return {m[1].decode():m[0]for m in rows}
def checker():
 sp=importlib.util.spec_from_file_location('f32_saved_fill_focused_source',HERE/'source_check.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def compose(parent,output):
 C=checker();focused=C.check();files=C.package();s=parent.lstat();need(stat.S_ISREG(s.st_mode)and not parent.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'whole ordinary0644 parent')
 raw=parent.read_bytes();need(pin(raw)==PARENT,'exact whole3836 parent');before=functions(raw,3836)
 old=files['before-admit.hepta'];new=files['admit.hepta'];helper=files[HELPER+'.hepta'];need(before[TARGET]==old and HELPER not in before,'exact old target and unique private helper')
 support=json.loads(files['complete-support.json'])
 for name,body in support.items():need(before[name]==body.encode(),'complete actual direct callee '+name)
 need(before['rankn_views_metadata_valid']==files['before-metadata.hepta'],'whole original metadata validator')
 need(raw.count(old)==1 and raw.endswith(b'end\n'),'whole unique target and final function boundary')
 actual=raw.replace(old,new,1)+helper;after=functions(actual,3837)
 need(set(after)-set(before)=={HELPER}and all(after[n]==b for n,b in before.items()if n!=TARGET),'only declared one replacement plus one addition')
 need(actual.endswith(helper)and actual[:-len(helper)].count(new)==1 and actual[:-len(helper)].replace(new,old,1)==raw,'complete aggregate inverse')
 calls=lambda b:re.findall(rb'\{"function":"(\w+)"\}',b)
 added_calls=len(calls(new))+len(calls(helper))-len(calls(old));need(added_calls==25,'exact declared additional call sites')
 need(all(n.decode()in after for n in calls(new)+calls(helper)),'all actual whole candidate callees exist')
 need(parent.read_bytes()==raw and parent.lstat()==s,'parent whole bytes and physical identity unchanged');C.package()
 output.mkdir(parents=True,exist_ok=False);p=output/'aggregate.hepta'
 with p.open('xb')as f:f.write(actual)
 p.chmod(0o644);need(p.read_bytes()==actual,'whole source readback')
 report=dict(schema='heptatorch.f32-saved-fill.whole-graft.v1',status='PASS_WHOLE_FUNCTION_GRAFT_ONLY',parent=PARENT,aggregate=pin(actual),functions=3837,unchanged_functions=3835,changed_functions=[TARGET],added_functions=[HELPER],whole_parent_source_inverse=True,additional_call_sites=added_calls,focused_source=focused,all_function_pins=[dict(name=n,**pin(b))for n,b in after.items()],full_SSA_ABI_gate_pending=True,original_projection_and_capacity_gate_pending=True,paired_native_pending=True,original84_reference_qualification=False,native_executed=False,Torch_executed=False)
 with (output/'graft-report.json').open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 return report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=compose(a.parent,a.output);print(json.dumps({k:r[k]for k in('status','parent','aggregate','functions','changed_functions','added_functions','additional_call_sites')},sort_keys=True))
if __name__=='__main__':main()
