from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,traceback
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
C=json.loads(sys.stdin.read());os.umask(0o022);assert sys.orig_argv[-1]==C['controller_code']
R=Path(C['root']);R.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
controller=C.pop('controller_code');(R/'controller.py').write_text(controller);files=C.pop('package');save(R/'request.json',C);S=R/'source';S.mkdir()
for row in files:
 assert '/' not in row['name'] and row['name'] not in ('','..');raw=row['text'].encode()
 assert pin(raw)==row['pin'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['blob']
 with (S/row['name']).open('xb') as f:f.write(raw)
 (S/row['name']).chmod(0o644)
parent=read(C['parent']);assert pin(parent)==C['parent_pin']
supervisor=Path(C['supervisor']);supraw=read(supervisor);assert pin(supraw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
sp=importlib.util.spec_from_file_location('whole_original_sourcegate_process',supervisor);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
D=R/'process';D.mkdir();argv=[sys.executable,'-I','-S','-B',str(S/'compose.py'),'--parent',C['parent'],'--output',str(R/'composed')]
save(D/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=600));result=dict(schema='heptatorch.double3353.sourcegate.r147.v1',status='FAIL',error=None,native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
try:
 t=P.execute(argv,D,600,cwd=R,mirror_stderr=True);save(D/'terminal.json',t)
 for ch in ('stdout','stderr'):assert pin(read(D/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
 assert t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 raw=read(R/'composed/source-admission.json');admission=json.loads(raw);source=pin(read(R/'composed/aggregate.hepta'))
 assert admission['status']=='PASS_COMPLETE_SOURCE_INVERSE' and admission['functions']==3353 and admission['source']==source and source['bytes']==10979641 and admission['parent']==C['parent_pin']
 assert admission['complete_parent_inverse'] and admission['all3351_other_function_bodies_unchanged'] and admission['all3353_function_SSA_checked'] and admission['all_inputs_unchanged'] and admission['changed']==['ranknf64double_inner','ranknf64double_inner_node']
 for row in files:assert pin(read(S/row['name']))==row['pin']
 assert read(C['parent'])==parent and read(supervisor)==supraw
 result.update(status='PASS_COMPLETE_SOURCE_GATE_ONLY',source=source,functions=3353,admission=pin(raw),inverse=pin(read(R/'composed/whole-parent-inverse.json')),actual_process=t,all_inputs_unchanged=True)
except BaseException:result['error']=traceback.format_exc()
save(R/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(int(result['status']!='PASS_COMPLETE_SOURCE_GATE_ONLY'))
