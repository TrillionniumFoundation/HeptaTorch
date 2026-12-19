"""Stage one explicit report-contract successor, verify existing actual reports, run original36."""
from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,os,stat,sys
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'ordinary whole0644 source/report')
 b=p.read_bytes();need(len(b)==s.st_size and identity(s)==identity(p.lstat()),'stable whole original')
 if want is not None:need(pin(b)==want,'whole frozen input '+str(p))
 return b,dict(path=str(p),**pin(b),physical=identity(s))
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original checked interpreter');os.umask(0o022)
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,'bounded original stdin');payload=json.loads(raw)
 need(set(payload)=={'schema','stage_root','old_root','old_stage_lock','new_stage_lock','changes','guard_argv','current_reports'}and payload['schema']=='heptatorch.reshape36.explicit-trace-report-staging.v2','exact frozen source payload')
 root=Path(payload['stage_root']);root.mkdir(parents=True,exist_ok=False);old=Path(payload['old_root']);out=root/'package';out.mkdir()
 lock_raw,lock_record=read(old/'stage-lock.json',payload['old_stage_lock']);lock=json.loads(lock_raw)
 need(len(lock['files'])+1==173 and not any(p.is_symlink()for p in old.rglob('*'))and{p.relative_to(old).as_posix()for p in old.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'stage-lock.json'},'complete frozen173 source stage')
 inputs={str(old/'stage-lock.json'):lock_record}
 save(out/'stage-lock.json',lock_raw)
 for row in lock['files']:
  b,record=read(old/row['path'],{k:row[k]for k in('bytes','sha256')});save(out/row['path'],b);inputs[str(old/row['path'])]=record
 for change in payload['changes']:
  name=change['path'];need(name and not name.startswith('/')and'..'not in Path(name).parts,'relative source member');p=out/name
  if change['before']is None:need(not p.exists(),'fresh added source member')
  else:read(p,change['before']);p.unlink()
  b=base64.b64decode(change['base64'],validate=True);need(pin(b)==change['after'],'whole derived source member');save(p,b)
 newlock,_=read(out/'stage-lock.json',payload['new_stage_lock']);names=json.loads(newlock)['files']
 need(len(names)+1==185 and not any(p.is_symlink()for p in out.rglob('*'))and{p.relative_to(out).as_posix()for p in out.rglob('*')if p.is_file()}=={r['path']for r in names}|{'stage-lock.json'},'complete explicit185 source stage')
 for row in names:read(out/row['path'],{k:row[k]for k in('bytes','sha256')})
 D=module(out/'native/run.py','reshape36_explicit_successor_observer');D.source()
 C=module(out/'comparison/compare.py','reshape36_explicit_successor_pure');C.source()
 Q=module(out/'native/parent_reproduction.py','reshape36_actual97fd_pair_contract');T=module(out/'native/trace_controls.py','reshape36_actual97fd_pair_controls')
 proof_root=root/'existing97fd-actual-report-proof';proof_root.mkdir()
 complete=[];apis=[]
 for item in payload['current_reports']:
  b,record=read(Path(item['path']),item['pin']);complete.append(record);d=json.loads(b)
  need(d['cases']==84 and d['Torch_executed']is False,'complete original84 observation scope')
  api=d['complete_image_admission'];need('audit'not in api,'original complete API boundary without standalone audit');apis.append(api)
  save(proof_root/(item['name']+'-complete-original-report.json.gz'),gzip.compress(b,compresslevel=6,mtime=0))
  save(proof_root/(item['name']+'-complete-api.json'),Q.encode(api))
 need(len(apis)==2,'two actual completed97fd J calls')
 before=Q.encode(dict(apis[0],audit=dict(process_attempts=0,Torch_import_attempts=0)));save(proof_root/'before-with-explicit-boundary-audit.json',before)
 reproduction=Q.compare_parent(apis[1],before);controls=T.run(Q)
 result=dict(status='PASS_TWO_COMPLETE_ACTUAL97FD_REPORTS_WITH_EXPLICIT_TRACE_ONLY_INVERSE',original_reports=complete,complete_inverse=reproduction,negative_controls=controls,audit_scope='Zero process/Torch facts attached explicitly at the original J API boundary; not a recovered standalone report.',old97fe_API_reports_recovered=False,old97fe_memory_reports_lost=True,J_reexecuted=False,native_executed=False,Torch_executed=False)
 for item in complete:need(read(item['path'])[1]==item,'complete original report reread identity and bytes')
 for path,row in inputs.items():need(read(path)[1]==row,'whole unchanged original source stage after preparation')
 save(proof_root/'report.json',encode(result));save(root/'staging-payload.json',raw)
 save(root/'source-preparation.json',encode(dict(status='PASS_WHOLE185_SOURCE_AND_EXISTING_ACTUAL_REPORT_INVERSE',source_stage_lock=pin(newlock),existing_actual_report_proof=pin(encode(result)),source_inputs=inputs,original_phase_seconds=1200,original_outer_seconds=3600,native_executed=False,Torch_executed=False)))
 print(json.dumps(dict(status=result['status'],actual_report_proof=pin(encode(result)),source_files=185,trace_rows=len(reproduction['rows']),controls=len(controls['rejected'])),sort_keys=True),flush=True)
 argv=payload['guard_argv'];need(argv[:5]==['/usr/bin/python3','-I','-S','-B',str(out/'guard.py')],'whole original guard execution prefix')
 need(pin((out/'guard.py').read_bytes())==dict(bytes=6275,sha256='a456b7b8495d2cc8894c8e4657d6f2bed3367a6e512d0150824aee8e3e3b0363'),'whole unchanged original36 guard')
 os.execv(argv[0],argv)
if __name__=='__main__':main()
