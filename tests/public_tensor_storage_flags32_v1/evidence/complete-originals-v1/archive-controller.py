import base64,hashlib,importlib.util,io,json,stat,sys,tarfile,time
from pathlib import Path
R=Path("/tmp/HeptaTorch-storage32-flags-fixed-reference-H-v1")
E=Path("/tmp/HeptaTorch-storage32-flags-complete-originals-v1");E.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
 b=p.read_bytes();t=p.lstat()
 assert all(getattr(s,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"))and len(b)==s.st_size
 return b,s
result=json.loads(stable(R/"report.json")[0]);assert result["status"]=="PASS_COMPLETE_STORAGE32_FLAGS_REFERENCE_AND_CUSTODY"and result["cases"]==32 and result["snapshots"]==96
paths=set(p for p in R.rglob("*")if p.is_file());expected={}
assert not any(p.is_symlink()for p in R.rglob("*"))
reference=json.loads(stable(R/"reference/report.json")[0]);assert reference["entire_before_after_custody_equal"]and reference["all_inputs_unchanged"]
for field in("inputs","fixed_sources"):
 for name,want in reference[field].items():
  identity={k:want[k]for k in("bytes","sha256")}
  if name in expected:assert expected[name]==identity
  expected[name]=identity;paths.add(Path(name))
before=stable(Path(reference["before"]["path"]))[0];after=stable(Path(reference["after"]["path"]))[0]
assert before==after and pin(before)=={k:reference["before"][k]for k in("bytes","sha256")}and pin(after)=={k:reference["after"][k]for k in("bytes","sha256")}
environment=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json');paths.add(environment);expected[str(environment)]=reference["environment"]
job=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28e5fb51f-774e-8a28")
terminal=json.loads(stable(job/"exit.json")[0]);assert terminal["exit_code"]==0 and not terminal.get("timed_out")and not terminal.get("cancelled")
for name in("request.json","started.json","exit.json","exit.witness.json","stdout.log","stderr.log"):paths.add(job/name)
records=[]
for p in sorted(paths):
 b,s=stable(p)
 if str(p)in expected:assert pin(b)==expected[str(p)]
 name=p.relative_to(R).as_posix()if p.is_relative_to(R)else("external/"+p.as_posix().lstrip("/"))
 records.append(dict(path=name,original_path=str(p),**pin(b),mode=stat.S_IMODE(s.st_mode),dev=s.st_dev,ino=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink))
assert len({r["path"]for r in records})==len(records)
index=dict(schema="heptatorch.scalar66.complete-workbench-index.v1",scope="Complete Storage flags32 independent reference execution: all source/checker/control/worker originals, all14 Tensor fields, all32 cases and96 snapshots, both full private custody inventories, unchanged original eleven predicate sources and durable worker streams. Private installed binary bodies are not duplicated; their full fixed inventories are preserved.",source=dict(bytes=8854,sha256="41dc355383c46ac6f72c5344758c4797b4de7d2f877d1545f34bd00930d72dc6"),native=None,file_count=len(records),total_file_bytes=sum(r["bytes"]for r in records),files=records,original_physical_identities_are_historical=True,restored_copies_are_new_physical_objects=True)
index_raw=dump(index);(E/"complete-index.json").write_bytes(index_raw)
archive=E/"complete-originals.tar.xz";started=time.monotonic()
with tarfile.open(archive,mode="w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
 def add(name,b,mode):
  t=tarfile.TarInfo(name);t.size=len(b);t.mode=mode;t.uid=t.gid=t.mtime=0;t.uname=t.gname="";tf.addfile(t,io.BytesIO(b))
 add("complete-index.json",index_raw,0o644)
 for row in records:
  b,s=stable(Path(row["original_path"]));assert pin(b)=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(s.st_mode)==row["mode"]and s.st_ino==row["ino"]and s.st_ctime_ns==row["ctime_ns"]
  add("workbench/"+row["path"],b,row["mode"])
raw=archive.read_bytes();parts=[];(E/"transport").mkdir()
for number,offset in enumerate(range(0,len(raw),524288)):
 part=raw[offset:offset+524288];name="transport/part-%05d.b64"%number;encoded=base64.b64encode(part)+b"\n";(E/name).write_bytes(encoded)
 parts.append(dict(path=name,offset=offset,encoded=pin(encoded),decoded=pin(part)))
(E/"transport-index.json").write_bytes(dump(dict(schema="heptatorch.complete-archive-transport.v1",archive=pin(raw),index=pin(index_raw),parts=parts)))
restored=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/repository/tests/optimizer_joint3815_regressions_v1/actual-v1/restore.py").read_bytes()
assert pin(restored)==dict(bytes=3360,sha256="5b64f7e1f4915dd4b6f4b391b664e6bebd52ae2b0b3b51a0f5c29c15a97194b5")
(E/"restore.py").write_bytes(restored);(E/"restore.py").chmod(0o644)
process=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py");assert pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("joint3836_archive_original_supervisor",process);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
C=E/"verification-control";C.mkdir()
argv=[sys.executable,"-I","-S","-B",str(E/"restore.py"),"--transport-root",str(E),"--verify-only","--report",str(E/"verification.json")]
(C/"request-intent.json").write_bytes(dump(dict(argv=argv,cwd=str(E),timeout_seconds=1200)))
t=P.execute(argv,C,1200,cwd=E,mirror_stderr=False);(C/"terminal.json").write_bytes(dump(t))
assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
v=json.loads((E/"verification.json").read_bytes())
assert v["status"]=="PASS_COMPLETE_ARCHIVE_VERIFIED"and v["file_count"]==index["file_count"]and v["total_file_bytes"]==index["total_file_bytes"]
report=dict(status="PASS_ALL_STORAGE32_REFERENCE_ORIGINALS_ARCHIVED_AND_INDEPENDENTLY_VERIFIED",files=index["file_count"],total_file_bytes=index["total_file_bytes"],archive=pin(raw),index=pin(index_raw),parts=len(parts),seconds=time.monotonic()-started,original_restorer=pin(restored),source=index["source"],native=index["native"],verification=pin((E/"verification.json").read_bytes()),verification_terminal=t,existing_complete_workbench_modified=False,HIA_native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False)
(E/"report.json").write_bytes(dump(report));print(json.dumps({k:v for k,v in report.items()if k!="verification_terminal"},sort_keys=True),flush=True)
