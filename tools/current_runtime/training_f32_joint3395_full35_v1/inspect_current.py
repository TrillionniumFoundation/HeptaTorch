#!/usr/bin/env python3
"""Read complete actual3395 source and frozen full35 inputs; no native execution."""
from pathlib import Path
import hashlib,json,os,re,resource,stat,sys,time,types
SOURCE=Path("/tmp/HeptaTorch-training-f32-joint3395-source-v1/source/aggregate.hepta")
SOURCE_PIN=dict(bytes=11117635,sha256="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")
OUT=Path("/tmp/HeptaTorch-joint3395-full35-actual-inputs-v1")
CACHE_ROOTS=tuple(Path(p) for p in (
 "/data/heptatorch-original35-declared-inputs-r137-v2/repository",
 "/data/heptatorch-root-shared-profiles-r126-v1/repository",
 "/data/heptatorch-canonical-original35-inputs-r131-v3/repository",
 "/data/heptatorch-original35-3335-profile-r138-v1/repository"))
SEEDS={
 "tools/current_runtime/canonical972_admission/metadata/original-inputs.json":"a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78",
 "tools/current_runtime/successor_admission/frozen-observer-inputs.json":"362dcee9af9f509f04074107a9c297aa235a2ea365ac497912f5387faf9067d2",
 "tools/current_runtime/successor_admission/frozen-inputs.json":"352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd",
 "tools/current_runtime/source/runtime.hepta":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
 "tests/common2019_sum_f32_v1/source_binding.py":"744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a",
 "tests/common2019_sum_f32_v1/source-delta.json":"7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"}
PACKAGE="tools/current_runtime/training_f32_joint3395_full35_v1"
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):
 s=p.lstat()
 need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink() and p.resolve(strict=True)==p,"ordinary whole source "+str(p))
 return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p,expected=None):
 before=identity(p);raw=p.read_bytes()
 need(identity(p)==before and len(raw)==before["bytes"],"unchanged entire source "+str(p))
 need(expected is None or pin(raw)["sha256"]==expected,"complete source SHA256 "+str(p))
 return raw,dict(path=str(p),physical=before,content=pin(raw))
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
def encoded(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def resource_state():
 st=os.statvfs(OUT.parent)
 mem=[line for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:")]
 need(len(mem)==1 and mem[0].split()[2]=="kB","one actual memory resource sample")
 return dict(disk_free_bytes=st.f_bavail*st.f_frsize,memory_available_bytes=int(mem[0].split()[1])*1024,rss_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
def audit(event,args):
 if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"):
  raise RuntimeError("source-only input read prohibits producer execution and network: "+event)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original enabled source-only interpreter")
 payload=json.loads(sys.stdin.buffer.read());need(payload["schema"]=="heptatorch.joint3395.full35.input-inspection-source.v1","complete fixed source payload")
 src=payload["source_inverse"].encode()
 need(pin(src)==dict(bytes=3396,sha256="566e6834f202f3958f415120ce14633bc67babc16fe4558c36d00d75ba9288a6"),"entire frozen new3395 inverse")
 started=time.monotonic();before_resource=resource_state()
 need(before_resource["disk_free_bytes"]>=2<<30 and before_resource["memory_available_bytes"]>=2<<30,"source inspection startup reserves")
 sys.addaudithook(audit)
 OUT.mkdir(parents=True,exist_ok=False);repo=OUT/"repository";repo.mkdir()
 source,source_id=read(SOURCE,SOURCE_PIN["sha256"]);need(pin(source)==SOURCE_PIN,"complete exact actual3395 bytes")
 entries={};missing={};cache_attempts={}
 def locate(name,expected):
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"literal declared repository path")
  attempts=[]
  for root in CACHE_ROOTS:
   p=root/name
   try:raw,record=read(p,expected)
   except (OSError,ValueError) as error:
    attempts.append(dict(path=str(p),error_type=type(error).__name__,message=str(error)));continue
   entries[name]=record;cache_attempts[name]=attempts
   return raw
  missing[name]=dict(expected_sha256=expected,attempts=attempts)
  return None
 seed_bytes={name:locate(name,sha) for name,sha in SEEDS.items()}
 put(OUT/"initial-source-inventory.json",encoded(dict(entries=entries,missing=missing,failed_prior_cache_attempts=cache_attempts)))
 required=dict(SEEDS)
 for name,count in (("tools/current_runtime/successor_admission/frozen-observer-inputs.json",90),("tools/current_runtime/successor_admission/frozen-inputs.json",23)):
  if seed_bytes[name] is None:continue
  data=json.loads(seed_bytes[name]);need(len(data)==count,"entire original helper inventory")
  for key,value in data.items():need(key not in required or required[key]==value,"consistent full fixed helper SHA");required[key]=value
 original=seed_bytes["tools/current_runtime/canonical972_admission/metadata/original-inputs.json"]
 if original is not None:
  o=json.loads(original);need(len(o["original_files"])==205 and (o["original_group_count"],o["original_case_count"],o["additional_f64_view_cases"],o["additional_f64_view_sessions"])==(35,16365,1124,1175),"all original fixed denominators")
  for key,value in o["original_files"].items():need(key not in required or required[key]==value,"consistent full original SHA");required[key]=value
  required["tests/current_runtime_original35/observer.py"]="b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
 for name,expected in required.items():
  if name not in entries and name not in missing:locate(name,expected)
 if missing:
  put(OUT/"report.json",encoded(dict(schema="heptatorch.joint3395.full35.actual-inputs.v1",status="BLOCKED_FROZEN_SOURCE_INPUTS_MISSING",source=source_id,inputs=entries,missing=missing,all_original_source_predicates_preserved=True,native_executed=False,Torch_executed=False)))
  print(json.dumps(dict(status="BLOCKED_FROZEN_SOURCE_INPUTS_MISSING",missing=len(missing),complete=len(entries))),flush=True)
  return 1
 for name in ("tools/current_runtime/source/runtime.hepta","tests/common2019_sum_f32_v1/source_binding.py","tests/common2019_sum_f32_v1/source-delta.json"):
  raw,record=read(Path(entries[name]["path"]),required[name]);need(record==entries[name],"original source before independent copy")
  put(repo/name,raw)
 inverse_path=repo/PACKAGE/"source_inverse.py";put(inverse_path,src)
 bound={}
 def bind(p,expected=None):
  raw,record=read(Path(p),expected);bound[str(p)]=record;return raw
 module=types.ModuleType("joint3395_complete_actual_source_inverse");module.__file__=str(inverse_path);sys.modules[module.__name__]=module
 exec(compile(src,str(inverse_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 canonical,inverse=module.verify(source,bind)
 need(inverse["whole_actual_to_original800_source_chain_verified"] and inverse["whole_forward_roundtrip_verified"] and inverse["all_68_original_numerical_bodies_byte_identical"],"all complete original source predicates")
 parser_raw=seed_bytes["tests/common2019_sum_f32_v1/source_binding.py"];parser=types.ModuleType("joint3395_complete_original_parser");parser.__file__=str(repo/"tests/common2019_sum_f32_v1/source_binding.py")
 exec(compile(parser_raw,parser.__file__,"exec",dont_inherit=True,optimize=0),parser.__dict__)
 header,current=parser.functions(source,3395);old_header,old=parser.functions(canonical,800)
 names={"command","entry","step","command_argument","predicate_command","to_command","typed_command","typed_fill","binary","unary","dtype_audit","tensor_row_release","dtype_original_graph_node_release"}
 names.update(name for name in current if name.endswith(("_previous_command","_original_command")))
 hook_pattern=rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
 hooks=[dict(owner=name,target=target.decode(),whole_owner=pin(body)) for name,body in current.items() for target in re.findall(hook_pattern,body)]
 names.update(row["owner"] for row in hooks);names.update(row["target"] for row in hooks)
 selected={name:dict(**pin(current[name]),body=current[name].decode(),callees=sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',current[name])))) for name in sorted(names) if name in current}
 old_selected={name:dict(**pin(old[name]),body=old[name].decode()) for name in sorted(names) if name in old}
 put(OUT/"complete-selected-functions.json",encoded(dict(schema="heptatorch.joint3395.full35.actual-selected-whole-bodies.v1",source=SOURCE_PIN,current=selected,canonical=old_selected,actual_unary_hook_locations=hooks,source_body_subset_is_not_route_qualification=True)))
 put(OUT/"complete-source-inverse.json",encoded(inverse))
 original_inputs_after={}
 for name,record in entries.items():
  raw,after=read(Path(record["path"]),required[name]);need(after==record,"complete original source inputs unchanged");original_inputs_after[name]=after
 need(read(SOURCE,SOURCE_PIN["sha256"])[1]==source_id,"actual3395 source unchanged")
 final=resource_state();need(final["disk_free_bytes"]>=1<<30 and final["memory_available_bytes"]>=1<<30 and final["rss_peak_bytes"]<=512<<20,"source-only final reserves and RSS")
 report=dict(schema="heptatorch.joint3395.full35.actual-inputs.v1",status="PASS_COMPLETE_ACTUAL3395_TO800_AND_FROZEN_SOURCE_INVENTORY_ONLY",source=source_id,source_inverse=pin((OUT/"complete-source-inverse.json").read_bytes()),selected_functions=pin((OUT/"complete-selected-functions.json").read_bytes()),original_inputs_before=entries,original_inputs_after=original_inputs_after,failed_prior_cache_attempts=cache_attempts,source_copy_bindings=bound,all_original_68_numerical_core_bodies_exact=True,actual_functions=3395,canonical_functions=800,all_original_source_inventory_complete=True,actual_unary_hook_locations=hooks,outer_command_route_not_yet_qualified=True,full33_source_gate_not_yet_executed=True,native_executed=False,Torch_executed=False,compiler_executed=False,numerical_qualification_transferred=False,resource_before=before_resource,resource_after=final,elapsed_seconds=time.monotonic()-started)
 put(OUT/"report.json",encoded(report))
 print(json.dumps(dict(status=report["status"],source=SOURCE_PIN,complete_original_inputs=len(entries),selected_current_functions=len(selected),selected_canonical_functions=len(old_selected),source_inverse=report["source_inverse"],selected_functions=report["selected_functions"],report=pin((OUT/"report.json").read_bytes()),elapsed_seconds=report["elapsed_seconds"])),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
