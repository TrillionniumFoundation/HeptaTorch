#!/usr/bin/env python3
import ast,hashlib,json,os,stat,sys,types
from pathlib import Path
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/public-cat-stack-rrelu-78728fdd-native65-machine64-v1')
P=Path('/workspace/library-files/heptatorch-execution-cp175/precision/public-cat-stack-f32-v1/complete113-v3')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def fields(s):return [str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
W={}
def read(p,n=None,h=None):
 need(not any(q.is_symlink() for q in (p,*p.parents)),'ordinary input')
 with p.open('rb') as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary single-link')
  b=f.read();need(fields(a)==fields(os.fstat(f.fileno()))==fields(p.lstat()) and len(b)==a.st_size,'stable complete EOF')
 if n is not None:need(len(b)==n and hashlib.sha256(b).hexdigest()==h,'whole fixed role')
 row=dict(path=str(p),content=pin(b),physical_fields_decimal=fields(a))
 if str(p) in W:need(W[str(p)]==row,'same actual entity')
 W[str(p)]=row;return b
def main():
 raw=read(R/'RUN_NATIVE65_ONCE.py',12235,'12a898a30b574e141225546b97cc8d9630f2162b1e06d013338777a46185cda2')
 relation=json.loads(read(R/'COMPLETE_NATIVE_CONTROLLER_INVERSE.json',28600,'ff9c358d3db81f711ffd6e1d655a38f860bae2dc1802b35792505d191ded0532'))
 need(relation['after']['text'].encode()==raw and pin(raw)=={k:relation['after'][k] for k in ('bytes','sha256','git_blob_sha')},'entire executable relation')
 text=raw.decode()
 for row in reversed(relation['edits']):
  need(text.count(row['after'])==row['count'],'inverse count');text=text.replace(row['after'],row['before'])
 need(text==relation['before']['text'] and pin(text.encode())=={k:relation['before'][k] for k in ('bytes','sha256','git_blob_sha')},'full12284 original inverse')
 old=ast.parse(text);new=ast.parse(raw);ob={n.name:ast.dump(n,include_attributes=False) for n in old.body if isinstance(n,ast.FunctionDef)};nb={n.name:ast.dump(n,include_attributes=False) for n in new.body if isinstance(n,ast.FunctionDef)}
 need(set(ob)==set(nb),'all original functions')
 changed=[n for n in ob if ob[n]!=nb[n]];need(changed==['inspect_inputs','audit_products','main'],'only binding predicates and schema affected')
 name='_new78728_native_fixed';m=types.ModuleType(name);m.__file__=str(R/'RUN_NATIVE65_ONCE.py');sys.modules[name]=m;exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
 profile,watched=m.inspect_inputs()
 gate=json.loads(read(P/'REPORT.json',105585,'b5a2dca3aa3475102135e7fb1b035fb74e5c34b281932428026204d389084745'))
 need(gate['status']=='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY' and gate['source_counts']==profile['source_counts']==dict(functions=4634,blocks=45030,instructions=213096,units_planned=64),'actual full source population')
 eraw=read(P/'ENTRY.py',11421,'e9a6c939c9a816d191d1e6cd474b3a8a82fcba0a8a479bdd4c49a169993a24c6');ast.parse(eraw)
 ep=next(n for n in ast.parse(eraw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='EXPECTED_PROFILE' for t in n.targets))
 need(ast.literal_eval(ep.value)==m.EXPECTED_PROFILE,'entire ENTRY profile pin')
 need(len(watched)==116 and len(profile['files'])==110 and profile['original14_limits']==m.LIMITS,'all113 and original14')
 for path,row in watched.items():need(m.read(Path(path),row)[1]==row,'all current116 identity recheck')
 for path,row in list(W.items()):read(Path(path),row['content']['bytes'],row['content']['sha256'])
 result=dict(schema='heptatorch.public78728fdd.actual-original65-input-preflight.v1',status='PASS_COMPLETE113_ENTRY_SOURCE_GATE_AND_ORIGINAL_CONTROL_INVERSE',inputs=list(W.values()),whole_native_inputs=watched,counts=profile['source_counts'],original14_limits=m.LIMITS,all116_current_inputs_rechecked=True,changed_function_ASTs=changed,native_started=False,aggregate_cgroup_qualification=False)
 b=enc(result)
 with (R/'PRE_NATIVE_INPUT_ADMISSION.json').open('xb') as f:need(f.write(b)==len(b),'whole create-only')
 need((R/'PRE_NATIVE_INPUT_ADMISSION.json').read_bytes()==b,'entire report')
 print(json.dumps(dict(status=result['status'],report=pin(b)),sort_keys=True))
if __name__=='__main__':main()
