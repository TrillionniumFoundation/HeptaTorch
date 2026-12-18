from pathlib import Path
import ast,hashlib,importlib.util,json,os,sys
root=Path("/tmp/HeptaTorch-l1-loss3599-public192-reference-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
payload=json.load(sys.stdin);need(len(payload["files"])==12,"all frozen reference files")
root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
for row in payload["files"]:
 rel=Path(row["path"]);need(len(rel.parts)==1 and not rel.is_absolute(),"flat ordinary package")
 data=row["content"].encode();need(pin(data)==dict(bytes=row["bytes"],sha256=row["sha256"]),"complete reference payload pin")
 path=package/rel
 with path.open("xb") as f:f.write(data)
 path.chmod(0o644);need(path.read_bytes()==data and path.stat().st_nlink==1,"full staged source")
 if path.suffix==".py":ast.parse(data,filename=str(path))
source=json.loads((package/"source-index.json").read_bytes())
need(set(source["files"])|{"source-index.json"}=={p.name for p in package.iterdir()},"exact complete frozen package")
for name,want in source["files"].items():need(pin((package/name).read_bytes())==want,"complete source index entry")
inverse_rows=[]
for name in ("run","collect"):
 before=(package/("basis-"+name+".py")).read_bytes();after=(package/(name+".py")).read_bytes()
 record=json.loads((package/(name+"-inverse.json")).read_bytes());need(pin(before)==record["original"] and pin(after)==record["derived"],"complete controller identities")
 forward=before.decode();reverse=after.decode()
 for edit in record["changes"]:
  need(forward.count(edit["before"])==edit["count"],"unique forward source substitution")
  forward=forward.replace(edit["before"],edit["after"])
 for edit in reversed(record["changes"]):
  need(reverse.count(edit["after"])==edit["count"],"unique inverse source substitution")
  reverse=reverse.replace(edit["after"],edit["before"])
 need(forward.encode()==after and reverse.encode()==before,"entire original fixed controller recovered")
 inverse_rows.append(dict(name=name,original=pin(before),derived=pin(after),complete_original_file_inverse=True))
plan=json.loads((package/"cases.json").read_bytes())
need(len(plan["cases"])==plan["expected_case_count"]==192 and sum(len(x["cycles"]) for x in plan["cases"])==plan["expected_cycle_count"]==288 and sum(x["expected_snapshot_count"] for x in plan["cases"])==plan["expected_snapshot_count"]==1680,"complete frozen matrix population")
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
save(root/"source-admission.json",dict(status="PASS_FULL_REFERENCE_SOURCE_AND_ORIGINAL_CONTROLLER_INVERSES",files=12,manifest=pin((package/"source-index.json").read_bytes()),cases=192,cycles=288,snapshots=1680,inverses=inverse_rows,numerical_qualification=False))
supervisor=Path("/tmp/HeptaTorch-l1-loss3599-native-H-v1/native-sampled-v1/sampler-repository/tests/current_runtime_process.py")
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original supervisor")
sp=importlib.util.spec_from_file_location("l1_reference_original_supervisor",supervisor);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
env=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
argv=[sys.executable,"-I","-S","-B",str(package/"run.py"),"--environment",str(env),"--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","--source-manifest-sha256",pin((package/"source-index.json").read_bytes())["sha256"],"--output",str(root/"actual")]
out=root/"process";out.mkdir();save(out/"request.json",dict(argv=argv,cwd=str(root),timeout_seconds=1500))
terminal=P.execute(argv,out,1500,cwd=root,mirror_stderr=True);save(out/"terminal.json",terminal)
need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual fixed reference coordinator")
report=json.loads((root/"actual/report.json").read_bytes())
need(report["status"]=="PASS_FIXED_TORCH_L1_LOSS_PUBLIC_AND_FULL_CUSTODY" and report["cases"]==192 and report["cycles"]==288 and report["snapshots"]==1680,"complete fixed reference result")
save(root/"report.json",dict(status="PASS_FIXED_L1_PUBLIC192_REFERENCE",cases=192,cycles=288,snapshots=1680,actual_report=pin((root/"actual/report.json").read_bytes()),process=terminal,native_executed=False,numerical_qualification=False))
print(json.dumps(dict(status="PASS_FIXED_L1_PUBLIC192_REFERENCE",cases=192,cycles=288,snapshots=1680)),flush=True)
