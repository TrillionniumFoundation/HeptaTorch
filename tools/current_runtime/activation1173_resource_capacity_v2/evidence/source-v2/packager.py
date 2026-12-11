#!/usr/bin/env python3
"""Package immutable capacity source and selected failures; no tensor execution."""
import hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
D=R/"tools/current_runtime/activation1173_resource_capacity_v2"
O=B/"publication-activation1173-capacity-resource-source-v2"
E=Path("tools/current_runtime/activation1173_resource_capacity_v2/evidence/source-v2")
CONTRACT="a28c8cdf2235be5b23b4e1f2e1afcd1446559b6f6d2008e2cc3833faa7594ff2"
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def dumps(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 raw=p.read_bytes();z=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 assert key(a)==key(z) and len(raw)==a.st_size
 return raw,stat.S_IMODE(a.st_mode)
assert not O.exists()
O.mkdir();(O/"payload").mkdir()
files={}
def add(p,pin=None):
 p=Path(p);raw,mode=stable(p)
 assert pin is None or sha(raw)==pin,(p,pin,sha(raw))
 name=str(p.relative_to(B));row=dict(original_path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode)
 if name in files:assert files[name]==(row,raw)
 else:files[name]=(row,raw)
 return raw
def tree(p):
 assert p.is_dir(),str(p)
 for f in sorted(p.rglob("*")):
  if f.is_file():add(f)
contract=json.loads(add(D/"source-contract.json",CONTRACT))
assert len(contract["local_inputs"])==16
for name,pin in contract["local_inputs"].items():add(D/name,pin)
for name in ["activation1173-resource-capacity-source-v2","resource-capacity-allocator-static-v1",
             "gelu1173-forward-resource-capacity-source-v1","gelu1173-forward-resource-first-failure-v1",
             "celu1173-forward-resource-first-failure-v1"]:tree(B/name)
failures={}
for op,diagnostic,root,child,resource in [
 ("gelu","gelu1173-forward-resource-first-failure-v1",B/"activation1173-final-gelu-native-v1/execution/native","resource-none-native","resource-none"),
 ("celu","celu1173-forward-resource-first-failure-v1",B/"integrated-activation1173/celu-lifecycle-resources-v2/actual-and-pure/strict86","resource-alpha-one-native","resource-alpha-one")]:
 d=json.loads(add(B/diagnostic/"report.json"))
 assert d["classification"]=="FIRST_PRESSURE_REQUEST_ALREADY_OOM_WITH_ZERO_SUCCESSES"
 assert d["successful_pressure_allocations"]==0 and d["qualification_granted"] is False
 for p,row in d["inputs"].items():
  raw=add(Path(p),row["sha256"]);assert len(raw)==row["bytes"]
 tree(root/child);tree(root/resource)
 for frame in d["all_frames"]:
  for which in ("before","after"):
   row=frame[which];raw=add(root/row["path"],row["compressed_sha256"])
   unpack=lzma.decompress(raw)
   assert len(unpack)==row["bytes"] and sha(unpack)==row["sha256"]
 failures[op]=dict(classification=d["classification"],completed_pressure_allocations=0,
  original_failure_sha256=d["original_failure_sha256"],original_child_directory=str(root/child),
  complete_all_original_child_streams_and_selected_owners_included=True,whole_main_execution_archive_included=False)
for name in ["run-capacity8-native-and-pure1173-v2.py","run-capacity8-native-and-pure1173-v3.py",
             "capacity8-controller-environment-derivation-v3.json","run-capacity-resource-source-v2.py"]:
 add(B/"runtime-publications"/name)
add(B/"activation1173-resource-capacity-native-v3/execution-plan.json","f9b7aba5645a21117d61e6839c25b94f54feb187a88a7ab3fcc68ea46300997d")
rows=[dict(logical_path=name,**row) for name,(row,raw) in sorted(files.items())]
members=dumps(dict(schema="heptatorch.capacity-source.complete-original-member-catalog.v1",files=rows))
objects={row["sha256"]:raw for row,raw in files.values()}
archive=O/"complete.cas.tar.xz"
with lzma.open(archive,"wb",preset=6,format=lzma.FORMAT_XZ) as z:
 with tarfile.open(fileobj=z,mode="w|") as tar:
  for name,raw in [("complete-members.json",members)]+[("objects/"+pin,raw) for pin,raw in sorted(objects.items())]:
   ti=tarfile.TarInfo(name);ti.size=len(raw);ti.mode=0o444;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname=""
   tar.addfile(ti,io.BytesIO(raw))
raw_archive=archive.read_bytes()
with tarfile.open(archive,mode="r:xz") as tar:
 names=tar.getnames();assert len(names)==1+len(objects) and len(names)==len(set(names))
 assert tar.extractfile("complete-members.json").read()==members
 for pin,raw in objects.items():assert tar.extractfile("objects/"+pin).read()==raw
for name,(row,raw) in files.items():
 current,mode=stable(B/name);assert current==raw and mode==row["mode"]
payload_rows=[]
def put(path,raw,mode=0o644,source=None):
 target=O/"payload"/path;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(raw)
 target.chmod(mode);assert target.read_bytes()==raw
 payload_rows.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),
  mode="100755" if mode&0o111 else "100644",physical_mode=mode,source=source))
for name in sorted(["source-contract.json",*contract["local_inputs"]]):
 p=D/name;raw,mode=stable(p);put(p.relative_to(R),raw,mode,str(p))
put(E/"complete-members.json",members);put(E/"complete.cas.tar.xz",raw_archive)
for rel in ["report.json","controls/report.json","authoritative-terminal.json","authoritative-output.json"]:
 p=B/"activation1173-resource-capacity-source-v2"/rel
 put(E/"source-checks"/rel,p.read_bytes(),source=str(p))
for op,root in [("gelu",B/"gelu1173-forward-resource-first-failure-v1"),("celu",B/"celu1173-forward-resource-first-failure-v1")]:
 put(E/(op+"-original-failure-diagnosis.json"),(root/"report.json").read_bytes(),source=str(root/"report.json"))
index=dict(schema="heptatorch.capacity-source.complete-cas-archive.v1",archive="complete.cas.tar.xz",
 archive_bytes=len(raw_archive),archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),
 original_files=len(rows),original_bytes=sum(row["bytes"] for row in rows),unique_objects=len(objects),
 catalog_sha256=sha(members),source_contract_sha256=CONTRACT,
 complete_roundtrip_and_original_live_hash_mode_verified=True,source_only=True,
 original_failures=failures,main_execution_raw_archives_included=False,current_new_resource_native_results_included=False)
put(E/"archive-index.json",dumps(index))
restore="""#!/usr/bin/env python3
import argparse,hashlib,json,stat,tarfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
here=Path(__file__).resolve().parent;index=json.loads((here/'archive-index.json').read_bytes())
raw=(here/index['archive']).read_bytes()
assert len(raw)==index['archive_bytes'] and hashlib.sha256(raw).hexdigest()==index['archive_sha256']
cat=(here/'complete-members.json').read_bytes()
assert hashlib.sha256(cat).hexdigest()==index['catalog_sha256']
rows=json.loads(cat)['files'];assert len(rows)==index['original_files']
a.output.mkdir(exist_ok=False)
with tarfile.open(here/index['archive'],'r:xz') as tar:
 names=tar.getnames();assert len(names)==len(set(names)) and len(names)==index['unique_objects']+1
 assert tar.extractfile('complete-members.json').read()==cat
 expected={'complete-members.json'}|{'objects/'+r['sha256'] for r in rows}
 assert set(names)==expected and all(m.isfile() and m.mode==0o444 for m in tar.getmembers())
 for r in rows:
  rel=Path(r['logical_path']);assert not rel.is_absolute() and '..' not in rel.parts
  data=tar.extractfile('objects/'+r['sha256']).read()
  assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
  target=a.output/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(data)
  target.chmod(r['mode'])
  assert target.read_bytes()==data and stat.S_IMODE(target.stat().st_mode)==r['mode']
print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_MEMBER_RESTORE',files=len(rows),bytes=sum(r['bytes'] for r in rows)),sort_keys=True))
"""
put(E/"restore.py",restore.encode(),0o755)
note=f"""# Capacity-aware GELU and CELU resource fixture: source evidence

This publication contains all 17 frozen production files of the independent fixture, source checks, explicit whole-file inverses, and complete selected original failure streams. It does not contain or claim a new native resource PASS.

The exact fixture contract is {CONTRACT}. Source-only job 1a262e150f4-10ced-61fb completed with exit 0 and complete stdout/stderr EOF: 93 actual rejection controls and 10 positive controls. See source-checks/report.json and the complete authority objects.

The scope is **eight concrete resource cases**, four per operator: GELU none/tanh each forward and backward; CELU alpha 1.0/0.5 each forward and backward. The native candidate is existing 1173 source ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62 / ELF 934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71. No native HIA or comparison predicate changed.

The new fixed resource window adds page-rounded actual Owner clone capacity plus the emitted 16-byte allocator header, the page-rounded 5056-byte scratch allocation plus its header, and the original 65536-byte margin. It changes the original fixed-window fixture. It retains the original 128 attempt bound, at least one successful pressure allocation, exact status 3/no-records, full Owner rollback, and unchanged recovery and word comparisons. It has no adaptive limit increases.

The old GELU and CELU first-pressure failures remain failures with zero successful allocations. The archive includes all selected child frame/transport/terminal/Owner bytes and their diagnosis inputs, not complete main-matrix runs. Static allocator inspection verifies both entire allocator/free code bodies and the eight source accounting functions; no allocation syscall at the original failure was observed.

complete.cas.tar.xz contains {len(rows)} original files / {sum(r['bytes'] for r in rows)} original bytes using {len(objects)} distinct content objects. Complete member hashes, sizes, modes, archive roundtrip, and unchanged live originals were actually checked. Run restore.py --output <new directory> to recover them. The archive is included in this publication payload.

The first capacity controller's preflight rejected inherited HEPTA_RUNTIME_JOB_ID before any native or Torch child. Its complete source/failure and explicit controller v3 environment inverse are in the archive. The reviewed 17 source files remain unchanged. Current resource execution is separate; its eventual results are not represented by this source publication. No original main or lifecycle is rerun or reclassified.
"""
put(E/"RESULTS.md",note.encode());put(E/"packager.py",Path(__file__).read_bytes())
entries=[];binary=[]
for row in sorted(payload_rows,key=lambda r:r["path"]):
 raw=(O/"payload"/row["path"]).read_bytes();e=dict(path=row["path"],mode=row["mode"],type="blob")
 try:e["content"]=raw.decode("utf-8")
 except UnicodeDecodeError:e["sha"]=row["git_blob_sha1"];binary.append(dict(**row,archive_path=str(archive)))
 entries.append(e)
assert len(binary)==1 and binary[0]["path"]==str(E/"complete.cas.tar.xz")
manifest=dict(schema="heptatorch.capacity-resource-source.publication.v1",
 files=sorted(payload_rows,key=lambda r:r["path"]),source_contract_sha256=CONTRACT,production_files=17,
 archive=index,root_owns_commit_and_ref=True,no_native_or_Torch_executed_by_packager=True,binary_upload_completed=False)
for name,value in [("publication-manifest.json",manifest),("tree-entries.json",entries),
                   ("inline-entries.json",[e for e in entries if "content" in e]),("binary-entries.json",binary)]:
 with (O/name).open("xb") as f:f.write(dumps(value))
report=dict(status="PASS_COMPLETE_SOURCE_FAILURE_EVIDENCE_PACKAGE_ONLY",payload_files=len(payload_rows),
 original_files=len(rows),original_bytes=index["original_bytes"],archive_bytes=len(raw_archive),
 archive_sha256=sha(raw_archive),archive_git_blob_sha1=git(raw_archive),
 manifest_sha256=sha((O/"publication-manifest.json").read_bytes()),
 tree_entries_sha256=sha((O/"tree-entries.json").read_bytes()),
 all_originals_roundtrip_verified=True,no_native_qualification_claimed=True)
with (O/"report.json").open("xb") as f:f.write(dumps(report))
print(json.dumps(report,sort_keys=True),flush=True)
