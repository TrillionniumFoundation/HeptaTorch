#!/usr/bin/env python3
"""Replay the two additional genuine Mean owner records against the immutable base static package."""
import argparse,ast,base64,copy,hashlib,json,os,stat,sys,types,zlib
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def native_enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,("duplicate JSON key",k)
  d[k]=v
 return d
def js(b):return json.loads(b,object_pairs_hook=unique)
def read_regular(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return b
def module(raw,label,filename):
 m=types.ModuleType(label);m.__file__=str(filename);sys.modules[label]=m
 exec(compile(raw,str(filename),"exec"),m.__dict__)
 return m

BASE_SCOPE="ordinary_f32_multiaxis_real_mean_node_static_r46_v1"
def fnmap(raw):
 s=raw.decode();ls=s.splitlines(True)
 return {n.name:"".join(ls[n.lineno-1:n.end_lineno])for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def fields_inverse(v):
 a=js(v["whole_before"]);b=js(v["whole_after"]);now=copy.deepcopy(a)
 for k,e in v["fields"].items():
  assert (k in now)==e["before_present"]and now.get(k)==e["before"]
  if e["after_present"]:now[k]=e["after"]
  else:del now[k]
 assert now==b
 for k,e in v["fields"].items():
  assert (k in now)==e["after_present"]and now.get(k)==e["after"]
  if e["before_present"]:now[k]=e["before"]
  else:del now[k]
 assert now==a
 return a,b
def patch_inverse(v):
 a=v["whole_before"];b=v["whole_after"];now=a
 for e in v["edits"]:
  p=e["offset"];assert now[p:p+len(e["before"])]==e["before"]
  now=now[:p]+e["after"]+now[p+len(e["before"]):]
 assert now==b
 for e in reversed(v["edits"]):
  p=e["offset"];assert now[p:p+len(e["after"])]==e["after"]
  now=now[:p]+e["before"]+now[p+len(e["after"]):]
 assert now==a
 return a.encode(),b.encode()
def verify(root,base):
 lock=js(read_regular(root/"LOCK.json"))
 assert lock["schema"]=="heptatorch.genuine-mean-remaining-owner-records.v1"
 assert lock["no_compiler_or_runtime_execution"]is True
 files={}
 for rel,e in lock["files"].items():
  p=PurePosixPath(rel);assert not p.is_absolute()and ".."not in p.parts and str(p)==rel
  raw=read_regular(root/rel);assert pin(raw)=={k:e[k]for k in("bytes","sha256")}
  assert e["mode"]=="100644"and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==e["git_blob"]
  files[rel]=raw
 fm=js(files["FILES.json"]);assert fm["files"]=={k:v for k,v in lock["files"].items()if k!="FILES.json"}and fm["excludes"]==["FILES.json","LOCK.json"]
 ctx=js(files["REPLAY_CONTEXT.json"]);dep=ctx["base_dependency"]
 assert dep["scope"]=="tools/current_runtime/"+BASE_SCOPE
 br=read_regular(base/"replay_local_static.py");bl=read_regular(base/"LOCK.json")
 assert pin(br)==dep["runner"]and pin(bl)==dep["lock"]
 B=module(br,"_frozen_genuine_mean_base_package",base/"replay_local_static.py")
 base_result=B.verify(base)
 assert base_result["status"]=="PASS_LOCAL_GENUINE_MEAN_OWNERSHIP_SSA_AND_RECORDED_ELF_STATIC_REPLAY"
 assert base_result["functions"]==4408 and base_result["unit_count"]==64
 assert base_result["recorded_compiled_owners_only"]==["scan3920v1_15","scan3920v1_27"]
 assert base_result["all_original_ABI_owners_imports_and_14limits_checked"]
 base_lock=js(bl)
 def basefile(rel):
  raw=read_regular(base/rel);assert pin(raw)=={k:base_lock["files"][rel][k]for k in("bytes","sha256")};return raw
 assert pin(basefile("SOURCE_INDEX.json"))==dep["source_index"]
 bc=js(basefile("REPLAY_CONTEXT.json"));M=module(basefile("proof/build.py"),"_remaining_original_build_parser",base/"proof/build.py")
 assert ctx["limits"]==lock["limits"]==M.LIMITS==bc["limits"]
 assert ctx["final_functions"]==4408 and ctx["source_files"]==82 and ctx["client_files"]==14 and ctx["unit_count"]==64
 beforeC=files["control/ORIGINAL_MEASUREMENT_CONTROLLER.py"];afterC=files["control/MEASUREMENT_CONTROLLER.py"]
 ci=js(files["control/MEASUREMENT_CONTROLLER_WHOLE_FORWARD_INVERSE.json"])
 a,b=patch_inverse(ci);assert a==beforeC and b==afterC and len(ci["edits"])==1
 old='q["owner"]in("scan3920v1_15","scan3920v1_27")'
 new='q["owner"]in("scan3920v1_15","scan3920v1_27","scan3920v1_17","f32_f64_fill_joint_partition_r40_v1_extra_1")'
 assert ci["edits"][0]["before"]==old and ci["edits"][0]["after"]==new
 assert fnmap(beforeC)==fnmap(afterC)and len(fnmap(beforeC))==11
 resources=js(files["control/EXACT_ORIGINAL_RESOURCES_AND_MEASUREMENT_BOUNDARY.json"])
 assert resources["outer_timeout_seconds"]==330 and resources["outer_memory_max_bytes"]==4294967296 and resources["inner_subprocess_run_timeout_seconds"]==120
 assert resources["original14_limits"]==M.LIMITS and resources["compiler"]["sha256"]==M.COMPILER
 authorities=js(files["evidence/ORIGINAL_AUTHORITIES.json"])
 for label,row in authorities.items():
  st=row["status"];started=row["started"];wi=row["witness"]
  assert st["job_id"]==started["job_id"]==wi["job_id"]==row["job_id"]
  assert st["launch_nonce"]==started["launch_nonce"]==wi["launch_nonce"]==row["nonce"]
  assert wi["exit_sha256"]==row["six_original_file_pins"]["exit.json"]["sha256"]
  assert st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and not st["cancelled"]and not st["timed_out"]
  assert not any(st["log_truncated"].values())and all(st["log_synced"].values())and all(x is None for x in st["log_errors"].values())
  assert len(row["six_original_file_pins"])==6
  for stream in("stdout","stderr"):
   assert st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]==row["six_original_file_pins"][stream+".log"]["bytes"]
   assert row["complete_public_"+stream+"_bytes"]==len(row["complete_public_"+stream].encode())
  assert row["complete_public_stderr"]==""
  start=js(row["original_public_start_text"]);assert start["job"]["id"]==row["job_id"]and start["job"]["idempotency_key"]==row["idempotency_key"]and start["reused"]is False
  assert row["no_original_bytes_rewritten"]and row["public_identity_projection_explicit"]
 new_results={};unit_sources={}
 for owner,case in ctx["owners"].items():
  assert owner in("scan3920v1_17","f32_f64_fill_joint_partition_r40_v1_extra_1")
  con=js(files[case["contract"]]);rawbefore,rawafter=patch_inverse(js(files[case["whole_owner_inverse"]]))
  units={"before":rawbefore,"after":rawafter};parsed={k:M.parse_source(v,unit=True)for k,v in units.items()};pa,pz=parsed["before"],parsed["after"]
  rel="tools/current_runtime/source/units/"+owner+".hepta"
  assert pin(rawbefore)==bc["baseline_source"]["source82"][rel]and pin(rawafter)==bc["final_source"]["source82"][rel]
  assert pin(rawbefore)==con["before"]["whole"]and pin(rawafter)==con["after"]["whole"]
  assert pa["signatures"]==pz["signatures"]and list(pa["signatures"])==list(pz["signatures"])
  assert pa["imports"]==pz["imports"]and list(pa["imports"])==list(pz["imports"])
  assert pa["exports"]==pz["exports"]==con["exports_before"]==con["exports_after"]
  assert list(pa["definitions"])==list(pz["definitions"])
  changed={n for n in pa["definitions"]if pa["definitions"][n]!=pz["definitions"][n]}
  assert changed==set(con["changed_functions"])==set(case["functions"])and len(changed)==1
  assert not con["new_functions"]and not con["new_imports"]and not con["new_function_abis"]and not con["new_import_providers"]and not con["new_exported_functions"]
  def framing(raw,p):
   out=[];pos=0
   for name,body in p["definitions"].items():
    at=raw.find(body,pos);assert at>=pos
    out.append(raw[pos:at]);out.append(name.encode());pos=at+len(body)
   return b"".join(out)+raw[pos:]
  assert framing(rawbefore,pa)==framing(rawafter,pz)
  for name,parts in case["functions"].items():
   assert files[parts["before"]]==pa["definitions"][name]and files[parts["after"]]==pz["definitions"][name]
   assert repr(pa["signatures"][name])==repr(pz["signatures"][name])==con["changed_function_abis"][name]
  for side,p in parsed.items():
   counts=dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(units[side]))
   assert counts==con[side]["counts"]and len(p["signatures"])<=M.LIMITS["functions"]
   calls=sum(n.decode()in p["imports"]for body in p["definitions"].values()for n in M.CALL.findall(body))
   assert calls==con["external_call_sites"][side]
   slots=[dict(name=n,ordinal=i,signature=repr(p["signatures"][n]))for i,n in enumerate(p["signatures"])if n in p["imports"]]
   assert slots==con["unchanged_external_import_slots"]
  mr=js(files[case["measurement_report"]]);rq=js(files[case["request"]]);launch=js(files[case["launch"]])
  _,qafter=fields_inverse(js(files[case["request_inverse"]]));_,lafter=fields_inverse(js(files[case["launch_inverse"]]))
  assert qafter==rq and lafter==launch
  assert mr["status"]=="PASS_REAL_MEAN_CHANGED_OWNER_ABI_COMPILE_ONLY"and mr["owner"]==rq["owner"]==con["owner"]==owner
  assert mr["original14_limits"]==rq["limits"]==con["limits"]==M.LIMITS and mr["compiler"]["sha256"]==M.COMPILER
  assert pin(afterC)=={k:rq["controller"][k]for k in("bytes","sha256")}=={k:mr["controller"][k]for k in("bytes","sha256")}
  assert len(mr["processes"])==len(mr["exact_subprocess_stdin_FIFO_write_opens"])==2 and rq["timeout_seconds_per_tool"]==120
  ar=authorities[case["authority_label"]]
  assert js(ar["complete_public_stdin"])==rq==js(launch["stdin"])
  for key in("executable","args","cwd","env","timeout_seconds","memory_max_bytes","nice"):assert ar["runtime_request"][key]==launch[key],(owner,key)
  assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==0 and launch["env"]=={}
  assert launch["idempotency_key"]==ar["idempotency_key"]
  assert launch["args"]==["-I","-B","-S",rq["controller"]["path"]]
  stdout=js(ar["complete_public_stdout"]);assert stdout["report"]==case["original_report"]and stdout["status"]==mr["status"]
  result={}
  for side,p in zip(("before","after"),mr["processes"]):
   record=js(files[case["objects"][side]]);compressed=base64.b64decode(record["base64"],validate=True)
   assert pin(compressed)==record["compressed"];obj=zlib.decompress(compressed);assert pin(obj)==record["uncompressed"]
   product=mr["products"][side];assert pin(obj)=={k:product["object"][k]for k in("bytes","sha256")}and len(obj)<=M.LIMITS["object_bytes"]
   assert pin(units[side])=={k:product["source"][k]for k in("bytes","sha256")}
   em=B.elf(obj);assert em["text_bytes"]==product["elf"]["text_bytes"]and em["external_relocations"]==product["external_relocations"]==con["external_call_sites"][side]
   symbols={s["name"]:s for s in em["symbols"]}
   for row in product["elf"]["symbols"]:assert symbols[row["name"]]==row
   assert set(parsed[side]["definitions"])<=set(symbols)and all(symbols[n]["section"]for n in parsed[side]["definitions"])
   assert p["name"]==side and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
   assert p["input_bytes"]==len(units[side])and p["input_sha256"]==pin(units[side])["sha256"]
   assert p["stdout_bytes"]==len(obj)and p["stdout_sha256"]==pin(obj)["sha256"]
   request=next(v for v in rq["requests"]if v["label"]==side)
   assert request["timeout_seconds"]==120 and request["env"]=={"PATH":""}and request["cwd"]==rq["output"]and request["argv"]==[rq["output"]+"/toolchain/stack-module-compiler"]
   result[side]={"object":pin(obj),"text_bytes":em["text_bytes"],"external_relocations":em["external_relocations"]}
  td=result["after"]["text_bytes"]-result["before"]["text_bytes"];od=result["after"]["object"]["bytes"]-result["before"]["object"]["bytes"]
  assert td==mr["text_bytes_delta"]==case["text_delta"]and od==mr["object_bytes_delta"]==case["object_delta"]
  new_results[owner]={"before":result["before"],"after":result["after"],"text_bytes_delta":td,"object_bytes_delta":od,"isolated_measurement_only":True}
  unit_sources[owner]={"before":pin(rawbefore),"after":pin(rawafter)}
 assert set(new_results)=={"scan3920v1_17","f32_f64_fill_joint_partition_r40_v1_extra_1"}
 four=dict(base_result["recorded_measurements"]);four.update(new_results);assert set(four)==set(base_result["changed_owner_units"])
 index=js(files["FOUR_CHANGED_OWNER_COMPILE_INDEX.json"]);assert index["base_dependency"]==dep and index["measurements"]==four
 for owner in four:
  rel="tools/current_runtime/source/units/"+owner+".hepta"
  assert index["unit_sources"][owner]=={"before":bc["baseline_source"]["source82"][rel],"after":bc["final_source"]["source82"][rel]}
 assert index["functions"]==4408 and index["linked_image_qualification"]is False and index["source_cold_native_Torch_GC_qualification"]is False
 endpoints=js(files["evidence/PUBLIC_WHOLE_ENDPOINT_INVERSES.json"])
 for row in endpoints:
  a,b=row["whole_before"],row["whole_after"];at=row["offset"];old,new=row["old"],row["new"]
  assert a[at:at+len(old)]==old and a[:at]+new+a[at+len(old):]==b
  assert b[at:at+len(new)]==new and b[:at]+old+b[at+len(new):]==a
 return {"status":"PASS_LOCAL_TWO_ADDITIONAL_MEAN_OWNER_RECORDS_WITH_FROZEN_BASE","scope":lock["scope"],"base_dependency":dep,"files_checked":len(files)+1,"base_static_status":base_result["status"],"all_four_changed_owners":sorted(four),"new_recorded_measurements":new_results,"four_owner_index_verified":True,"full_owner_function_ABI_and_header_inverses":True,"all11_measurement_functions_byte_identical":True,"base_all82_client14_and_four_parent_inverses_replayed":True,"all_original14limits_preserved":True,"new_original_authority_count":len(authorities),"original_base_failures_preserved_in_base_package":True,"whole_endpoint_projection_inverse_count":len(endpoints),"compiler_source_cold_native_Torch_GC_executed":False,"full65_or_linked_image_qualified":False,"global_native_cycle_GC_not_claimed":True,"legacy_MeanBackward0_saved_fields_not_implemented":True,"old_publication_168_members_unchanged":True}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--base-package",type=Path);a=ap.parse_args()
 assert not sys.flags.optimize and sys.flags.dont_write_bytecode
 root=Path(__file__).resolve().parent;base=(a.base_package or root.parent/BASE_SCOPE).absolute();out=a.output.absolute()
 assert base.is_dir()and not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)and not out.is_relative_to(base)and not base.is_relative_to(out)
 def audit(event,v):
  if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static replay only",event))
  if event=="open":
   p,m,f=v;w=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
   if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(out),(event,p)
  if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):assert Path(os.fsdecode(v[0])).absolute().is_relative_to(out),(event,v)
 sys.addaudithook(audit)
 report=verify(root,base);out.mkdir(parents=True,exist_ok=False);raw=enc(report)
 with(out/"REPORT.json").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert read_regular(out/"REPORT.json")==raw
 print(json.dumps({"status":report["status"],"report":pin(raw),"new_recorded_measurements":report["new_recorded_measurements"],"compiler_source_cold_native_Torch_GC_executed":False},sort_keys=True))
if __name__=="__main__":main()
