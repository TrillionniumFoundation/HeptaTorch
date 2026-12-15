#!/usr/bin/env python3
"""Move the frozen AD-leaf Saved implementation to its registered wire60001."""
import argparse, hashlib, importlib.util, json, re, stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=6748956,sha256='00b436448456793d0a463d7e46886f9bd8139a7f3ae593173ed0ed4429294f9b',git_blob_sha1='fda36de31e527a7efd58bd655e1d0d362b63f5c6')
INPUTS=dict(bytes=1818800,sha256='80397c63a17fed560655ae07ca30bfbb479c578bff2f3b149bb7e45fe6b62489',git_blob_sha1='0e6c4cd7143e8fe4fea3ec0f295aafd17a49dcab')
FUNCTION=re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
OLD='saved_adleaf228_';NEW='saved_adleaf60001_'
OLD_MAGIC=0x3138323256415448;NEW_MAGIC=int.from_bytes(b'HTAD6001','little')
def pin(t):
 b=t.encode() if isinstance(t,str) else t
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();q=p.stat();assert (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(q.st_dev,q.st_ino,q.st_mode,q.st_size,q.st_mtime_ns,q.st_ctime_ns) and len(b)==s.st_size;return b.decode()
def split(t):
 i=t.index('fn ');h=t[:i];m=list(FUNCTION.finditer(t));d={x[1]:x[0] for x in m};assert len(d)==len(m) and h+''.join(d.values())==t;return h,d
def external(d): return sorted(set(re.findall(r'"function":"(\w+)"',''.join(d.values())))-set(d))
def once(t,a,b): assert a!=b and t.count(a)==1;return t.replace(a,b,1)
def migrate(name,body):
 result=body.replace(OLD,NEW).replace('ad228_','ad60001_')
 if name in ('command',OLD+'emit_response'):result=once(result,'{"value":228}','{"value":60001}')
 if name in (OLD+'hold',OLD+'create'):result=once(result,'{"value":'+str(OLD_MAGIC)+'}','{"value":'+str(NEW_MAGIC)+'}')
 return result
def inverse(name,body):
 result=body
 if name in ('command',OLD+'emit_response'):result=once(result,'{"value":60001}','{"value":228}')
 if name in (OLD+'hold',OLD+'create'):result=once(result,'{"value":'+str(NEW_MAGIC)+'}','{"value":'+str(OLD_MAGIC)+'}')
 return result.replace(NEW,OLD).replace('ad60001_','ad228_')
def compose(parent,registration,routing):
 assert pin(parent)==PARENT and pin(routing)==INPUTS
 reg=json.loads(registration);data=json.loads(routing)
 assert reg['schema']=='heptatorch.saved-adleaf60001.protocol-registration.v1'
 assert reg['main_snapshot']==data['main']=='0fbcdd8246794b6fac5c4ac77bce7baaa0b5e64d'
 assert reg['allocation']==dict(opcode=60001,wire_version=1,namespace=NEW,hold_magic_decimal=str(NEW_MAGIC),hold_magic_hex=hex(NEW_MAGIC),hold_bytes=192)
 assert reg['retired_local_opcode']==228 and reg['legacy_alias'] is False
 assert reg['complete_routing_inputs']==INPUTS and reg['parent']==PARENT
 spec=importlib.util.spec_from_file_location('saved60001_census',HERE/'check-main-routes.py');c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
 census=c.inspect(data,parent);census['complete_input_capsule']=pin(routing)
 census_text=json.dumps(census,indent=2)+'\n';assert pin(census_text)==reg['complete_main_census']
 h,before=split(parent);assert len(before)==2136
 names=[n for n in before if n.startswith(OLD)];assert len(names)==21
 assert not any(n.startswith(NEW) for n in before)
 changed=[n for n,b in before.items() if OLD in b or 'ad228_' in b]
 assert len(changed)==25 and set(changed)-set(names)=={'command','saved_release','optimizer_audit','so_audit_records'}
 after={};rows=[]
 for name,body in before.items():
  newname=name.replace(OLD,NEW);newbody=migrate(name,body) if name in changed else body
  assert newname not in after;after[newname]=newbody
  assert inverse(name,newbody)==body
  assert newbody.split('\n')[0].replace(NEW,OLD)==body.split('\n')[0]
  if newbody!=body:rows.append(dict(before_name=name,after_name=newname,before=body,after=newbody))
 assert len(after)==2136 and len(rows)==25 and external(before)==external(after)
 candidate=h+''.join(after.values());assert split(candidate)[1]==after
 assert h+''.join(inverse(n,after[n.replace(OLD,NEW)]) for n in before)==parent
 assert all(after[n]==b for n,b in before.items() if n not in changed)
 assert [n for n,b in after.items() if '{"value":60001}' in b]==[NEW+'emit_response','command']
 assert [n for n,b in after.items() if '{"value":'+str(NEW_MAGIC)+'}' in b]==[NEW+'hold',NEW+'create']
 assert OLD not in candidate and 'ad228_' not in candidate
 assert [n for n,b in after.items() if '{"value":228}' in b]==['exha_amd_seed_group_3']
 report=dict(schema='heptatorch.saved-adleaf60001.source.v1',status='PASS_WIRE_NAMESPACE_HOLD_ONLY_SOURCE_INVERSE',parent=PARENT,candidate=pin(candidate),functions=2136,renamed_functions=21,unchanged_functions=2111,changed_whole_bodies=25,
  registration=pin(registration),routing_inputs=pin(routing),census=pin(census_text),wire_before=228,wire_after=60001,magic_before=str(OLD_MAGIC),magic_after=str(NEW_MAGIC),hold_bytes=192,legacy_alias=False,
  numerical_owner_version_geometry_release_instructions_unchanged_after_inverse=True,unchanged_external_dependencies=external(after),old228_qualification_transferred=False,formal_parser=None,own_cold=None,native20=None,official20=None)
 inv=dict(schema='heptatorch.saved-adleaf60001.whole-inverse.v1',parent=PARENT,candidate=pin(candidate),old_order=list(before),new_order=list(after),whole_functions=rows,namespace=dict(before=OLD,after=NEW),local_ssa_labels=dict(before='ad228_',after='ad60001_'),wire=dict(before=228,after=60001,functions=['command',OLD+'emit_response']),hold=dict(before=str(OLD_MAGIC),after=str(NEW_MAGIC),functions=[OLD+'hold',OLD+'create']),all_other2136_function_bytes_accounted_for=True)
 return candidate,inv,report,census_text
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,required=True);p.add_argument('--registration',type=Path,default=HERE/'protocol-registration.json');p.add_argument('--routing-inputs',type=Path,default=HERE/'routing-inputs.json');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 inputs={str(x.resolve(strict=True)):read(x) for x in (a.parent,a.registration,a.routing_inputs,Path(__file__),HERE/'check-main-routes.py')}
 candidate,inv,report,census=compose(inputs[str(a.parent.resolve())],inputs[str(a.registration.resolve())],inputs[str(a.routing_inputs.resolve())])
 a.output.mkdir(parents=True,exist_ok=False)
 for name,text in {'aggregate.hepta':candidate,'whole-inverse.json':json.dumps(inv,indent=2)+'\n','source-report.json':json.dumps(report,indent=2)+'\n','main-route-census.json':census}.items():
  with (a.output/name).open('x') as f:f.write(text)
  assert read(a.output/name)==text
 assert all(read(path)==text for path,text in inputs.items())
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
