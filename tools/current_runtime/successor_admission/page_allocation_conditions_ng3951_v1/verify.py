"""Restore every complete page-proof original and replay the unchanged source theorem."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(n):
 p=PurePosixPath(n);assert p.as_posix()==n and p.parts and not p.is_absolute()and '..'not in p.parts;return p
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b and p.stat().st_mode&511==mode
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');args=a.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 O=args.output.absolute();O.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 config=json.loads((P/'container.json').read_bytes());assert config['schema']=='heptatorch.page-allocation-complete-container.v1'
 chunks=[]
 for row in config['parts']:
  b=(P/safe(row['path'])).read_bytes();assert pin(b)==row['encoded']and b.endswith(b'\n')and b.count(b'\n')==1
  c=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(c)+b'\n'==b and pin(c)==row['decoded'];chunks.append(c)
 compressed=b''.join(chunks);assert pin(compressed)==config['archive']
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256<<20);raw=decoder.decompress(compressed)
 assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==config['raw_tar']
 save(O/'complete-originals.tar.xz',compressed);seen=set();index=None;restored=[];total=0
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  for m in t:
   assert m.isfile()and not m.linkname;b=t.extractfile(m).read()
   if index is None:
    assert m.name=='index.json'and pin(b)==config['index'];index=json.loads(b);save(O/'index.json',b)
    assert len(index['members'])==config['members']and index['logical_bytes']==config['logical_bytes']
    names=[r['path']for r in index['members']];assert len(names)==len(set(names))
    objects={}
    for row in index['members']:safe(row['path']);objects.setdefault(row['sha256'],[]).append(row)
    assert len(objects)==config['unique_objects'];continue
   assert m.name.startswith('objects/');key=m.name[8:];assert key in objects and key not in seen and pin(b)['sha256']==key;seen.add(key)
   for row in objects[key]:
    assert pin(b)=={k:row[k]for k in('bytes','sha256')};f=O/'originals'/safe(row['path']);save(f,b,row['mode']);st=f.lstat()
    assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
    restored.append(dict(path=row['path'],mode=row['mode'],physical=[st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns],**pin(b)));total+=len(b)
 assert index is not None and seen==set(objects)and total==config['logical_bytes']and len(restored)==config['members']
 save(O/'restored-inputs.json',enc(restored))
 for p in sorted((P/'source').glob('*.py')):assert p.read_bytes()==(O/'originals/root/source'/p.name).read_bytes()
 for n in('run.py','PROOF.md','ssa-extension-inverse.json'):assert(P/n).read_bytes()==(O/'originals/root'/n).read_bytes()
 term=None;reproduced=[]
 if args.replay:
  argv=[sys.executable,'-I','-S','-B',str(O/'originals/root/run.py'),'--output',str(O/'replay'),'--phase','full']
  save(O/'replay-request.json',enc(dict(argv=argv,cwd='/',timeout_seconds=300,new_physical_identity=True,native_executed=False)))
  at=time.monotonic()
  with(O/'replay.stdout').open('xb')as so,(O/'replay.stderr').open('xb')as se:
   p=subprocess.Popen(argv,cwd='/',stdout=so,stderr=se);code=p.wait(timeout=300);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
  term=dict(exit_code=code,elapsed_seconds=time.monotonic()-at,stdout=pin((O/'replay.stdout').read_bytes()),stderr=pin((O/'replay.stderr').read_bytes()),stdout_EOF=True,stderr_EOF=True)
  save(O/'replay-terminal.json',enc(term));assert code==0 and term['stderr']['bytes']==0
  for n,key in [('proof.json','original_complete_proof'),('controls/report.json','original_complete_controls')]:
   a=(O/'replay'/n).read_bytes();b=(O/'originals/root/development-compose-v2'/n).read_bytes()
   assert a==b and pin(a)==index[key];reproduced.append(dict(path=n,**pin(a)))
 report=dict(status='PASS_COMPLETE_PAGE_ORIGINALS_AND_UNCHANGED_REPLAY'if args.replay else'PASS_COMPLETE_PAGE_ORIGINALS',
  original_members=len(restored),logical_bytes=total,unique_objects=len(objects),archive=config['archive'],single_crc64_xz=True,replay=term,complete_outputs=reproduced,
  native_executed=False,source33_admitted=False,global_owner_induction=False,elapsed_seconds=time.monotonic()-start)
 save(O/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()

