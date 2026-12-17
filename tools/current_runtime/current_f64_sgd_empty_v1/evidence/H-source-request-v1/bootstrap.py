import gzip,hashlib,importlib.util,json,os,stat,sys,time,traceback,urllib.request
from pathlib import Path
SPEC=json.loads("{\"schema\":\"heptatorch.current3152.source-only-request.v1\",\"repository\":\"TrillionniumFoundation/HeptaTorch\",\"ref\":\"01172a95054adf37cc81d6a2c08593935fc2e2dd\",\"root\":\"/tmp/HeptaTorch-f64-sgd-empty3152-source-v1\",\"old_repository\":\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/repository\",\"own\":[{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/graft.py\",\"bytes\":4329,\"sha256\":\"da27df17068261ccdf7151c9285075811b0c2ecf70b6929c9ad298e4c5aa60f4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/previous-sgd.hepta\",\"bytes\":688,\"sha256\":\"0635798fad73f2b574e2af22613a080c2fe5ba846bbcce7f28e74bc99f9ed588\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/empty-gradient-sgd.hepta\",\"bytes\":3781,\"sha256\":\"dccddae35c37b8cd7d2a0563256e5f463e62dac4ec58c7c377ec71cf45bae5a4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/compose.py\",\"bytes\":9037,\"sha256\":\"b82ace45006d8371d8bb0b043c48f20a40f6fb8b750b0918a88be68184c9a6f4\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/basis-compose3151.py\",\"bytes\":7883,\"sha256\":\"2c1b21af27c1d0a67d08df3ad7c2f1a4dabf4112d191313d2bd2926acf4327eb\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/composition-origin.json\",\"bytes\":5591,\"sha256\":\"2cbc21af2a0518a138c87183af70c2837956ac867ec1cc618c84de7b20234d6b\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/README.md\",\"bytes\":1481,\"sha256\":\"c15e564145590bdd59f98f67640fed1764b1da515f0ea11d313f77f1d971262e\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/inputs-lock.json\",\"bytes\":43154,\"sha256\":\"754f6a856f2dd0927e38c0c00dae92fd414746904bcb54d319530562d40c8586\"},{\"path\":\"tools/current_runtime/current_f64_sgd_empty_v1/evidence/source-increment-v1/publication-manifest.json\",\"bytes\":1874,\"sha256\":\"64bd6c9dc3bbbc404df732a70e9ebbb8a1bc121c24258903159805c50084b052\"}],\"parent_source_arguments\":[[\"--parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/paired-build/composed/aggregate.hepta\"],[\"--parent3147\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3147/aggregate.hepta\"],[\"--parent3146\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3146/aggregate.hepta\"],[\"--parent3143\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3143/aggregate.hepta\"],[\"--parent3131\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3131/aggregate.hepta\"],[\"--parent3125\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3125.hepta\"],[\"--chain-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3118.hepta\"],[\"--saved-donor\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3061.hepta\"],[\"--seed-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/2812.hepta\"],[\"--base3112\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3112.hepta\"]]}")
OUT=Path(SPEC["root"]);ROOT=OUT/"repository";OLD=Path(SPEC["old_repository"])
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular source "+str(path))
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable source "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def create(path,raw,mode=420):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.chmod(path,mode);need(read(path)==(raw,mode),"complete created source "+str(path))
def save(path,obj):create(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+chr(10)).encode())
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
OUT.mkdir(parents=True,exist_ok=False);ROOT.mkdir()
start=time.monotonic();report=dict(schema=SPEC["schema"],status="FAIL_PRESERVED",native_executed=False,Torch_executed=False)
try:
 save(OUT/"request-intent.json",SPEC)
 for row in SPEC["own"]:
  url="https://raw.githubusercontent.com/"+SPEC["repository"]+"/"+SPEC["ref"]+"/"+row["path"]
  with urllib.request.urlopen(url,timeout=60) as response:
   need(response.status==200,"fixed Git HTTP status")
   raw=response.read(row["bytes"]+1);tail=response.read(1)
  need(not tail and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"complete fixed new source "+row["path"])
  create(ROOT/row["path"],raw)
 package=ROOT/"tools/current_runtime/current_f64_sgd_empty_v1";lock=json.loads(read(package/"inputs-lock.json")[0])
 own={r["path"] for r in SPEC["own"]};inherited=[];captured=[]
 for relative,expected in lock["files"].items():
  rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts,"contained fixed producer")
  if relative not in own:
   raw,mode=read(OLD/rel);need(pin(raw)==expected,"whole actual parent producer "+relative)
   create(ROOT/rel,raw,mode);inherited.append(dict(path=str(OLD/rel),mode=mode,**expected))
  raw,mode=read(ROOT/rel);need(pin(raw)==expected,"whole local producer "+relative)
  if rel.suffix==".py":compile(raw,str(ROOT/rel),"exec",dont_inherit=True,optimize=0)
  captured.append(dict(path=str(ROOT/rel),mode=mode,**expected))
 save(OUT/"complete-source-copy.json",dict(fixed_sources=captured,inherited_actual_sources=inherited))
 origin=json.loads(read(package/"composition-origin.json")[0]);derived=read(package/"compose.py")[0].decode()
 for edit in reversed(origin["edits"]):
  need(derived.count(edit["after"])==edit["count"],"complete composer inverse occurrence")
  derived=derived.replace(edit["after"],edit["before"])
 need(derived.encode()==read(package/"basis-compose3151.py")[0],"whole original3151 composer inverse")
 original_resource=ROOT/"tools/ci/common2699_original_groups_v1/resource.py"
 need(pin(read(original_resource)[0])==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"whole resource source")
 resource=module(original_resource,"current3152_source_resource")
 GIB=1<<30;MIB=1<<20
 limits=dict(schema="heptatorch.current3152.source-only-resource.v1",startup_disk_bytes=4*GIB,disk_reserve_bytes=2*GIB,startup_memory_bytes=3*GIB,memory_reserve_bytes=2*GIB,group_output_cap_bytes=256*MIB,stop_before_group_bytes=224*MIB,sample_interval_seconds=2,timeout_seconds=720)
 initial=resource.observation(OUT,OUT);save(OUT/"resource-intent.json",dict(profile=limits,initial=initial))
 need(resource.violation(initial,limits,startup=True) is None,"source-only startup reserve")
 argv=[sys.executable,"-I","-S","-B",str(package/"compose.py")]
 for flag,value in SPEC["parent_source_arguments"]:argv += [flag,value]
 argv+=["--output",str(OUT/"source")]
 save(OUT/"source-request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=720))
 process=resource.execute(argv,OUT/"control",720,ROOT,OUT,limits)
 need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0 and not process["forced_cleanup"] and not any(process.get(k) for k in ("error","execution_error","timed_out","resource_violation","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete exact-PID source terminal")
 raw=read(OUT/"source/source-admission.json")[0];full=json.loads(raw);source=read(OUT/"source/aggregate.hepta")[0]
 need(full["status"]=="PASS_COMPLETE_SOURCE_INVERSE" and full["functions"]==3152 and full["source"]==pin(source) and full["all_complete_inputs_unchanged"] and not full["runtime_qualified"],"complete actual3152 source admission")
 need(len(full["inputs"])==231 and len(full["source_inputs"])==10 and len(full["corruption_controls"])==4 and all(x["status"]=="PASS_EXPECTED_REJECTION" for x in full["corruption_controls"]),"full producers parents and actual controls")
 compressed=gzip.compress(raw,compresslevel=6,mtime=0);create(OUT/"complete-source-admission.json.gz",compressed)
 need(gzip.decompress(compressed)==raw,"complete proof gzip inverse")
 for row in inherited:
  content,mode=read(Path(row["path"]));need(mode==row["mode"] and pin(content)=={k:row[k] for k in ("bytes","sha256")},"actual source originals unchanged")
 for row in captured:
  content,mode=read(Path(row["path"]));need(mode==row["mode"] and pin(content)=={k:row[k] for k in ("bytes","sha256")},"all local source bytes and modes unchanged")
 report.update(status="PASS_COMPLETE_CURRENT3152_SOURCE_ONLY",source=pin(source),full_admission=pin(raw),full_admission_gzip=pin(compressed),complete_fixed_producers=231,complete_parents=10,functions=3152,corruption_controls=full["corruption_controls"],source_proof=full["complete_source_proof"],process=process,all_complete_sources_unchanged=True,runtime_qualified=False)
except BaseException:report["error"]=traceback.format_exc()
report["elapsed_seconds"]=time.monotonic()-start;save(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","error","source","functions","complete_fixed_producers","complete_parents","full_admission","full_admission_gzip","elapsed_seconds")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_CURRENT3152_SOURCE_ONLY"))
