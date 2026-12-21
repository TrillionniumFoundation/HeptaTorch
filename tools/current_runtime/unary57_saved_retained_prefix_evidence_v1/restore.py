"""Restore every captured original from the complete CAS archive, with new identities."""
import argparse,base64,hashlib,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def regular(path):
 s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;return s
def identity(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def safe(name):
 p=PurePosixPath(name);assert name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts and str(p)==name;return p.parts
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--verify',action='store_true');a=p.parse_args()
 O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 index=json.loads((ROOT/'transport-manifest.json').read_bytes());expected=index['archive'];parts=index['parts']
 assert expected['archive_bytes']==12330800 and expected['archive_sha256']=='9be83dc1979860a68e2d833ecf2d8b86221501ae1eb2bbf2649b50e6d55b29c2'
 archive=O/'originals-cas.tar.xz';total=0;h=hashlib.sha256();part_names=set()
 with archive.open('xb')as f:
  for row in parts:
   assert row['path']not in part_names;part_names.add(row['path']);q=ROOT.joinpath(*safe(row['path']));before=identity(regular(q));text=q.read_bytes()
   assert identity(q.lstat())==before and text.endswith(b'\n')and len(text)==row['text_bytes']and sha(text)==row['text_sha256']
   b=base64.b64decode(text[:-1],validate=True);assert len(b)==row['bytes']and sha(b)==row['sha256'];f.write(b);h.update(b);total+=len(b)
 assert len(parts)==257 and total==expected['archive_bytes']and h.hexdigest()==expected['archive_sha256']
 cas=O/'cas';cas.mkdir();seen=set();manifest=None;chunks=None
 class Reader:
  def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
  def read(self,n=-1):
   b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
 with lzma.open(archive,'rb')as compressed:
  reader=Reader(compressed)
  with tarfile.open(fileobj=reader,mode='r|')as tar:
   for member in tar:
    assert member.isfile()and member.name not in seen;seen.add(member.name);safe(member.name)
    if member.name=='manifest.json':
     assert manifest is None and len(seen)==1 and member.size==expected['manifest_bytes'];raw=tar.extractfile(member).read();assert sha(raw)==expected['manifest_sha256']
     (O/'archive-manifest.json').write_bytes(raw);manifest=json.loads(raw)
     assert manifest['schema']=='heptatorch.unary57.complete-originals.cas.v1'and manifest['chunk_bytes']==65536
     chunks={r['sha256']:r['bytes']for r in manifest['chunks']};assert len(chunks)==len(manifest['chunks'])==expected['unique_chunks']
    else:
     assert manifest is not None and member.name.startswith('chunks/');c=member.name[7:];assert len(c)==64 and all(x in'0123456789abcdef'for x in c)and c in chunks
     assert member.size==chunks[c]and 0<member.size<=65536;b=tar.extractfile(member).read();assert len(b)==chunks[c]and sha(b)==c
     with(cas/c).open('xb')as f:f.write(b)
  while reader.read(1048576):pass
  assert reader.n==expected['raw_tar_bytes']and reader.h.hexdigest()==expected['raw_tar_sha256']
 assert seen=={'manifest.json'}|{'chunks/'+c for c in chunks}
 assert sum(chunks.values())==expected['unique_chunk_bytes']
 destination=O/'originals';destination.mkdir();restored=[];file_names=set();used=set();total=0
 for row in manifest['files']:
  assert row['path']not in file_names;file_names.add(row['path']);q=destination.joinpath(*safe(row['path']));q.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
  with q.open('xb')as f:
   for c in row['chunks']:
    assert c in chunks;used.add(c);b=(cas/c).read_bytes();assert len(b)==chunks[c]and sha(b)==c;f.write(b);h.update(b);n+=len(b)
  assert n==row['bytes']and h.hexdigest()==row['sha256']and 0<=row['mode']<=0o777;os.chmod(q,row['mode']);s=regular(q)
  assert stat.S_IMODE(s.st_mode)==row['mode'];restored.append(dict(path=row['path'],bytes=n,sha256=h.hexdigest(),mode=row['mode'],physical=identity(s)));total+=n
 assert used==set(chunks)and len(restored)==expected['logical_files']==7038 and total==expected['logical_bytes']==344895164
 assert {str(q.relative_to(destination))for q in destination.rglob('*')if q.is_file()}==file_names
 for row in sorted(manifest['directories'],key=lambda r:len(safe(r['path'])),reverse=True):
  q=destination.joinpath(*safe(row['path']));q.mkdir(parents=True,exist_ok=True);assert 0<=row['mode']<=0o777;os.chmod(q,row['mode'])
 (O/'restored-identities.json').write_text(json.dumps(restored,sort_keys=True,indent=2)+'\n')
 report=dict(status='PASS_COMPLETE_7038_ORIGINAL_RESTORATION',files=len(restored),bytes=total,unique_chunks=len(chunks),all_bytes_and_modes_verified=True,xz_crc_and_eof_verified=True,raw_tar_sha256=reader.h.hexdigest(),restored_physical_qualification_transferred=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start)
 (O/'restore-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True),flush=True)
 if a.verify:
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'verify_all.py'),'--originals',str(destination),'--output',str(O/'verified')]
  (O/'verification-request.json').write_text(json.dumps(dict(argv=argv,timeout_seconds=1200),sort_keys=True,indent=2)+'\n');t=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
  (O/'verification-stdout.bin').write_bytes(p.stdout);(O/'verification-stderr.bin').write_bytes(p.stderr);term=dict(exit_code=p.returncode,elapsed_seconds=time.monotonic()-t,stdout_eof=True,stderr_eof=True,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr))
  (O/'verification-terminal.json').write_text(json.dumps(term,sort_keys=True,indent=2)+'\n');print(json.dumps(term,sort_keys=True),flush=True)
  if p.returncode:sys.stderr.buffer.write(p.stderr);return p.returncode
 return 0
if __name__=='__main__':raise SystemExit(main())
