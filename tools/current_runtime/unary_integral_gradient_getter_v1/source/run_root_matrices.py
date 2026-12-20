"""Run frozen ROOT matrices on one explicit newly built combined image."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
SOURCE='5fa7a431d3910238cb38392f2938768c965baab98aa10c44e66542afcdb90018'
S=Path('/var/tmp/HeptaTorch-functional-selection-root-v3')
B=Path('/var/tmp/HeptaTorch-integral-gradient-binary-regression-v1')
OLD_IMAGE='/var/tmp/HeptaTorch-rankn-integral-gradient-root-v2/cold-first-v1/native/heptatorch'
OLD_SHA='95b376ddb8c290af71c10d347d3368e943611d922c26044bda98bbc333fe3d9b'
OLD_SOURCE='4bb0f09a806906949c0283e813a1f4b6528819fd367429c5614a365fe276669d'
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 assert not p.is_symlink();s=p.stat();raw=p.read_bytes();t=p.stat()
 f=lambda v:[v.st_dev,v.st_ino,v.st_mode,v.st_nlink,v.st_size,v.st_mtime_ns,v.st_ctime_ns]
 assert stat.S_ISREG(s.st_mode) and f(s)==f(t)
 return dict(bytes=len(raw),sha256=sha(raw),physical=f(s))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--cold-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();R=a.output;R.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();originals={};copies={};adapt=[]
 def put(p,raw):
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as f:f.write(raw)
 def copy(src,dst):
  old=pin(src);raw=src.read_bytes();assert pin(src)==old;put(dst,raw)
  dst.chmod(stat.S_IMODE(old['physical'][2]));assert dst.read_bytes()==raw
  originals[str(src)]=old;copies[str(dst)]=pin(dst);return raw
 def tree(src,dst):
  for p in sorted(src.rglob('*')):
   if p.is_file():copy(p,dst/p.relative_to(src))
 native=a.cold_root/'actual-v1/native-first';image=native/'heptatorch';ip=pin(image)
 identity={k:ip[k] for k in ['bytes','sha256']}
 build_raw=copy(native/'build.json',R/'original-inputs/build.json');build=json.loads(build_raw)
 assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE
 assert build['native_sha256']==ip['sha256'] and build['native_bytes']==ip['bytes']
 assert len(build['processes'])==32 and all(x['exit_code']==0 and x['stdout_EOF'] and x['stderr_EOF'] and not x['stderr_bytes'] for x in build['processes'])
 originals[str(image)]=ip;copy(Path(__file__).resolve(),R/'executed-source/run_root_matrices.py')
 wrapper=a.cold_root/'source/execute_command.py';copy(wrapper,R/'executed-source/execute_command.py')
 selection=R/'selection';binary=R/'binary'
 for name in ['run_selection.py','cases-v1.json','test_empty_gradient_v1.py','test_rankn_integral.py','image-profile-v1.json']:
  copy(S/name,R/'original-inputs/selection'/name)
 for name in ['run_native_v2.py','cases.json','image-profile.json']:
  copy(B/name,R/'original-inputs/binary'/name)
 tree(S/'bindings',selection/'bindings');tree(B/'work/bindings',binary/'work/bindings')
 for name in ['run_selection.py','cases-v1.json','test_empty_gradient_v1.py']:copy(S/name,selection/name)
 copy(B/'cases.json',binary/'cases.json')
 assert pin(selection/'cases-v1.json')['sha256']=='cd99a6c049a92c186f924c221d72170c58e73dee6de252a4656b0bc55a68c536'
 assert pin(binary/'cases.json')['sha256']=='70bc7258add51cb0cc63c256d396d665b00e663f8a6f6ceee56ee7494136da29'
 def changed_profile(original,dest,selection_profile):
  before=original.read_bytes();x=json.loads(before);y=dict(x)
  assert x['image']=={'bytes':13864960,'sha256':OLD_SHA} and x['source_sha256']==OLD_SOURCE
  y['image']=identity;y['source_sha256']=SOURCE;fields=['image','source_sha256']
  if selection_profile:
   assert x['path']==OLD_IMAGE;y['path']=str(image);fields.append('path')
  assert all(x[k]==y[k] for k in x if k not in fields);inverse=dict(y)
  for k in fields:inverse[k]=x[k]
  assert enc(inverse)==before;raw=enc(y);put(dest,raw);copies[str(dest)]=pin(dest)
  adapt.append(dict(kind='profile',before=str(original),after=str(dest),before_sha256=sha(before),after_sha256=sha(raw),changed_fields=fields,complete_inverse=True))
 changed_profile(R/'original-inputs/selection/image-profile-v1.json',selection/'image-profile-v1.json',True)
 changed_profile(R/'original-inputs/binary/image-profile.json',binary/'image-profile.json',False)
 def changed_source(original,dest,edits):
  before=original.read_text();after=before
  for old,new,count in edits:
   assert after.count(old)==count,(str(original),old,after.count(old),count);after=after.replace(old,new)
  inverse=after
  for old,new,count in reversed(edits):
   assert inverse.count(new)==count;inverse=inverse.replace(new,old)
  assert inverse==before;put(dest,after.encode());copies[str(dest)]=pin(dest)
  adapt.append(dict(kind='runner',before=str(original),after=str(dest),before_sha256=sha(before.encode()),after_sha256=sha(after.encode()),edits=[dict(old=x,new=y,count=n) for x,y,n in edits],complete_inverse=True,assertions_and_expectations_unchanged=True))
 changed_source(R/'original-inputs/selection/test_rankn_integral.py',selection/'test_rankn_integral.py',[(OLD_IMAGE,str(image),1),(OLD_SHA,ip['sha256'],1),('13864960',str(ip['bytes']),2)])
 changed_source(R/'original-inputs/binary/run_native_v2.py',binary/'run_native_v2.py',[(OLD_IMAGE,str(image),1),(OLD_SHA,ip['sha256'],1),('13864960',str(ip['bytes']),1),(OLD_SOURCE,SOURCE,1)])
 put(R/'adaptations.json',enc(adapt));put(R/'original-inputs-before.json',enc(originals));put(R/'copied-inputs-before.json',enc(copies))
 stages=[];py=[sys.executable,'-I','-S','-B']
 def run(name,args):
  command=py+[str(v) for v in args]
  outer=py+[str(R/'executed-source/execute_command.py'),'--output',str(R/'processes'/name),'--cwd',str(R),'--timeout','1200','--']+command
  result=subprocess.run(outer,capture_output=True,timeout=1245)
  put(R/'processes'/(name+'.controller.stdout.bin'),result.stdout)
  put(R/'processes'/(name+'.controller.stderr.bin'),result.stderr)
  terminal=json.loads((R/'processes'/name/'terminal.json').read_bytes())
  assert result.returncode==terminal['exit_code'] and not terminal['timed_out'] and terminal['all_inputs_unchanged']
  stages.append(dict(name=name,controller_exit=result.returncode,terminal=terminal))
  print(json.dumps(dict(stage=name,exit_code=result.returncode)),flush=True)
 run('selection114-and-29',[selection/'run_selection.py','--backend','native','--output',selection/'actual-v1','--image-profile',selection/'image-profile-v1.json'])
 run('queries26',[selection/'test_empty_gradient_v1.py','--backend','native','--output',selection/'queries26-v1'])
 run('focus6',[selection/'test_rankn_integral.py'])
 run('binary32-and-12',[binary/'run_native_v2.py'])
 reports={
  'selection114-and-29':selection/'actual-v1/report.json',
  'queries26':selection/'queries26-v1/report.json',
  'focus6':selection/'rankn-focused-v2/report.json',
  'binary32-and-12':binary/'actual-v1/report.json'}
 observed={name:json.loads(path.read_bytes()) for name,path in reports.items()}
 assert observed['selection114-and-29']['cases']==114 and observed['selection114-and-29']['controls']==29
 assert observed['queries26']['cases']==26 and observed['focus6']['cases']==6
 assert observed['binary32-and-12']['cases']==32 and observed['binary32-and-12']['controls']==12
 assert all(pin(Path(path))==p for path,p in originals.items())
 assert all(pin(Path(path))==p for path,p in copies.items())
 put(R/'original-inputs-after.json',enc({path:pin(Path(path)) for path in originals}))
 put(R/'copied-inputs-after.json',enc({path:pin(Path(path)) for path in copies}))
 failed=any(s['controller_exit']!=0 for s in stages)
 summary={name:{k:v for k,v in r.items() if k in ['status','cases','passed_cases','controls','passed_controls','sessions','frames','failures']} for name,r in observed.items()}
 result=dict(status='FAIL_FROZEN_FINITE_MATRIX' if failed else 'PASS_FROZEN_FINITE_MATRIX',
  source_sha256=SOURCE,native_image=identity,native_path=str(image),
  actual_new_native_sessions=sum(r['sessions'] for r in observed.values()),
  matrices=summary,stages=stages,adaptations=adapt,
  original_inputs_physically_unchanged=True,copied_inputs_physically_unchanged=True,
  reports={name:pin(path) for name,path in reports.items()},
  elapsed_seconds=time.monotonic()-started,Torch_executed=False,
  source33_qualified=False,original35_qualified=False,default_promoted=False,
  known_parent_selection_failures_not_waived=True)
 put(R/'report.json',enc(result))
 print(json.dumps({k:result[k] for k in ['status','native_image','source_sha256','actual_new_native_sessions','matrices','elapsed_seconds']},sort_keys=True),flush=True)
 return 1 if failed else 0
if __name__=='__main__':raise SystemExit(main())
