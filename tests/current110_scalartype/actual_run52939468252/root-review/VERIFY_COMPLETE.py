from pathlib import Path,PurePosixPath
import base64,hashlib,json,stat,time,zipfile,zlib
R=Path('/tmp/heptatorch-root-scalartype-success-readback-v1')
Z=Path('/dev/shm/heptatorch-current110-scalartype-success-52939468252/complete.zip')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
start=time.monotonic();ledger=json.loads((R/'DELIVERY_LEDGER.json').read_bytes());census=json.loads((R/'ORIGINAL_CENSUS.json').read_bytes())
expected=dict(bytes=34318526,sha256='377897e1cf03ef3c526b24e27a3a95558a8a198893057547788d1e9082708318')
before=Z.stat();h=hashlib.sha256();at=0;parts=[]
with Z.open('rb')as f:
 for row in ledger['files']:
  if not row['name'].endswith('.b64'):continue
  raw=Path(row['path']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and git(raw)==row['git_blob_sha'],'whole original immutable part')
  stripped=raw.rstrip(b'\n');b=base64.b64decode(stripped,validate=True)
  need(base64.b64encode(b)==stripped and len(b)==row['decoded_bytes']and row['decoded_offset']==at,'canonical original base64 and extent')
  need(f.read(len(b))==b,'every whole transported byte equals actual ZIP');h.update(b);at+=len(b);parts.append(dict(name=row['name'],decoded_bytes=len(b),whole=pin(raw),git_blob_sha=git(raw)))
 need(f.read(1)==b''and len(parts)==22 and dict(bytes=at,sha256=h.hexdigest())==expected,'entire original archive identity and EOF')
records={x['name']:x for x in census['members']};actual=[];pfx='heptatorch-current110-scalartype-52939468252-1/'
with zipfile.ZipFile(Z)as z:
 infos=z.infolist();need(len(infos)==len(records)==336 and len({x.filename for x in infos})==336,'complete exact336 members')
 for m in infos:
  path=PurePosixPath(m.filename);need(not path.is_absolute()and '..'not in path.parts and not stat.S_ISLNK(m.external_attr>>16),'ordinary original member')
  h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(m.file_size).encode()+b'\0');n=0;crc=0
  with z.open(m)as f:
   for b in iter(lambda:f.read(1<<20),b''):n+=len(b);h.update(b);g.update(b);crc=zlib.crc32(b,crc)
   need(f.read(1)==b'','whole member EOF')
  row=records[m.filename];need(n==m.file_size==row['bytes']and h.hexdigest()==row['sha256']and g.hexdigest()==row['git_blob_sha']and crc&0xffffffff==m.CRC and f'{crc&0xffffffff:08x}'==row['crc32'],'all original CRC/SHA256/GitSHA/length records')
  actual.append(dict(name=m.filename,bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),CRC_EOF_verified=True))
 need(sum(x['bytes']for x in actual)==85898644,'entire decoded byte total')
 selected=[];marker='tests/current110_scalartype/actual_run52939468252/actual/'
 for row in ledger['files']:
  if not row['target'].startswith(marker):continue
  name=pfx+row['target'][len(marker):];b=z.read(name)
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_blob_sha'],'every selected original report identical to committed bytes');selected.append(name)
 outer=json.loads(z.read(pfx+'REPORT.json'));stage=json.loads(z.read(pfx+'stage/REPORT.json'));terminal=json.loads(z.read(pfx+'prepared/native-observation/process/terminal.json'))
 need(outer['status']=='PASS_COMPLETE_CURRENT110_SCALARTYPE_CI'and outer['exit_code']==0 and outer['failure']is None and outer['run_id']=='52939468252'and outer['head']=='678cc0012729111dfd42278304b4b1a4f1b8e88c','actual complete successful CI identity')
 need(stage['status']=='PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER'and stage['error']is None and stage['functions']==4470 and stage['matrix_observations']==4608 and stage['frames']==4961 and stage['Owner_endpoints']==9922 and stage['reference_records']==16554,'all original reported populations')
 need(stage['original1500_child_1800_outer_4GiB_nice19_verified']and stage['whole_original_refusal_populations_preserved'],'original resource and refusal report')
 resource=stage['original_resource_observation'];need(resource['aggregate_memory_max_bytes']==4294967296 and resource['runtime_max_seconds']==1800 and resource['nice']==19 and resource['service_CPU_quota']is None,'exact original observed limits')
 need(terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not terminal['cleanup_errors']and not terminal['running_descendants_after_cleanup']and terminal['timeout_seconds']==1500,'complete actual original process termination')
 need(outer['actual_stage']==dict(path=outer['actual_stage']['path'],**pin(z.read(pfx+'stage/REPORT.json'))),'outer binds exact actual stage')
 actual_replay=z.read(pfx+'stage/complete-readback/REPORT.json');need({k:stage['complete_original_replay'][k]for k in('bytes','sha256')}==pin(actual_replay),'complete original replay report joined')
after=Z.stat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'archive unchanged during complete read')
report=dict(schema='heptatorch.root-complete-scalartype-success-readback.v1',status='PASS_COMPLETE_ORIGINAL_SUCCESS_ARCHIVE_AND_REPORTS',elapsed_seconds=time.monotonic()-start,run_id=52939468252,job_id=163901753800,artifact_id=18319448807,archive=expected,parts=parts,members=actual,selected_original_reports=selected,original_stage=stage,root_native_or_reference_execution=False,qualification_registry_changed=False,full_pytorch_rewrite_complete=False)
raw=enc(report)
with (R/'REPORT.json').open('xb')as f:f.write(raw)
need((R/'REPORT.json').read_bytes()==raw,'whole root reader output')
print(json.dumps({'status':report['status'],'elapsed_seconds':report['elapsed_seconds'],'report':pin(raw),'members':len(actual),'parts':len(parts)}),flush=True)
