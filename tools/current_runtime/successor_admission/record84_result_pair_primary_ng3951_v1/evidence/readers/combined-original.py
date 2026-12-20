#!/usr/bin/env python3
"""Offline complete restore and unchanged conditional-source replays."""
import argparse,base64,hashlib,json,lzma,os,re,shutil,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(x,message):
 if not x:raise ValueError(message)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
def pin(p,physical=False):
 s=p.stat(follow_symlinks=False);need(stat.S_ISREG(s.st_mode),'regular file '+str(p));h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 t=p.stat(follow_symlinks=False)
 need((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink),'stable complete read '+str(p))
 q=dict(bytes=n,sha256=h.hexdigest(),mode=t.st_mode&4095)
 if physical:q.update(device=t.st_dev,inode=t.st_ino,mtime_ns=t.st_mtime_ns,ctime_ns=t.st_ctime_ns,nlink=t.st_nlink)
 return q
def checked(p,gold,mode=False):
 q=pin(p,True)
 for k in('bytes','sha256')+(('mode',)if mode else()):need(q[k]==gold[k],'whole expected '+k+' '+str(p))
 return q
def relpath(s):
 p=PurePosixPath(s);need(s and not p.is_absolute()and all(x not in('','..','.')for x in p.parts)and '\\'not in s,'safe relative path '+repr(s));return p
def restore(spec,out):
 name=spec['name'];relpath(name);idxpath=ROOT/relpath(spec['index']);checked(idxpath,spec['index_pin'])
 idx=json.loads(idxpath.read_bytes());need(idx['schema']=='heptatorch.complete-cas-base64-transport.v1','exact transport schema')
 stage=out/'transport'/name;stage.mkdir(parents=True);archive=stage/'originals.tar.xz'
 h=hashlib.sha256();total=0;parts=[]
 with archive.open('xb')as f:
  for row in idx['parts']:
   p=idxpath.parent/relpath(row['path']);checked(p,row)
   encoded=p.read_bytes();need(encoded.endswith(b'\n')and encoded.count(b'\n')==1,'canonical encoded part')
   raw=base64.b64decode(encoded[:-1],validate=True)
   need(base64.b64encode(raw)+b'\n'==encoded,'complete canonical base64')
   need(row['raw_offset']==total and len(raw)==row['raw_bytes']and hashlib.sha256(raw).hexdigest()==row['raw_sha256'],'whole decoded part')
   oid=hashlib.sha1(b'blob '+str(len(encoded)).encode()+b'\0'+encoded).hexdigest()
   need(oid==row['git_blob_sha1'],'whole Git object content')
   f.write(raw);h.update(raw);total+=len(raw);parts.append(dict(path=row['path'],bytes=len(raw),sha256=row['raw_sha256']))
 need(total==idx['archive']['bytes']and h.hexdigest()==idx['archive']['sha256'],'whole assembled archive')
 checked(archive,spec['archive'])
 cas=out/'cas'/name;cas.mkdir(parents=True);seen={};manifest=None;manifest_bytes=None
 with lzma.open(archive,'rb')as z:
  with tarfile.open(fileobj=z,mode='r|')as tf:
   for member in tf:
    need(member.isfile()and member.mode==0o444,'regular exact CAS member mode')
    fd=tf.extractfile(member)
    if member.name=='manifest.json':
     need(manifest is None and not seen,'single first manifest')
     manifest_bytes=fd.read();need(len(manifest_bytes)==member.size,'whole manifest bytes')
     need(len(manifest_bytes)==spec['manifest']['bytes']and hashlib.sha256(manifest_bytes).hexdigest()==spec['manifest']['sha256'],'whole archive manifest pin')
     manifest=json.loads(manifest_bytes);need(manifest['schema']=='heptatorch.complete-cas-originals.v1','exact CAS schema');continue
    need(manifest is not None and member.name.startswith('blobs/'),'manifest first and known namespace')
    sha=member.name[6:];need(re.fullmatch('[0-9a-f]{64}',sha)and sha not in seen,'unique exact blob name')
    target=cas/sha;ch=hashlib.sha256();count=0
    with target.open('xb')as f:
     for b in iter(lambda:fd.read(1048576),b''):f.write(b);ch.update(b);count+=len(b)
    need(count==member.size and ch.hexdigest()==sha,'entire CAS blob');os.chmod(target,0o444);seen[sha]=dict(bytes=count,sha256=sha)
  while z.read(1048576):pass
 need(manifest is not None,'manifest present')
 expected={row['sha256']:row['bytes']for row in manifest['files']}
 need(set(seen)==set(expected)and all(seen[s]['bytes']==n for s,n in expected.items()),'exact complete CAS population')
 need(manifest['logical_files']==len(manifest['files'])==spec['logical_files'],'exact logical population')
 need(manifest['logical_bytes']==sum(x['bytes']for x in manifest['files'])and manifest['unique_blobs']==len(seen)==spec['unique_blobs'],'exact logical bytes and unique population')
 recovered=out/'originals'/name;recovered.mkdir(parents=True);rows=[];names=set()
 for row in manifest['files']:
  path=relpath(row['path']);need(row['path']not in names,'unique logical member');names.add(row['path'])
  dst=recovered/path;dst.parent.mkdir(parents=True,exist_ok=True)
  with(cas/row['sha256']).open('rb')as src,dst.open('xb')as f:shutil.copyfileobj(src,f,1048576)
  os.chmod(dst,row['mode']);q=checked(dst,row,True)
  rows.append(dict(path=row['path'],recorded_original_origin=row['origin'],recorded_original_identity={k:row[k]for k in('device','inode','mode','mtime_ns','ctime_ns','nlink')},new_restored_identity=q))
 save(out/'reports'/(name+'-original-manifest.json'),manifest_bytes)
 report=dict(schema='heptatorch.record84.complete-archive-restoration.v1',status='PASS_ALL_BYTES_MODES_AND_LOGICAL_MEMBERS',archive=pin(archive),parts=parts,logical_files=len(rows),logical_bytes=manifest['logical_bytes'],unique_blobs=len(seen),files=rows,original_physical_identity_transferred=False)
 save(out/'reports'/(name+'-restore.json'),enc(report))
 return recovered,report
def copy_inputs(old,new,extra=()):
 expected=json.loads((old/'actual-v1/inputs-before.json').read_bytes())
 need(expected==json.loads((old/'actual-v1/inputs-after.json').read_bytes()),'retained whole input identities unchanged')
 for rel in extra:expected[rel]=pin(old/rel,True)
 new.mkdir(parents=True,exist_ok=False);rows=[]
 for rel,gold in sorted(expected.items()):
  source=old/relpath(rel);checked(source,gold,True);dest=new/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with source.open('rb')as f,dest.open('xb')as g:shutil.copyfileobj(f,g,1048576)
  os.chmod(dest,gold['mode']);q=checked(dest,gold,True)
  rows.append(dict(path=rel,expected={k:gold[k]for k in('bytes','sha256','mode')},new_identity=q))
 return rows
def execute(argv,control,timeout_s=None):
 control.mkdir(parents=True,exist_ok=False);save(control/'argv.json',enc(argv));start=time.monotonic()
 with(control/'stdout.bin').open('xb')as stdout,(control/'stderr.bin').open('xb')as stderr:
  p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
  save(control/'started.json',enc(dict(pid=p.pid,argv=argv,per_child_stage_timeout_s=1200,extra_total_1200_limit_added=False)))
  timed=False
  try:code=p.wait(timeout=timeout_s)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(p.pid,signal.SIGTERM)
   try:code=p.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);code=p.wait()
 r=dict(argv=argv,exit_code=code,timed_out=timed,outer_timeout_s=timeout_s,elapsed_s=time.monotonic()-start,stdout_eof=True,stderr_eof=True,stdout=pin(control/'stdout.bin',True),stderr=pin(control/'stderr.bin',True))
 save(control/'terminal.json',enc(r));need(code==0 and not timed,'actual complete child exit zero within its original limit '+str(control));need(r['stderr']['bytes']==0,'complete child empty stderr')
 return r
def same_file(old,new):
 a=pin(old);b=pin(new);need((a['bytes'],a['sha256'])==(b['bytes'],b['sha256']),'whole exact stable output '+str(old));return dict(bytes=a['bytes'],sha256=a['sha256'])
def compare_tree(old,new,old_code_root,new_code_root,tracebacks=False):
 aa={p.relative_to(old).as_posix():p for p in old.rglob('*')if p.is_file()}
 bb={p.relative_to(new).as_posix():p for p in new.rglob('*')if p.is_file()}
 need(set(aa)==set(bb),'complete stable output file population '+str(old));rows=[]
 for rel in sorted(aa):
  a,b=aa[rel],bb[rel]
  if tracebacks and a.name=='result.json':
   x=json.loads(a.read_bytes());y=json.loads(b.read_bytes());tx=x.pop('traceback',None);ty=y.pop('traceback',None)
   need(x==y,'all complete control-result assertion fields')
   need(isinstance(tx,str)and isinstance(ty,str)and tx and ty,'both complete diagnostic traceback strings retained')
   equal=tx.replace(old_code_root,'<EXECUTION_ROOT>')==ty.replace(new_code_root,'<EXECUTION_ROOT>')
   rows.append(dict(path=rel,status='PASS_ALL_ASSERTION_FIELDS',original=pin(a),replay=pin(b),diagnostic_traceback_path_normalized_equal=equal,traceback_format_not_used_as_an_assertion=True))
  else:rows.append(dict(path=rel,status='PASS_WHOLE_BYTE_EQUALITY',**same_file(a,b)))
 return rows
def terminal_ok(path,status,count,inputs):
 t=json.loads(path.read_bytes());need(t['status']==status and t['all_inputs_unchanged']and t['complete_input_files']==inputs and t['phase_timeout_s']==1200,'actual exact supervisor result')
 need(len(t['stages'])==count and all(x['exit_code']==0 and not x['timed_out']and x['stdout_eof']and x['stderr_eof']and x['stderr']['bytes']==0 for x in t['stages']),'every original phase passed with complete streams')
 need(t['source33_admitted']is False and t['native_executed']is False and t['Torch_executed']is False,'finite source-only qualification')
 return t
def record_replay(primary,h,out):
 old=primary/'primary-final';fresh=out/'replays/record84';inputs=copy_inputs(old,fresh)
 need(len(inputs)==53,'all 53 exact record inputs')
 for row in inputs:
  if not row['path'].startswith('basis/'):checked(ROOT/'record84'/row['path'],row['expected'],False)
 ctrl=execute([sys.executable,'-I','-S','-B',str(fresh/'supervise.py'),'--output',str(fresh/'actual-v1')],out/'controls/record84')
 t=terminal_ok(fresh/'actual-v1/terminal.json','PASS_CONDITIONAL_FUNCTIONAL_SOURCE_AND_CONTROLS',2,53)
 old_root=str(Path(json.loads((old/'actual-v1/source-control/argv.json').read_bytes())[4]).parent)
 comparisons=dict(proof=compare_tree(old/'actual-v1/source',fresh/'actual-v1/source',old_root,str(fresh)),
  controls=compare_tree(old/'actual-v1/controls',fresh/'actual-v1/controls',old_root,str(fresh),True))
 cr=json.loads((fresh/'actual-v1/controls/report.json').read_bytes());need(cr['count']==33,'all 33 original final controls')
 failure=h/'h-record-first-failure';ft=json.loads((failure/'actual-v1/terminal.json').read_bytes())
 need(ft['status']=='FAIL'and ft['all_inputs_unchanged']and len(ft['stages'])==2 and ft['stages'][0]['exit_code']==0 and ft['stages'][1]['exit_code']==1,'retain first actual H failure unchanged')
 same_file(failure/'actual-v1/source/proof.json',old/'actual-v1/source/proof.json')
 fresult=json.loads((failure/'actual-v1/controls/cases/node-retain-overwrites-public-word/result.json').read_bytes())
 need(fresult=={'status':'FAILED_TO_REJECT'},'exact wrongly located first-run control failure')
 before=(failure/'check_controls.py').read_bytes();after=(old/'check_controls.py').read_bytes()
 original=b"""('node-retain-overwrites-public-word','node_retain','v10:u64 = const() {"value":208}','v10:u64 = const() {"value":200}','capture')"""
 corrected=b"""('node-retain-overwrites-public-word','node_retain','v25:u64 = const() {"value":208}','v25:u64 = const() {"value":200}','capture')"""
 need(before.count(original)==1 and before.replace(original,corrected)==after,'entire single control-locator correction inverse')
 for rel in sorted(p.relative_to(old).as_posix()for p in(old/'source').glob('*.py')):same_file(failure/rel,old/rel)
 for rel in('run.py','supervise.py'):same_file(failure/rel,old/rel)
 return dict(status='PASS_COMPLETE_CONDITIONAL_RECORD84_REPLAY',inputs=inputs,outer=ctrl,actual=t,complete_output_comparisons=comparisons,retained_first_H_failure_verified=True,complete_control_locator_inverse_verified=True,generic_release_ownership_discharged=False,global_reference_accounting_proved=False)
def caller_replay(h,out):
 old=h/'h-caller';fresh=out/'replays/callers';inputs=copy_inputs(old,fresh,('hold-geometry/run.py','PROOF.md'))
 ctrl=execute([sys.executable,'-I','-S','-B',str(fresh/'supervise.py'),'--output',str(fresh/'actual-v1')],out/'controls/callers')
 t=terminal_ok(fresh/'actual-v1/terminal.json','PASS_CONDITIONAL_SOURCE_AND_CONTROLS',3,52)
 hold=execute([sys.executable,'-I','-S','-B',str(fresh/'hold-geometry/run.py'),'--output',str(fresh/'hold-actual-v1')],out/'controls/hold',1200)
 old_root=str(Path(json.loads((old/'actual-v1/complete-proof/argv.json').read_bytes())[4]).parent)
 comparisons={}
 for sub,trace in(('proof',False),('source-controls',True),('layout-controls',False)):
  comparisons[sub]=compare_tree(old/'actual-v1'/sub,fresh/'actual-v1'/sub,old_root,str(fresh),trace)
 comparisons['hold']=compare_tree(old/'hold-actual-v1',fresh/'hold-actual-v1',old_root,str(fresh))
 return dict(status='PASS_COMPLETE_CONDITIONAL_CALLER_REPLAY',inputs=inputs,outer=ctrl,hold_outer=hold,actual=t,complete_output_comparisons=comparisons,old83866_terminal='UNKNOWN',old_missing_original_custody_transferred=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--restore-only',action='store_true');a=p.parse_args()
 out=Path(a.output);out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 config=json.loads((ROOT/'PACKET.json').read_bytes());recovered={};reports={}
 try:
  for spec in config['archives']:
   recovered[spec['name']],reports[spec['name']]=restore(spec,out)
  need(set(recovered)=={'primary','H'},'both complete original archives required')
  replays=None
  if not a.restore_only:replays=dict(record84=record_replay(recovered['primary'],recovered['H'],out),callers=caller_replay(recovered['H'],out))
  result=dict(schema='heptatorch.record84.complete-offline-recovery-and-replay.v1',status='PASS_COMPLETE_RESTORE_ONLY'if a.restore_only else'PASS_COMPLETE_RESTORATION_AND_CONDITIONAL_SOURCE_REPLAYS',
   archives={k:{z:v[z]for z in('logical_files','logical_bytes','unique_blobs')}for k,v in reports.items()},replays=replays,elapsed_s=time.monotonic()-start,
   old83866_terminal='UNKNOWN',H_v2_launch_job='1a293e07fac-774e-c9e8',H_v2_launch_terminal='UNKNOWN',
   native_executed=False,Torch_executed=False,generic_release_ownership_discharged=False,global_reference_accounting_proved=False,
   source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
  save(out/'report.json',enc(result));print(json.dumps(dict(status=result['status'],elapsed_s=result['elapsed_s'],report=pin(out/'report.json')),sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.txt',traceback.format_exc().encode());raise
if __name__=='__main__':main()

