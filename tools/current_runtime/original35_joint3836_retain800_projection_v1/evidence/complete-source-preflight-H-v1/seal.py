#!/usr/bin/env python3
"""Seal every retain800 source/preflight byte plus its complete source-only input basis."""
import base64, hashlib, io, json, shutil, stat, tarfile
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-original35-projection-retain800-H-v1")
OUT=Path("/tmp/HeptaTorch-original35-retain800-complete-publication-H-v1")
BASIS=Path("/tmp/HeptaTorch-joint3836-public-Make-v1/actual/inputs/build-basis")
SOURCE=Path("/tmp/HeptaTorch-joint3836-public-Make-v1/actual/source/aggregate.hepta")
CANONICAL=Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository/tools/current_runtime/source/runtime.hepta")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(st):return(st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_nlink,st.st_mtime_ns,st.st_ctime_ns)
def read(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode)and before.st_nlink==1
 raw=path.read_bytes();assert ident(before)==ident(path.lstat())and len(raw)==before.st_size
 return raw,stat.S_IMODE(before.st_mode)
run=json.loads((ROOT/"actual-v1/preflight/report.json").read_bytes())
outer=json.loads((ROOT/"actual-v1/report.json").read_bytes())
status=json.loads((ROOT/"H-control/status.json").read_bytes())
assert run["status"]=="PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY"
assert run["all_original800_in_actual_partition"]and run["complete_two_layer_inverse"]
assert run["functions"]==3632 and len(run["units"])==31
assert run["partition_capacity"]["external_call_sites"]==31533
assert outer["status"]=="PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY"
assert status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]
assert not status["timed_out"]and not status["cancelled"]
for channel,size in(("stdout",2649),("stderr",0)):
 raw=(ROOT/"H-control"/channel).read_bytes()
 assert len(raw)==size==status["log_bytes"][channel]["stored"]==status["log_bytes"][channel]["seen"]
 assert status["log_synced"][channel]and not status["log_truncated"][channel]
t=outer["terminal"]
assert t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
assert t["timeout_seconds"]==1200
assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
assert not any(run[k]for k in("compiler_executed","linker_executed","native_executed","Torch_executed","original35_qualified"))
entries=[]
for path in sorted(p for p in ROOT.rglob("*")if p.is_file()):
 entries.append(("run/"+path.relative_to(ROOT).as_posix(),path))
entries.extend([("inputs/full3836.hepta",SOURCE),("inputs/canonical800.hepta",CANONICAL)])
for relative in("package/project.py","package/capacity/partition.py","package/capacity/partition-inverse.json"):
 entries.append(("inputs/build-basis/"+relative,BASIS/relative))
frozen=BASIS/"package/capacity/frozen-builder"
for path in sorted(p for p in frozen.rglob("*")if p.is_file()):
 entries.append(("inputs/build-basis/"+path.relative_to(BASIS).as_posix(),path))
assert len(entries)==len({name for name,path in entries})
OUT.mkdir(exist_ok=False);PUB=OUT/"publication";PUB.mkdir();(PUB/"transport").mkdir()
archive=OUT/"complete-source-preflight.tar.xz";rows=[];identities={}
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tf:
 for name,path in entries:
  raw,mode=read(path);identities[str(path)]=ident(path.lstat())
  row=dict(path=name,mode=mode,**pin(raw));rows.append(row)
  member=tarfile.TarInfo("workbench/"+name);member.size=len(raw);member.mode=mode;member.mtime=0
  tf.addfile(member,io.BytesIO(raw))
 index=dict(schema="heptatorch.scalar66.complete-workbench-index.v1",
  root_at_sealing=str(ROOT),files=rows,file_count=len(rows),total_file_bytes=sum(r["bytes"]for r in rows),
  input_origins={name:str(path)for name,path in entries if name.startswith("inputs/")},
  all_regular=True,all_complete_bytes=True,tar_metadata_normalized=True,
  original_H_physical_identity_claimed_for_copies=False)
 ib=encoded(index);member=tarfile.TarInfo("complete-index.json");member.size=len(ib);member.mode=0o644;member.mtime=0
 tf.addfile(member,io.BytesIO(ib))
for(row,(name,path))in zip(rows,entries,strict=True):
 raw,mode=read(path);assert pin(raw)=={k:row[k]for k in("bytes","sha256")}and mode==row["mode"]
 assert identities[str(path)]==ident(path.lstat())
data=archive.read_bytes();parts=[]
for n,start in enumerate(range(0,len(data),196608)):
 raw=data[start:start+196608];body=base64.b64encode(raw)+b"\n";name=f"transport/part-{n:05d}.b64"
 (PUB/name).write_bytes(body);parts.append(dict(path=name,offset=start,decoded=pin(raw),encoded=pin(body)))
transport=dict(schema="heptatorch.complete-archive-transport.v1",archive=pin(data),index=pin(ib),parts=parts,
 encoding="base64, each part independently decoded, concatenate decoded bytes",part_binary_bytes=196608)
(PUB/"transport-index.json").write_bytes(encoded(transport));(PUB/"complete-index.json").write_bytes(ib)
for path,name in((ROOT/"sealing/restore.py","restore.py"),(ROOT/"sealing/seal.py","seal.py"),
 (ROOT/"actual-v1/preflight/report.json","complete-preflight-report.json"),
 (ROOT/"actual-v1/report.json","complete-outer-report.json"),
 (ROOT/"actual-v1/preflight/projection/report.json","complete-projection-report.json"),
 (ROOT/"actual-v1/preflight/projection/inverse.json","complete-two-layer-inverse.json"),
 (ROOT/"actual-v1/preflight/partition/partition.json","complete-partition-report.json")):
 shutil.copyfile(path,PUB/name)
report=dict(schema="heptatorch.original800.complete-source-preflight-seal.v1",
 status="PASS_ALL_RETAIN800_SOURCES_OUTPUTS_INPUTS_AND_CONTROLS_SEALED",
 files=len(rows),total_file_bytes=index["total_file_bytes"],archive=pin(data),index=pin(ib),parts=len(parts),
 complete_project_removed_bodies_included=True,complete_original_and_augmented_projections_included=True,
 complete_selected31_partition_units_included=True,complete_full3836_and_canonical800_included=True,
 entire_original_source_planner_basis_included=True,all_complete_bytes_and_modes_unchanged=True,
 source_commit="a8dd41829b32fcf645b5ebab1dd399a2dfe0ca3b",actual_job="1a28e1aa982-774e-8721",
 preflight_report=pin((PUB/"complete-preflight-report.json").read_bytes()),
 source=run["source"],original_projection=run["original_projection"],projected=run["projected"],
 functions=run["functions"],units=31,external_call_sites=31533,
 compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
 original35_qualified=False,whole_pytorch_rewrite_complete=False)
(PUB/"sealing-report.json").write_bytes(encoded(report))
(PUB/"README.md").write_text("# Complete actual retain800 source and preflight\n\nThis archive preserves every file of the frozen14-source package, the whole actual preflight tree, all original removed bodies and both projections, the complete two-layer inverse, every actual partition unit and capacity record, and all original process/H controls. It additionally contains the whole fixed full3836 source, canonical800 source, and the unchanged complete source planner basis needed for fresh reproduction. No compiler, linker, runtime or Torch was executed by this source preflight.\n\nThe original3630 projection remains separate and unchanged. The retained3632 projection adds exactly two original convolution bodies. Actual original31-unit planning passed with31533 external calls; all800 old definitions are present. The16MiB image limit and all numerical gates require the separate new cold image and its actual gate executions.\n\nUse restore.py --verify-only --report PATH for complete transport and member verification, or --output FRESH_PATH --report PATH to restore all full files. Use restored run/source-package/run_supervised.py with explicit --source inputs/full3836.hepta, --basis inputs/build-basis, --canonical-source inputs/canonical800.hepta, and source-lock7daf46933962929cf76ce912952456d481ce488994afbf8896bbbc9ae9a9bede to repeat the source preflight into a new output directory. Restored copies do not inherit original physical identities or qualification.\n")
for path in PUB.rglob("*"):
 if path.is_file():path.chmod(0o644)
print(json.dumps(report,sort_keys=True),flush=True)
