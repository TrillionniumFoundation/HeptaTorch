#!/usr/bin/env python3
"""Validate explicit flat/portable path bijection and immutable prior failure. No compiler."""
from pathlib import Path
import ast,copy,hashlib,json,math,os,stat,sys,time,traceback
CONFIG=json.loads(r'''{"controller":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3.py","bytes":18032,"sha256":"70e1c6c07bf816c39d45a9c93ae821d92eefe92f1a76057829864f035fd746d8"},"derivation":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3-derivation.json","bytes":47554,"sha256":"60d6f7b12a228d1e1968911061ef6f60a82faada7d8381ba59f6d3d1579b26c7"},"intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-intent-v3.json","bytes":9775,"sha256":"b20c437797b82fa286022f6fdab6997a468b333441fd235e7d38937a1bf149d3"},"previous_controller":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v2.py","bytes":15721,"sha256":"0ebcaf1a704df8ce31ca3b5e0874ea898c4d6ed344afaa92bdafe8d8d73b64c2"},"previous_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v2/actual-authority-raw-v1.json","bytes":11273,"sha256":"26470d0f277e0723943b78ca66261456b37c9fd67acabf833ad575d1b85ea919"},"source_generator":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-complete-composition-source-v1.py","bytes":10514,"sha256":"4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7"},"portable_generator":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/partition_portable.py","bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},"builder":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py","bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"actual_partition":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/partition-recovery-v2","actual_partition_report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/partition-recovery-v2/partition.json","bytes":10148,"sha256":"0c06b92793e70123796d4180320ea4cf7c5e29eb50019f1aeded25c121aa1709"},"actual_failure":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v2/failure.json","bytes":2185,"sha256":"fd5d9b5fd59d6c9b1b4c1b08cd49ca7e0d8eefd165fd4c6bdecc77e4549f7cd4"},"output":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-path-projection-source-v3"}''')
O=Path(CONFIG["output"]);WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete stable original")
 WATCH[str(p)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));return raw
def pinned(row):
 raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"],"complete fixed source bytes");return raw
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
def dump(path,value):write(path,encoded(value))
def raw_tool(result):
 need(result["isError"]is False,"complete successful tool return")
 xs=[x["text"]for x in result["content"]if x["type"]=="text"];need(len(xs)==1,"one original raw H JSON");return json.loads(xs[0])
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.posix_spawn"):raise RuntimeError("no compiler or native in source check")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated Python")
 need(not O.exists(),"fresh independent SOURCE output");O.mkdir();start=time.monotonic();sys.addaudithook(deny)
 try:
  raw=pinned(CONFIG["controller"]);old=pinned(CONFIG["previous_controller"]);der=json.loads(pinned(CONFIG["derivation"]));intent=json.loads(pinned(CONFIG["intent"]))
  need(der["before"].encode()==old and der["after"].encode()==raw and len(der["edits"])==5,"complete old/new controller text")
  forward=old;inverse=raw
  for e in der["edits"]:
   need(forward.count(e["before"].encode())==1,"unique complete forward anchor");forward=forward.replace(e["before"].encode(),e["after"].encode())
  for e in reversed(der["edits"]):
   need(inverse.count(e["after"].encode())==1,"unique complete inverse anchor");inverse=inverse.replace(e["after"].encode(),e["before"].encode())
  need(forward==raw and inverse==old,"entire old controller exact inverse")
  oldfunc={n.name:ast.get_source_segment(old.decode(),n)for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
  newfunc={n.name:ast.get_source_segment(raw.decode(),n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
  need(set(newfunc)-set(oldfunc)=={"match_source_partition"}and set(oldfunc)-set(newfunc)==set(),"one new explicit checker")
  unchanged=sorted(set(oldfunc)-{"main"})
  need(all(oldfunc[n]==newfunc[n]for n in unchanged),"all ten complete admission and IO bodies unchanged")
  authority=json.loads(pinned(CONFIG["previous_authority"]));terminal=raw_tool(authority["terminal"]);output=raw_tool(authority["output"]);launch=raw_tool(authority["launch"])
  need(terminal["job_id"]==output["job_id"]==launch["job"]["id"]=="1a26a324e59-10ced-ec3d"and terminal["state"]=="failed"and terminal["exit_code"]==1 and terminal["terminal_publication_confirmed"]is True and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["timed_out"]is False and terminal["cancelled"]is False,"actual failed original attempt retained")
  for name in("stdout","stderr"):
   x=output[name];body=bytes.fromhex(x["bytes_hex"]);need(x["offset"]==0 and x["next_offset"]==x["size"]==len(body)and x["eof"]is True and body.decode()==x["text"]and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(body)and terminal["log_synced"][name]is True and terminal["log_truncated"][name]is False,"entire original H stream")
  failure=json.loads(pinned(CONFIG["actual_failure"]));need(failure["stage"]=="complete-partition"and len(failure["processes"])==1 and failure["processes"][0]["exit_code"]==0 and failure["processes"][0]["label"]=="complete-partition","no prior compiler processes")
  elapsed_ms=terminal["at_unix_ms"]-launch["job"]["created_unix_ms"];need(elapsed_ms==2158 and math.ceil(elapsed_ms/1000)==3,"entire actual prior launch-to-terminal debit")
  need(der["original_request"]==authority["request"]and intent["request"]==der["new_request"],"exact actual prior and proposed new requests")
  need({k:v for k,v in intent["request"].items()if k not in("args","idempotency_key","timeout_seconds")}=={k:v for k,v in authority["request"].items()if k not in("args","idempotency_key","timeout_seconds")},"unchanged host/interpreter/cwd/CPU/memory")
  need(authority["request"]["timeout_seconds"]==3600 and intent["request"]["timeout_seconds"]==3600-math.ceil(elapsed_ms/1000)==3597 and b"deadline=started+3597"in raw and b"timeout=remaining"in raw,"aggregate original budget preserved")
  source_gen=pinned(CONFIG["source_generator"]);portable_gen=pinned(CONFIG["portable_generator"]);pinned(CONFIG["builder"])
  source_anchor=b'entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))'
  portable_anchor=b'"path": f"units/{name}.hepta"'
  need(source_gen.count(source_anchor)==1 and portable_gen.count(portable_anchor)==1,"complete fixed producer paths explain difference")
  module=type(sys)("singleton1433_path_projection_preflight");module.__file__=CONFIG["controller"]["path"];sys.modules[module.__name__]=module;exec(compile(raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
  need(not module.O.exists()and not module.PD.exists()and not module.D.exists(),"next three cold outputs absent")
  source_report,proof,contract=module.source_admission();pd=Path(CONFIG["actual_partition"])
  actual_report=json.loads(pinned(CONFIG["actual_partition_report"]));actual_raw=module.read(pd/"manifest.json","809ef9e7c66d3dc35d1d256bcbcc0d61eeec609b2f24b46cb3991ff64d664118");manifest=json.loads(actual_raw)
  need(actual_report["compiler_executed"]is False and actual_report["runtime_executed"]is False and actual_report["manifest_sha256"]==sha(actual_raw)and actual_report["functions"]==1433 and actual_report["units_planned"]==27,"actual original completed partition scope")
  actual_bijection=module.match_source_partition(manifest,pd);dump(O/"actual-complete-partition-bijection.json",actual_bijection)
  builder=module.load(Path(CONFIG["builder"]["path"]),CONFIG["builder"]["sha256"],"singleton1433_path_projection_builder")
  aggregate,units,summary=builder.check_sources(manifest,pd,module.read)
  need(sha(aggregate)==module.SOURCE and summary["complete_core_bodies_matched"]==1433 and len(units)==27 and builder.LIMITS==contract["unit_limits"]==source_report["fixed_limits"],"entire fixed parser/global signatures and all limits")
  changes=[]
  def variant(label,edit):
   bad=copy.deepcopy(manifest);edit(bad);need(bad!=manifest,"actual distinct manifest mutant")
   path=O/"controls"/(label+".json");dump(path,bad)
   try:module.match_source_partition(bad,pd)
   except AssertionError as e:
    need(str(e)=="whole portable manifest is exact fixed path projection","intended full-field refusal")
    changes.append(dict(label=label,kind="complete_manifest",sha256=sha(encoded(bad)),refused=True,reason=str(e)))
   else:raise AssertionError("bad manifest accepted "+label)
  variant("old-flat-path",lambda m:m["units"][0].update(path="rng03.hepta"))
  variant("missing-unit",lambda m:m["units"].pop())
  variant("extra-unit",lambda m:m["units"].append(copy.deepcopy(m["units"][0])))
  variant("swapped-units",lambda m:m["units"].reverse())
  variant("duplicate-name",lambda m:m["units"][2].update(name=m["units"][1]["name"]))
  variant("wrong-name",lambda m:m["units"][1].update(name="changed"))
  variant("wrong-unit-sha",lambda m:m["units"][1].update(sha256="0"*64))
  variant("absolute-path",lambda m:m["units"][1].update(path="/"+m["units"][1]["path"]))
  variant("parent-path",lambda m:m["units"][1].update(path="../"+m["units"][1]["path"]))
  variant("double-prefix",lambda m:m["units"][1].update(path="units/"+m["units"][1]["path"]))
  variant("wrong-runtime-path",lambda m:m["runtime"].update(path="units/runtime.hepta"))
  variant("wrong-runtime-sha",lambda m:m["runtime"].update(sha256="0"*64))
  variant("wrong-runtime-count",lambda m:m["runtime"].update(functions=1434))
  variant("wrong-profile-name",lambda m:m.update(name="changed"))
  variant("unknown-top-field",lambda m:m.update(extra=0))
  variant("unknown-unit-field",lambda m:m["units"][1].update(expected_object_sha256="0"*64))
  variant("unknown-runtime-field",lambda m:m["runtime"].update(extra=0))
  for label,target in(("raw-manifest-whitespace","manifest.json"),("runtime-byte","runtime.hepta"),("rng-byte",manifest["units"][0]["path"]),("core-byte",manifest["units"][13]["path"]),("owners-byte",manifest["units"][-1]["path"])):
   fixture=O/"physical-fixtures"/label;fixture.mkdir(parents=True)
   paths=["manifest.json",manifest["runtime"]["path"]]+[x["path"]for x in manifest["units"]]
   for rel in paths:
    data=read(pd/rel)
    if rel==target:data=(data+b" ")if rel=="manifest.json"else data[:-1]+bytes([data[-1]^1])
    write(fixture/rel,data)
   try:module.match_source_partition(manifest,fixture)
   except AssertionError as e:
    need(str(e)=="whole immutable input "+str(fixture/target),"actual intended physical whole-byte refusal")
    changes.append(dict(label=label,kind="physical_full_file",path=str(fixture/target),sha256=sha((fixture/target).read_bytes()),refused=True,reason=str(e)))
   else:raise AssertionError("bad physical source accepted "+label)
  need(len(changes)==22 and len({x["label"]for x in changes})==22,"all distinct original-field and physical controls")
  dump(O/"controls.json",dict(status="PASS_ALL22_EXACT_FIELD_AND_PHYSICAL_REFUSALS",controls=changes))
  for path,row in list(module.WATCH.items()):module.read(path,row["sha256"])
  for path,row in list(WATCH.items()):read(path,row["sha256"])
  need(not module.O.exists()and not module.PD.exists()and not module.D.exists(),"no next cold artifacts created")
  dump(O/"input-inventory.json",dict(checker=WATCH,controller=module.WATCH))
  result=dict(status="PASS_1433_PORTABLE_PATH_BIJECTION_SOURCE_ONLY",prior_failed_job="1a26a324e59-10ced-ec3d",old_failure_retained=True,whole_old_controller_inverse=True,controller_edits=5,unchanged_complete_function_bodies=unchanged,source_sha256=module.SOURCE,functions=1433,source_inputs=len(proof["inputs"]),units=27,complete_runtime_and27units_byte_equal=True,only_manifest_differences=27,source_manifest_sha256=module.MANIFEST_SHA,actual_portable_manifest_sha256=sha(actual_raw),whole_source_manifest_byte_inverse=True,source_generator_sha256=CONFIG["source_generator"]["sha256"],portable_generator_sha256=CONFIG["portable_generator"]["sha256"],refused_controls=len(changes),controller_sha256=CONFIG["controller"]["sha256"],intent_sha256=CONFIG["intent"]["sha256"],original_outer_seconds=3600,prior_complete_attempt_ms=elapsed_ms,debit_seconds=3,remaining_outer_seconds=3597,per_tool_seconds=120,cpu_quota_percent=200,memory_max_bytes=4294967296,compiler_executed=False,native_executed=False,Torch_executed=False,next_cold_launched=False,seconds=time.monotonic()-start)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_PATH_PROJECTION_SOURCE_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,next_cold_launched=False));raise
if __name__=="__main__":main()
