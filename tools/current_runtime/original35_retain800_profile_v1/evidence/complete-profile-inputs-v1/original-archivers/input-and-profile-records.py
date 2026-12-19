"""Preserve complete immutable-input recovery records; original Git blobs remain explicit external inputs."""
import gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
BASE=Path('/tmp/HeptaTorch-original35-retain800-validation19-recovery-H-v1')
RESTORE=Path('/tmp/HeptaTorch-original35-retain800-validation2829-complete-H-v1')
PROFILE=Path('/tmp/HeptaTorch-original35-retain800-profile-records-archive-H-v1')
OUT=Path('/tmp/HeptaTorch-original35-retain800-input-records-archive-H-v1')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(p):
 s=p.lstat();return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p):
 a=ident(p);assert p.resolve(strict=True)==p and stat.S_ISREG(a[2])and a[3]==1;b=p.read_bytes();assert ident(p)==a and len(b)==a[4];return b,a
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def main():
 OUT.mkdir(exist_ok=False);rows={};external={};roots=[]
 for i in range(19):
  name='case-'+str(i).zfill(2)+('-v2'if i==1 else'-v1');root=BASE/name;raw,_=read(root/'actual-v1/report.json');r=json.loads(raw)
  assert r['case']==i and r['status']=='PASS_COMPLETE_IMMUTABLE_VALIDATION_BLOB_RECOVERED_ONLY'and r['all_original_bytes_unchanged']
  external[name]=dict(report=pin(raw),immutable_Git_entry=r['expected'],restored=r['restored']);roots.append(('recovery19/'+name,root))
 raw,_=read(RESTORE/'actual-v1/report.json');r=json.loads(raw);assert r['status']=='PASS_ACTUAL_COMPLETE_ORIGINAL2829_VALIDATION_INPUTS_ONLY'and r['terminal']['exit_code']==0
 complete,_=read(RESTORE/'actual-v1/restored/report.json');assert pin(complete)==r['complete_report'];whole=json.loads(complete)
 assert whole['fresh_files']==2829 and whole['total_bytes']==708963896 and not whole['fresh_inventory']['missing']and not whole['fresh_inventory']['mismatched']
 roots.extend([('complete2829',RESTORE),('profile-records-archive',PROFILE)])
 for label,root in roots:
  for directory,dirs,files in os.walk(root):
   parent=Path(directory)
   if root==RESTORE and parent==root/'actual-v1/restored':dirs[:]=[n for n in dirs if n!='validation-source']
   for name in files:
    if name=='downloaded-original.bin':continue
    path=parent/name;raw,a=read(path);relative=label+'/'+path.relative_to(root).as_posix();assert relative not in rows
    rows[relative]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a[2]),source=str(path),physical_identity=a)
 index=dict(schema='heptatorch.original35.complete-profile-and-frozen-input-recovery-records.v1',files=rows,file_count=len(rows),payload_bytes=sum(r['bytes']for r in rows.values()),external_immutable_archives=external,external_complete_validation_files=2829,external_complete_validation_bytes=708963896,external_materialized_profile_repository_files=3349,old_case01_unknown_attempt_omitted_from_actual_PASS=True,old_case01_official_fence_and_original_request_retained_in_separate_transport_packet=True,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 (OUT/'index.json').write_bytes(enc(index));archive=OUT/'complete-input-and-profile-records.tar.gz'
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
 receipt=dict(status='PASS_COMPLETE_ORIGINAL_INPUT_RECOVERY_RECORDS_ARCHIVED_AND_REREAD',archive=pin(archive.read_bytes()),index=pin((OUT/'index.json').read_bytes()),file_count=len(rows),payload_bytes=index['payload_bytes'],complete_recovery_reports=19,complete_validation_files=2829,complete_validation_bytes=708963896,complete_profile_record_members=84,external_original_blobs_not_replaced_by_summary=True,numerical_qualification_transferred=False)
 (OUT/'receipt.json').write_bytes(enc(receipt));print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
