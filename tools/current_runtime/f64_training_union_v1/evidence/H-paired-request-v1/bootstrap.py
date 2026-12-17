import concurrent.futures,gzip,hashlib,importlib.util,json,os,stat,sys,time,traceback,urllib.request
from pathlib import Path
SPEC=json.loads("{\"schema\":\"heptatorch.f64-training-union3167.paired-request.v1\",\"repository\":\"TrillionniumFoundation/HeptaTorch\",\"ref\":\"70985555e24bc5d0b31245a85eacec58c510ee86\",\"root\":\"/tmp/HeptaTorch-f64-training-union3167-paired-H-v1\",\"source_repository\":\"/tmp/HeptaTorch-f64-training-union-source-v1/repository\",\"source_lock\":{\"path\":\"tools/current_runtime/f64_training_union_v1/inputs-lock.json\",\"bytes\":46368,\"sha256\":\"eb64584296130e301adcd67c81038e028e25dc840514a23dc02e7c54115f9af3\"},\"builder_sources\":[{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/launcher-origin.json\",\"bytes\":3531,\"sha256\":\"8610e9e0e48aa69da32574d2031a65de71f4d12c9b944feec1a0fdb1a369c68f\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/build.py\",\"bytes\":10505,\"sha256\":\"44d47404231d20ad159990ffedd2f8f1ec0a4b8cc667b0ebc0b341f399dece65\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-launcher3150.py\",\"bytes\":8658,\"sha256\":\"37365adc74c11e16ea573bdc5d7ff1920cd57378bd1fa1ac1414913f77319e11\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/paired-build-inverse.json\",\"bytes\":5016,\"sha256\":\"c90a889ff863a1e77f73e575f583c46c78c9f4e48487c0e2c75c1e856e66c742\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3150.py\",\"bytes\":15543,\"sha256\":\"2e2511fd0964af04ad7ca0489309dc5415a93e2c2ba73512c667ba66db70f818\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/paired-build-derived.py\",\"bytes\":15668,\"sha256\":\"06332e38dea457a0edc988726b2850a95017f7c39d955699f6a6b4e3d2832e8f\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3150-inverse.json\",\"bytes\":4706,\"sha256\":\"eb77bc59a76177ae2390c9450cd55c85a38738341b97553faa90dd407ed2ab4a\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3147.py\",\"bytes\":15336,\"sha256\":\"37d6ae9722ccbb1a925f2be43b7a1a43d29813cb3c160065cf636153af5bfc46\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3147-inverse.json\",\"bytes\":4330,\"sha256\":\"17fd029ae2d4c1b09b37a5238fc7fb34ebc5da172c25a32215e8640da82b7d82\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3146.py\",\"bytes\":15161,\"sha256\":\"d0c8f2fbc6350b1c25a14cece7c8fc54daa30fe1b46214ef35ca2201ec3f76bf\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3146-inverse.json\",\"bytes\":4013,\"sha256\":\"be796050ba9911303f32f77871b09137f046879ddc5f30c28822358e4d6047fc\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3143.py\",\"bytes\":15005,\"sha256\":\"364002a00ccf92b8b1e09fda32058eaceebcd6e7adb2a7d5e0e722f7d62c51da\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3143-inverse.json\",\"bytes\":4033,\"sha256\":\"ab965f2bf93a0e23e0930cabedf7947ad7d06d9c14cae15757f5716453169cb2\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3131.py\",\"bytes\":14846,\"sha256\":\"896684c96b8d3e8d6bac35dd90a2b142c7dc2582c80b3429b4f0c443cc559b46\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3131-inverse.json\",\"bytes\":3650,\"sha256\":\"aecf6a3ca5cd0be4fb33c8da316d82a63f00e8cfcd3c41b80eb1007bc61aec1f\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired3125.py\",\"bytes\":14605,\"sha256\":\"e1beb706b2dbf1d8aa6ca016ebb06c705a2731d449b1ae254ca50af10251cfa8\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis3125-inverse.json\",\"bytes\":3120,\"sha256\":\"80cd3a9d43096651e54a0e16488e78ed89a3c78814aedb840cb856feb519b9d4\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-paired2806.py\",\"bytes\":13997,\"sha256\":\"a14402a858115c1e59d4447b2799ee923aece367f50f93dd70157b6dac52e8e3\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/build-dependencies.json\",\"bytes\":1987,\"sha256\":\"c16163c562019d930d9f7c7f13bae02d6f63e7539ac3de69027df36e80a750a3\",\"ref\":\"2143eb30941fba743a5c2a82aad24fb3e82265bc\"},{\"path\":\"tools/current_runtime/f64_training_union_v1/build.py\",\"bytes\":3716,\"sha256\":\"3591f6c8c3bffef50a4091408c2f3f5713d84b05d0475bfef315400418a706d1\"},{\"path\":\"tools/current_runtime/f64_training_union_v1/basis-paired3152.py\",\"bytes\":15668,\"sha256\":\"06332e38dea457a0edc988726b2850a95017f7c39d955699f6a6b4e3d2832e8f\"},{\"path\":\"tools/current_runtime/f64_training_union_v1/paired-build-derived.py\",\"bytes\":16282,\"sha256\":\"9e0aff5f7a519722aaaa7467bd9ff18b173e19c4bf12a0da5d98dd33bb19db57\"},{\"path\":\"tools/current_runtime/f64_training_union_v1/paired-build-inverse.json\",\"bytes\":8025,\"sha256\":\"9dd3766694c3b455e8b40501ac88c9150c1ff8502c8d361aea9351bedbb4470c\"}],\"parent_arguments\":[[\"--parent\",\"/tmp/HeptaTorch-current-f64-sgd-empty3152-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--strided-source\",\"/tmp/HeptaTorch-current-f64-sgd-strided3151-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--binary-source\",\"/tmp/HeptaTorch-f64-binary-ad3161-paired-H-v1/paired-cold/build/composed/aggregate.hepta\"],[\"--parent3150\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/paired-build/composed/aggregate.hepta\"],[\"--parent3147\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3147/aggregate.hepta\"],[\"--parent3146\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3146/aggregate.hepta\"],[\"--parent3143\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3143/aggregate.hepta\"],[\"--parent3131\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3131/aggregate.hepta\"],[\"--parent3125\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3125.hepta\"],[\"--chain-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3118.hepta\"],[\"--saved-donor\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3061.hepta\"],[\"--seed-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/2812.hepta\"],[\"--base3112\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3112.hepta\"]],\"compiler\":\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler\",\"linker_image16\":\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-linker-session\",\"expected_source\":{\"bytes\":10354807,\"sha256\":\"78da6325064c97f3626aafeb6baf564feae41c0ddfccdd348bf5bf4fd07d1e88\"},\"prior_source_admission\":{\"path\":\"/tmp/HeptaTorch-f64-training-union-source-v1/source/source-admission.json\",\"bytes\":16507924,\"sha256\":\"08c2cc690569c5ee5cd7bc7328bb987ca77d00607375f64516b4260e03992170\"}}")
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
 proof_path=Path(SPEC["prior_source_admission"]["path"]);proof_raw,proof_mode=read(proof_path)
 need(pin(proof_raw)=={k:SPEC["prior_source_admission"][k] for k in ("bytes","sha256")},"whole actual original union source proof")
 packed=gzip.compress(proof_raw,compresslevel=9,mtime=0);need(len(packed)<=4<<20,"bounded complete source-proof transport")
 proof_target=OUT/"prior-complete-source-admission.json.gz";create(proof_target,packed)
 reread=read(proof_target)[0];recovered=gzip.decompress(reread)
 need(recovered==proof_raw and read(proof_path)==(proof_raw,proof_mode),"independent whole source proof gzip CRC/EOF and original bytes unchanged")
 save(OUT/"prior-source-proof-readback.json",dict(status="PASS_COMPLETE_ORIGINAL_SOURCE_PROOF_GZIP_READBACK",original=dict(path=str(proof_path),**pin(proof_raw)),compressed=dict(path=str(proof_target),**pin(reread)),full_decompressed_bytes=pin(recovered),all_original_bytes_equal=True,CRC_and_EOF_verified=True,native_or_Torch_executed=False))
 package=ROOT/"tools/current_runtime/f64_training_union_v1"
 P=module(ROOT/"tests/current_runtime_process.py","current3152_original_exact_process")
 helpdir=OUT/"actual-help";helpdir.mkdir()
 hp=P.execute([sys.executable,"-I","-S","-B",str(package/"build.py"),"--project",str(ROOT),"--parent",SPEC["parent_arguments"][0][1],"--help"],helpdir,60,cwd=ROOT);terminal(hp)
 save(OUT/"actual-source-preflight.json",dict(status="PASS_ALL_SOURCE_COMPILE_AND_ORIGINAL_PLUS_UNION_WHOLE_BUILDER_INVERSES",complete_sources=len(complete),whole_original_source_and_launcher_inverse=True,CLI=hp,native_executed=False))
 resource=module(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","current3152_original_resource")
 GIB=1<<30
 limits=dict(schema="heptatorch.f64-training-union3167.paired-resource.v1",startup_disk_bytes=8*GIB,disk_reserve_bytes=2*GIB,startup_memory_bytes=3*GIB,memory_reserve_bytes=2*GIB,group_output_cap_bytes=4*GIB,stop_before_group_bytes=7*GIB//2,sample_interval_seconds=2,timeout_seconds=3600)
 initial=resource.observation(OUT,OUT);save(OUT/"resource-intent.json",dict(profile=limits,initial=initial))
 need(resource.violation(initial,limits,startup=True) is None,"unchanged paired startup resources")
 argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--project",str(ROOT),"--compiler",SPEC["compiler"],"--linker-image16",SPEC["linker_image16"]]
 for flag,value in SPEC["parent_arguments"]:argv += [flag,value]
 argv += ["--timeout","1800","--output",str(OUT/"paired-cold/build")]
 save(OUT/"paired-request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=3600))
 p=resource.execute(argv,OUT/"control",3600,ROOT,OUT,limits);save(OUT/"process.json",p);terminal(p)
 pairedraw=read(OUT/"paired-cold/build/report.json")[0];paired=json.loads(pairedraw)
 need(paired["status"]=="PASS_F64_TRAINING_UNION3167_PAIRED_COLD_BUILD_ONLY" and paired["source"]==SPEC["expected_source"] and paired["functions"]==3167 and paired["all_inputs_unchanged"] and paired["complete_products_identical"] and paired["complete_parent_inverse"],"complete actual paired cold")
 need(paired["builds"]["native-first"]["artifacts"]==paired["builds"]["native-second"]["artifacts"],"all full physical products identical")
 for row in complete:
  raw,m=read(Path(row["path"]));need(m==row["mode"] and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole executed producer unchanged")
 for row in capture:
  raw,m=read(Path(row["path"]));need(m==row["mode"] and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole original source repository unchanged")
 native=OUT/"paired-cold/build/native-first/heptatorch"
 report.update(status="PASS_COMPLETE_F64_TRAINING_UNION3167_PAIRED_COLD",source=paired["source"],native=pin(read(native)[0]),units=paired["builds"]["native-first"]["units"],paired_artifacts=paired["paired_artifacts"],paired_report=pin(pairedraw),complete_source_files=len(complete),process=p,all_complete_inputs_unchanged=True,complete_products_identical=True)
except BaseException:report["error"]=traceback.format_exc()
report["elapsed_seconds"]=time.monotonic()-start;save(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","error","source","native","units","paired_artifacts","paired_report","elapsed_seconds")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_F64_TRAINING_UNION3167_PAIRED_COLD"))
