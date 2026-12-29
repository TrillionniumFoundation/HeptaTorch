"""Collect immutable actual v6 failure and v7 complete SOURCE pass."""
from pathlib import Path
import gzip,hashlib,json,os,tarfile,types
BASE=Path("/home/qian-qi/HeptaTorch-work")
PUB=BASE/"r47-source-final-io-39d4e389-publication-v7"
TOOLS=PUB/"tools/current_runtime/source_gate_final_io_r47_v1"
JOBS=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")
HELPER=BASE/"r47-source-cache-39d4e389-publication-v5-finalize.py"
raw=HELPER.read_bytes()
assert len(raw)==7112 and hashlib.sha256(raw).hexdigest()=="52edeedbfdb9722ae0e11827e3f6389db27681d8b97cf67c1442bc9168fd4cec"
M=types.ModuleType("_publication_helpers");M.__file__=str(HELPER)
exec(compile(raw,M.__file__,"exec"),M.__dict__)
pin,enc,put=M.pin,M.enc,M.put
STAGES=[
 ("v6","source-proof-pipeline-39d4e389-v6","3de9b135c50d61dc8a73a5bf64f2b2a19588c4ff8d034da57bff4ee97a714b94",
 ["1a2bfe296ce-49c7-10c0c","1a2bfe0d78f-49c7-10bcd","1a2bfe42e68-49c7-10c2b"],369,371),
 ("v7","source-final-readback-39d4e389-v7","2dd1958d7939e3050f3dedb97c1906cef9f5fd593ca1f48e94c39c21b667678b",
 ["1a2bfef37a6-49c7-10d7f","1a2bff05ef4-49c7-10db6","1a2bff1188d-49c7-10dd7"],371,373)]
TRANSPORT=("request.json","runner.py","launch.json","owner-intent.json","started.json",
 "child.json","exit.json","exit.witness.json","stdout.log","stderr.log")
def filepin(path):
 h=hashlib.sha256();size=0
 with path.open("rb")as f:
  for block in iter(lambda:f.read(1048576),b""):size+=len(block);h.update(block)
 return dict(bytes=size,sha256=h.hexdigest())
def archive(path,base,names):
 with path.open("xb")as f:
  with gzip.GzipFile(fileobj=f,mode="wb",compresslevel=1,mtime=0)as gz:
   with tarfile.open(fileobj=gz,mode="w")as tar:
    for name in names:
     info=tar.gettarinfo(str(base/name),arcname=name)
     info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
     with (base/name).open("rb")as stream:tar.addfile(info,stream)
  f.flush();os.fsync(f.fileno())
 return dict(path=str(path),**filepin(path))
def manifest(root):
 rows={p.relative_to(root).as_posix():filepin(p)for p in sorted(root.rglob("*"))
 if p.is_file()and p!=root/"MANIFEST.json"}
 put(root/"MANIFEST.json",enc(dict(schema="r47.source-final-io.publication-manifest.v1",
 scope="All regular files; excludes only this root MANIFEST.json",file_count=len(rows),files=rows)))
 return dict(manifest=filepin(root/"MANIFEST.json"),files=len(rows)+1)
def main():
 PUB.mkdir(parents=True,exist_ok=False);TOOLS.mkdir(parents=True)
 put(TOOLS/"COLLECT_PUBLICATION.py",Path(__file__).read_bytes())
 put(TOOLS/"PARENT_PUBLICATION_HELPERS.py",raw)
 for name,file in [
 ("FINAL_PROOF_WRITES.py","r47-source-proof-pipeline-39d4e389-v6-module.py"),
 ("PREPARE_PIPELINE.py","r47-source-proof-pipeline-39d4e389-v6-prepare.py"),
 ("VERIFY_PIPELINE.py","r47-source-proof-pipeline-39d4e389-v6-verify.py"),
 ("PREPARE_FINAL_READBACK.py","r47-source-final-readback-39d4e389-v7-prepare.py"),
 ("VERIFY_FINAL_READBACK.py","r47-source-final-readback-39d4e389-v7-verify.py")]:
  put(TOOLS/name,(BASE/file).read_bytes())
 roots={};summaries={}
 for version,stage,expected,jobs,before_count,after_count in STAGES:
  source=BASE/("r47-"+stage);valid=PUB/"validation"/("r47-"+stage)
  valid.mkdir(parents=True)
  control_raw=(source/"controls/CONTROL_MANIFEST.json").read_bytes()
  assert pin(control_raw)["sha256"]==expected
  control=json.loads(control_raw)
  assert {p.relative_to(source/"controls").as_posix()for p in (source/"controls").rglob("*")if p.is_file()}==set(control["files"])|{"CONTROL_MANIFEST.json"}
  for name,row in control["files"].items():
   b=(source/"controls"/name).read_bytes();assert pin(b)==row
   put(TOOLS/("controls-"+version)/name,b)
  put(TOOLS/("controls-"+version)/"CONTROL_MANIFEST.json",control_raw)
  put(valid/"PREPARE_RESULT.json",(source/"PREPARE_RESULT.json").read_bytes())
  receipts=source/"actual/receipts"/stage
  receipt=json.loads((receipts/"RECEIPT.json").read_bytes())
  outer=json.loads((source/"actual/FINAL_REPORT.json").read_bytes())
  observation=json.loads((receipts/"OBSERVED_CGROUP.json").read_bytes())
  assert receipt["output_complete"]and receipt["observation_check"]is True
  assert receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648
  assert observation["runtime_max_seconds"]==180 and observation["memory_max"]=="2147483648"
  assert observation["systemd_properties"]["RuntimeMaxUSec"]=="3min"
  assert receipt["error"]is None and receipt["supervisor_timeout"]is False
  assert receipt["exit_code"]==(1 if version=="v6"else 0)
  phases=[json.loads(line)["structure_phase"]for line in (receipts/"stdout.log").read_text().splitlines()
  if "structure_phase"in json.loads(line)]
  selected={p.relative_to(source).as_posix():filepin(p)for directory in("actual","proposal")
  for p in sorted((source/directory).rglob("*"))if p.is_file()
  and "candidate"not in p.relative_to(source).parts}
  small={n:r for n,r in selected.items()if r["bytes"]<=1048576}
  large={n:r for n,r in selected.items()if r["bytes"]>1048576}
  for name,row in small.items():
   b=(source/name).read_bytes();assert pin(b)==row;put(valid/name,b)
  dest=source/"publication-collection";dest.mkdir(exist_ok=False)
  all_archive=archive(dest/"ALL_RECORDS.tar.gz",source,sorted(selected))
  small_archive=archive(dest/"SMALL_RECORDS.tar.gz",source,sorted(small))
  assert all(filepin(source/name)==row for name,row in selected.items())
  put(valid/"collection/ARTIFACT_MANIFEST.json",enc(selected))
  put(valid/"collection/SMALL_RECORDS.tar.gz",(dest/"SMALL_RECORDS.tar.gz").read_bytes())
  for label,job in zip(("prepare","controls","source"),jobs):
   for name in TRANSPORT:put(valid/"transport"/label/name,(JOBS/job/name).read_bytes())
  test_name=("r47-source-proof-pipeline-39d4e389-v6-controls-test"if version=="v6"
  else"r47-source-final-readback-39d4e389-v7-io-controls")
  test=(BASE/test_name/"REPORT.json").read_bytes()
  assert json.loads(test)["status"].startswith("PASS_")
  put(TOOLS/"records"/version/"IO_CONTROLS.json",test)
  summary=dict(schema="r47.source-final-io.actual-stage.v1",version=version,
  source_root=str(source),status=outer["status"],full_SOURCE_admission=outer["full_SOURCE_admission"],
  stage_exit_code=receipt["exit_code"],elapsed_seconds=receipt["elapsed_seconds"],
  original_cgroup_limits=dict(seconds=180,memory_bytes=2147483648),
  observed_cgroup=receipt["observed_cgroup"],all_prior_assertions_retained=[before_count,after_count],
  phases=phases,selected_members=len(selected),included_members=len(small),
  omitted_large_members=large,all_records_archive=all_archive,small_records_archive=small_archive,
  source_index=outer.get("source_index"),latest_current110_full_SOURCE_admission=None,
  scope="Historical c6d8 view endpoint only. No qualification transfer to current110.")
  put(valid/"PUBLICATION.json",enc(summary));summaries[version]=summary
  table="\n".join("| "+p["name"]+" | "+format(p["elapsed_ns"]/1e9,".9f")+" |"for p in phases)
  readme=("# Actual SOURCE "+version+"\n\n"+outer["status"]+"\n\n"+
  "Stage exit "+str(receipt["exit_code"])+" after "+format(receipt["elapsed_seconds"],".9f")+
  " seconds. The original observed 180-second / 2-GiB cgroup limit is retained. "+
  "The full admission field is "+str(outer["full_SOURCE_admission"])+".\n\n"+
  "This is the historical c6d8 view endpoint; latest current110 qualification remains open. "+
  "All prior assertions remain ("+str(before_count)+" to "+str(after_count)+"). "+
  "The original runner, supervisor, model callables/populations and limits remain. "+
  "No model results are cached and no new processes are introduced.\n\n"+
  "## Durable phases\n\n| Phase | Elapsed seconds |\n| --- | ---: |\n"+table+"\n\n"+
  "## Records\n\nactual/ includes complete outer and supervisor evidence. proposal/ includes "+
  "selected files at most 1 MiB. collection/ARTIFACT_MANIFEST.json pins all actual/proposal "+
  "regular files except directories named candidate. PUBLICATION.json pins every omitted "+
  "large file and the complete remote archive. transport/ preserves raw H requests, "+
  "runner/launch/start/exit/witness bytes and complete logs. A successful transient unit "+
  "may be collected after exit; runtime limits are verified from OBSERVED_CGROUP, not "+
  "the absent unit's default terminal fields. Each manifest excludes only itself.\n")
  put(valid/"README.md",readme.encode());roots[valid.relative_to(PUB).as_posix()]=manifest(valid)
 tool_readme="""# Exact final SOURCE I/O scheduling

v6 preserves the original final proof dictionary, encoder, compressor, complete
decompression checks and original write/fsync/full-readback functions. Encoding
remains sequential. Two threads overlap original I/O with encoding; pending
payloads are bounded at 16 MiB and larger values write synchronously. All
writes join and the original put binding is restored before pins are used.
The byte bound is not a process-memory observation. The existing independent
candidate write pool grows from four to eight threads.

v7 retains every original SOURCE read/put call AST. It runs independent small
metadata writes in groups of 2, 3 and 2, then uses eight threads for independent
final reads. Each task retains the original stability/hash/byte assertions
and returns no full byte buffers. All reads join before the final index.

v6 retains all 369 preceding assertions and adds two; v7 retains all 371 and
adds two. Both complete control closures and reversible edit records are here.
The original 180-second / 2-GiB cgroup, runner, supervisor, Owner cache v3,
model callables and populations are unchanged. No new processes are added.

v6 controls pass six complete byte pairs and six failures. v7 controls pass
seven metadata byte pairs, 32 complete reads and four failures. Full actual
v6/v7 terminals are in the paired validation packages. v7 completes the
historical c6d8 view SOURCE gate; latest current110 qualification remains open.
"""
 put(TOOLS/"README.md",tool_readme.encode())
 put(TOOLS/"PUBLICATION.json",enc(dict(schema="r47.source-final-io.publication.v1",stages=summaries)))
 roots[TOOLS.relative_to(PUB).as_posix()]=manifest(TOOLS)
 names=sorted(p.relative_to(PUB).as_posix()for p in PUB.rglob("*")if p.is_file())
 package=archive(BASE/"r47-source-final-io-39d4e389-publication-v7.tar.gz",PUB,names)
 delivery=dict(schema="r47.source-final-io.delivery.v1",publication_root=str(PUB),
 archive=package,roots=roots,latest_current110_full_SOURCE_admission=None)
 put(PUB/"DELIVERY.json",enc(delivery));print(json.dumps(delivery,sort_keys=True))
if __name__=="__main__":main()
