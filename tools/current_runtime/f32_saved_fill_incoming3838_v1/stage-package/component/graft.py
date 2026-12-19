#!/usr/bin/env python3
"""One metadata callee change plus one whole original counter validator clone."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
TARGET='f32savedfill3836_metadata'
HELPER='f32savedfill3838_incoming_valid'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(raw,count):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==count,'complete unique function census');return {m[1].decode():m[0]for m in rows}
def checker():
 sp=importlib.util.spec_from_file_location('f32_saved_fill_full_counter_source',HERE/'source_check.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def compose(parent,output):
 C=checker();focused=C.check();files=C.package();s=parent.lstat();need(stat.S_ISREG(s.st_mode)and not parent.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'whole ordinary0644 parent')
 raw=parent.read_bytes();need(pin(raw)==PARENT,'exact complete3837 parent');before=functions(raw,3837)
 old=files['before-metadata.hepta'];new=files['metadata.hepta'];helper=files['incoming.hepta'];need(before[TARGET]==old and HELPER not in before,'whole exact metadata and new helper name')
 support=json.loads(files['complete-support.json'])
 for name,body in support.items():need(before[name]==body.encode(),'whole actual support '+name)
 need(raw.count(old)==1 and raw.endswith(b'end\n'),'unique whole target and source boundary');actual=raw.replace(old,new,1)+helper;after=functions(actual,3838)
 need(set(after)-set(before)=={HELPER}and all(after[n]==b for n,b in before.items()if n!=TARGET),'exact one replacement and one addition;3836 other bodies unchanged')
 need(actual.endswith(helper)and actual[:-len(helper)].count(new)==1 and actual[:-len(helper)].replace(new,old,1)==raw,'entire aggregate forward and reverse')
 calls=lambda b:re.findall(rb'\{"function":"(\w+)"\}',b)
 need(len(calls(actual))==len(calls(raw))+9 and all(n.decode()in after for n in calls(new)+calls(helper)),'exact9 calls and all actual callees')
 need(parent.read_bytes()==raw and parent.lstat()==s,'whole parent bytes/identity unchanged');C.package();output.mkdir(parents=True,exist_ok=False)
 p=output/'aggregate.hepta'
 with p.open('xb')as f:f.write(actual)
 p.chmod(0o644);need(p.read_bytes()==actual,'complete candidate readback')
 report=dict(schema='heptatorch.f32_saved_fill.incoming_counter.whole_graft.v1',status='PASS_WHOLE_FUNCTION_GRAFT_ONLY',parent=PARENT,aggregate=pin(actual),functions=3838,unchanged_functions=3836,changed_functions=[TARGET],added_functions=[HELPER],whole_parent_source_inverse=True,additional_call_sites=9,focused_source=focused,all_function_pins=[dict(name=n,**pin(b))for n,b in after.items()],full_SSA_ABI_gate_pending=True,original_projection_and_capacity_gate_pending=True,paired_native_pending=True,fixed84_numeric_qualification=False,native_executed=False,Torch_executed=False)
 with(output/'graft-report.json').open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
 (output/'graft-report.json').chmod(0o644);return report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=compose(a.parent,a.output);print(json.dumps({k:r[k]for k in('status','parent','aggregate','functions','changed_functions','added_functions','additional_call_sites')},sort_keys=True))
if __name__=='__main__':main()
