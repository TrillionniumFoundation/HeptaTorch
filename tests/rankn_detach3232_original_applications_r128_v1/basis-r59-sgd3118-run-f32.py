#!/usr/bin/env python3
"""Run the unchanged original F32 application on the completely restored exact SGD3118 image."""
import argparse,hashlib,importlib.util,inspect,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='a19cd1efb072d4fc73b1f4618309640deb5fd482a5e23323555a5c0ea92d6bfb'
IMAGE='c3ee6929f8aa2062c82bb82c670019b53a75990ae3f69bc92dadd2f7fb309993'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary whole input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'complete stable bytes');return b
def hash_file(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary streamed complete input');h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 z=p.lstat();need(n==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'all streamed input bytes stable')
 return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def source_admit(index_sha):
 raw=read(HERE/'source-index.json');need(pin(raw)['sha256']==index_sha,'external complete source index');index=json.loads(raw)
 actual={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
 need(actual==set(index['files'])|{'source-index.json'},'all and only original source')
 for name,w in index['files'].items():need(hash_file(HERE/name)==w and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'every complete source byte and mode')
 for row in json.loads(read(HERE/'original-sources.json'))['files']:
  need(hash_file(HERE/row['path'])=={k:row[k] for k in ('bytes','sha256')},'unchanged original source whole pin')
 return pin(raw)
def build_admit(paired):
 old_root=Path('/tmp/heptatorch-f64sgd3118-r58-build-v1')
 current=paired.parent
 need(paired==current/'paired','explicit restored paired location')
 members_raw=read(HERE/'cold/complete-members.json');need(pin(members_raw)==dict(bytes=94189,sha256='50936010535d51f4b54e1f70be7858e8f93cfda30c8bb1edb1f0e34c4874d9d4'),'complete externally fixed original481 manifest')
 members=json.loads(members_raw);rows=members['members']
 need(members['files']==len(rows)==481 and members['original_bytes']==180211722 and sum(x['bytes'] for x in rows)==180211722,'whole481 denominator')
 need(len({x['path'] for x in rows})==481,'whole481 unique relative paths')
 need({p.relative_to(current).as_posix() for p in current.rglob('*') if p.is_file()}=={x['path'] for x in rows},'all and only restored481 originals')
 for row in rows:
  rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'complete contained original path')
  need(hash_file(current/rel)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE((current/rel).stat().st_mode)==row['mode'],'each complete481 byte and original mode')
 def mapped(path):
  p=Path(path);need(p.is_absolute() and p.is_relative_to(old_root),'only exact original root relocation')
  return current/p.relative_to(old_root)
 actual_raw=read(paired/'report.json')
 need(actual_raw==read(HERE/'cold/report.json') and pin(actual_raw)==dict(bytes=86356,sha256='62b28c90af6d1346d334d9dcb65a9753e1a3c8f099a1c10d057cb94599db3590'),'exact original paired cold report')
 p=json.loads(actual_raw);need(p['status']=='PASS_F64_SGD3118_PAIRED_COLD_BUILD_ONLY' and p['functions']==3118 and p['source']==dict(bytes=10184529,sha256=SOURCE) and p['native_sha256']==IMAGE and p['paired_artifacts']==184 and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True,'exact full SGD3118 paired identity')
 ledger={}
 def bind(path,w):
  path=str(path);want={k:w[k] for k in ('bytes','sha256')}
  if path in ledger:need(ledger[path]==want,'same original path consistent')
  else:need(hash_file(mapped(path))==want,'whole relocated cold input '+path);ledger[path]=want
 for path,w in p['inputs'].items():bind(path,w)
 products=None
 for name in ('native-first','native-second'):
  build=paired/name;record=p['builds'][name]
  need(record['path']==str(old_root/'paired'/name) and mapped(record['path'])==build and record['units']==59 and record['native_sha256']==IMAGE and len(record['artifacts'])==184,'exact cold product census')
  if products is None:products=record['artifacts']
  else:need(products==record['artifacts'],'every original product byte equal in both cold builds')
  for rel,w in record['artifacts'].items():
   path=Path(rel);need(not path.is_absolute() and '..' not in path.parts,'contained complete build product');bind(old_root/'paired'/name/path,w)
  braw=read(build/'build.json');need(braw==read(HERE/('cold/'+name+'-build.json')),'complete original per-build report')
  b=json.loads(braw);need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['source_sha256']==SOURCE and b['native_sha256']==IMAGE and b['native_bytes']==11669504 and b['functions']==3118 and b['units_planned']==len(b['units'])==59 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'full actual build result')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'all59 original compilation units')
  need(len(b['processes'])==60 and all(x['started'] is True and x['exit_code']==0 and x['stdout_EOF'] is True and x['stderr_EOF'] is True for x in b['processes']),'all59 compiler and one linker actual processes')
  for path,w in b['inputs'].items():bind(path,w)
  bind(old_root/'paired'/name/'runtime.hepta',dict(bytes=10184529,sha256=SOURCE));bind(old_root/'paired'/name/'heptatorch',dict(bytes=11669504,sha256=IMAGE))
 need(len(p['processes'])==4 and all(x['exit_code']==0 and x['stdout_EOF'] is True and x['stderr_EOF'] is True and x['timed_out'] is False for x in p['processes']),'all paired supervisor stages')
 for stage in p['processes']:
  authority=paired/'processes'/stage['stage']
  need(json.loads(read(authority/'process.json'))==stage,'entire original stage receipt equality')
  for channel in ('stdout','stderr'):need(hash_file(authority/(channel+'.bin'))==stage[channel],'every original complete stage stream')
 for stage,w in p['child_reports'].items():bind(w['path'],w)
 outer=json.loads(read(current/'cold-process/runner.json'))
 need(outer['started'] is True and outer['exit_code']==0 and outer['stdout_EOF'] is True and outer['stderr_EOF'] is True and outer['forced_cleanup'] is False and not outer.get('error') and not outer.get('terminated_process_groups') and not outer.get('running_descendants_after_cleanup') and not outer.get('cleanup_errors'),'whole actual cold outer authority')
 for channel in ('stdout','stderr'):need(hash_file(current/('cold-process/runner.'+channel))==dict(bytes=outer[channel+'_bytes'],sha256=outer[channel+'_sha256']),'whole original cold outer stream')
 return dict(report=pin(actual_raw),source=p['source'],native=dict(bytes=11669504,sha256=IMAGE),products_per_build=184,units_per_build=59,original481_manifest=pin(members_raw),original_root=str(old_root),restored_root=str(current),original_path_reads=0,inputs=ledger)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated original native application')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--paired',type=Path,required=True);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);stages=[]
 try:
  source_pin=source_admit(a.source_index_sha256);before=build_admit(a.paired);save(a.output/'complete-admission-before.json',before)
  ref=read(HERE/'reference/reference-report.json');need(pin(ref)==dict(bytes=31648,sha256='d43d23f4967db8e5b334150b50c06a41be55bcb37cd93fd79e765fa7c0021353'),'whole original fixed F32 reference')
  spec=importlib.util.spec_from_file_location('actual_original9586',HERE/'process.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
  authority=a.output/'native-authority';authority.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(HERE/'repository/tests/typed_training_f32_application_v1/run.py'),'--mode','native','--repo',str(HERE/'repository'),'--build',str(a.paired/'native-first'),'--source-sha256',SOURCE,'--reference',str(HERE/'reference/reference-report.json'),'--output',str(a.output/'native')]
  save(authority/'request-intent.json',dict(argv=argv,cwd=str(HERE),timeout_seconds=900))
  inspect.signature(P.execute).bind(argv,authority,900,cwd=HERE,mirror_stderr=True)
  r=P.execute(argv,authority,900,cwd=HERE,mirror_stderr=True);stages.append(r)
  need(r==json.loads(read(authority/'runner.json')) and r['argv']==argv and r['started'] is True and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['forced_cleanup'] is False and not r.get('error') and not r.get('execution_error') and not r.get('timed_out') and not r.get('terminated_process_groups') and not r.get('running_descendants_after_cleanup') and not r.get('cleanup_errors'),'entire original supervisor terminal')
  for channel in ('stdout','stderr'):need(hash_file(authority/('runner.'+channel))==dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']),'complete original stage stream')
  report_raw=read(a.output/'native/report.json');q=json.loads(report_raw)
  after=build_admit(a.paired);save(a.output/'complete-admission-after.json',after);need(before==after and source_admit(a.source_index_sha256)==source_pin and read(HERE/'reference/reference-report.json')==ref,'all entire inputs unchanged')
  good=r['exit_code']==0 and q['status']=='PASS' and q['error'] is None and not q['differences'] and not q.get('finish_error') and not q.get('cleanup_errors')
  if good:need(len(q['steps'])==3 and len(q['held'])==6 and sum(len(x['forward']) for x in q['steps'])==18 and q['frames']==234 and q['complete_Owner_endpoints']==468 and q['native_exit_code']==0 and q['complete_owner_lifetime']['counts']==[0,1,0,0,0,1,0,0],'entire original finite training application denominator and final descriptor-page lifetime')
  result=dict(status='PASS_SGD3118_RESTORED_ORIGINAL_F32_THREE_STEP_APPLICATION' if good else 'FAIL_PRESERVED_SGD3118_RESTORED_ORIGINAL_F32_APPLICATION',source=before['source'],native=before['native'],original_driver_unchanged=True,original_reference=pin(ref),source_index=source_pin,actual_process=r,native_report=pin(report_raw),steps=len(q['steps']),held_gradients=len(q['held']),forward_stages=sum(len(x['forward']) for x in q['steps']),frames=q['frames'],complete_Owner_endpoints=q['complete_Owner_endpoints'],differences=q['differences'],error=q['error'],new_Torch_executed=False,old_qualification_transferred=False,full_pytorch_rewrite_complete=False)
  save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
  return int(not good)
 except BaseException:
  failure=dict(status='FAIL_PRESERVED_SGD3118_RESTORED_F32_APPLICATION_CONTROLLER',error=traceback.format_exc(),stages=stages,new_Torch_executed=False,old_qualification_transferred=False);save(a.output/'failure.json',failure);print(json.dumps(failure,sort_keys=True),flush=True);raise
if __name__=='__main__':raise SystemExit(main())
