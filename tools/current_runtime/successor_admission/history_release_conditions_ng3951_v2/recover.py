#!/usr/bin/env python3
"""Restore every archived byte/mode and execute a new complete history-v2 proof."""
import argparse,base64,hashlib,io,json,lzma,os,shutil,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import verify_records as V
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def ph(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p
 b=p.read_bytes();assert ph(s)==ph(p.lstat());return b
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def safe(name):
 p=PurePosixPath(name);assert type(name)is str and name and not p.is_absolute()and str(p)==name
 assert '\\'not in name and all(x not in('','.','..')for x in p.parts);return p
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 out=a.output.absolute();assert out.resolve()==out;out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 inputs=[R/'archive-index.json',R/'archive-manifest.json',Path(__file__),R/'verify_records.py']+sorted((R/'transport').glob('*.b64'))
 before=[dict(path=str(q),physical=ph(q.lstat()),mode=stat.S_IMODE(q.stat().st_mode),**pin(read(q)))for q in inputs]
 save(out/'publication-inputs-before.json',enc(before))
 try:
  index=json.loads(read(R/'archive-index.json'));mraw=read(R/'archive-manifest.json');manifest=json.loads(mraw)
  assert index['schema']=='heptatorch.history-release-v2.transport.v1'and manifest['schema']=='heptatorch.history-release-v2.complete-cas.v1'
  assert pin(mraw)==index['manifest']
  assert index['logical_files']==manifest['logical_files']==len(manifest['rows'])
  assert index['logical_bytes']==manifest['logical_bytes']==sum(x['bytes']for x in manifest['rows'])
  blobs={r['sha256']:r for r in manifest['blobs']};assert len(blobs)==len(manifest['blobs'])==manifest['unique_blobs']==index['unique_blobs']
  assert all(type(h)is str and len(h)==64 and all(c in'0123456789abcdef'for c in h)for h in blobs)
  assert len({r['path']for r in manifest['rows']})==len(manifest['rows'])
  for row in manifest['rows']:
   safe(row['path']);assert row['blob']==row['sha256']and blobs[row['blob']]=={k:row[k]for k in('bytes','sha256')}
   assert type(row['mode'])is int and 0<=row['mode']<=0o777
  assert{r['path']for r in index['parts']}=={str(q.relative_to(R))for q in(R/'transport').glob('*.b64')}
  archive=out/'complete-records.tar.xz';position=0;part_rows=[]
  with archive.open('xb')as f:
   for i,row in enumerate(index['parts']):
    assert row['path']=='transport/part-%04d.b64'%i and row['offset']==position
    text=read(R/row['path']);assert pin(text)==row['encoded']and oid(text)==row['git_blob']
    assert text.endswith(b'\n')and b'\n'not in text[:-1]
    raw=base64.b64decode(text[:-1],validate=True);assert pin(raw)==row['decoded']
    assert base64.b64encode(raw)+b'\n'==text
    f.write(raw);position+=len(raw);part_rows.append(dict(path=row['path'],complete_encoded_and_decoded_verified=True))
   f.flush();os.fsync(f.fileno())
  assert filepin(archive)==index['archive']
  cas=out/'cas';cas.mkdir();seen=set()
  class Counter:
   def __init__(self,f):self.f=f;self.n=0;self.h=hashlib.sha256()
   def read(self,n=-1):
    b=self.f.read(n);self.n+=len(b);self.h.update(b);return b
  with lzma.open(archive,'rb')as comp:
   counted=Counter(comp)
   with tarfile.open(fileobj=counted,mode='r|')as tar:
    for member in tar:
     assert member.isfile()and member.mode==0o644 and not member.linkname and member.name not in seen
     seen.add(member.name)
     reader=tar.extractfile(member);assert reader is not None
     if member.name=='manifest.json':
      body=reader.read();assert body==mraw and member.size==len(mraw)
     else:
      assert member.name.startswith('blobs/')and member.name[6:]in blobs
      h=member.name[6:];assert member.size==blobs[h]['bytes']
      path=cas/h;digest=hashlib.sha256();n=0
      with path.open('xb')as f:
       while True:
        chunk=reader.read(1048576)
        if not chunk:break
        f.write(chunk);digest.update(chunk);n+=len(chunk)
       f.flush();os.fsync(f.fileno())
      assert dict(bytes=n,sha256=digest.hexdigest())==blobs[h]
    while counted.read(1048576):pass
   assert dict(bytes=counted.n,sha256=counted.h.hexdigest())==index['raw_tar']
  assert seen=={'manifest.json'}|{'blobs/'+h for h in blobs}
  restored=out/'restored';restored.mkdir();mapping=[]
  for row in manifest['rows']:
   q=restored/safe(row['path']);save(q,read(cas/row['blob']),row['mode'])
   assert filepin(q)=={k:row[k]for k in('bytes','sha256')}
   mapping.append(dict(path=row['path'],mode=row['mode'],bytes=row['bytes'],sha256=row['sha256'],new_physical=ph(q.lstat())))
  restored_manifest=dict(status='PASS_EVERY_LOGICAL_BYTE_AND_MODE_RESTORED',logical_files=len(mapping),logical_bytes=sum(x['bytes']for x in mapping),unique_blobs=len(blobs),new_physical_identity=True,original_physical_identity_not_reused=True,rows=mapping)
  save(out/'restored-files.json',enc(restored_manifest))
  old=V.verify(restored);save(out/'preserved-record-verification.json',enc(old))
  childroot=restored/'history-v2';actual=out/'fresh-execution';control=out/'fresh-control';control.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(childroot/'run_proof.py'),'--basis',str(childroot/'basis'),'--output',str(actual),'--phase','full']
  save(control/'request.json',enc(dict(argv=argv,cwd='/',timeout_seconds=300,source=pin(read(childroot/'run_proof.py')),python_version=sys.version,verifier=pin(read(R/'verify_records.py')),recover=pin(read(Path(__file__))))))
  t=time.monotonic();timed_out=False;exception=None;code=None;child=None
  with(control/'stdout').open('xb')as stdout,(control/'stderr').open('xb')as stderr:
   try:
    child=subprocess.Popen(argv,cwd='/',stdout=stdout,stderr=stderr,start_new_session=True)
    try:code=child.wait(timeout=300)
    except subprocess.TimeoutExpired:timed_out=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
   except BaseException:exception=traceback.format_exc()
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  terminal=dict(exit_code=code,timeout=timed_out,exception=exception,elapsed_seconds=time.monotonic()-t,stdout=filepin(control/'stdout'),stderr=filepin(control/'stderr'),stdout_EOF=code is not None,stderr_EOF=code is not None)
  save(control/'terminal.json',enc(terminal))
  assert code==0 and not timed_out and exception is None and terminal['stderr']['bytes']==0
  current=json.loads(read(actual/'report.json'));assert current['status']=='PASS_CONDITIONAL_HISTORY_RELEASE_V2_WITH_EXPLICIT_LAYOUT'
  assert current['actual_control_count']==60 and current['all_input_physical_identities_bytes_modes_unchanged']is True
  V.assertion_flags(current);assert json.loads(read(control/'stdout'))==current
  for name,wanted in V.GOLD.items():assert filepin(actual/name)==wanted
  assert read(actual/'inputs-before.json')==read(actual/'inputs-after.json')
  fixture=V.controls(actual);save(out/'fresh-record-verification.json',enc(dict(status='PASS_NEW_FULL_EXECUTION_AND_ALL_FOUR_WHOLE_GOLDS',gold_reports=V.GOLD,controls=fixture,actual=current,terminal=terminal,source33_admitted=False)))
  after=[dict(path=str(q),physical=ph(q.lstat()),mode=stat.S_IMODE(q.stat().st_mode),**pin(read(q)))for q in inputs]
  assert before==after;save(out/'publication-inputs-after.json',enc(after))
  for row in mapping:
   q=restored/row['path'];assert filepin(q)=={k:row[k]for k in('bytes','sha256')}and ph(q.lstat())==row['new_physical']
  result=dict(schema='heptatorch.history-release-v2.portable-restoration.v1',status='PASS_COMPLETE_RESTORE_AND_FRESH_CONDITIONAL_PROOF',archive=index['archive'],raw_tar=index['raw_tar'],restored_files=len(mapping),restored_logical_bytes=sum(x['bytes']for x in mapping),all_bytes_modes_and_new_physical_identities_verified=True,publication_inputs_unchanged=True,restored_originals_unchanged_by_replay=True,whole_four_report_golds_equal=True,new_actual=terminal,old_v1_raw_custody_incomplete=True,old_v1_claim_requalified=False,caller_layout_premises_discharged=False,hold_release_imports_composed=False,global_memory_induction_complete=False,source33_admitted=False,whole_original35_qualified=False,default_runtime_promoted=False,native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-start)
  save(out/'report.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(out/'failure.json',enc(dict(status='FAIL_PORTABLE_HISTORY_V2_ATTEMPT',traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start,native_executed=False,source33_admitted=False)));raise
if __name__=='__main__':main()

