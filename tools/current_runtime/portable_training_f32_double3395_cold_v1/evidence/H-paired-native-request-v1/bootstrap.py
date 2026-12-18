import hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary input")
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return raw
def save(p,value):
 with p.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin)
root=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
out=Path("/tmp/HeptaTorch-portable-double3395-native-H-v1");out.mkdir(exist_ok=False)
source_work=Path("/tmp/HeptaTorch-portable-double3395-H-v1/source")
save(out/"request.json",payload)
captured={}
for entry in payload["helpers"]:
 rel=Path(entry["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"contained helper")
 raw=entry["content"].encode();need(pin(raw)==entry["identity"],"whole original helper")
 path=root/rel;path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(read(path)==raw,"same existing whole helper")
 else:
  with path.open("xb") as f:f.write(raw)
  path.chmod(0o644)
 captured[str(path)]=entry["identity"]
package=root/"tools/current_runtime/portable_training_f32_double3395_cold_v1"
lock_raw=read(package/"inputs-lock.json");need(pin(lock_raw)==payload["controller_lock"],"frozen entire cold-controller lock")
lock=json.loads(lock_raw)
for name,wanted in lock["files"].items():need(pin(read(package/name))==wanted,"whole exact tested controller input");captured[str(package/name)]=wanted
captured[str(package/"inputs-lock.json")]=pin(lock_raw)
parent_terminal=json.loads(read(source_work.parent/"control/terminal.json"))
need(parent_terminal["started"] and parent_terminal["exit_code"]==0 and parent_terminal["stdout_EOF"] and parent_terminal["stderr_EOF"] and parent_terminal["stderr_bytes"]==0 and not any(parent_terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"actual complete source producer")
rp=root/"tools/ci/common2699_original_groups_v1/resource.py"
spec=importlib.util.spec_from_file_location("portable_fma_original_resource",rp)
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
limits=dict(schema="heptatorch.portable-double3395.paired-resource.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
initial=resource.observation(out,out);need(resource.violation(initial,limits,startup=True) is None,"original startup resource reserves")
save(out/"resource-start.json",dict(profile=limits,actual=initial));save(out/"source-inputs.json",captured)
argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--source-work",str(source_work),"--parent-native",payload["parent_native"],"--compiler",payload["compiler"],"--linker",payload["linker"],"--output",str(out/"native")]
save(out/"native-request.json",dict(argv=argv,timeout_seconds=3600,cwd=str(root)))
process=resource.execute(argv,out/"control",3600,out,out,limits)
result=dict(status="FAIL_PORTABLE_DOUBLE3395_PAIRED_NATIVE_RETAINED",process=process,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
try:
 need(process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error")),"whole original resource/process predicates")
 need(read(out/"control/runner.stderr")==b"","whole empty native stderr")
 for path,want in captured.items():need(pin(read(path))==want,"all original controller/helper inputs unchanged")
 top_raw=read(out/"native/report.json");top=json.loads(top_raw)
 paired_raw=read(out/"native/build/report.json");paired=json.loads(paired_raw)
 need(top["status"]=="PASS_COMPLETE_CHECKOUT_PAIRED_NATIVE_BUILD" and top["native"]==payload["expected_native"] and top["source_inputs"]==payload["expected_source_inputs"] and top["all_original841_source_inputs_unchanged"],"entire actual portable native admission")
 need(paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["complete_products_identical"] and paired["all_inputs_unchanged"] and paired["complete_frozen_builder_copies"] and paired["complete_products_and_reports_reread_after_both_builds"],"all original actual paired predicates")
 final=resource.observation(out,out);need(resource.violation(final,limits) is None,"original final resource reserves")
 result.update(status=top["status"],source=top["source"],native=top["native"],functions=top["functions"],source_inputs=payload["expected_source_inputs"],paired_report=pin(paired_raw),portable_native_report=pin(top_raw),all_inputs_unchanged=True,final_resource=final)
except BaseException:
 result["error"]=traceback.format_exc();raise
finally:save(out/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","source","native","functions","paired_report")}),flush=True)
