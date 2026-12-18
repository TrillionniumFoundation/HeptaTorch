import hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
spec=json.load(sys.stdin);out=Path("/data/heptatorch-combined3397-owner28-r148-v2");root=out/"repository";out.mkdir(parents=True,exist_ok=False);root.mkdir()
base=Path("/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/repository")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();c=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"));return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
own={x["path"]:x for x in spec["files"]};lp="tools/current_runtime/combined_training_owner3397_r148_v1/owner28-v2/build-inputs-lock.json"
wanted=dict(json.loads(own[lp]["content"])["files"]);wanted[lp]={k:own[lp][k] for k in ("bytes","sha256")}
wanted["tools/ci/common2699_original_groups_v1/resource.py"]=dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
wanted["tests/current_runtime_process.py"]=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
before={}
for name,expected in sorted(wanted.items()):
 assert not Path(name).is_absolute() and ".." not in Path(name).parts
 b=own[name]["content"].encode() if name in own else read(base/name);assert pin(b)==expected,name
 if name not in own:before[str(base/name)]=expected
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
assert set(own)<=set(wanted)
rp=root/"tools/ci/common2699_original_groups_v1/resource.py";s=importlib.util.spec_from_file_location("outer_original_resource",rp);resource=importlib.util.module_from_spec(s);s.loader.exec_module(resource)
limits=dict(schema="heptatorch.combined3397.owner28-resource.r148.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
initial=resource.observation(out,out);assert resource.violation(initial,limits,startup=True) is None
save(out/"resource-start.json",dict(profile=limits,actual=initial));save(out/"source-inputs.json",wanted)
argv=[sys.executable,"-I","-S","-B",str(root/"tools/current_runtime/combined_training_owner3397_r148_v1/owner28-v2/probe.py"),str(root/"tools/current_runtime/combined_training_owner3397_r148_v1/owner28-v2/actual-config.json")]
process=resource.execute(argv,out/"control",3600,out,out,limits)
result=dict(status="FAIL_COMPLETE_OWNER28_RETAINED",process=process,native_application_executed=True,Torch_executed=False,numerical_qualification_transferred=False)
try:
 assert process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error"))
 assert (out/"control/runner.stderr").read_bytes()==b""
 assert {name:pin(read(root/name)) for name in wanted}==wanted and {name:pin(read(name)) for name in before}==before
 r=json.loads(read(out/"actual/report.json"));assert r["status"]=="PASS_COMPLETE_EXCLUDED_OWNER_CONTROLS" and r["cases"]==28 and r["failed_cases"]==[] and r["all_inputs_unchanged"] and len(r["rows"])==28
 assert all(row["status"]=="PASS_WHOLE_PAIRED_CONTROL" and row["differences"]==[] and all(v["status"]=="PASS_COMPLETE_ORIGINAL_OBSERVER" and v["native_exit_code"]==0 for v in row["observations"].values()) for row in r["rows"])
 assert r["complete_Owner_endpoints"]==2*r["frames"] and r["frames"]>0
 final=resource.observation(out,out);assert resource.violation(final,limits) is None
 result.update(status=r["status"],cases=r["cases"],frames=r["frames"],complete_Owner_endpoints=r["complete_Owner_endpoints"],complete_report=pin(read(out/"actual/report.json")),all_inputs_unchanged=True,final_resource=final)
except BaseException:
 result["traceback"]=traceback.format_exc();raise
finally:save(out/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","cases","frames","complete_Owner_endpoints","complete_report")}),flush=True)
