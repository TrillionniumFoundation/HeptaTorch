import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin)
root=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository")
out=Path("/tmp/HeptaTorch-f32-double3395-native-H-v1");out.mkdir(exist_ok=False)
package=out/"controller";package.mkdir()
save(out/"request.json",payload);captured={}
def capture(path):
 raw=read(path);wanted=pin(raw);need(captured.setdefault(str(path),wanted)==wanted,"unchanged complete input");return raw
for name,text in payload["files"].items():
 need(Path(name).name==name,"contained frozen controller path")
 with (package/name).open("xb") as f:f.write(text.encode())
 (package/name).chmod(0o644)
lock_raw=capture(package/"inputs-lock.json");need(pin(lock_raw)==payload["controller_lock"],"whole new controller lock")
lock=json.loads(lock_raw);need(set(lock["files"])|{"inputs-lock.json"}==set(payload["files"]),"entire controller census")
for name,wanted in lock["files"].items():
 raw=capture(package/name);need(pin(raw)==wanted,"whole frozen controller input")
 if name.endswith(".py"):ast.parse(raw)
inverse=json.loads(capture(package/"controller-inverse.json"));restored=capture(package/"run.py").decode()
need(pin(restored.encode())==inverse["derived"],"whole derived paired controller")
for edit in reversed(inverse["edits"]):
 need(restored.count(edit["after"])==edit["count"],"complete controller inverse count")
 restored=restored.replace(edit["after"],edit["before"])
need(restored.encode()==capture(package/"basis-run-fma.py") and pin(restored.encode())==inverse["original"]==dict(bytes=12163,sha256="2d52bc4e5f3d9927561df98a96d89a6037966d0da5ee00216df4ee1951a2c881"),"entire original native controller restored")
for entry in payload["helpers"]:
 path=root/entry["path"];need(pin(capture(path))==entry["identity"] and capture(path)==entry["content"].encode(),"whole unchanged original resource helper")
old_path=Path("/tmp/HeptaTorch-portable-f32-tanh-vjp-native-H-v1/native/config.json")
old_raw=capture(old_path);need(pin(old_raw)==dict(bytes=5067,sha256="1e577cab12711c31a5d162ed3d9e8cc72d486a938c0f8e8b0f46e441f62ddcd2"),"entire actual parent native config")
config=json.loads(old_raw)
config.update(output=str(out/"build"),double_source_root="/tmp/HeptaTorch-f32-double3395-source-H-v1",double_completion_report="/tmp/HeptaTorch-f32-double3395-source-completion-H-v1/report.json",parent_native="/tmp/HeptaTorch-portable-f32-tanh-vjp-native-H-v1/native/build/native-first/heptatorch")
restored_config={k:v for k,v in config.items() if k not in ("double_source_root","double_completion_report","parent_native")}
restored_config["output"]=json.loads(old_raw)["output"]
need(restored_config==json.loads(old_raw),"every original native input and tool parameter retained")
save(out/"config.json",config);capture(out/"config.json")
rp=root/"tools/ci/common2699_original_groups_v1/resource.py"
spec=importlib.util.spec_from_file_location("double3395_original_resource",rp)
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
limits=dict(schema="heptatorch.f32-double3395.paired-resource.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
initial=resource.observation(out,out);need(resource.violation(initial,limits,startup=True) is None,"original startup resource reserves")
save(out/"resource-start.json",dict(profile=limits,actual=initial));save(out/"controller-inputs.json",captured)
argv=[sys.executable,"-I","-S","-B",str(package/"run.py"),"--config",str(out/"config.json")]
save(out/"native-request.json",dict(argv=argv,timeout_seconds=3600,cwd=str(root)))
process=resource.execute(argv,out/"control",3600,out,out,limits)
result=dict(schema="heptatorch.f32-double3395.resource-paired-build.v1",status="FAIL_DOUBLE3395_PAIRED_NATIVE_RETAINED",process=process,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 need(process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and not any(process.get(k) for k in ("timed_out","resource_violation","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error")),"whole original resource and process predicates")
 need(read(out/"control/runner.stderr")==b"","whole empty native stderr")
 paired_raw=capture(out/"build/report.json");paired=json.loads(paired_raw)
 policy=json.loads(capture(package/"policy.json"))
 need(paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["functions"]==3395 and paired["source"]==policy["source"] and paired["partition_units"]==29 and paired["product_count"]==94,"complete actual new native partition and source")
 for name in ("complete_products_identical","all_inputs_unchanged","complete_frozen_builder_copies","complete_products_and_reports_reread_after_both_builds","complete841_checkout_source_inputs_checked","both_actual_successor_source_processes_and_streams_checked","new_native_identity_from_two_complete_builds","old_FMA_exact_image_checked_as_parent"):
  need(paired[name] is True,"entire actual native predicate "+name)
 need(paired["double_source_admission"]["fused_tanh_vjp_preserved"] and paired["double_source_admission"]["all3393_other_functions_unchanged"],"exact combined source checked")
 for path,wanted in captured.items():need(pin(read(path))==wanted,"all frozen controller and helper inputs unchanged")
 final=resource.observation(out,out);need(resource.violation(final,limits) is None,"original final resource reserves")
 result.update(status="PASS_COMPLETE_DOUBLE3395_PAIRED_NATIVE_BUILD",source=paired["source"],native=paired["native"],functions=3395,units=29,products_per_build=94,paired_report=pin(paired_raw),all_inputs_unchanged=True,final_resource=final,whole_original_cold_controller_inverse=True,all_original_resource_limits_preserved=True)
except BaseException:result["error"]=traceback.format_exc()
save(out/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","source","native","functions","paired_report","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_COMPLETE_DOUBLE3395_PAIRED_NATIVE_BUILD")
