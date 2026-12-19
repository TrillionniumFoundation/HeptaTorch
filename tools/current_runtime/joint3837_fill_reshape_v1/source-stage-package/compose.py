#!/usr/bin/env python3
"""Compose two independently reversible public-operation fixes on the same full3836 parent."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
RESHAPE=dict(bytes=12565953,sha256='fb41d01e61a7b513afccb5dcae34b9957e5bb4055aa9c7af83e213468a0f1a4f')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def functions(raw,count):
 rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));need(len(rows)==len({m[1]for m in rows})==count,'complete unique function census')
 return {m[1].decode():m[0]for m in rows}
def save(p,raw):
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw,'entire output readback')
def compose(parent,output):
 s=parent.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not parent.is_symlink()and stat.S_IMODE(s.st_mode)==420,'complete ordinary parent mode')
 raw=parent.read_bytes();need(pin(raw)==PARENT,'complete shared actual parent');before=functions(raw,3836)
 F=module(HERE/'fill/graft.py','joint3837_whole_fill_component');R=module(HERE/'reshape/graft.py','joint3837_whole_reshape_component');need(F.PARENT==R.PARENT==PARENT,'same complete parent for both components')
 output.mkdir(parents=True,exist_ok=False);fill=F.compose(parent,output/'fill3837');reshape=R.compose(parent,output/'reshape3836')
 fraw=(output/'fill3837/aggregate.hepta').read_bytes();rraw=(output/'reshape3836/aggregate.hepta').read_bytes();need(pin(rraw)==RESHAPE,'whole previously source-qualified independent reshape successor')
 fo=(HERE/'fill/before-admit.hepta').read_bytes();fn=(HERE/'fill/admit.hepta').read_bytes();helper=(HERE/'fill/f32savedfill3836_metadata.hepta').read_bytes();ro=(HERE/'reshape/before-to_command.hepta').read_bytes();rn=(HERE/'reshape/to_command.hepta').read_bytes()
 need(before[F.TARGET]==fo and before['to_command']==ro,'both whole original functions in actual parent')
 need(fraw==raw.replace(fo,fn,1)+helper and rraw==raw.replace(ro,rn,1),'two complete independent forward compositions')
 candidate=fraw.replace(ro,rn,1);need(fraw.count(ro)==candidate.count(rn)==1,'one complete reshape target')
 from_fill=rraw.replace(fo,fn,1)+helper;need(candidate==from_fill,'commuting full-source compositions')
 need(candidate.replace(rn,ro,1)==fraw,'entire projection to actual fill child')
 need(candidate.endswith(helper)and candidate[:-len(helper)].replace(fn,fo,1)==rraw,'entire projection to actual reshape child')
 need(candidate[:-len(helper)].replace(fn,fo,1).replace(rn,ro,1)==raw,'whole common parent inverse')
 after=functions(candidate,3837);need(set(after)-set(before)=={F.HELPER},'exact one private helper addition')
 changed=[n for n in before if before[n]!=after[n]];need(set(changed)=={F.TARGET,'to_command'}and len(changed)==2,'exact two independent changed whole functions')
 calls=lambda b:re.findall(rb'\{"function":"(\w+)"\}',b)
 additional_calls=len(calls(candidate))-len(calls(raw));need(additional_calls==27,'exact two plus25 call-site addition')
 need(parent.read_bytes()==raw and parent.lstat()==s,'complete parent unchanged');F.checker().package();R.package()
 save(output/'aggregate.hepta',candidate)
 report=dict(schema='heptatorch.joint3837.fill-and-untracked-reshape.complete-graft.v1',status='PASS_BOTH_COMPLETE_COMPONENT_PROJECTIONS_ONLY',parent=PARENT,aggregate=pin(candidate),functions=3837,changed_functions=changed,added_functions=[F.HELPER],unchanged_functions=3834,additional_call_sites=additional_calls,whole_parent_source_inverse=True,both_component_projections_whole_equal=True,both_composition_orders_whole_equal=True,fill_source=pin(fraw),reshape_source=pin(rraw),fill_report=pin((output/'fill3837/graft-report.json').read_bytes()),reshape_report=pin((output/'reshape3836/graft-report.json').read_bytes()),all_function_pins=[dict(name=n,**pin(b))for n,b in after.items()],original_no_grad_write_version_and_Saved_bodies_changed=False,full_source_gate_pending=True,projection_capacity_pending=True,paired_native_pending=True,original84_reference_qualification=False,native_executed=False,Torch_executed=False)
 save(output/'graft-report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode());return report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=compose(a.parent,a.output);print(json.dumps({k:r[k]for k in('status','parent','aggregate','functions','changed_functions','added_functions','additional_call_sites')},sort_keys=True))
if __name__=='__main__':main()
