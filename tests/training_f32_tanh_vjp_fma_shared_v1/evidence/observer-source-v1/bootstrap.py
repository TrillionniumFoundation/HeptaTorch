import hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
spec=json.load(sys.stdin);out=Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-observed-pair-v1");root=out/"repository";out.mkdir(parents=True,exist_ok=False);root.mkdir()
base=Path("/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/repository")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();c=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"));return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
own={x["path"]:x for x in spec["files"]};lp="tests/training_f32_tanh_vjp_fma_shared_v1/observer-source-lock.json"
wanted={str(Path(lp).parent/name):value for name,value in json.loads(own[lp]["content"])["files"].items()};wanted[lp]={k:own[lp][k] for k in ("bytes","sha256")}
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
limits=dict(schema="heptatorch.f32-tanh-vjp-fma.observed-pair-resource.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
initial=resource.observation(out,out);assert resource.violation(initial,limits,startup=True) is None
save(out/"resource-start.json",dict(profile=limits,actual=initial));save(out/"source-inputs.json",wanted)
argv=[sys.executable,"-I","-S","-B",str(root/"tests/training_f32_tanh_vjp_fma_shared_v1/observe.py"),"--paired","/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build","--source-lock-sha256","4ba3515d9e807b0999856076a7a9bcd74894a85a29d92e425dbac965b935e89f","--output",str(out/"readback")]
process=resource.execute(argv,out/"control",3600,out,out,limits)
result=dict(status="FAIL_COMPLETE_OBSERVED_PAIR_RETAINED",process=process,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
try:
 assert process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error"))
 assert (out/"control/runner.stderr").read_bytes()==b""
 assert {name:pin(read(root/name)) for name in wanted}==wanted and {name:pin(read(name)) for name in before}==before
 r=json.loads(read(out/"readback/report.json"));assert r["status"]=="PASS_OBSERVED_COMPLETE_PAIR" and r["all_complete_inputs_unchanged"]
 profile_raw=read(out/"readback/execution-lock.json");profile=json.loads(profile_raw);assert pin(profile_raw)==r["profile"]
 assert profile["source"]==dict(bytes=11117679,sha256="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9") and profile["native"]==dict(bytes=12525568,sha256="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7") and profile["functions"]==3395 and profile["units"]==29 and profile["products"]==94
 assert pin(read(out/"readback/complete-cold-readback.json"))=={k:r["complete_readback"][k] for k in ("bytes","sha256")}
 final=resource.observation(out,out);assert resource.violation(final,limits) is None
 result.update(status=r["status"],source=r["source"],native=r["native"],profile=r["profile"],complete_readback=r["complete_readback"],units=r["units"],products=r["products"],all_inputs_unchanged=True,final_resource=final)
except BaseException:
 result["traceback"]=traceback.format_exc();raise
finally:save(out/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","source","native","profile","complete_readback","units","products")}),flush=True)
