"""Restore every complete capacity-to-slot original and replay the frozen theorem."""
import argparse,base64,hashlib,io,json,lzma,os,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p
 b=p.read_bytes();assert phys(s)==phys(p.lstat());return b
def safe(n):
 p=PurePosixPath(n);assert type(n)is str and p.as_posix()==n and p.parts and not p.is_absolute()and '..'not in p.parts and '\\'not in n;return p
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def snapshot(paths):return[dict(path=str(p),physical=phys(p.lstat()),**pin(read(p)))for p in paths]
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');args=a.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 O=args.output.absolute();assert O.resolve()==O and not O.is_relative_to(P);O.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 inputs=sorted(p for p in P.rglob('*')if p.is_file());before=snapshot(inputs);save(O/'publication-before.json',enc(before))
 try:
  config=json.loads(read(P/'container.json'));assert config['schema']=='heptatorch.capacity-slot-birth-complete-container.v1'
  chunks=[];assert{r['path']for r in config['parts']}=={p.relative_to(P).as_posix()for p in(P/'parts').glob('*.b64')}
  for i,row in enumerate(config['parts']):
   assert row['path']=='parts/%04d.b64'%i
   b=read(P/safe(row['path']));assert pin(b)==row['encoded']and b.endswith(b'\n')and b.count(b'\n')==1
   c=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(c)+b'\n'==b and pin(c)==row['decoded'];chunks.append(c)
  compressed=b''.join(chunks);assert pin(compressed)==config['archive']
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);raw=decoder.decompress(compressed)
  assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==config['raw_tar']
  save(O/'complete-originals.tar.xz',compressed);seen=set();index=None;restored=[];total=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
   for m in t:
    assert m.isfile()and not m.linkname and m.mode==420;b=t.extractfile(m).read()
    if index is None:
     assert m.name=='index.json'and pin(b)==config['index'];index=json.loads(b);save(O/'index.json',b)
     assert index['schema']=='heptatorch.complete-capacity-slot-birth-originals.v1'
     assert len(index['members'])==config['members']and index['logical_bytes']==config['logical_bytes']
     names=[r['path']for r in index['members']];assert len(names)==len(set(names));objects={}
     for row in index['members']:
      safe(row['path']);assert type(row['mode'])is int and 0<=row['mode']<=511;objects.setdefault(row['sha256'],[]).append(row)
     assert len(objects)==config['unique_objects'];continue
    assert m.name.startswith('objects/');key=m.name[8:];assert key in objects and key not in seen and pin(b)['sha256']==key;seen.add(key)
    for row in objects[key]:
     assert pin(b)=={k:row[k]for k in('bytes','sha256')};f=O/'originals'/safe(row['path']);save(f,b,row['mode'])
     restored.append(dict(path=row['path'],mode=row['mode'],physical=phys(f.lstat()),**pin(b)));total+=len(b)
  assert index is not None and seen==set(objects)and total==config['logical_bytes']and len(restored)==config['members']
  save(O/'restored-inputs.json',enc(restored))
  for p in sorted((P/'source').glob('*.py')):assert read(p)==read(O/'originals/root/source'/p.name)
  assert read(P/'run.py')==read(O/'originals/root/run.py')
  for n in('ssa_paths.original.py','ssa-extension-inverse.json'):assert read(P/'projector'/n)==read(O/'originals/projector'/n)
  inverse=json.loads(read(P/'projector/ssa-extension-inverse.json'));extended=read(P/'source/ssa_paths.py');original=read(P/'projector/ssa_paths.original.py')
  assert pin(extended)==inverse['whole_extended']and pin(original)==inverse['whole_original']
  restored_source=extended
  for old,new in reversed(inverse['edits']):
   old=old.encode();new=new.encode();assert restored_source.count(new)==1;restored_source=restored_source.replace(new,old,1)
  assert restored_source==original
  save(O/'whole-projector-inverse.json',enc(dict(status='PASS_ALL_FOUR_WHOLE_SOURCE_INVERSE_EDITS',extended=pin(extended),original=pin(original),max_states=200000,max_steps=12000,original_guard_changed=False)))
  peer=json.loads(read(O/'originals/peer/independent-review.json'));producer=json.loads(read(O/'originals/root/capacity-proof-v1/report.json'))
  assert peer['proof']==producer['proof']==index['original_complete_proof']and peer['controls']==producer['controls']['proof']==index['original_complete_controls']
  for name,key in [('proof.json','original_complete_proof'),('controls/proof.json','original_complete_controls')]:
   old=read(O/'originals/root/capacity-proof-v1'/name);other=read(O/'originals/peer/process-v1/actual'/name)
   assert old==other and pin(old)==index[key]
  assert read(O/'originals/root/capacity-proof-v1/inputs-before.json')==read(O/'originals/root/capacity-proof-v1/inputs-after.json')
  assert read(O/'originals/peer/process-v1/actual/inputs-before.json')==read(O/'originals/peer/process-v1/actual/inputs-after.json')
  term=None;reproduced=[]
  if args.replay:
   argv=[sys.executable,'-I','-S','-B',str(O/'originals/root/run.py'),'--output',str(O/'replay'),'--phase','full']
   save(O/'replay-request.json',enc(dict(argv=argv,cwd='/',timeout_seconds=300,new_physical_identity=True,native_executed=False)))
   at=time.monotonic();timeout=False
   with(O/'replay.stdout').open('xb')as so,(O/'replay.stderr').open('xb')as se:
    child=subprocess.Popen(argv,cwd='/',stdout=so,stderr=se,start_new_session=True)
    try:code=child.wait(timeout=300)
    except subprocess.TimeoutExpired:timeout=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
   term=dict(exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-at,stdout=pin(read(O/'replay.stdout')),stderr=pin(read(O/'replay.stderr')),stdout_EOF=True,stderr_EOF=True)
   save(O/'replay-terminal.json',enc(term));assert code==0 and not timeout and term['stderr']['bytes']==0
   for name,key in [('proof.json','original_complete_proof'),('controls/proof.json','original_complete_controls')]:
    actual=read(O/'replay'/name);old=read(O/'originals/root/capacity-proof-v1'/name);assert actual==old and pin(actual)==index[key];reproduced.append(dict(path=name,**pin(actual)))
   actual=json.loads(read(O/'replay/report.json'));assert actual['status']=='PASS_CONDITIONAL_CAPACITY_TO_ZEROED_SLOT_BIRTH'and actual['phase']=='full'
   assert actual['controls']['complete_typed_capacity_controls']==12 and actual['controls']['complete_typed_slot_controls']==22 and actual['controls']['effect_controls']==2
   assert json.loads(read(O/'replay.stdout'))==actual and read(O/'replay/inputs-before.json')==read(O/'replay/inputs-after.json')
  for row in restored:
   p=O/'originals'/safe(row['path']);assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and phys(p.lstat())==row['physical']
  after=snapshot(inputs);save(O/'publication-after.json',enc(after));assert before==after
  report=dict(status='PASS_COMPLETE_CAPACITY_SLOT_ORIGINALS_AND_UNCHANGED_REPLAY'if args.replay else'PASS_COMPLETE_CAPACITY_SLOT_ORIGINALS',
   original_members=len(restored),logical_bytes=total,unique_objects=len(objects),archive=config['archive'],single_crc64_xz=True,
   all_publication_inputs_physically_unchanged=True,all_restored_originals_physically_unchanged=True,
   replay=term,complete_outputs=reproduced,native_executed=False,source33_admitted=False,global_owner_induction=False,
   whole_original35_qualified=False,default_runtime_promoted=False,elapsed_seconds=time.monotonic()-start)
  save(O/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(O/'failure.json',enc(dict(status='FAIL_CAPACITY_SLOT_PACKET_RESTORE_ATTEMPT',traceback=traceback.format_exc(),source33_admitted=False)));raise
if __name__=='__main__':main()

