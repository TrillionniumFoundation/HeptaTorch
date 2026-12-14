import hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
root=Path('/tmp/heptatorch-fill-recovery');members=root/'members';payload=(members/'MANIFEST.json').read_bytes();manifest=json.loads(payload);out=root/'fill1888-complete-evidence.tar.xz';files=manifest['files']
with out.open('xb')as sink,lzma.LZMAFile(sink,'wb',preset=3)as compressed,tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as archive:
 first=tarfile.TarInfo('MANIFEST.json');first.size=len(payload);first.mode=0o644;first.mtime=0;archive.addfile(first,io.BytesIO(payload))
 for name,e in sorted(files.items()):
  item=tarfile.TarInfo(name);item.size=e['bytes'];item.mode=e['mode'];item.mtime=0
  with (members/name).open('rb')as stream:archive.addfile(item,stream)
def digest(path):
 h=hashlib.sha256();count=0
 with path.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);count+=len(b)
 return dict(bytes=count,sha256=h.hexdigest())
a=digest(out);assert a==dict(bytes=30428044,sha256='215c95548e09fd9354eff1dbd25497fd7221fb680a7709d3323f644ec08a72eb'),a
seen=set()
with tarfile.open(out,'r|xz')as archive:
 for member in archive:
  assert member.isfile()and member.name not in seen;seen.add(member.name);f=archive.extractfile(member)
  if member.name=='MANIFEST.json':assert f.read()==payload;continue
  e=files[member.name];h=hashlib.sha256();count=0
  for b in iter(lambda:f.read(1048576),b''):h.update(b);count+=len(b)
  assert count==e['bytes'] and h.hexdigest()==e['sha256'] and member.mode==e['mode']
assert seen==set(files)|{'MANIFEST.json'}
for name,e in files.items():assert digest(members/name)=={k:e[k]for k in ('bytes','sha256')}and stat.S_IMODE((members/name).stat().st_mode)==e['mode'],name
report=dict(schema='heptatorch.clone-fill.recovered-full-archive-readback.v1',status='PASS_ORIGINAL_COMPLETE_ARCHIVE_REPRODUCED_WITH_IDENTICAL_SHA256_AND_ALL_1705_MEMBERS',artifact=dict(name=out.name,**a),original_files=len(files),original_bytes=manifest['original_bytes'],archive_members=len(seen),original_manifest=digest(members/'MANIFEST.json'),full_original_archive_sha256_reproduced=True,all_original_names_bytes_sha256_and_modes_verified=True,all_restored_originals_unchanged_after_readback=True,all_original_execution_evidence_from_retained_prefix=True,missing_nonexecution_duplicates_restored_from_published_originals=True,original_executor_filesystem_loss_cause_confirmed=False,native_or_torch_rerun=False,new_cold_build=False,complete_original_reference_cases=48,implemented_native_cases=43,held_original_cases=[36,37,38,39,42],complete_original48_native_qualification=False,full_pytorch_rewrite_complete=False)
(root/'full-archive-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True)
