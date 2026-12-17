from pathlib import Path, PurePosixPath
import hashlib,json,os,stat,zipfile
root=Path('/dev/shm/root-heptatorch-recovery-c10d-v4')
base=root/'native-build-v1'
out=root/'preserved-build-v1'
out.mkdir(exist_ok=False)
archive=out/'HeptaTorch_LinkerLookupHoist_FirstNativeBuild_CompleteOriginals_v1.zip'
fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();c=p.lstat()
 assert all(getattr(a,k)==getattr(c,k) for k in fields)
 return b,dict(bytes=len(b),sha256=digest(b),mode=stat.S_IMODE(c.st_mode),physical={k:getattr(c,k) for k in fields},source_path=str(p))
sources={str(p.relative_to(base)):p for p in base.rglob('*') if p.is_file()}
for n in ['audit.py','build.py']:
 sources['actual-producers/'+n]=root/'repo/tools/ci/linker_lookup_hoist_v1'/n
rows={}
with zipfile.ZipFile(archive,'x',allowZip64=True) as z:
 for name,p in sorted(sources.items()):
  b,row=read(p);rows[name]=row
  q=zipfile.ZipInfo(name,(2026,12,17,0,0,0));q.create_system=3;q.external_attr=(stat.S_IFREG|row['mode'])<<16
  q.compress_type=zipfile.ZIP_STORED if name.endswith('.zip') else zipfile.ZIP_DEFLATED
  z.writestr(q,b)
 manifest=dict(schema='heptatorch.linker-lookup-hoist.first-native-build-originals.v1',files=rows,file_count=len(rows),complete_bytes=sum(x['bytes'] for x in rows.values()),actual_native_processes=4,archive_includes_completed_input_zip=True,old_native_exactly_reproduced=True,candidate_native_sha256='02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33',benchmark_executed=False,full_pytorch_rewrite_complete=False)
 raw=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
 q=zipfile.ZipInfo('MANIFEST.json',(2026,12,17,0,0,0));q.create_system=3;q.external_attr=(stat.S_IFREG|0o600)<<16;q.compress_type=zipfile.ZIP_DEFLATED;z.writestr(q,raw)
for name,p in sources.items():
 b,row=read(p);assert row==rows[name]
with zipfile.ZipFile(archive) as z:
 assert len(z.infolist())==len(rows)+1 and len(set(z.namelist()))==len(rows)+1
 assert z.read('MANIFEST.json')==raw
 for name,row in rows.items():
  b=z.read(name);assert len(b)==row['bytes'] and digest(b)==row['sha256']
  assert stat.S_IMODE(z.getinfo(name).external_attr>>16)==row['mode']
( out/'MANIFEST.json').write_bytes(raw)
b,fact=read(archive)
fact.update(complete_original_files=len(rows),zip_members=len(rows)+1,manifest_sha256=digest(raw),whole_SHA_mode_CRC_EOF=True,all_original_physical_identities_unchanged=True)
(out/'archive-info.json').write_text(json.dumps(fact,indent=2,sort_keys=True)+'\n')
print(json.dumps(fact,sort_keys=True))
