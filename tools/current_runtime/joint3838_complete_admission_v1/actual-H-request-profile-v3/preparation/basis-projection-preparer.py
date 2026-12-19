#!/usr/bin/env python3
"""Bind the complete3838 source to the unchanged original14 projection gate."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
SOURCE_PROOF=dict(bytes=55041,sha256='3ad05679ca1609686623a476e15068c7b1a057144320c18fdca86dd78f1298eb')
PREVIOUS=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
PARENT=dict(bytes=12564779,sha256='1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0')
PROJECTIONS=[dict(bytes=11416416,sha256='640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e'),dict(bytes=11424246,sha256='52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04'),dict(bytes=11428116,sha256='91559e7eebfa014951a5babdb5d6e796a2896d26eb4cd766e8f40c800e2b5904')]
ADAPTER_LOCK=dict(bytes=2889,sha256='7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede')
PREVIOUS_ADAPTER_LOCK=dict(bytes=2889,sha256='ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encode(value):return (json.dumps(value,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,'whole output readback')
def whole_inverse(before,after,changes):
 value=before
 for e in changes:
  a=e['before'].encode();b=e['after'].encode();need(value.count(a)==e['count'],'whole forward edit count');value=value.replace(a,b)
 need(value==after,'complete forward file')
 for e in reversed(changes):
  a=e['before'].encode();b=e['after'].encode();need(value.count(b)==e['count'],'whole reverse edit count');value=value.replace(b,a)
 need(value==before,'complete reverse file')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source interpreter');os.umask(0o022)
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('source-root','parent-source','parent-projection','adapter','joint-package','incoming-package','basis','canonical-source','old-status-source','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);ledger={}
 def read(path,want=None,mode=0o644,physical=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary single-link exact-mode input '+str(path));raw=path.read_bytes()
  need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,'complete stable input')
  if want is not None:need(pin(raw)=={k:want[k]for k in ('bytes','sha256')},'complete fixed input '+str(path))
  if physical is not None:need(ident(s)==physical,'same complete checked physical input')
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,'unchanged physical source input')
  ledger[key]=row;return raw
 read(Path(__file__))
 proof=json.loads(read(a.source_root/'source-report.json',SOURCE_PROOF))
 need(proof['status']=='PASS_COMPLETE_GRAFT_AND_ORIGINAL_SOURCE_GATES_ONLY'and proof['source']==SOURCE and proof['previous']==PREVIOUS and proof['parent']==PARENT and proof['functions']==3838 and proof['whole_component_and_both_parent_inverses']and proof['old_counter_validator_unchanged'],'complete independent source proof')
 need(proof['source_checks']==[dict(functions=f,calls=c,highest_ssa_slot=1504,complete_original_parser_and_all_function_checks=True,complete_call_DAG=True)for f,c in[(3836,42822),(3837,42849),(3838,42858)]],'all three complete grammar/SSA/ABI/DAG results')
 for path,row in proof['inputs'].items():read(Path(path),row,row['mode'],row['physical'])
 source=read(a.source_root/'joint3838/aggregate.hepta',SOURCE);previous=read(a.source_root/'joint3837/aggregate.hepta',PREVIOUS);parent=read(a.parent_source,PARENT);original=read(a.parent_projection,PROJECTIONS[0])
 q=a.joint_package;r=a.incoming_package
 ro=read(q/'reshape/before-to_command.hepta');rn=read(q/'reshape/to_command.hepta');fo=read(q/'fill/before-admit.hepta');fn=read(q/'fill/admit.hepta');mo=read(r/'before-metadata.hepta');mn=read(r/'metadata.hepta');incoming=read(r/'incoming.hepta')
 need(mo==read(q/'fill/f32savedfill3836_metadata.hepta')and parent.count(ro)==parent.count(fo)==original.count(ro)==original.count(fo)==1,'complete actual fixed original functions')
 need(parent.replace(ro,rn,1).replace(fo,fn,1)+mo==previous and previous.endswith(mo)and previous[:-len(mo)].replace(rn,ro,1).replace(fn,fo,1)==parent,'whole3837 forward and parent inverse')
 need(previous.count(mo)==1 and previous.replace(mo,mn,1)+incoming==source and source.endswith(incoming)and source[:-len(incoming)].replace(mn,mo,1)==previous,'whole3838 forward and parent inverse')
 proj37=original.replace(ro,rn,1).replace(fo,fn,1)+mo;need(pin(proj37)==PROJECTIONS[1]and proj37[:-len(mo)].replace(rn,ro,1).replace(fn,fo,1)==original,'whole actual3837 projection and inverse')
 proj38=proj37.replace(mo,mn,1)+incoming;need(pin(proj38)==PROJECTIONS[2]and proj38[:-len(incoming)].replace(mn,mo,1)==proj37,'complete3838 projection delta and inverse')
 oldstatus=read(a.old_status_source,dict(bytes=10435,sha256='462c57eddb8ce000a967bf36667b4abf1c70fc53f7de868e348b34187bec807f'))
 replacements=[('SOURCE = dict(bytes=12572609, sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")','SOURCE = dict(bytes=12576479, sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")'),('==3837,"complete3837 unique definitions"','==3838,"complete3838 unique definitions"'),('"whole actual3837 source identity"','"whole actual3838 source identity"'),("schema='heptatorch.joint3837.old-admission-status-source-proof.v1'","schema='heptatorch.joint3838.old-admission-status-source-proof.v1'")]
 status=oldstatus;edits=[]
 for before,after in replacements:
  need(status.count(before.encode())==1,'one full status binding edit');status=status.replace(before.encode(),after.encode(),1);edits.append(dict(before=before,after=after,count=1))
 whole_inverse(oldstatus,status,edits);save(out/'basis-old_admit_readonly.py',oldstatus);save(out/'old_admit_readonly.py',status);save(out/'old-admit-inverse.json',encode(dict(original=pin(oldstatus),derived=pin(status),changes=edits)))
 spec=importlib.util.spec_from_file_location('joint3838_complete_old_admit_status',out/'old_admit_readonly.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);statusproof=M.prove(source)
 need(statusproof['proof']['complete_closure_functions']==204 and statusproof['proof']['old_admit_cannot_leave_error_state_before_fallback']and len(statusproof['negative_controls'])==7,'complete unchanged204 closure and seven refusal controls');save(out/'old-admit-status-proof.json',encode(statusproof))
 lockraw=read(a.adapter/'source-lock.json',ADAPTER_LOCK);lock=json.loads(lockraw);need(len(lock['files'])==13 and not any(q.is_symlink()for q in a.adapter.rglob('*'))and{q.relative_to(a.adapter).as_posix()for q in a.adapter.rglob('*')if q.is_file()}=={row['path']for row in lock['files']}|{'source-lock.json'},'complete original14 projection package')
 files={row['path']:read(a.adapter/row['path'],row)for row in lock['files']};files['source-lock.json']=lockraw;need(encode(lock)==lockraw,'original lock complete encoding')
 policy_raw=files['policy.json'];policy=json.loads(policy_raw);need(encode(policy)==policy_raw,'original policy complete encoding')
 stages=[];last_policy=policy_raw;last_lock=lockraw
 for src,proj,fcount,pcount,expectedlock in[(PREVIOUS,PROJECTIONS[1],3837,3631,PREVIOUS_ADAPTER_LOCK),(SOURCE,PROJECTIONS[2],3838,3632,None)]:
  current=json.loads(last_policy);updated=copy.deepcopy(current);updated['source'].update(src);updated['source']['functions']=fcount;updated['original_projection'].update(proj);updated['original_projection']['functions']=pcount
  names=[k for k in current if current[k]!=updated[k]];need(names==['source','original_projection'],'only complete source and original projection identities change')
  edits=[dict(before=json.dumps(current[n],indent=2).replace('\n','\n  '),after=json.dumps(updated[n],indent=2).replace('\n','\n  '),count=1)for n in names];newpolicy=encode(updated);whole_inverse(last_policy,newpolicy,edits)
  oldlock=json.loads(last_lock);newlock=copy.deepcopy(oldlock);rows=[row for row in newlock['files']if row['path']=='policy.json'];need(len(rows)==1,'one complete policy lock row');rows[0].update(pin(newpolicy));newlockraw=encode(newlock)
  inverse=copy.deepcopy(newlock)
  for row in inverse['files']:
   if row['path']=='policy.json':row.update(pin(last_policy))
  need(encode(inverse)==last_lock,'entire lock reverse equality')
  if expectedlock is not None:need(pin(newlockraw)==expectedlock,'entire previously executed3837 projection lock reproduced')
  stages.append(dict(source=src,original_projection=proj,policy_inverse=dict(original=pin(last_policy),derived=pin(newpolicy),changes=edits),lock_inverse=dict(original=pin(last_lock),derived=pin(newlockraw),only_changed_row='policy.json')));last_policy,last_lock=newpolicy,newlockraw
 target=out/'projection-package';target.mkdir()
 for name,raw in files.items():save(target/name,last_policy if name=='policy.json'else last_lock if name=='source-lock.json'else raw)
 for name,raw in files.items():need(read(target/name)==(last_policy if name=='policy.json'else last_lock if name=='source-lock.json'else raw),'whole unchanged original12 checker and producer files')
 for path,row in list(ledger.items()):read(Path(path),row,row['mode'],row['physical'])
 report=dict(schema='heptatorch.joint3838.primary.projection-policy.v1',status='PASS_COMPLETE_POLICY_SOURCE_AND_COUNTER_INVERSES_ONLY',source=SOURCE,source_proof=SOURCE_PROOF,original_projection=PROJECTIONS[2],source_lock=pin(last_lock),two_complete_policy_and_lock_inverses=stages,unchanged12_files={n:pin(raw)for n,raw in files.items()if n not in('policy.json','source-lock.json')},whole_source_and_projection_delta_inverses=True,old_admit_status_source=pin(status),old_admit_status_proof=pin((out/'old-admit-status-proof.json').read_bytes()),all_original_budgets_unchanged=json.loads(last_policy)['budgets']==policy['budgets'],inputs=ledger,physical_parent_J_pending=True,capacity_preflight_pending=True,paired_native_pending=True,native_executed=False,Torch_executed=False)
 save(out/'adaptation.json',encode(report));argv=[sys.executable,'-I','-S','-B',str(target/'run_supervised.py'),'--source',str(a.source_root/'joint3838/aggregate.hepta'),'--basis',str(a.basis),'--canonical-source',str(a.canonical_source),'--expected-source-lock-sha256',pin(last_lock)['sha256'],'--output',str(out/'actual-preflight')]
 save(out/'original-supervisor-request.json',encode(dict(argv=argv,outer_timeout_seconds=3600,original_phase_seconds=1200)))
 print(json.dumps({k:report[k]for k in('status','source','original_projection','source_lock')},sort_keys=True),flush=True);os.execv(sys.executable,argv)
if __name__=='__main__':main()
