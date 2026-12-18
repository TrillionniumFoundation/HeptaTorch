from pathlib import Path
import hashlib,json,zipfile
R=Path(__file__).resolve().parent
OUT=R/'repository'
D='reports/f64_factory3485_noalias_profile_execution_v1/preparation-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,raw):
 p=OUT/D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o644);assert p.read_bytes()==raw
inputs=[('archive-controls.py',R/'archive_controls.py'),('publish.py',Path(__file__).resolve()),
 ('archive-controls-launch-tool.json',R/'archive-controls-launch-tool.json'),
 ('archive-controls-terminal-tool.json',R/'archive-controls-terminal-tool.json'),
 ('execute-help-tool.json',R/'execute-help-tool.json'),
 ('components-c4ce-complete-remote-postread.json',Path('/tmp/heptatorch-noalias-components-deployment-c10d-v1/remote-postread.json'))]
for p in sorted((R/'archive-controls-v1').rglob('*')):
 if p.is_file() and 'explicit-failed-fixture' not in p.parts:
  inputs.append(('archive-controls-v1/'+p.relative_to(R/'archive-controls-v1').as_posix(),p))
rows=[]
for name,p in inputs:
 raw=p.read_bytes();parts=[]
 if len(raw)<=250000:put(name,raw);parts.append(name)
 else:
  for i,offset in enumerate(range(0,len(raw),250000)):
   part=name+'.part-'+str(i).zfill(3);put(part,raw[offset:offset+250000]);parts.append(part)
 assert b''.join((OUT/D/n).read_bytes() for n in parts)==raw
 rows.append(dict(name=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),payload_files=parts))
zpath=R/'archive-controls-v1/complete-archive/complete-originals.zip'
with zipfile.ZipFile(zpath) as z:
 inventory=json.loads(z.read('complete-file-manifest.json'))
 assert inventory['original_execution_status']=='FAIL_ORIGINAL_E48_PROFILE_EXECUTION'
 for row in inventory['files']:
  raw=z.read(row['payload']);assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
 assert z.testzip() is None
put('index.json',enc(dict(schema='heptatorch.noalias3485.profile-execution-preparation-originals.v1',
 files=rows,all_originals_retained_byte_exact=True,archive_integrity_controls_only=True,
 explicit_failed_fixture=True,original_cold_admission_executed=False,numerical_qualification_transferred=False)))
manifest=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file():
  raw=p.read_bytes();manifest.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(raw),sha256=sha(raw),git_blob_sha1=blob(raw),status='added'))
(R/'publication-manifest.json').write_bytes(enc(dict(repository='TrillionniumFoundation/HeptaTorch',files=manifest,all_added_only=True)))
print(json.dumps(dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest),original_records=len(rows))))
