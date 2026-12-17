#!/usr/bin/env python3
"""Recover explicit bootstrap inputs from the complete retained hosted original."""
from pathlib import Path, PurePosixPath
import hashlib,io,json,lzma,os,stat,tarfile,zipfile
ROOT=Path('/dev/shm/root-heptatorch-recovery-c10d-v5')
SOURCE=Path('/workspace/scratch/c10d27f434b9/root-runtime-bootstrap-recovery-v5/HeptaTorch_RuntimeImage16_IndependentDualCold_50070269056_Original.zip')
EXPECTED=(22513791,'b9a7f0263e77f39b1a1e38128e8207489abfcfe7d07d30c3c28f74c42ccb5642')
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def jsonb(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
before=SOURCE.stat();raw=SOURCE.read_bytes();assert (len(raw),hashlib.sha256(raw).hexdigest())==EXPECTED
assert os.getxattr(SOURCE,'user.library-file-id').decode()=='libfile_fde3_f-4b693505464c8191b52987dc65fdc2ea_8da960a3c0b48191a74898256d846263'
selected={
 'compiler':'inputs/stack-build/native/stack-module-compiler',
 'bridge':'cold-a/processes/04-link-bootstrap/tool',
 'provenance/original-custody.json':'custody.json',
 'provenance/original-hosted-report.json':'report.json',
 'provenance/original-recovery.json':'recovery.json',
 'provenance/original-cold-a-build.json':'cold-a/build.json',
 'provenance/original-cold-b-build.json':'cold-b/build.json',
 'provenance/original-source-admission.json':'cold-a/source-admission.json',
 'provenance/bridge-source.hepta':'cold-a/bootstrap.hepta',
 'provenance/bridge-authoring.txt':'cold-a/bootstrap-authoring.txt',
}
payload={};inventory={}
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 infos=z.infolist();names={i.filename for i in infos};ledger=json.loads(z.read('custody.json'))
 assert len(infos)==len(names)==582 and set(ledger['files'])|{'custody.json'}==names
 for info in infos:
  name=info.filename;p=PurePosixPath(name);mode=info.external_attr>>16
  assert str(p)==name and not p.is_absolute() and '..' not in p.parts and '\\' not in name and stat.S_ISREG(mode)
  b=z.read(info);row=dict(**ident(b),mode=stat.S_IMODE(mode));assert len(b)==info.file_size
  if name!='custody.json':assert all(row[k]==ledger['files'][name][k] for k in ('bytes','sha256','mode'))
  inventory[name]=row
  for dest,origin in selected.items():
   if name==origin:payload[dest]=b
 assert payload['bridge']==z.read('cold-b/processes/04-link-bootstrap/tool')==z.read('cold-a/processes/06-link-runtime-image16/actual-exe.bin')
 assert payload['compiler']==z.read('cold-a/processes/05-compile-runtime-image16/actual-exe.bin')
assert (len(payload['compiler']),hashlib.sha256(payload['compiler']).hexdigest())==(729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f')
assert (len(payload['bridge']),hashlib.sha256(payload['bridge']).hexdigest())==(421888,'caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286')
after=SOURCE.stat();assert all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
readback=dict(schema='heptatorch.linker-lookup-hoist.bootstrap-original-archive-readback.v1',
 status='PASS_ALL_582_ORIGINAL_MEMBERS',archive=ident(raw),inventory=inventory,
 artifact_id=17126833196,run_id=50070269056,run_attempt=1,head_sha='486a311f1103b744c26552180cc1cc601c64bf86',
 source_library_file_id='libfile_fde3_f-4b693505464c8191b52987dc65fdc2ea_8da960a3c0b48191a74898256d846263',
 every_member_SHA_mode_CRC_EOF=True,all_originals_unchanged=True,new_native_processes=0,
 bootstrap_executables_are_retained_inputs=True,historical_execution_qualification_transferred=False)
payload['provenance/archive-readback.json']=jsonb(readback)
manifest=dict(schema='heptatorch.linker-lookup-hoist.fixed-bootstrap-capsule.v1',
 files={name:dict(**ident(b),mode=0o400,original_member=selected.get(name)) for name,b in payload.items()},
 source_archive=ident(raw),file_count=len(payload),
 explicit_bootstrap_trust=[dict(path=n,**ident(payload[n])) for n in ('compiler','bridge')],
 original_source_archive_members=582,compiler_rebuilt=False,bridge_rebuilt=False,
 old_physical_execution_not_relabelled=True,full_pytorch_rewrite_complete=False)
payload['manifest.json']=jsonb(manifest)
tar=io.BytesIO()
with tarfile.open(fileobj=tar,mode='w') as t:
 for name,b in sorted(payload.items()):
  i=tarfile.TarInfo(name);i.size=len(b);i.mode=0o400;i.uid=i.gid=0;i.mtime=0;t.addfile(i,io.BytesIO(b))
packed=lzma.compress(tar.getvalue(),format=lzma.FORMAT_XZ,preset=6)
d=ROOT/'fixed-bootstrap';d.mkdir();(d/'bootstrap.tar.xz').write_bytes(packed);(d/'manifest.json').write_bytes(payload['manifest.json'])
with tarfile.open(fileobj=io.BytesIO(lzma.decompress(packed)),mode='r:') as t:
 assert len(t.getmembers())==len(payload)
 for member in t:
  assert member.isfile() and member.mode==0o400 and t.extractfile(member).read()==payload[member.name]
result=dict(status='PASS_NEW_EXPLICIT_BOOTSTRAP_CAPSULE_FROM_COMPLETE_ARCHIVE',archive=ident(packed),members=len(payload),
 manifest=ident(payload['manifest.json']),source_archive=ident(raw),all_whole_bytes_XZ_EOF_and_TAR_modes_checked=True,
 historical_native_execution_transferred=False)
(d/'capsule-readback.json').write_bytes(jsonb(result))
print(json.dumps(result,sort_keys=True))

