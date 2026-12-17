#!/usr/bin/env python3
"""Reconstruct the fixed registered2971 runtime using every original source gate."""
import concurrent.futures, hashlib, importlib.util, json, re, stat, sys, time, traceback, urllib.request
from pathlib import Path
COMMIT="dbf8f9955cc5644b8368302a552c9a5fbcfe26b3"
REMOTE="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/"
GROUP=Path("/tmp/HeptaTorch-canonical2971-source-v1")
PROFILE="tools/current_runtime/typed_training2971_v1/profile.json"
PROFILE_PIN={"bytes":15360,"sha256":"f96fbaed4c041ac4333d61458816a37899f187259aae4e2cb7fdadd2ecf08016"}
SOURCE_PIN={"bytes":9709380,"sha256":"e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"}
BASE_PIN={"bytes":9503602,"sha256":"78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e"}
RESOURCE=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/ci/common2699_original_groups_v1/resource.py")
RESOURCE_PIN={"bytes":7709,"sha256":"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"}
LIMITS=dict(startup_disk_bytes=8*(1<<30),disk_reserve_bytes=2*(1<<30),startup_memory_bytes=3*(1<<30),memory_reserve_bytes=2*(1<<30),group_output_cap_bytes=512*(1<<20),stop_before_group_bytes=480*(1<<20),sample_interval_seconds=2,timeout_seconds=600)
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"regular exact source "+str(path))
 raw=path.read_bytes();after=path.lstat()
 need(len(raw)==before.st_size and all(getattr(before,key)==getattr(after,key) for key in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full source")
 return raw
def dump(path,value):
 with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated asserted source process")
need(pin(read(RESOURCE))==RESOURCE_PIN,"whole original resource supervisor")
GROUP.mkdir(parents=True,exist_ok=False)
ROOT=GROUP/"repository";ROOT.mkdir()
spec=importlib.util.spec_from_file_location("canonical2971_original_resource",RESOURCE)
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
initial=resource.observation(GROUP,GROUP);dump(GROUP/"startup-resource.json",{"profile":LIMITS,"actual":initial})
need(resource.violation(initial,LIMITS,startup=True) is None,"source reconstruction startup resource guards")
started=time.monotonic();report={"schema":"heptatorch.canonical2971.reconstruction.v1","status":"RUNNING","commit":COMMIT,"native_executed":False,"qualification_transferred":False}
try:
 def fetch(relative,expected):
  parts=Path(relative)
  need(not parts.is_absolute() and ".." not in parts.parts and str(parts)==relative,"bounded immutable Git path")
  with urllib.request.urlopen(REMOTE+relative,timeout=20) as response:raw=response.read((1<<20)+1)
  observed=pin(raw);need(len(raw)<=1<<20,"bounded full source response")
  need(observed["sha256"]==(expected if isinstance(expected,str) else expected["sha256"]),"whole Git source SHA "+relative)
  if isinstance(expected,dict):need(observed==expected,"whole Git source length "+relative)
  destination=ROOT/relative;destination.parent.mkdir(parents=True,exist_ok=True)
  with destination.open("xb") as stream:stream.write(raw)
  need(read(destination)==raw,"whole published source readback")
  return relative,observed
 relative,identity=fetch(PROFILE,PROFILE_PIN);allpins={relative:identity}
 profile=json.loads(read(ROOT/PROFILE))
 required=dict(profile["source_pins"]);required[profile["composer"]]=profile["composer_sha256"]
 need(PROFILE not in required,"profile not duplicated")
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  futures=[pool.submit(fetch,p,h) for p,h in sorted(required.items())]
  for future in concurrent.futures.as_completed(futures):
   relative,identity=future.result();need(relative not in allpins,"unique source input");allpins[relative]=identity
 parts={}
 for relative in sorted(required):
  if not relative.endswith("/source-index.json"):continue
  index=json.loads(read(ROOT/relative));need(index["schema"]=="heptatorch.complete-hia-source-parts.v1","original snapshot schema")
  for part in index["parts"]:
   name=str(Path(relative).parent/part["path"]);expected={k:part[k] for k in ("bytes","sha256")}
   need(name not in allpins and (name not in parts or parts[name]==expected),"unique complete snapshot part")
   parts[name]=expected
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  futures=[pool.submit(fetch,p,h) for p,h in sorted(parts.items())]
  for future in concurrent.futures.as_completed(futures):
   relative,identity=future.result();need(relative not in allpins,"unique snapshot input");allpins[relative]=identity
 need(sum(v["bytes"] for v in allpins.values())<64*(1<<20),"complete source download cap")
 dump(GROUP/"inputs-before.json",allpins)
 need(pin(read(RESOURCE))==RESOURCE_PIN,"original supervisor unchanged")
 download=resource.observation(GROUP,GROUP)
 need(resource.violation(download,LIMITS,startup=True) is None,"resources after full source download")
 argv=[sys.executable,"-I","-S","-B",str(ROOT/profile["composer"]),"--output",str(GROUP/"source")]
 dump(GROUP/"argv.json",argv)
 process=resource.execute(argv,GROUP/"control",600,GROUP,GROUP,LIMITS)
 need(process.get("exit_code")==0 and process.get("resource_violation") is None and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"complete successful original source process")
 need(read(GROUP/"control/runner.stderr")==b"","complete empty source stderr")
 after={p:pin(read(ROOT/p)) for p in allpins};dump(GROUP/"inputs-after.json",after);need(after==allpins,"every full input unchanged")
 source=read(GROUP/"source/aggregate.hepta");need(pin(source)==SOURCE_PIN,"entire registered2971 source reproduced")
 proof=json.loads(read(GROUP/"source/source-admission.json"))
 for field,value in profile["admission_required_fields"].items():
  need(type(proof.get(field)) is type(value) and proof[field]==value,"whole registered source predicate "+field)
 need(proof["functions"]==2971 and proof["source"]==SOURCE_PIN,"actual source admission identity")
 base=read(GROUP/"source/base2962/base2914/aggregate.hepta");need(pin(base)==BASE_PIN,"exact common2914 source")
 pattern=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
 old={m[1].decode("ascii"):m[0].decode("ascii") for m in pattern.finditer(base)}
 new={m[1].decode("ascii"):m[0].decode("ascii") for m in pattern.finditer(source)}
 need(len(old)==2914 and len(new)==2971 and len(old)==len(re.findall(rb"^fn ",base,re.M)) and len(new)==len(re.findall(rb"^fn ",source,re.M)),"complete duplicate-free function populations")
 changed={n:b for n,b in new.items() if n in old and b!=old[n]};added={n:b for n,b in new.items() if n not in old}
 need(len(changed)==9 and len(added)==57 and all(n in new for n in old),"complete actual canonical delta")
 dump(GROUP/"whole-function-delta.json",{"schema":"heptatorch.canonical2971.whole-function-delta.v1","base":BASE_PIN,"source":SOURCE_PIN,"original":{n:old[n] for n in changed},"changed":changed,"added":added,"all_other_base_functions_identical":True,"candidate_generated_by_original_complete_composer":True})
 final=resource.observation(GROUP,GROUP);need(resource.violation(final,LIMITS) is None,"complete source resource guards")
 report.update(status="PASS_COMPLETE_ORIGINAL2971_SOURCE_RECONSTRUCTION",source=SOURCE_PIN,base=BASE_PIN,functions=2971,inputs=allpins,all_inputs_unchanged=True,original_admission_required_fields=profile["admission_required_fields"],source_admission=pin(read(GROUP/"source/source-admission.json")),delta=pin(read(GROUP/"whole-function-delta.json")),process=process,final_resource=final)
except BaseException:
 report.update(status="FAIL_RETAINED",traceback=traceback.format_exc())
 raise
finally:
 report["elapsed_seconds"]=time.monotonic()-started;dump(GROUP/"report.json",report)
print(json.dumps({k:report[k] for k in ("status","source","functions","source_admission","delta","elapsed_seconds")},sort_keys=True))
