#!/usr/bin/env python3
"""Retire only exact Library-backed SumNan2824 duplicate files after complete readback."""
import gzip,hashlib,json,os,shutil,stat,tarfile,zipfile
from pathlib import Path
BASE=Path('/workspace/scratch/c10d27f434b9')
CACHE=BASE/'sum-nan2824-v2'
RECOVERY=BASE/'recovery2822'
ZIP=RECOVERY/'HeptaTorch_SumNan2824_Cold_ExactRebuild_v2.zip'
TAR=RECOVERY/'HeptaTorch_SumNan2824_Cold_ExactRebuild_v2.tar.gz'
OUT=BASE/'native-cache-retirement-v4'
ZIP_PIN=dict(bytes=17494739,sha256='01cd0b2eeb8a84d814b7ab07ed44ed838008e2bd28de814e06ede0bef4980b96')
LIB='libfile_fde3_f-30d77851c630819182975024309ccda4_8da960a3c0b48191a74898256d846263'
def need(ok,message):
 if not ok:raise ValueError(message)
def digest(stream):
 h=hashlib.sha256();n=0
 while block:=stream.read(1<<20):h.update(block);n+=len(block)
 return dict(bytes=n,sha256=h.hexdigest())
def pin(path):
 a=path.stat()
 with path.open('rb')as f:r=digest(f)
 b=path.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode),'unchanged physical file')
 return r
def identity(path):
 s=path.lstat();r=dict(mode=s.st_mode&0o7777,dev=s.st_dev,ino=s.st_ino,mtime_ns=s.st_mtime_ns)
 if stat.S_ISREG(s.st_mode):r.update(type='file',**pin(path))
 elif stat.S_ISDIR(s.st_mode):r.update(type='directory')
 elif stat.S_ISLNK(s.st_mode):r.update(type='symlink',target=os.readlink(path))
 else:raise ValueError('unsupported local member')
 return r
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
OUT.mkdir(exist_ok=False)
receipt=json.loads((RECOVERY/'sum-nan2824-library-readback.json').read_bytes())
need(receipt['status']=='PASS_WHOLE_LIBRARY_FILE_READBACK'and receipt['library']['status']=='succeeded'
 and receipt['library']['library_file_id']==LIB and {k:receipt[k]for k in ZIP_PIN}==ZIP_PIN,'known complete Library identity')
need(pin(ZIP)==ZIP_PIN,'whole retained exact Library ZIP')
attrs={x:os.getxattr(ZIP,x).decode()for x in ['user.library-file-id','user.library-file-version']}
need(attrs=={'user.library-file-id':LIB,'user.library-file-version':'0'},'exact retained Library xattrs')
with zipfile.ZipFile(ZIP)as z:
 names=z.namelist();need(len(names)==len(set(names))==3,'all original three members')
 verification_name=next(n for n in names if n.endswith('.verification.json'))
 verification=json.loads(z.read(verification_name))
 need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'and verification['files']==265
 and verification['entries']==296 and verification['original_bytes']==105707860
 and verification['root']==str(CACHE)and not verification['exclusions'],'entire original archive scope')
 archive_name=next(n for n in names if n.endswith('.tar.gz'))
 manifest_name=archive_name+'.manifest.jsonl.gz'
 for name,key in [(archive_name,'archive'),(manifest_name,'manifest')]:
  with z.open(name)as f:got=digest(f)
  need(got=={k:verification[key][k]for k in ['bytes','sha256']},'complete compressed original member '+name)
 with z.open(manifest_name)as f:
  with gzip.GzipFile(fileobj=f)as g:manifest_bytes=g.read()
 rows=[json.loads(line)for line in manifest_bytes.splitlines()]
 manifest={row['path']:row for row in rows}
 need(len(manifest)==len(rows)==296,'whole original 296-member manifest')
 all_paths={'.':CACHE}
 for p in CACHE.rglob('*'):all_paths[str(p.relative_to(CACHE))]=p
 need(set(all_paths)==set(manifest),'complete exact local extraction population')
 before={name:identity(p)for name,p in sorted(all_paths.items())}
 for name,expected in manifest.items():
  need({k:before[name][k]for k in expected if k!='path'}=={k:v for k,v in expected.items()if k!='path'},'every local original byte/mode/link '+name)
 observed=[]
 with z.open(archive_name)as compressed:
  with gzip.GzipFile(fileobj=compressed)as raw:
   with tarfile.open(fileobj=raw,mode='r|')as t:
    for m in t:
     need(m.name in manifest and m.name not in observed,'each exact archive member once')
     row=dict(path=m.name,mode=m.mode)
     if m.isdir():row['type']='directory'
     elif m.issym():row.update(type='symlink',target=m.linkname)
     elif m.isfile():
      f=t.extractfile(m);need(f is not None,'complete regular member');row.update(type='file',**digest(f))
     else:raise ValueError('unsupported original member')
     need(row==manifest[m.name],'every original tar byte/mode/link '+m.name);observed.append(m.name)
   while tail:=raw.read(1<<20):need(not any(tail),'only original terminal tar padding')
 need(set(observed)==set(manifest),'all original tar members and gzip EOF')
 need(pin(TAR)=={k:verification['archive'][k]for k in ['bytes','sha256']},'whole standalone compressed duplicate')
 need(z.testzip()is None,'all complete ZIP member CRCs')
after={name:identity(p)for name,p in sorted(all_paths.items())}
need(before==after and pin(ZIP)==ZIP_PIN,'all physical originals stable through complete verification')
free_before=shutil.disk_usage(BASE).free
proof=dict(status='PASS_COMPLETE_LIBRARY_2824_CACHE_READBACK_BEFORE_RETIREMENT',library=receipt['library'],
 exact_zip=ZIP_PIN,xattrs=attrs,all296_members_read=True,files=265,original_bytes=105707860,
 all_original_bytes_modes_links_and_CRC_EOF_verified=True,physical_before=before,physical_after=after,
 retirement_paths=[str(CACHE),str(TAR),str(ZIP)],untouched_new_cold52668=True,untouched_all_numerical_population_outputs=True)
save(OUT/'before-retirement.json',proof)
shutil.rmtree(CACHE)
TAR.unlink()
ZIP.unlink()
need(not CACHE.exists()and not TAR.exists()and not ZIP.exists(),'only exact backed-up duplicates retired')
save(OUT/'retirement.json',dict(status='PASS_RETIRE_LIBRARY_BACKED_DUPLICATE_2824_CACHE_ONLY',
 library_file_id=LIB,files_retired=267,bytes_retired=105707860+17484622+17494739,
 free_before=free_before,free_after=shutil.disk_usage(BASE).free,
 original_library_file_unchanged=True,new_cold52668_or_numeric_outputs_removed=False))
print((OUT/'retirement.json').read_text(),flush=True)
