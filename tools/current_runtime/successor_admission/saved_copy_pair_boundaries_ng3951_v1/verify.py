"""Restore all saved-copy attempts and replay the exact final Primary source."""
import argparse,base64,hashlib,io,json,lzma,os,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p;b=p.read_bytes();assert phys(p)==[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns];return b
def safe(n):
 p=PurePosixPath(n);assert type(n)is str and p.as_posix()==n and p.parts and not p.is_absolute()and '..'not in p.parts and '\\'not in n;return p
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def snap(paths):return[dict(path=str(p),physical=phys(p),mode=stat.S_IMODE(p.lstat().st_mode),**pin(read(p)))for p in paths]
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');args=a.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 O=args.output.absolute();assert O.resolve()==O and not O.is_relative_to(P);O.mkdir(parents=True,exist_ok=False);at=time.monotonic()
 public=sorted(p for p in P.rglob('*')if p.is_file());before=snap(public);put(O/'public-before.json',enc(before))
 try:
  config=json.loads(read(P/'container.json'));assert config['schema']=='heptatorch.saved-copy-complete-container.v1'
  assert{r['path']for r in config['parts']}=={p.relative_to(P).as_posix()for p in(P/'parts').glob('*.b64')}
  pieces=[]
  for i,row in enumerate(config['parts']):
   assert row['path']=='parts/%04d.b64'%i;b=read(P/safe(row['path']));assert pin(b)==row['encoded']and b.endswith(b'\n')and b.count(b'\n')==1
   raw=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(raw)+b'\n'==b and pin(raw)==row['decoded'];pieces.append(raw)
  packed=b''.join(pieces);assert pin(packed)==config['archive'];del pieces
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);rawtar=decoder.decompress(packed)
  assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(rawtar)==config['raw_tar']
  put(O/'complete-originals.tar.xz',packed);del packed,decoder
  index=None;restored=[];seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(rawtar),mode='r:')as tar:
   for m in tar:
    assert m.isfile()and not m.linkname and m.mode==420;b=tar.extractfile(m).read()
    if index is None:
     assert m.name=='index.json'and pin(b)==config['index'];index=json.loads(b);put(O/'index.json',b)
     assert index['schema']=='heptatorch.complete-saved-copy-originals.v1'
     assert len(index['members'])==config['members']and index['logical_bytes']==config['logical_bytes']
     names=[r['path']for r in index['members']];assert len(names)==len(set(names));objects={}
     for row in index['members']:
      safe(row['path']);assert type(row['mode'])is int and 0<=row['mode']<=511;objects.setdefault(row['sha256'],[]).append(row)
     assert len(objects)==config['unique_objects'];continue
    assert m.name.startswith('objects/');key=m.name[8:];assert key in objects and key not in seen and pin(b)['sha256']==key;seen.add(key)
    for row in objects[key]:
     assert pin(b)=={k:row[k]for k in('bytes','sha256')};p=O/'originals'/safe(row['path']);put(p,b,row['mode']);total+=len(b)
     restored.append(dict(path=row['path'],mode=row['mode'],physical=phys(p),**pin(b)))
  del rawtar,b
  assert index is not None and seen==set(objects)and total==config['logical_bytes']and len(restored)==config['members']
  put(O/'restored-inputs.json',enc(restored))
  registered=[]
  for reg in index['registered_inputs']:
   ledger=json.loads(read(O/'originals'/safe(reg['ledger'])));row=ledger[reg['index']];assert row==reg['original_input']
   mode=row.get('mode',stat.S_IMODE(row['physical'][2]));assert mode==reg['mode']
   assert reg['complete_archived_copies']
   for name in reg['complete_archived_copies']:
    p=O/'originals'/safe(name);assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(p.lstat().st_mode)==mode
   registered.append(dict(ledger=reg['ledger'],index=reg['index'],complete_archived_copies=reg['complete_archived_copies'],original_physical_not_recreated=True))
  assert len(registered)==335==config['registered_inputs'];put(O/'complete-input-registration-check.json',enc(registered))
  R=O/'originals/root'
  for p in sorted((P/'source').glob('*.py')):assert read(p)==read(R/'source'/p.name)
  assert read(P/'run.py')==read(R/'run.py')
  inverse=json.loads(read(O/'originals/projector/ssa-extension-inverse.json'));extended=read(R/'source/ssa_paths.py');original=read(O/'originals/projector/ssa_paths.original.py')
  assert pin(extended)==inverse['whole_extended']and pin(original)==inverse['whole_original'];result=extended
  for old,new in reversed(inverse['edits']):
   old=old.encode();new=new.encode();assert result.count(new)==1;result=result.replace(new,old,1)
  assert result==original;put(O/'whole-projector-inverse.json',enc(dict(status='PASS_ALL_FOUR_EXACT_SOURCE_INVERSE_EDITS',original_guard_changed=False,max_states=200000,max_steps=12000)))
  old=R/'loop-full-v2';producer=json.loads(read(old/'report.json'));terminal=json.loads(read(R/'loop-full-v2-control/terminal.json'))
  assert producer['proof']==index['original_complete_proof']and producer['controls']['proof']==index['original_complete_controls']
  assert producer['source_inputs']==49 and producer['controls']['count']==16 and terminal['exit_code']==0 and not terminal['timed_out']and terminal['stderr']['bytes']==0
  assert read(old/'inputs-before.json')==read(old/'inputs-after.json')
  for name,key in[('proof.json','original_complete_proof'),('controls/proof.json','original_complete_controls')]:assert pin(read(old/name))==index[key]
  dead=json.loads(read(R/'loop-full-v1-control/terminal.json'));assert dead['exit_code']==-9 and not dead['timed_out']
  replay=None;comparisons=[];mapping=None
  if args.replay:
   command=[sys.executable,'-I','-S','-B',str(R/'run.py'),'--output',str(O/'replay'),'--phase','full']
   put(O/'replay-request.json',enc(dict(argv=command,cwd='/',timeout_seconds=300)));started=time.monotonic();expired=False
   with(O/'replay.stdout').open('xb')as so,(O/'replay.stderr').open('xb')as se:
    proc=subprocess.Popen(command,cwd='/',stdout=so,stderr=se,start_new_session=True)
    try:code=proc.wait(timeout=300)
    except subprocess.TimeoutExpired:expired=True;os.killpg(proc.pid,signal.SIGKILL);code=proc.wait()
    so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
   replay=dict(exit_code=code,timed_out=expired,elapsed_seconds=time.monotonic()-started,stdout=pin(read(O/'replay.stdout')),stderr=pin(read(O/'replay.stderr')),stdout_EOF=True,stderr_EOF=True)
   put(O/'replay-terminal.json',enc(replay));assert code==0 and not expired and replay['stderr']['bytes']==0
   new=O/'replay'
   for name,key in[('proof.json','original_complete_proof'),('controls/proof.json','original_complete_controls')]:
    current=read(new/name);assert current==read(old/name)and pin(current)==index[key];comparisons.append(dict(path=name,**pin(current)))
   rawold=read(old/'controls/raw-observations.json');rawnew=read(new/'controls/raw-observations.json')
   previous=b'/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/owner-descriptor-loop-pairs-v1';current=str(R).encode()
   assert rawold.replace(previous,current)==rawnew;mapping=dict(original=pin(rawold),actual=pin(rawnew),old_prefix=previous.decode(),new_prefix=current.decode(),substitutions=rawold.count(previous),whole_bytes_identical=rawold==rawnew,exact_fixed_prefix_only=True)
   put(O/'complete-raw-path-comparison.json',enc(mapping))
   actual=json.loads(read(new/'report.json'));assert actual['status']==producer['status']and actual['phase']=='full'and actual['controls']['count']==16 and actual['source_inputs']==49
   assert json.loads(read(O/'replay.stdout'))==actual and read(new/'inputs-before.json')==read(new/'inputs-after.json')
  for row in restored:
   p=O/'originals'/safe(row['path']);assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and phys(p)==row['physical']
  after=snap(public);put(O/'public-after.json',enc(after));assert before==after
  result=dict(status='PASS_COMPLETE_SAVED_COPY_ORIGINALS_AND_UNCHANGED_REPLAY'if args.replay else'PASS_COMPLETE_SAVED_COPY_ORIGINALS',members=len(restored),logical_bytes=total,registered_inputs=335,archive=config['archive'],single_crc64_xz=True,all_public_and_restored_physical_identities_unchanged=True,replay=replay,whole_outputs=comparisons,raw_path_comparison=mapping,elapsed_seconds=time.monotonic()-at,source33_admitted=False,native_executed=False,global_owner_induction=False,default_promoted=False)
  put(O/'report.json',enc(result));print(json.dumps(result,sort_keys=True))
 except BaseException:
  put(O/'failure.json',enc(dict(traceback=traceback.format_exc(),source33_admitted=False)));raise
if __name__=='__main__':main()

