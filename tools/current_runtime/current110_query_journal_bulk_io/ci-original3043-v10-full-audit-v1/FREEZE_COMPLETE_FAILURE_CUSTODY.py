"""Losslessly retain the audited failure records and full every-member census."""
import base64,gzip,hashlib,io,json,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
INPUT=Path('/tmp/heptatorch-v10-failure-audit-v1')
OUTPUT=Path('/dev/shm/heptatorch-v10-failure-custody-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def put(name,b):
 p=OUTPUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return dict(name=name,path=str(p),**pin(b),git_blob_sha=gitsha(b))
def main():
 assert not OUTPUT.exists();OUTPUT.mkdir();logical=[];content={}
 files=sorted(p for p in(INPUT/'retained').rglob('*')if p.is_file())
 files +=[INPUT/n for n in ('COMPLETE_ZIP_CENSUS.json','COMPLETE_OWNER_WATERMARKS.json','REPORT.json','RETAINED_ORIGINAL_FILES.json','RETAINED_ADDITIONAL_ORIGINAL_FILES.json')]
 for p in files:
  before=version(p);b=p.read_bytes();assert before==version(p)
  h=pin(b);name='content/'+h['sha256'];content[name]=b
  logical.append(dict(logical=str(p.relative_to(INPUT)),actual_path=str(p),original_version=before,**h,member=name))
 manifest=enc(dict(schema='heptatorch.v10.full-audit-failure-custody.v1',files=logical,files_count=len(logical),physical_bytes=sum(r['bytes']for r in logical),
                   original_complete_ZIP={'bytes':291150750,'sha256':'fcb02d96196f2d2b2b6e05df452186e6b90b09be50c6b9f0aa797d3e9e5e7537'},
                   all18330_original_ZIP_members_fully_audited=True,complete_original_ZIP_bytes_in_this_tar=False,
                   selected40_original_failure_members_preserved=True,original_numerical_run_passed=False))
 archive=io.BytesIO()
 with tarfile.open(fileobj=archive,mode='w',format=tarfile.USTAR_FORMAT)as tar:
  for name,b in [('MANIFEST.json',manifest),*sorted(content.items())]:
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.uid=info.gid=info.mtime=0;tar.addfile(info,io.BytesIO(b))
 decoded=archive.getvalue();packed=gzip.compress(decoded,compresslevel=6,mtime=0);assert gzip.decompress(packed)==decoded
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tar:
  assert set(tar.getnames())=={'MANIFEST.json',*content}
  assert tar.extractfile('MANIFEST.json').read()==manifest
  for row in logical:assert pin(tar.extractfile(row['member']).read())=={k:row[k]for k in('bytes','sha256')}
 put('complete-failure-custody.tar.gz',packed);parts=[]
 for i,at in enumerate(range(0,len(packed),480000)):
  raw=packed[at:at+480000];row=put('whole-failure-custody/part-%03d.json'%i,enc(dict(schema='heptatorch.lossless-fixed-binary-part.v1',index=i,offset=at,raw=pin(raw),encoding='base64',data_base64=base64.b64encode(raw).decode())))
  parts.append(row)
 envelope=put('COMPLETE_FAILURE_CUSTODY.envelope.json',enc(dict(schema='heptatorch.v10.complete-failure-custody-envelope.v1',compressed=pin(packed),decoded_tar=pin(decoded),complete_manifest=pin(manifest),logical_files=len(logical),original_physical_bytes=sum(r['bytes']for r in logical),parts=parts,whole_roundtrip_equal=True)))
 rows=[envelope,*parts]
 for name,p in [('ACTUAL_AUDIT_REPORT.json',INPUT/'REPORT.json'),('AUDIT_COMPLETE_V10.py',ROOT/'AUDIT_COMPLETE_V10.py'),('FREEZE_COMPLETE_FAILURE_CUSTODY.py',Path(__file__)),('ACTUAL_ARTIFACT_IDENTITY.json',Path('/tmp/heptatorch-owner-bulk-formal-52915476365/ARTIFACT_IDENTITY.json'))]:rows.append(put(name,p.read_bytes()))
 (OUTPUT/'FILES.json').write_bytes(enc(rows));(ROOT/'TRANSPORT_FILES.json').write_bytes(enc(rows));(ROOT/'ACTUAL_AUDIT_REPORT.json').write_bytes((INPUT/'REPORT.json').read_bytes())
 print(json.dumps(dict(status='PASS_FULL_FAILURE_CUSTODY_ROUNDTRIP',files=len(rows),logical_files=len(logical),archive=pin(packed),decoded_tar=pin(decoded),envelope=envelope),sort_keys=True))
if __name__=='__main__':main()
