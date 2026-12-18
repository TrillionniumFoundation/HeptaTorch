import hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
SPEC=json.load(sys.stdin)
BASE=Path("/tmp/HeptaTorch-empty48-native-commit-source-v2/repository")
PRODUCTION=Path("/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/repository")
OUT=Path("/tmp/HeptaTorch-training-union-empty48-source-v1")
ROOT=OUT/"repository"
OUT.mkdir(parents=True,exist_ok=False)
ROOT.mkdir()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==a.st_size
 return raw,pin(raw)
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
sources={x["path"]:x for x in SPEC["new_files"]}
lock=json.loads(sources["tests/current_training_union_empty_v1/native-source-lock.json"]["content"])
expected=dict(lock["files"])
expected["tests/current_training_union_empty_v1/native-source-lock.json"]={k:sources["tests/current_training_union_empty_v1/native-source-lock.json"][k] for k in ("bytes","sha256")}
baseline={}
for rel,want in sorted(expected.items()):
 assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
 if rel in sources:
  raw=sources[rel]["content"].encode();assert pin(raw)=={k:sources[rel][k] for k in ("bytes","sha256")}
 else:
  actual=BASE/rel if (BASE/rel).exists() else PRODUCTION/rel
  raw,observed=identity(actual);baseline[str(actual)]=observed
 assert pin(raw)==want,rel
 target=ROOT/rel;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(raw)
assert set(sources)<=set(expected)
save(OUT/"restoration.json",dict(files=expected,baseline=baseline,new_source_files=len(sources)))
rp=ROOT/"tools/ci/common2699_original_groups_v1/resource.py"
assert identity(rp)[1]==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
s=importlib.util.spec_from_file_location("empty48_v2_original_resource",rp);resource=importlib.util.module_from_spec(s);s.loader.exec_module(resource)
limits=dict(schema="heptatorch.empty48.union3168.source-resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,sample_interval_seconds=2,timeout_seconds=600)
initial=resource.observation(OUT,OUT);assert resource.violation(initial,limits,startup=True) is None
save(OUT/"resource-start.json",dict(profile=limits,actual=initial))
HERE=ROOT/"tests/current_training_union_empty_v1";ref=Path("/tmp/HeptaTorch-f64-sgd-empty48-reference-v1")
plan=[
 ("consumer-inverse",[str(HERE/"check_consumer.py")]),
 ("source",[str(HERE/"check_native_source.py"),"--lock-sha256",SPEC["lock_sha256"],"--observations",str(ref/"reference/observations.jsonl.gz"),"--output",str(OUT/"source-check")]),
 ("fault-controls",[str(HERE/"check_owner_commit.py")]),
 ("reference",[str(HERE/"check_complete_reference.py"),"--reference",str(ref),"--output",str(OUT/"complete-reference")]),
 ("runner-help",[str(HERE/"run.py"),"--help"]),
 ("gate-help",[str(HERE/"gate_stage.py"),"--help"])]
save(OUT/"plan.json",plan)
started=time.monotonic();result=dict(status="RUNNING",processes={},sources=len(expected),native_executed=False,Torch_executed=False)
try:
 for label,args in plan:
  process=resource.execute([sys.executable,"-I","-S","-B",*args],OUT/"control"/label,600,OUT,OUT,limits)
  result["processes"][label]=process
  assert process.get("exit_code")==0 and process.get("stdout_EOF") and process.get("stderr_EOF") and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error"))
  assert (OUT/"control"/label/"runner.stderr").read_bytes()==b""
 after={rel:identity(ROOT/rel)[1] for rel in expected}
 assert after==expected and {path:identity(path)[1] for path in baseline}==baseline
 final=resource.observation(OUT,OUT);assert resource.violation(final,limits) is None
 save(OUT/"inputs-after.json",after)
 result.update(status="PASS_ALL559_SOURCE_AND_COMPLETE48_REFERENCE_WITH14_FAULT_CONTROLS",all_sources_unchanged=True,all_baseline_sources_unchanged=True,actual_reference_cases=48,actual_reference_sgd_steps=144,negative_controls=14,final_resource=final)
except BaseException:
 result.update(status="FAIL_COMPLETE_EMPTY48_UNION3168_SOURCE_RETAINED",traceback=traceback.format_exc());raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started;save(OUT/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","sources","actual_reference_cases","negative_controls","elapsed_seconds")}),flush=True)
