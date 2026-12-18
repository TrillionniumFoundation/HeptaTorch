import gzip,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
spec=json.load(sys.stdin);out=Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-shared-sourcecheck-v1");root=out/"repository";out.mkdir(parents=True,exist_ok=False);root.mkdir()
base=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();c=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"));return b
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
own={x["path"]:x for x in spec["files"]};lp="tests/training_f32_tanh_vjp_fma_shared_v1/source-lock.json"
lock=json.loads(own[lp]["content"]);prefix=str(Path(lp).parent)+"/"
wanted=dict(lock["original_sources"]);assert len(wanted)==174
assert len(lock["previous_shared_sources"])==204;wanted.update(lock["previous_shared_sources"])
wanted.update(lock["admission_sources"])
wanted.update({prefix+name:want for name,want in lock["own_sources"].items()})
wanted[lp]={k:own[lp][k] for k in ("bytes","sha256")}
assert len(wanted)==247 and set(own)=={name for name in wanted if name.startswith(prefix)}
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
limits=dict(schema="heptatorch.f32-tanh-vjp-fma.shared-source-resource.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
initial=resource.observation(out,out);assert resource.violation(initial,limits,startup=True) is None
save(out/"resource-start.json",dict(profile=limits,actual=initial));save(out/"source-inputs.json",wanted)
argv=[sys.executable,"-I","-S","-B",str(root/"tests/training_f32_tanh_vjp_fma_shared_v1/check.py"),"--output",str(out/"source-check/report.json")]
process=resource.execute(argv,out/"control",3600,out,out,limits)
result=dict(status="FAIL_COMPLETE_SHARED_SOURCE_CHECK_RETAINED",process=process,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
try:
 assert process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error"))
 assert (out/"control/runner.stderr").read_bytes()==b""
 assert {name:pin(read(root/name)) for name in wanted}==wanted and {name:pin(read(name)) for name in before}==before
 r=json.loads(read(out/"source-check/report.json"));assert r["status"]=="PASS_COMPLETE_SHARED_SOURCE_ONLY" and r["all_complete_inputs_unchanged"] is True and r["files"]==247 and r["complete_original204_sources"]==204
 assert r["rejected_profile_controls"]==["source","native","paired","status","units","products","scope","proof"] and r["current_physical_cold_admission_executed"] is False and r["native_executed"] is False and r["Torch_executed"] is False
 assert {name:pin(read(name)) for name in before}==before
 source_map={name:read(root/name).decode("utf-8") for name in lock["original_sources"]}
 assert {name:pin(content.encode()) for name,content in source_map.items()}==lock["original_sources"]
 raw=json.dumps(source_map,sort_keys=True,indent=2,ensure_ascii=False).encode()
 packed=gzip.compress(raw,mtime=0)
 with (out/"complete-original174-sources.json.gz").open("xb") as f:f.write(packed)
 assert gzip.decompress(read(out/"complete-original174-sources.json.gz"))==raw and json.loads(raw)==source_map
 archive=dict(path=str(out/"complete-original174-sources.json.gz"),gzip=pin(packed),decompressed=pin(raw),files=len(source_map),complete_source_bytes_preserved=True)
 save(out/"source-archive-receipt.json",archive)
 final=resource.observation(out,out);assert resource.violation(final,limits) is None
 assert {name:pin(read(root/name)) for name in wanted}==wanted and {name:pin(read(name)) for name in before}==before
 result.update(status=r["status"],source=r["source"],files=r["files"],rejected_profile_controls=r["rejected_profile_controls"],source_check_report=pin(read(out/"source-check/report.json")),source_archive=archive,all_inputs_unchanged=True,final_resource=final)
except BaseException:
 result["traceback"]=traceback.format_exc();raise
finally:save(out/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","source","files","rejected_profile_controls","source_check_report","source_archive")}),flush=True)
