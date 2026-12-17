import hashlib,json,os,stat,struct,zipfile
from pathlib import Path,PurePosixPath
R=Path('/workspace/scratch/c10d27f434b9/heptatorch-root-v8')
P=R/'HeptaTorch_Constructor_Whole_Inverses_CompleteOriginals_v1.zip'
def need(ok,why):
 if not ok:raise AssertionError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
receipt=json.loads((R/'constructor-whole-library-create.json').read_bytes())['structuredContent']
need(receipt['status']=='succeeded' and receipt['file_size_bytes']==612275,'actual Library create')
for x in receipt['xattrs']:os.setxattr(P,x['name'],x['value'].encode())
os.setxattr(P,'user.library-file-id',receipt['library_file_id'].encode())
before=P.stat();raw=P.read_bytes()
need(len(raw)==612275 and sha(raw)=='de0734bd60487a06d45ca28e87ca562d660360ce38179c5f9cb1e3ad0fdb1b55','whole post-Library archive')
checked={}
with zipfile.ZipFile(P) as z:
 mr=z.read('manifest.json');need(len(mr)==16421 and sha(mr)=='44bdce98125d1528ece71b894d2007eb3838ea2112ec1ca83bb0499662486d9c','whole original manifest')
 manifest=json.loads(mr);need(manifest['original_files']==40 and manifest['complete_bytes']==2853506,'entire original census')
 for m in z.infolist():
  n=m.filename;p=PurePosixPath(n);mode=m.external_attr>>16
  need(str(p)==n and not p.is_absolute() and '..' not in p.parts and n not in checked and stat.S_ISREG(mode),'unique regular original')
  data=z.read(m);a=dict(bytes=len(data),sha256=sha(data),mode=stat.S_IMODE(mode))
  expected=dict(bytes=len(mr),sha256=sha(mr),mode=0o644) if n=='manifest.json' else {k:manifest['files'][n][k] for k in a}
  need(a==expected and len(data)==m.file_size,'all original SHA mode CRC EOF');checked[n]=a
 need(set(checked)==set(manifest['files'])|{'manifest.json'},'exact original namespace')
q=raw.rfind(b'PK\x05\x06');need(q>=0 and q+22<=len(raw),'ZIP EOCD');e=struct.unpack_from('<4s4H2LH',raw,q);need(q+22+e[-1]==len(raw),'exact ZIP EOF')
after=P.stat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
need(all(getattr(before,k)==getattr(after,k) for k in fields) and P.read_bytes()==raw,'whole post-read physical stability')
attrs={k:os.getxattr(P,k).decode() for k in ['user.library-file-id','user.library-file-version']}
need(attrs=={'user.library-file-id':receipt['library_file_id'],'user.library-file-version':'0'},'returned Library metadata')
report=dict(schema='heptatorch.constructor-whole-inverse.library-full-read.v1',status='PASS_ALL_41_MEMBERS_AFTER_LIBRARY_CREATE',
 archive=dict(bytes=len(raw),sha256=sha(raw),physical={k:getattr(after,k) for k in fields}),members=checked,
 original_files=40,original_bytes=2853506,manifest=dict(bytes=len(mr),sha256=sha(mr)),xattrs=attrs,
 library_file_id=receipt['library_file_id'],file_id=receipt['file_id'],all_SHA_mode_CRC_EOF=True,new_native_executions=0)
(R/'constructor-whole-library-postread.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='members'},sort_keys=True))
