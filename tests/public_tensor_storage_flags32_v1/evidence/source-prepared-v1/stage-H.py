import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
R=Path('/tmp/HeptaTorch-storage32-flags-fixed-reference-H-v1');R.mkdir(exist_ok=False);os.umask(0o022)
E=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json')
ES='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'
INDEX=dict(bytes=8854,sha256='41dc355383c46ac6f72c5344758c4797b4de7d2f877d1545f34bd00930d72dc6')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open('x')as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
 p.chmod(0o644)
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'whole regular file');b=p.read_bytes();t=p.lstat()
 need(all(getattr(s,k)==getattr(t,k)for k in('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')),'stable complete input');return b
phases=[]
try:
 raw=sys.stdin.buffer.read();data=json.loads(raw);rows=data['files'];need(len(rows)==len({r['path']for r in rows})==62,'complete62 source files')
 S=R/'source-package';S.mkdir()
 for row in rows:
  name=row['path'];need(Path(name).name==name and name not in('.','..'),'flat source name');b=row['content'].encode();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and row['mode']==0o644,'whole source pin')
  with(S/name).open('xb')as f:f.write(b)
  (S/name).chmod(0o644);need(read(S/name)==b,'complete actual source copy')
 index=read(S/'source-index.json');need(pin(index)==INDEX,'explicit frozen source index');locked=json.loads(index)['files']
 need(set(locked)|{'source-index.json'}=={p.name for p in S.iterdir()},'closed package')
 for name,want in locked.items():need(pin(read(S/name))==want,'entire locked source')
 save(R/'source-transfer.json',dict(payload=pin(raw),source_index=INDEX,files=[{k:r[k]for k in('path','bytes','sha256','mode')}for r in rows]))
 need(pin(read(E))==dict(bytes=1837,sha256=ES),'whole original generation3 environment')
 PFILE=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py')
 need(pin(read(PFILE))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged original supervisor')
 spec=importlib.util.spec_from_file_location('storage32_original_supervisor',PFILE);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 def phase(name,args,timeout):
  C=R/(name+'-control');C.mkdir();argv=[sys.executable,'-I','-S','-B',*map(str,args)];save(C/'request-intent.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout));t=P.execute(argv,C,timeout,cwd=R,mirror_stderr=False);save(C/'terminal.json',t);phases.append(dict(name=name,terminal=t))
  print(json.dumps(dict(phase=name,exit_code=t.get('exit_code'),seconds=t.get('elapsed_seconds'))),flush=True)
  need(t['started']and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['stderr_bytes']==0 and not any(t.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete phase '+name)
 phase('whole-source',[S/'check_source.py','--output',R/'source-check/report.json'],1200)
 source_raw=read(R/'source-check/report.json');source=json.loads(source_raw)
 need(source['status']=='PASS_COMPLETE_STORAGE32_FLAGS_SOURCE_ONLY'and source['source_count']==62 and source['source_index']==INDEX and source['Boolean_state_transition_checks']==64 and len(source['negative_controls'])==9,'all actual source checks')
 phase('fixed-Torch-reference',[S/'run.py','--environment',E,'--environment-sha256',ES,'--source-manifest-sha256',INDEX['sha256'],'--output',R/'reference'],3600)
 outer_raw=read(R/'reference/report.json');outer=json.loads(outer_raw);actual_raw=read(R/'reference/actual-provenance/mse-storage-flags-report.json');actual=json.loads(actual_raw)
 need(outer['status']=='PASS_FIXED_TORCH_MSE_STORAGE_FLAGS32_AND_FULL_CUSTODY'and actual['status']=='OBSERVED_FIXED_TORCH_MSE_STORAGE_FLAGS32'and outer['cases']==actual['cases']==32 and outer['snapshots']==actual['snapshots']==96,'complete real reference')
 need(outer['entire_before_after_custody_equal']and outer['all_inputs_unchanged']and actual['deterministic_state_before']==actual['deterministic_state_after'],'complete custody and flag restoration')
 need(all(x['deterministic_state_restored']and x['deterministic_state_stable']for x in actual['rows']),'all per-case states')
 for row in rows:need(pin(read(S/row['path']))=={k:row[k]for k in('bytes','sha256')},'all source files unchanged')
 result=dict(status='PASS_COMPLETE_STORAGE32_FLAGS_REFERENCE_AND_CUSTODY',source_index=INDEX,source_report=pin(source_raw),reference_report=pin(outer_raw),actual_reference=pin(actual_raw),cases=32,snapshots=96,original_tensor_fields=14,deterministic_state_before=actual['deterministic_state_before'],deterministic_state_after=actual['deterministic_state_after'],original_eleven_predicates_executed=True,original_private_custody_equal=True,original_worker_timeout_seconds=1200,coordinator_timeout_seconds=3600,phases=phases,original8_reference_modified=False,historical_uncaptured_flags_inferred=False,HIA_native_executed=False,HIA_numeric_qualification_granted=False,full35_qualified=False)
 save(R/'report.json',result);print(json.dumps({k:v for k,v in result.items()if k!='phases'},sort_keys=True),flush=True)
except BaseException:
 save(R/'failure.json',dict(status='FAIL_STORAGE32_FLAGS_REFERENCE',phases=phases,error=traceback.format_exc()));raise
