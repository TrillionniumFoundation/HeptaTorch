import concurrent.futures,hashlib,importlib.util,json,os,stat,sys,time,traceback,urllib.request
from pathlib import Path
SPEC=json.loads("{\"schema\":\"heptatorch.f64-binary-ad3161.paired-request.v1\",\"repository\":\"TrillionniumFoundation/HeptaTorch\",\"ref\":\"7b17357a567c6c3b19228e4a22396967873c0e78\",\"root\":\"/tmp/HeptaTorch-f64-binary-ad3161-paired-H-v1\",\"source_repository\":\"/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/repository\",\"source_lock\":{\"path\":\"tools/current_runtime/f64_binary_ad_v1/inputs-lock.json\",\"bytes\":34368,\"sha256\":\"1454c78f5db87c60eaa44d0dd7e3d2be595c771e05ae89fcd4d3adf8b17c56da\"},\"builder_sources\":[{\"path\":\"tools/current_runtime/f64_binary_ad_v1/build.py\",\"bytes\":2456,\"sha256\":\"8f07df250c171297347a616c3f138ec09f68373c8b5897a913f6eca6ab3261e4\"},{\"path\":\"tools/current_runtime/f64_binary_ad_v1/basis-paired3147.py\",\"bytes\":15336,\"sha256\":\"37d6ae9722ccbb1a925f2be43b7a1a43d29813cb3c160065cf636153af5bfc46\"},{\"path\":\"tools/current_runtime/f64_binary_ad_v1/paired-build-derived.py\",\"bytes\":15469,\"sha256\":\"a841c5977307be2b5980ee50e95e962b15a7ea6063fc66a6a3659b6bf0bb61ec\"},{\"path\":\"tools/current_runtime/f64_binary_ad_v1/paired-build-inverse.json\",\"bytes\":5569,\"sha256\":\"7c58cc7fd7bf3694d4773dc678c6ab3a81f8bfe0b73efb43d17c2d5286655393\"},{\"path\":\"tools/current_runtime/f64_binary_ad_v1/README.md\",\"bytes\":1225,\"sha256\":\"3fcec2e41ec8360b0bacc74969214c55cfd51c95852c515547fbaa61c625f141\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/paired-build-inverse.json\",\"bytes\":4330,\"sha256\":\"17fd029ae2d4c1b09b37a5238fc7fb34ebc5da172c25a32215e8640da82b7d82\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis-paired3146.py\",\"bytes\":15161,\"sha256\":\"d0c8f2fbc6350b1c25a14cece7c8fc54daa30fe1b46214ef35ca2201ec3f76bf\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/paired-build-derived.py\",\"bytes\":15336,\"sha256\":\"37d6ae9722ccbb1a925f2be43b7a1a43d29813cb3c160065cf636153af5bfc46\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis3146-inverse.json\",\"bytes\":4013,\"sha256\":\"be796050ba9911303f32f77871b09137f046879ddc5f30c28822358e4d6047fc\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis-paired3143.py\",\"bytes\":15005,\"sha256\":\"364002a00ccf92b8b1e09fda32058eaceebcd6e7adb2a7d5e0e722f7d62c51da\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis3143-inverse.json\",\"bytes\":4033,\"sha256\":\"ab965f2bf93a0e23e0930cabedf7947ad7d06d9c14cae15757f5716453169cb2\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis-paired3131.py\",\"bytes\":14846,\"sha256\":\"896684c96b8d3e8d6bac35dd90a2b142c7dc2582c80b3429b4f0c443cc559b46\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis3131-inverse.json\",\"bytes\":3650,\"sha256\":\"aecf6a3ca5cd0be4fb33c8da316d82a63f00e8cfcd3c41b80eb1007bc61aec1f\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis-paired3125.py\",\"bytes\":14605,\"sha256\":\"e1beb706b2dbf1d8aa6ca016ebb06c705a2731d449b1ae254ca50af10251cfa8\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis3125-inverse.json\",\"bytes\":3120,\"sha256\":\"80cd3a9d43096651e54a0e16488e78ed89a3c78814aedb840cb856feb519b9d4\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/basis-paired2806.py\",\"bytes\":13997,\"sha256\":\"a14402a858115c1e59d4447b2799ee923aece367f50f93dd70157b6dac52e8e3\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/build.py\",\"bytes\":7512,\"sha256\":\"27a7635effe3b10ee55b35007d94cf0e498f877570e0e5efd955bdabd213e139\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_nan_v1/build-dependencies.json\",\"bytes\":1987,\"sha256\":\"c16163c562019d930d9f7c7f13bae02d6f63e7539ac3de69027df36e80a750a3\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tools/ci/common2699_original_groups_v1/resource.py\",\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"},{\"path\":\"tests/current_runtime_process.py\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"ref\":\"e47bf2ab7d5f3a88596ae62f5eea4c4d46ebf2d4\"}],\"parent_arguments\":[[\"--parent\",\"/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--parent3146\",\"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--parent3143\",\"/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--parent3131\",\"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta\"],[\"--parent3125\",\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3125.hepta\"],[\"--chain-parent\",\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3118.hepta\"],[\"--saved-donor\",\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3061.hepta\"],[\"--seed-parent\",\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/2812.hepta\"],[\"--base3112\",\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3112.hepta\"]],\"compiler\":\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler\",\"linker_image16\":\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-linker-session\",\"expected_source\":{\"bytes\":10346908,\"sha256\":\"b67fb776f1e55ed7529b75dd6a83303a006916c324d47f57949f3a417ad693eb\"}}")
OUT=Path(SPEC["root"]);ROOT=OUT/"repository";OLD=Path(SPEC["source_repository"])
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"complete ordinary file "+str(path))
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable file "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def create(path,raw,mode=420):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chmod(path,mode);need(read(path)==(raw,mode),"complete create "+str(path))
def save(path,value):create(path,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+chr(10)).encode())
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def terminal(p):
 need(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 and not p["forced_cleanup"] and not any(p.get(k) for k in ("error","execution_error","timed_out","resource_violation","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original process and resource terminal")
OUT.mkdir(parents=True,exist_ok=False);ROOT.mkdir()
start=time.monotonic();report=dict(schema=SPEC["schema"],status="FAIL_PRESERVED",runtime_qualified=False,Torch_executed=False,native_application_executed=False)
try:
 save(OUT/"request-intent.json",SPEC)
 lockraw,mode=read(OLD/SPEC["source_lock"]["path"]);need(pin(lockraw)=={k:SPEC["source_lock"][k] for k in ("bytes","sha256")},"full qualified source lock")
 lock=json.loads(lockraw);capture=[]
 for rel,expected in lock["files"].items():
  p=Path(rel);need(not p.is_absolute() and ".." not in p.parts,"contained whole source")
  raw,source_mode=read(OLD/p);need(pin(raw)==expected,"complete frozen producer "+rel)
  create(ROOT/p,raw,source_mode);capture.append(dict(path=str(OLD/p),relative_path=rel,mode=source_mode,**expected))
 create(ROOT/SPEC["source_lock"]["path"],lockraw,mode)
 capture.append(dict(path=str(OLD/SPEC["source_lock"]["path"]),relative_path=SPEC["source_lock"]["path"],mode=mode,**pin(lockraw)))
 def fetch(row):
  url="https://raw.githubusercontent.com/"+SPEC["repository"]+"/"+row.get("ref",SPEC["ref"])+"/"+row["path"]
  with urllib.request.urlopen(url,timeout=60) as f:
   need(f.status==200,"whole builder Git status")
   raw=f.read(row["bytes"]+1);tail=f.read(1)
  need(not tail and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"full builder Git bytes "+row["path"])
  create(ROOT/row["path"],raw);return dict(path=str(ROOT/row["path"]),mode=420,**pin(raw))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:built=list(pool.map(fetch,SPEC["builder_sources"]))
 complete=[]
 for p in sorted(ROOT.rglob("*")):
  need(not p.is_symlink(),"ordinary complete repository")
  if p.is_file():
   raw,m=read(p)
   if p.suffix==".py":compile(raw,str(p),"exec",dont_inherit=True,optimize=0)
   complete.append(dict(path=str(p),mode=m,**pin(raw)))
 save(OUT/"whole-source-capture.json",dict(actual_inherited=capture,actual_builder=built,all_actual_sources=complete))
 package=ROOT/"tools/current_runtime/f64_binary_ad_v1"
 P=module(ROOT/"tests/current_runtime_process.py","f64binary3161_original_exact_process")
 helpdir=OUT/"actual-help";helpdir.mkdir()
 hp=P.execute([sys.executable,"-I","-S","-B",str(package/"build.py"),"--project",str(ROOT),"--parent",SPEC["parent_arguments"][0][1],"--help"],helpdir,60,cwd=ROOT);terminal(hp)
 save(OUT/"actual-source-preflight.json",dict(status="PASS_ALL_SOURCE_COMPILE_AND_SIX_WHOLE_BUILDER_INVERSES",complete_sources=len(complete),whole_original_source_and_launcher_inverse=True,CLI=hp,native_executed=False))
 resource=module(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","f64binary3161_original_resource")
 GIB=1<<30
 limits=dict(schema="heptatorch.f64-binary-ad3161.paired-resource.v1",startup_disk_bytes=8*GIB,disk_reserve_bytes=2*GIB,startup_memory_bytes=3*GIB,memory_reserve_bytes=2*GIB,group_output_cap_bytes=4*GIB,stop_before_group_bytes=7*GIB//2,sample_interval_seconds=2,timeout_seconds=3600)
 initial=resource.observation(OUT,OUT);save(OUT/"resource-intent.json",dict(profile=limits,initial=initial))
 need(resource.violation(initial,limits,startup=True) is None,"unchanged paired startup resources")
 argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--project",str(ROOT),"--compiler",SPEC["compiler"],"--linker-image16",SPEC["linker_image16"]]
 for flag,value in SPEC["parent_arguments"]:argv += [flag,value]
 argv += ["--timeout","1800","--output",str(OUT/"paired-cold/build")]
 save(OUT/"paired-request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=3600))
 p=resource.execute(argv,OUT/"control",3600,ROOT,OUT,limits);save(OUT/"process.json",p);terminal(p)
 pairedraw=read(OUT/"paired-cold/build/report.json")[0];paired=json.loads(pairedraw)
 need(paired["status"]=="PASS_F64_BINARY_AD3161_PAIRED_COLD_BUILD_ONLY" and paired["source"]==SPEC["expected_source"] and paired["functions"]==3161 and paired["all_inputs_unchanged"] and paired["complete_products_identical"] and paired["complete_parent_inverse"],"complete actual paired cold")
 need(paired["builds"]["native-first"]["artifacts"]==paired["builds"]["native-second"]["artifacts"],"all full physical products identical")
 for row in complete:
  raw,m=read(Path(row["path"]));need(m==row["mode"] and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole executed producer unchanged")
 for row in capture:
  raw,m=read(Path(row["path"]));need(m==row["mode"] and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole original source repository unchanged")
 native=OUT/"paired-cold/build/native-first/heptatorch"
 report.update(status="PASS_COMPLETE_F64_BINARY_AD3161_PAIRED_COLD",source=paired["source"],native=pin(read(native)[0]),units=paired["builds"]["native-first"]["units"],paired_artifacts=paired["paired_artifacts"],paired_report=pin(pairedraw),complete_source_files=len(complete),process=p,all_complete_inputs_unchanged=True,complete_products_identical=True)
except BaseException:report["error"]=traceback.format_exc()
report["elapsed_seconds"]=time.monotonic()-start;save(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","error","source","native","units","paired_artifacts","paired_report","elapsed_seconds")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_F64_BINARY_AD3161_PAIRED_COLD"))
