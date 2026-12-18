from pathlib import Path
import gzip,hashlib,json,os,stat,zipfile,time
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'heptatorch-noalias-materializer-archive-c10d-v1'
assert not OUT.exists();OUT.mkdir()
sha=lambda b:hashlib.sha256(b).hexdigest()
git=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
encoded=lambda v:(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
report_prefix=ROOT/'repository/reports/f64_factory3485_noalias_materializer_v1'
report_prefix.mkdir(parents=True)
parts={}
for name in ('actual-generation-v1','actual-generation-v3','actual-policy-v1','actual-FE-v1','actual-runtime-adapter-v2'):
 d=ROOT/name;i=json.loads((d/'index.json').read_bytes());z=d/'report.json.gz';b=z.read_bytes()
 assert len(b)==i['bytes'] and sha(b)==i['sha256']
 h=hashlib.sha256();n=0
 with gzip.open(z,'rb') as stream:
  while chunk:=stream.read(1024*1024):h.update(chunk);n+=len(chunk)
 assert n==i['uncompressed_bytes'] and h.hexdigest()==i['uncompressed_sha256']
 parts[name]=dict(i,complete_gzip_CRC_EOF=True)
terminals={}
for name in ('actual-generation-v3','actual-policy-v1','actual-FE-v1','actual-runtime-adapter-v2','actual-controls-v1'):
 d=ROOT/name;t=json.loads((d/'terminal.json').read_bytes())
 assert t['exit_code']==0 and not t['timed_out'] and t['stdout_eof'] and t['stderr_eof'] and t['stderr_bytes']==0
 assert len((d/'stdout').read_bytes())==t['stdout_bytes'] and (d/'stderr').read_bytes()==b''
 terminals[name]=t
failed=json.loads((ROOT/'actual-runtime-adapter-v1/terminal.json').read_bytes());assert failed['exit_code']==1
assert b"validate_result() missing 1 required positional argument: 'old'" in (ROOT/'actual-runtime-adapter-v1/stderr').read_bytes()
control=json.loads((ROOT/'actual-controls-v1/report.json').read_bytes())
assert control['retained_original_refusals']==22 and control['additional_refusals']==15
source_manifest=[]
for p in sorted((ROOT/'repository').rglob('*')):
 if p.is_file():
  b=p.read_bytes();source_manifest.append(dict(path=p.relative_to(ROOT/'repository').as_posix(),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),mode=stat.S_IMODE(p.stat().st_mode)))
qualification=dict(schema='heptatorch.E48.original35.materializer.source-qualification.v1',
 status='PASS_E48_MATERIALIZER_SOURCE_INTERFACES_AND_COMPONENT_PROOFS_ONLY',
 source=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'),
 profile_commit='36bf801f518816fa6b51d6f10f27717ae7a65dfa',
 actual_component_reports=parts,actual_terminals=terminals,original_interface_failure=failed,
 actual_twelve_domain_source_proof=True,actual125127_complete_parameter_proof=True,
 actual_FE99=True,actual_FE_guard_cases=380,actual_FE_completed_leaves=524,
 actual_original_transition_and_complete_resource37=True,original_resource_conditions_preserved=True,
 actual_transition_field_refusals=15,actual_materializer_retained_refusals=22,actual_new_source_refusals=15,
 original_generator_whole_inverse=True,original6_Generator_calls_and_budgets_unchanged=True,
 constructor_domain_and_pins_copied_whole=True,constructor_semantic_domain_execution_still_required=True,
 original206_source_inverses_required=206,original221_inputs_required=221,original33_gates_required=33,
 original35_groups=35,original35_cases=16365,F64_cases=1124,F64_sessions=1175,
 original206_materialized=False,original221_materialized=False,original33_source_gates_passed=False,
 actual_cold_profile_admitted=False,native_executed=False,Torch_executed=False,compiler_executed=False,
 full_original35_qualified=False,original_numerical_qualification_transferred=False,
 source_files=source_manifest)
(report_prefix/'qualification.json').write_bytes(encoded(qualification))
(report_prefix/'source-files.json').write_bytes(encoded(source_manifest))
for name in ('actual-generation-v3','actual-policy-v1','actual-FE-v1','actual-runtime-adapter-v1','actual-runtime-adapter-v2','actual-controls-v1'):
 d=report_prefix/name;d.mkdir()
 for f in ('terminal.json','stdout','stderr','index.json'):
  original=ROOT/name/f
  if original.exists():(d/f).write_bytes(original.read_bytes())
for name in ('resource-validator-argument-inverse.json','source-runner-support-path-inverse.json','source-runner-whole-input-inverse.json'):
 (report_prefix/name).write_bytes((ROOT/name).read_bytes())
for name in ('run-source-parts-v1.py','run-source-parts-v2.py','run-source-parts.py','full-runtime-adapter-source.py',
             'capture-full-v1.py','capture-full.py','capture-part-v1.py','capture-part.py','capture-controls.py','prepare-fixed.py','preserve.py'):
 d=report_prefix/'producers';d.mkdir(exist_ok=True);(d/name).write_bytes((ROOT/name).read_bytes())
rows=[]
fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
for p in sorted(ROOT.rglob('*')):
 assert not p.is_symlink()
 if p.is_file():
  s=p.stat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  b=p.read_bytes();rows.append(dict(name=p.relative_to(ROOT).as_posix(),path=str(p),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical={k:getattr(s,k) for k in fields}))
source=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta')
s=source.stat();b=source.read_bytes();assert len(b)==11598882 and sha(b)==qualification['source']['sha256']
rows.append(dict(name='external-inputs/aggregate.hepta',path=str(source),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical={k:getattr(s,k) for k in fields}))
manifest=encoded(dict(schema='heptatorch.complete-materializer-originals.v1',files=rows,files_count=len(rows),bytes=sum(r['bytes'] for r in rows),source_only=True))
(OUT/'complete-file-manifest.json').write_bytes(manifest)
archive=OUT/'complete-originals.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for r in rows:
  p=Path(r['path']);b=p.read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
  info=zipfile.ZipInfo(r['name'],date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|r['mode'])<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,b)
 info=zipfile.ZipInfo('complete-file-manifest.json',date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,manifest)
with zipfile.ZipFile(archive) as z:
 assert len(z.infolist())==len(rows)+1 and z.testzip() is None
 for r in rows:
  info=z.getinfo(r['name']);b=z.read(info)
  assert len(b)==r['bytes'] and sha(b)==r['sha256'] and stat.S_IMODE(info.external_attr>>16)==r['mode']
 assert z.read('complete-file-manifest.json')==manifest
for r in rows:
 p=Path(r['path']);s=p.stat();assert {k:getattr(s,k) for k in fields}==r['physical']
 assert sha(p.read_bytes())==r['sha256']
archive_sha=hashlib.sha256();size=0;chunks=[];partsdir=report_prefix/'archive';partsdir.mkdir()
with archive.open('rb') as f:
 while b:=f.read(786432):
  name='part-%04d.bin'%len(chunks);(partsdir/name).write_bytes(b);archive_sha.update(b);size+=len(b)
  chunks.append(dict(path=name,bytes=len(b),sha256=sha(b),git_blob_sha1=git(b)))
join=dict(schema='heptatorch.complete-materializer-archive-parts.v1',archive_bytes=size,archive_sha256=archive_sha.hexdigest(),
 files_count=len(rows),payload_bytes=sum(r['bytes'] for r in rows),zip_entries=len(rows)+1,
 manifest_bytes=len(manifest),manifest_sha256=sha(manifest),parts=chunks,
 complete_all_member_SHA_mode_CRC_EOF_verified=True,all_original_inputs_physically_unchanged=True,
 original_failure_preserved=True,native_executed=False,full_original35_qualified=False)
(partsdir/'join.json').write_bytes(encoded(join));(partsdir/'complete-file-manifest.json').write_bytes(manifest)
print(json.dumps(join))
