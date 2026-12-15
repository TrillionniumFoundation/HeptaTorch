import sys,json,hashlib,stat,os
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-indexed331-publication-v1")
ARCH=Path("/home/qian-qi/heptatorch-1b03-indexed331-archive-v2")
SAVED=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v2")
payload_raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(payload_raw).hexdigest()==sys.argv[2]
payload=json.loads(payload_raw);os.umask(0o077);ROOT.mkdir(exist_ok=False)
(ROOT/"prepare-input.json").write_bytes(payload_raw)
for name,content in payload["source"].items():
 assert name in("publisher.py","upstream-index866-publisher.py","publisher-derivation.json")
 (ROOT/name).open("x").write(content)
publisher=(ROOT/"publisher.py").read_text();upstream=(ROOT/"upstream-index866-publisher.py").read_text()
proof=json.loads((ROOT/"publisher-derivation.json").read_bytes());inverse=publisher
for e in reversed(proof["edits"]):
 assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"])
assert inverse==upstream and hashlib.sha256(upstream.encode()).hexdigest()=="a019b648da274e0e0073d43b95ff7683592b3570b8a0df172e4466027c30a30d"
import ast
ast.parse(publisher);ast.parse(Path(__file__).read_bytes())
(ROOT/"source-validation.json").open("x").write(json.dumps(dict(status="PASS_COMPLETE_PUBLISHER_NAMESPACE_INVERSE_AND_AST",publisher_sha256=hashlib.sha256(publisher.encode()).hexdigest(),whole_source_inverse_equal=True,native_executed=False),sort_keys=True)+"\n")
(ROOT/"prepare-manifests.py").write_bytes(Path(__file__).read_bytes())
control=ROOT/"controls";control.mkdir(exist_ok=False)
for name,value in payload["controls"].items():
 p=control/name;assert p.parent==control;p.open("x").write(value)
def fact(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 h=hashlib.sha256()
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b)
 z=p.lstat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns)
 return dict(bytes=a.st_size,sha256=h.hexdigest())
def save(p,value):p.open("x").write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
report=json.loads((ARCH/"report.json").read_bytes())
assert fact(ARCH/"report.json")==payload["archive_report"]
assert report["status"]=="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK"
assert report["raw_files"]==5430 and report["member_count"]==5431
assert report["all_raw_member_bytes_sha256_mode_and_unique_census_rechecked"]and report["all_inputs_byte_mode_physical_unchanged"]
assert report["archive"]["sha256"]==payload["archive_sha256"]
manifest=json.loads((ARCH/"manifest.json").read_bytes())
assert manifest["exact_original508_source_population_verified"]and manifest["duplicated_installed_snapshot_members_excluded"]==12567
assert manifest["original_failed_source_preparation_retained"]and manifest["complete_Tensor_and_Saved_role_offset_scan_pass"]
assert fact(ARCH/"manifest.json")=={k:report["manifest"][k]for k in("bytes","sha256")}
parts=report["parts"];assert parts
joined=hashlib.sha256()
for i,p in enumerate(parts):
 path=Path(p["path"]);assert path==ARCH/("complete.tar.xz.part-%03d"%i)
 assert 0<p["bytes"]<=64*1024*1024 and fact(path)=={k:p[k]for k in("bytes","sha256")}
 with path.open("rb")as f:
  while b:=f.read(1<<20):joined.update(b)
assert sum(p["bytes"]for p in parts)==report["archive"]["bytes"]and joined.hexdigest()==report["archive"]["sha256"]
original_parts=parts
assert fact(ARCH/"complete.tar.xz")=={k:report["archive"][k]for k in("bytes","sha256")}
transport=ROOT/"transport6";transport.mkdir()
parts=[];joined=hashlib.sha256()
with (ARCH/"complete.tar.xz").open("rb")as f:
 i=0
 while b:=f.read(6*1024*1024):
  p=transport/("complete.tar.xz.part-%03d"%i)
  with p.open("xb")as o:o.write(b);o.flush();os.fsync(o.fileno())
  assert p.read_bytes()==b
  parts.append(dict(path=str(p),**fact(p)));joined.update(p.read_bytes());i+=1
assert len(parts)==69 and sum(x["bytes"]for x in parts)==report["archive"]["bytes"]and joined.hexdigest()==report["archive"]["sha256"]
save(ROOT/"transport.json",dict(status="PASS_SAME_ARCHIVE_COMPLETE6MIB_TRANSPORT",original_archive={k:report["archive"][k]for k in("bytes","sha256")},original_parts=original_parts,transport_parts=parts,original_archive_modified=False,original_parts_modified=False,raw_members_unchanged=True))
prefix="evidence/common2019-indexed331-complete/"
phases=[]
for i,p in enumerate(parts):
 row=dict(path=prefix+"transport6/"+Path(p["path"]).name,source=p["path"],bytes=p["bytes"],sha256=p["sha256"])
 phase=ROOT/("phase-%02d.json"%i);save(phase,dict(files=[row]))
 phases.append(dict(phase=i,manifest=str(phase),files=1,bytes=p["bytes"],kind="same_archive_6MiB_transport_part"))
metadata=[]
def add(source,relative):
 p=Path(source);metadata.append(dict(path=prefix+relative,source=str(p),**fact(p)))
for p in sorted(ARCH.rglob("*")):
 if not p.is_file():continue
 if p.parent==ARCH and(p.name=="complete.tar.xz"or p.name.startswith("complete.tar.xz.part-")):continue
 add(p,"archive/"+p.relative_to(ARCH).as_posix())
for name in("offsets.py","derivation.json","report.json","prepare.py","reader.py","indexed331-authority.json","indexed331-launch.py"):
 add(SAVED/name,"saved-supplement/"+name)
for name in("report.json","complete-session-offsets.json","reader.py"):
 add(SAVED/"indexed331"/name,"saved-supplement/indexed331/"+name)
for name in("driver-report.json","driver.py"):
 add(Path("/home/qian-qi/heptatorch-1b03-indexed331-current2019-run-v1")/name,"qualification/native-"+name)
for name in("derivation.json","source-proof.json","preparation.py"):
 add(Path("/home/qian-qi/heptatorch-1b03-indexed331-current2019-src-v2")/name,"source-census/"+name)
for name in("publisher.py","upstream-index866-publisher.py","publisher-derivation.json","source-validation.json","prepare-manifests.py","prepare-input.json","transport.json"):
 add(ROOT/name,"publication-source/"+name)
for p in sorted(control.iterdir()):add(p,"authority/"+p.name)
assert len({r["path"]for r in metadata})==len(metadata)
plan=dict(schema="heptatorch.indexed331.complete-evidence-publication-plan.v1",source_parent="94bb99fed95a66c7e0158a0d2f06f55e461626ed",
 branch="codex/hia-indexed331-full-raw-20261215",archive=report["archive"],archive_report=payload["archive_report"],
 archive_member_count=report["member_count"],raw_files=report["raw_files"],raw_bytes=report["raw_bytes"],parts=parts,original_parts_retained=original_parts,
 phase_count=len(parts)+1,archive_phases=phases,metadata_files_before_plan=len(metadata),metadata_bytes_before_plan=sum(p["bytes"]for p in metadata),
 maximum_archive_part_bytes=6*1024*1024,full_original_source_population=508,duplicated_installed_members_excluded=12567,
 separate_saved_producer_and_original_authority_retained=True,publication_complete=False)
save(ROOT/"publication-plan.json",plan);add(ROOT/"publication-plan.json","publication-plan.json")
assert sum(p["bytes"]for p in metadata)<=64000000
last=ROOT/("phase-%02d.json"%len(parts));save(last,dict(files=metadata))
phases.append(dict(phase=len(parts),manifest=str(last),files=len(metadata),bytes=sum(p["bytes"]for p in metadata),kind="complete_metadata_and_producers"))
out=dict(status="PASS_SAME_ARCHIVE_6MIB_TRANSPORT_AND_COMPLETE_MANIFESTS",archive_sha256=report["archive"]["sha256"],
 phases=phases,total_explicit_files=sum(p["files"]for p in phases),total_explicit_bytes=sum(p["bytes"]for p in phases),publication_executed=False)
save(ROOT/"manifest-preparation.json",out);print(json.dumps(out,sort_keys=True),flush=True)
