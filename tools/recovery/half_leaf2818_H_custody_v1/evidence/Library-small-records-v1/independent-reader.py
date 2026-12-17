from pathlib import Path
import gzip,hashlib,json,os,stat,tarfile
ROOT=Path('/workspace/scratch/d5c0a953b5f8/half2818-H-custody-transfer-v1')
D=ROOT/'Library-independent-v1'
ITEMS=[('HeptaTorch_HalfLeaf2818_H_CompleteOriginalReadbackRecords_20261216.tar.gz',349170,'499175c9eef799975000c450197a5db5fc43fcd3e42bf66d691c8feba561d550','libfile_fde3_f-5e158aaab5b88191b2d2f17fe5c58bfb_8da960a3c0b48191a74898256d846263','file_000000003ca48212a872d076c636f53f'),('HeptaTorch_HalfLeaf2818_H_OriginalReadbackRecords_Verification_20261216.json',2449,'c05dd88d09420157d3d9337441e6ada85598f29148743f6050fdaa153108e8d8','libfile_fde3_f-e34e4b85f1e8819185ca43410a8b3fe9_8da960a3c0b48191a74898256d846263','file_00000000c29c8212800ca372435718c5')]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1<<20):h.update(b)
 return h.hexdigest()
def ident(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return dict(bytes=s.st_size,sha256=sha(p),mode=stat.S_IMODE(s.st_mode),dev=s.st_dev,ino=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,xattrs={k:os.getxattr(p,k).decode() for k in os.listxattr(p)})
before={};files=[]
for name,size,digest,lid,fid in ITEMS:
 p=D/name;old=ROOT/name;q=ident(p);before[name]=q
 assert q['bytes']==size and q['sha256']==digest and old.stat().st_size==size and sha(old)==digest
 assert p.read_bytes()==old.read_bytes()
 assert q['xattrs']['user.library-file-id']==lid and q['xattrs']['user.library-file-version']=='0'
 files.append(dict(name=name,path=str(p),library_file_id=lid,file_id=fid,version=0,complete_identity=q))
verification=json.loads((D/ITEMS[1][0]).read_bytes());expected={x['member']:x for x in verification['files']}
assert len(expected)==5
archive=D/ITEMS[0][0];seen=[]
with tarfile.open(archive,'r|gz') as t:
 for m in t:
  assert m.name in expected and m.name not in seen and m.isfile() and not m.issym() and not m.islnk()
  pin=expected[m.name];assert m.mode==pin['mode'] and m.size==pin['bytes']
  f=t.extractfile(m);h=hashlib.sha256();n=0
  while b:=f.read(1<<20):h.update(b);n+=len(b)
  assert n==pin['bytes'] and h.hexdigest()==pin['sha256']
  old=ROOT/'original-records'/m.name;assert old.stat().st_size==n and sha(old)==h.hexdigest()
  seen.append(m.name)
assert set(seen)==set(expected)
decoded=0
with gzip.open(archive,'rb') as f:
 while b:=f.read(1<<20):decoded+=len(b)
after={name:ident(D/name) for name,*_ in ITEMS};assert before==after
report=dict(schema='heptatorch.half2818.original-small-records.Library-independent.v1',status='PASS_TWO_ACTUAL_LIBRARY_OBJECTS_AND_ALL_FIVE_ORIGINAL_RECORDS',complete_original_members=5,complete_gzip_crc_eof=True,decoded_pax_bytes=decoded,files=files,members=verification['files'],before_after_identical=True,large_XZ_archive_complete_on_Primary=False,large_XZ_archive_Library_saved=False,original_Primary_raw_restored=False,native_Torch_executed=False,source_native_predicates_modified=False)
out=D/'complete-readback.json';raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with out.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
os.chmod(out,0o600)
print(json.dumps(dict(status=report['status'],path=str(out),bytes=len(raw),sha256=sha(out),members=len(seen))))
