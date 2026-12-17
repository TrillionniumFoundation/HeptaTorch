C={"ref":"c6c3da27c3e1690498309f2660618c469765c8d0","prefix":"tools/current_runtime/typed_training_f64_saved_fix_v1/","files":{"graft.py":{"bytes":14049,"sha256":"3aa72a411bd4269dabee9aa1fead3c0f6928e2486815d03a69e36342d1fc8aa4"},"inputs-lock.json":{"bytes":3923,"sha256":"5fb53fc230826718dda444279cbed7ce10b807589524e7c4e8a785607dcd2ba8"},"README.md":{"bytes":2882,"sha256":"932f335b2c05caa78f2f808a99946505b5757662f4315cf7ec83f7eaa215a939"}},"group":"/tmp/HeptaTorch-f64-saved-unified3061-source-v1","repository":"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch","parent_package":"/tmp/HeptaTorch-unified3056-cold-package-v1/tools/current_runtime/typed_training_unified_inplace_v1","parent":"/tmp/HeptaTorch-unified3056-native-v1/build/aggregate.hepta","donor":"/tmp/HeptaTorch-f64-saved-fix2812-native-v1/build/aggregate.hepta"}

from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,time,traceback,urllib.request
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode)and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat();assert len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return raw
def save(path,value):
 with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2)+chr(10))
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
root=Path(C["repository"]);group=Path(C["group"]);group.mkdir(exist_ok=False);package=group/"package";package.mkdir()
save(group/"request.json",C)
resource_path=root/"tools/ci/common2699_original_groups_v1/resource.py";process_path=root/"tests/current_runtime_process.py"
assert pin(read(resource_path))==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3")
assert pin(read(process_path))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
resource=load(resource_path,"f64_saved_unified_original_resource")
limits=dict(schema="heptatorch.f64-saved-unified.source-resource.v1",startup_disk_bytes=900000000,disk_reserve_bytes=512<<20,
 startup_memory_bytes=2<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=128<<20,stop_before_group_bytes=120<<20,sample_interval_seconds=2,timeout_seconds=300)
initial=resource.observation(group,group);save(group/"startup-resource.json",dict(profile=limits,actual=initial))
assert resource.violation(initial,limits,startup=True)is None
for name,expected in C["files"].items():
 url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+C["ref"]+"/"+C["prefix"]+name
 with urllib.request.urlopen(url,timeout=45)as response:
  assert response.status==200
  raw=response.read(expected["bytes"]+1);assert response.read(1)==b""
 assert pin(raw)==expected
 if name.endswith(".py"):compile(raw,str(package/name),"exec",dont_inherit=True,optimize=0)
 with (package/name).open("xb")as f:f.write(raw)
graft=load(package/"graft.py","f64_saved_unified_3061")
assert pin(read(C["parent"]))==graft.PARENT and pin(read(C["donor"]))==graft.DONOR
lock=json.loads(read(package/"inputs-lock.json"));all_paths={str(root/p):v for p,v in lock["files"].items()}
all_paths.update({str(Path(C["parent_package"])/p):v for p,v in lock["parent_package_files"].items()})
all_paths.update({str(package/p):v for p,v in C["files"].items()})
all_paths.update({C["parent"]:graft.PARENT,C["donor"]:graft.DONOR,str(resource_path):pin(read(resource_path)),str(process_path):pin(read(process_path))})
before={p:pin(read(p))for p in all_paths};assert before==all_paths;save(group/"inputs-before.json",before)
argv=[sys.executable,"-I","-S","-B",str(package/"graft.py"),"--parent",C["parent"],"--donor",C["donor"],
 "--repository",C["repository"],"--parent-package",C["parent_package"],"--output",str(group/"source")]
save(group/"argv.json",argv);started=time.monotonic();report=dict(schema="heptatorch.f64-saved-unified.source-process.v1",status="RUNNING",native_or_Torch_executed=False)
try:
 result=resource.execute(argv,group/"control",300,group,group,limits)
 assert result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]and not result.get("forced_cleanup")and not result.get("cleanup_errors")and not result.get("running_descendants_after_cleanup")and not result.get("execution_error")and not result.get("resource_violation")
 assert (group/"control/runner.stderr").read_bytes()==b""
 after={p:pin(read(p))for p in before};assert after==before;save(group/"inputs-after.json",after)
 proof=json.loads(read(group/"source/source-admission.json"))
 assert proof["functions"]==3061 and proof["complete_source_proof"]["complete_parent_inverse"]and proof["complete_source_proof"]["changed_functions"]==[graft.TARGET]
 assert len(proof["complete_source_proof"]["added_functions"])==5 and len(proof["corruption_controls"])==5
 final=resource.observation(group,group);assert resource.violation(final,limits)is None
 report.update(status="PASS_COMPLETE_SOURCE_ONLY",source=proof["source"],functions=3061,
  process=result,all_inputs_unchanged=True,input_count=len(before),inputs_before=before,inputs_after=after,
  complete_proof=pin(read(group/"source/source-admission.json")),final_resource=final)
except BaseException:
 report.update(status="FAIL_SOURCE_ATTEMPT_RETAINED",traceback=traceback.format_exc());raise
finally:
 report["elapsed_seconds"]=time.monotonic()-started;save(group/"report.json",report)
print(json.dumps({k:report[k]for k in("status","source","functions","input_count","complete_proof","elapsed_seconds")}),flush=True)
