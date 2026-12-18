"""Read every transported byte and fully decode both original source-report streams."""
import base64,gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-noalias-source-reports-offhost-c10d-v1')
REPO='reports/portable_f64_factory3485_noalias_source_v1/desktop-source-preparation-v1/complete-reports-v1/'
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def encoded(j):return (json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def json_read(p):return json.loads(p.read_bytes())
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():
  assert path.is_file()and not path.is_symlink()and path.read_bytes()==raw,'exact already-restored local bytes'
 else:
  with path.open('xb')as f:f.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw
def physical(p):
 s=p.lstat()
 return {k:getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')}
started=time.monotonic()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
entries=json_read(ROOT/'transport-entries.json');assert len(entries)==37
assert len({r['path']for r in entries})==37
text=json_read(ROOT/'text-inputs-v2.json');assert len(text['files'])==25
text_by_path={r['path']:r for r in text['files']}
binary=json_read(ROOT/'binary-inputs.json');assert len(binary)==12
binary_by_path={r['path']:r for r in binary}
assert set(text_by_path).isdisjoint(binary_by_path)
assert set(text_by_path)|set(binary_by_path)=={r['path']for r in entries}
restored=[]
for row in entries:
 name=row['path'];assert name.startswith(REPO)and row['mode']=='100644'and row['type']=='blob'
 assert all(p not in ('','.','..')for p in name.split('/'))
 if name in text_by_path:
  raw=base64.b64decode(text_by_path[name]['data_base64'],validate=True)
 else:
  original_encoding=Path(binary_by_path[name]['encoded']).read_bytes()
  raw=base64.b64decode(b''.join(original_encoding.split()),validate=True)
 assert len(raw)==row['bytes']and sha(raw)==row['sha256']and git(raw)==row['sha'],'complete remote original bytes/SHA256/GitSHA'
 path=ROOT/'files'/name;write(path,raw)
 s=path.lstat();assert stat.S_ISREG(s.st_mode)and stat.S_IMODE(s.st_mode)==0o644 and s.st_nlink==1
 restored.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_sha=git(raw),physical=physical(path)))
index=json_read(ROOT/'files'/REPO/'index.json')
assert index==json_read(ROOT/'files'/REPO/'complete-input-admission.json')
assert len(index['reports'])==2 and index['original_raw_bytes']==241785543
full=[]
for row in index['reports']:
 path=ROOT/(row['name']+'.json.gz')
 assembled=bytearray();offset=0
 for part in row['parts']:
  data=(ROOT/'files'/part['path']).read_bytes()
  assert part['offset']==offset and len(data)==part['bytes']and sha(data)==part['sha256']
  assembled.extend(data);offset+=len(data)
 assert dict(bytes=len(assembled),sha256=sha(assembled))==row['gzip']
 write(path,assembled);del assembled
 count=0;digest=hashlib.sha256()
 with gzip.open(path,'rb')as f:
  while block:=f.read(1<<20):
   count+=len(block);digest.update(block);assert count<=row['raw']['bytes']
 assert dict(bytes=count,sha256=digest.hexdigest())==row['raw'],'every decoded original byte / full gzip CRC EOF SHA256'
 full.append(dict(name=row['name'],gzip=row['gzip'],raw=row['raw'],full_CRC_EOF_SHA256_verified=True))
for row in restored:
 path=ROOT/'files'/row['path'];raw=path.read_bytes()
 assert len(raw)==row['bytes']and sha(raw)==row['sha256']and git(raw)==row['git_sha']
 assert physical(path)==row['physical'],'all independently restored inputs stable during full readback'
report=dict(schema='heptatorch.noalias3485.complete-source-reports.offhost-readback.v1',
 status='PASS_TWO_COMPLETE_ORIGINAL_SOURCE_REPORTS_OFFHOST_READBACK_ONLY',
 transport_commit='78e5234b4fc3d2fef31ae88d98fa7c7778e4d98f',
 files=len(restored),compressed_and_metadata_bytes=sum(r['bytes']for r in restored),
 original_report_decoded_bytes=sum(r['raw']['bytes']for r in full),reports=full,complete_files=restored,
 all_37_remote_original_files_read_whole=True,all_SHA256_GitSHA_modes_and_complete_population_verified=True,
 all_decoded_original_bytes_CRC_EOF_SHA256_verified=True,
 earlier_local_restore_failure=text['earlier_local_restore_failure'],
 source_gate_or_native_or_Torch_reexecuted=False,original_UNKNOWN_binding_history_preserved=True,
 cold_or_numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
write(ROOT/'readback.json',encoded(report))
print(json.dumps({k:report[k]for k in('status','files','compressed_and_metadata_bytes','original_report_decoded_bytes')},sort_keys=True))
