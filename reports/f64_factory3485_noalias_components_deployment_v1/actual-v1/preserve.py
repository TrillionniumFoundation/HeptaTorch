"""Preserve every original deployment record without JSON reserialization."""
from pathlib import Path
import hashlib,json,shutil,stat,zipfile,io

R=Path(__file__).resolve().parent
OUT=R/'repository'
P='tools/current_runtime/f64_factory3485_noalias_components_deployment_v1'
D='reports/f64_factory3485_noalias_components_deployment_v1/actual-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o644)
 assert p.read_bytes()==raw

for name in ['deploy.py','README.md','components-manifest.json']:
 save(P+'/'+name,(R/name).read_bytes())
records=[]
inputs=[(n,R/n) for n in ['components.zip','preparation.json','prepare.py','export.py','preserve.py',
 'component-source-remote-postread.json','profile-36bf-remote-postread.json','desktop-launch-request.json',
 'desktop-launch-result.json','desktop-terminal-result.json','desktop-streams-result.json',
 'desktop-deployment.json','desktop-stdout','desktop-stderr','desktop-report-chunks.json',
 'desktop-read-retries.json','program-write.json','upload-chunk-receipts.json','upload-commit.json',
 'local-tool-result.json']]
inputs.append(('local-deployment.json',Path('/tmp/heptatorch-noalias-original35-components-c10d-v1/deployment.json')))
for p in sorted((R/'first-preparation-attempt-v1').rglob('*')):
 if p.is_file():inputs.append(('first-preparation-attempt-v1/'+p.name,p))
for name,path in inputs:
 raw=path.read_bytes()
 names=[]
 if len(raw)<=250000:
  save(D+'/'+name,raw);names.append(name)
 else:
  for i,offset in enumerate(range(0,len(raw),250000)):
   part=name+'.part-'+str(i).zfill(3);save(D+'/'+part,raw[offset:offset+250000]);names.append(part)
 assert b''.join((OUT/D/n).read_bytes() for n in names)==raw
 records.append(dict(name=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),payload_files=names))
archive=(R/'components.zip').read_bytes()
z=zipfile.ZipFile(io.BytesIO(archive))
assert z.testzip() is None and len(z.infolist())==210
source=json.loads((R/'components-manifest.json').read_bytes())
for row in source['files']:
 raw=z.read('repository/'+row['path'])
 assert len(raw)==row['bytes'] and sha(raw)==row['sha256'] and blob(raw)==row['git_blob_sha1']
index=dict(schema='heptatorch.noalias3485.complete-components-deployment-originals.v1',
 status='PASS_COMPLETE_SOURCE_COMPONENT_DEPLOYMENT_ONLY',actual_job_id='1a28a2670b4-774e-5ef3',
 actual_request_digest='47a26552fd0f17babe43733393e18b99019cc14cdc87932af46f30d356084db6',
 files=records,original_file_count=len(records),original_bytes=sum(x['bytes'] for x in records),
 complete_source_components=source['files_count'],complete_source_bytes=source['files_bytes'],
 actual_desktop_report_sha256='a7ccc8622f96ae64cadfac9152e23beff5a5e03b198c3bc768413618e9d79bcc',
 all_originals_byte_exact=True,all_zip_members_full_crc_and_eof_verified=True,
 compiler_executed=False,native_execution_performed=False,Torch_executed=False,
 profile_admission_executed=False,original35_numerically_qualified=False,
 numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(D+'/index.json',encoded(index))
manifest=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file():
  raw=p.read_bytes();manifest.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),status='added'))
value=dict(repository='TrillionniumFoundation/HeptaTorch',all_added_only=True,files=manifest)
(R/'publication-manifest.json').write_bytes(encoded(value))
print(json.dumps(dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest),original_records=len(records),original_bytes=index['original_bytes'],full_archive_sha256=sha(archive))))
