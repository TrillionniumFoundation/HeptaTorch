"""Restore every complete root-review record with fresh physical identity."""
import argparse,base64,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def need(c,m):
 if not c:raise ValueError(m)
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p,'ordinary stable source')
 b=p.read_bytes();need(phys(s)==phys(p.lstat()),'unchanged complete input');return b
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)==b,'whole restored bytes')
def inside(root,n):
 p=PurePosixPath(n);need(not p.is_absolute()and p.parts and all(x not in('..','.')for x in p.parts)and str(p)==n,'strict relative member');return root.joinpath(*p.parts)
def snapshot():
 return[dict(path=p.relative_to(P).as_posix(),physical=phys(p.lstat()),mode=stat.S_IMODE(p.lstat().st_mode),**pin(read(p)))for p in sorted(P.rglob('*'))if p.is_file()]
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated enabled assertions')
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.resolve()
 need(out!=P and P not in out.parents and out not in P.parents,'separate output')
 out.mkdir(parents=True,exist_ok=False);before=snapshot();put(out/'publication-before.json',enc(before));put(out/'executed-reader.py',read(Path(__file__).resolve()))
 raw_manifest=read(P/'originals-manifest.json');index=json.loads(read(P/'transport-index.json'));need(pin(raw_manifest)==index['manifest'],'complete manifest pin');manifest=json.loads(raw_manifest)
 packed=bytearray()
 for row in index['chunks']:
  b=read(inside(P,row['path']));need(pin(b)==row['encoded']and b.endswith(b'\n')and b.count(b'\n')==1,'canonical complete part')
  r=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(r)+b'\n'==b and pin(r)==row['raw']and row['start']==len(packed),'exact ordered raw part');packed.extend(r)
 need(pin(packed)==index['compressed'],'complete compressed archive');tarbytes=lzma.decompress(packed);need(pin(tarbytes)==index['tar'],'complete tar')
 expected={r['path']:r for r in manifest['files']};need(len(expected)==len(manifest['files']),'unique originals');restored=[]
 with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:')as tar:
  members=tar.getmembers();need([m.name for m in members]==sorted(expected),'complete exact member population')
  for m in members:
   row=expected[m.name];need(m.isfile()and not m.linkname and m.mode==row['mode']and m.size==row['bytes'],'ordinary full-mode member')
   b=tar.extractfile(m).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'complete original bytes')
   dest=inside(out/'originals',m.name);put(dest,b,m.mode);s=dest.lstat();need(phys(s)!=row['source_physical'],'new physical record identity')
   restored.append(dict(path=m.name,physical=phys(s),mode=stat.S_IMODE(s.st_mode),**pin(read(dest))))
 need(sum(r['bytes']for r in restored)==manifest['total_bytes'],'all original bytes restored');put(out/'restored-records.json',enc(restored))
 after=snapshot();put(out/'publication-after.json',enc(after));need(before==after,'all public inputs physically unchanged')
 report=dict(status='PASS_COMPLETE_ROOT_REVIEW_RECORD_RESTORATION',files=len(restored),original_bytes=manifest['total_bytes'],compressed=pin(packed),all_full_bytes_and_modes_checked=True,all_public_inputs_physically_unchanged=True,old_physical_ledgers_reused=False,proofs_reexecuted_by_this_reader=False,source33_admitted=False,default_promoted=False)
 put(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

