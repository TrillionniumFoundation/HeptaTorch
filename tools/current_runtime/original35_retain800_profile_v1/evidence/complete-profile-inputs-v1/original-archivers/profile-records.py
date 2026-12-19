"""Archive every profile execution record and frozen controller, with external materialized sources explicit."""
import gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-original35-retain800-full-profile-H-v2')
OUT=Path('/tmp/HeptaTorch-original35-retain800-profile-records-archive-H-v1')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(p):
 s=p.lstat();return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 a=ident(p);assert p.resolve(strict=True)==p and stat.S_ISREG(a[2])and a[3]==1;b=p.read_bytes();assert ident(p)==a and len(b)==a[4];return b,a
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def main():
 OUT.mkdir(exist_ok=False)
 report_raw,_=read(ROOT/'actual-v1/report.json');assert pin(report_raw)==dict(bytes=7206,sha256='07f906bab2d1ccfbc3b6d42a0eed0f67df2e9f7ace53824c5f2258f2eb508e25')
 report=json.loads(report_raw);assert report['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_COPY_AND_ACTUAL_CURRENT_PROFILE_ONLY'
 rows={}
 for directory,dirs,files in os.walk(ROOT):
  parent=Path(directory)
  if parent==ROOT/'actual-v1':dirs[:]=[n for n in dirs if n!='repository']
  for name in files:
   path=parent/name;b,a=read(path);rows[path.relative_to(ROOT).as_posix()]=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a[2]),source=str(path),physical_identity=a)
 expected={'actual-v1/profile/admission.json':report['complete_admission'],'actual-v1/profile/profile.json':report['complete_profile'],'actual-v1/original-source-copy-ledger.json':report['original_source_copy_ledger'],'actual-v1/fresh-index-names.bin':report['fresh_Git_index_names'],'actual-v1/inputs/original-materialized-files.json':report['original_catalog']}
 for name,want in expected.items():assert{k:rows[name][k]for k in('bytes','sha256')}==want
 index=dict(schema='heptatorch.original35.complete-profile-execution-records-archive.v1',source_root=str(ROOT),files=rows,file_count=len(rows),payload_bytes=sum(r['bytes']for r in rows.values()),materialized_repository_files_external=3349,materialized_repository=str(ROOT/'actual-v1/repository'),original_repository_files=3310,original_repository_catalog_sha256=report['original_catalog']['sha256'],complete_current_profile_files=40,full_validation_inventory_pending_original_preparation=True,native_execution=False,Torch_execution=False,numerical_qualification_transferred=False)
 (OUT/'index.json').write_bytes(enc(index));archive=OUT/'complete-profile-records.tar.gz'
 with archive.open('xb')as f,gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0,compresslevel=6)as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT)as tar:
  for name,row in sorted(rows.items()):
   b,a=read(Path(row['source']));assert a==tuple(row['physical_identity'])and pin(b)=={k:row[k]for k in('bytes','sha256')};item=tarfile.TarInfo(name);item.size=len(b);item.mode=row['mode'];item.mtime=0;tar.addfile(item,io.BytesIO(b))
 seen=set()
 with tarfile.open(archive,'r:gz')as tar:
  for member in tar:
   assert member.isfile()and member.name in rows and member.name not in seen;row=rows[member.name];b=tar.extractfile(member).read();assert pin(b)=={k:row[k]for k in('bytes','sha256')}and member.mode==row['mode'];seen.add(member.name)
 assert seen==set(rows)
 for row in rows.values():
  b,a=read(Path(row['source']));assert a==tuple(row['physical_identity'])and pin(b)=={k:row[k]for k in('bytes','sha256')}
 receipt=dict(status='PASS_COMPLETE_PROFILE_EXECUTION_RECORDS_ARCHIVED_AND_ALL_ORIGINALS_REREAD',archive=pin(archive.read_bytes()),index=pin((OUT/'index.json').read_bytes()),file_count=len(rows),payload_bytes=index['payload_bytes'],materialized_repository_files_external=3349,full_validation_inventory_pending_original_preparation=True,numerical_qualification_transferred=False)
 (OUT/'receipt.json').write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
