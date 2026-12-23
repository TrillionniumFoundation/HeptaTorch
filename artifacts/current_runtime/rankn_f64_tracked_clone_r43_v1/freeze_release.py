#!/usr/bin/env python3
"""Freeze full source-function and cold-product bindings for the qualified Clone V8 increment."""
import hashlib,json,os,stat,struct,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
P=R/"tools/current_runtime/rankn_f64_tracked_clone_r43_v1"
BASIS=R/"build/source-v31-mixed-grad-query-v6-r2"
SOURCE=R/"build/source-f64-clone-r43-v8"
NATIVE=R/"build/native-f64-clone-r43-v8"
COLD=R/"build/f64-clone-cold-qualification-r43-v8"
STATIC=R/"build/f64-clone-static-r43-v8"
OUT=R/"build/f64-clone-v8-release-freeze"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
watched={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def physical(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p)
 before=physical(p);b=p.read_bytes();assert before==physical(p),str(p)
 row={**pin(b),"physical":before}
 if str(p)in watched:assert watched[str(p)]==row,str(p)
 if expected is not None:assert pin(b)==expected,str(p)
 watched[str(p)]=row
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return{**pin(b),"path":str(p),"mode":stat.S_IMODE(p.stat().st_mode),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def module(name,path,expected=None):
 b=read(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec"),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
OUT.mkdir(exist_ok=False)
read(Path(__file__).resolve())
B=module("clone_release_fixed_builder",BASIS/"tools/current_runtime/build.py",{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
def source_tree(root):
 sr=root/"tools/current_runtime/source";mr=read(sr/"manifest.json");m=json.loads(mr)
 def bind(path,sha=None):
  b=read(path)
  if sha is not None:assert pin(b)["sha256"]==sha
  return b
 runtime,units,summary=B.check_sources(m,sr,bind)
 raw={str((sr/"manifest.json").relative_to(root)):mr,str((sr/"runtime.hepta").relative_to(root)):runtime}
 raw.update({"tools/current_runtime/source/"+e["path"]:b for e,b,_ in units})
 for name in("tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"):raw[name]=read(root/name)
 assert len(raw)==47
 return m,runtime,units,summary,raw
bm,br,bu,bs,bt=source_tree(BASIS)
am,ar,au,asummary,at=source_tree(SOURCE)
fm,fr,fu,fs,ft=source_tree(COLD/"forward")
rm,rr,ru,rs,rt=source_tree(COLD/"reverse-source")
assert ft==at and rt==bt
assert pin(br)["sha256"]=="412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b"
assert pin(ar)=={"bytes":13282636,"sha256":"214beb88bae60089b88adacbb180d9a1f2508a4076548a46ba9ac1de97c8a8ca"}
bp=B.parse_source(br);ap=B.parse_source(ar)
patch=json.loads(read(P/"PATCH_V8.json"))
package_index=json.loads(read(STATIC/"INPUTS.json"));static_members={}
for name,expected in package_index["files"].items():
 raw=read(STATIC/name,expected);static_members[name]=put(OUT/"static"/name,raw)
static_members["INPUTS.json"]=put(OUT/"static/INPUTS.json",read(STATIC/"INPUTS.json"))
assert len(static_members)==7
frozen_functions=json.loads(read(STATIC/"functions.json"))
assert set(frozen_functions)==set(patch["functions"])
before_owners={n:e["name"] for e,b,u in bu if e["name"]not in B.SUPPORT for n in u["definitions"]}
after_owners={n:e["name"] for e,b,u in au if e["name"]not in B.SUPPORT for n in u["definitions"]}
entries={}
for name in sorted(patch["functions"]):
 row=patch["functions"][name];static_row=frozen_functions[name];before=None
 if row["before"]is not None:
  old=read(P/row["before"]["path"],{k:row["before"][k]for k in("bytes","sha256")})
  assert old==bp["definitions"][name]==static_row["before"]["text"].encode("ascii")
  assert pin(old)=={k:static_row["before"][k]for k in("bytes","sha256")}
  before={**put(OUT/"composition/before"/(name+".hepta"),old),"owner":before_owners[name],"signature":[[x.decode("ascii")for x in v]for v in bp["signatures"][name]]}
 else:assert name not in bp["definitions"]and static_row["before"]is None
 new=read(P/row["after"]["path"],{k:row["after"][k]for k in("bytes","sha256")})
 assert new==ap["definitions"][name]==static_row["after"]["text"].encode("ascii")
 assert pin(new)=={k:static_row["after"][k]for k in("bytes","sha256")}
 after={**put(OUT/"composition/after"/(name+".hepta"),new),"owner":after_owners[name],"signature":[[x.decode("ascii")for x in v]for v in ap["signatures"][name]],"callees":sorted(ap["calls"][name])}
 if before is not None:assert before["signature"]==after["signature"]
 entries[name]={"role":"new"if before is None else"changed","before":before,"after":after}
moves={}
for name,row in patch["moves"].items():
 assert before_owners[name]==row["before"]and after_owners[name]==row["after"]
 unchanged=name not in patch["changed_functions"]
 item={"before_owner":row["before"],"after_owner":row["after"],"body_unchanged":unchanged}
 if unchanged:
  assert bp["definitions"][name]==ap["definitions"][name]
  item["complete_body"]=put(OUT/"composition/unchanged-moves"/(name+".hepta"),bp["definitions"][name])
 moves[name]=item
assert len(entries)==27 and sum(v["role"]=="changed"for v in entries.values())==15 and sum(v["body_unchanged"]for v in moves.values())==2
assert all(ap["definitions"][n]==b for n,b in bp["definitions"].items()if n not in entries)
assert all(ap["signatures"][n]==sig for n,sig in bp["signatures"].items())
composition={"schema":"heptatorch.rankn-f64-tracked-clone.complete-function-index.v1","status":"PASS_COMPLETE_BODY_AND_PLACEMENT_BINDINGS","basis":{"runtime":pin(br),"manifest":pin(read(BASIS/"tools/current_runtime/source/manifest.json"))},"target":{"runtime":pin(ar),"manifest":pin(read(NATIVE/"manifest.json"))},"changed_functions":15,"added_functions":12,"unchanged_original_complete_functions":3968,"original_signatures_unchanged":True,"functions":entries,"moves":moves,"source_forward_files":47,"source_reverse_files":47,"all_source_file_bytes_compared":True,"composition_warning":"This index is relative to published V31 V6. A later cumulative source must preserve its existing computed-Mul and held-release fallbacks; do not replace such later whole functions blindly. No result from a distinct image transfers to a merged product."}
put(OUT/"composition/INDEX.json",enc(composition))
build=json.loads(read(NATIVE/"build.json"));assert build["status"]=="PASS_NATIVE_BUILD_ONLY"
assert build["objects_reused"]is False and build["all_inputs_unchanged"]is True
assert len(build["units"])==len(build["processes"])-1==43 and build["units_planned"]==43
assert build["functions"]==3995 and build["limits"]==B.LIMITS
for path,expected in build["inputs"].items():read(Path(path),expected)
assert read(NATIVE/"runtime.hepta")==ar
assert read(NATIVE/"manifest.json")==read(SOURCE/"tools/current_runtime/source/manifest.json")
objects=[];products=[];views=[]
inspector_path=COLD/"forward/tools/stack_budget/inspect_stack.py"
I=module("clone_release_original_stack_inspector",inspector_path)
assert pin(read(inspector_path))["sha256"]==build["stack_inspector_sha256"]==B.INSPECTOR
for i,(entry,source,parsed)in enumerate(au):
 name=entry["name"];proc=build["processes"][i];unit=build["units"][i]
 assert proc["name"]==unit["name"]==name
 assert proc["started"]is True and proc["exit_code"]==0 and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True
 assert read(NATIVE/(name+".hepta"))==source
 obj=read(NATIVE/(name+".o"));err=read(NATIVE/(name+".stderr"))
 assert not err and len(obj)<=B.LIMITS["object_bytes"]and obj[:6]==b"\x7fELF\x02\x01"
 assert struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62
 for label,raw in(("input",source),("stdout",obj),("stderr",err)):
  assert pin(raw)=={"bytes":proc[label+"_bytes"],"sha256":proc[label+"_sha256"]}
 assert unit["source_sha256"]==pin(source)["sha256"]==entry["sha256"]
 assert unit["object_sha256"]==pin(obj)["sha256"]and unit["object_bytes"]==len(obj)
 if"expected_object_sha256"in entry:assert unit["object_sha256"]==entry["expected_object_sha256"]
 assert all(unit[k]==parsed[k]for k in("functions","blocks","instructions"))
 objects.append(obj);views.append(I.inspect(source,obj))
 products.append({"name":name,"source":pin(source),"object":pin(obj),"stderr":pin(err),"exit_code":0,"stdout_EOF":True,"stderr_EOF":True})
request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
assert read(NATIVE/"link.request.bin")==request
image=read(NATIVE/"heptatorch");err=read(NATIVE/"link.stderr");proc=build["processes"][-1]
assert proc["name"]=="link"and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]is True and proc["stderr_EOF"]is True
for label,raw in(("input",request),("stdout",image),("stderr",err)):assert pin(raw)=={"bytes":proc[label+"_bytes"],"sha256":proc[label+"_sha256"]}
assert not err and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62
assert pin(image)=={"bytes":15200256,"sha256":"1573bdbda0bc3020c974d0982f0008e0d300f5f874cbb3572fd4f9809e58ba06"}=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]}
stack=I.longest(views);stack={k:v for k,v in stack.items()if k!="per_function_path_bytes"}
assert stack==build["stack"]and stack["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"]
for name,sha in(("stack-module-compiler",B.COMPILER),("stack-linker-session",B.LINKER)):
 assert pin(read(NATIVE/"toolchain"/name))["sha256"]==sha
cold_report=json.loads(read(COLD/"report.json"));assert cold_report["status"]=="PASS_SOURCE_ROUNDTRIP_AND_COLD_ONLY"
for phase in cold_report["phases"]:
 receipt=json.loads(read(COLD/phase["name"]/"process.json",phase["process"]))
 assert receipt["exit_code"]==0 and receipt["timed_out"]is False
 assert all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
 for stream in("stdout","stderr"):read(COLD/phase["name"]/stream,phase[stream])
calls=sum(sum(1 for target in B.CALL.findall(body)if target.decode("ascii")not in parsed["definitions"])for entry,raw,parsed in au for body in parsed["definitions"].values())
assert calls==32616
audit={"schema":"heptatorch.rankn-f64-clone.cold-product-readback.v1","status":"PASS","image":pin(image),"runtime":pin(ar),"manifest":pin(read(NATIVE/"manifest.json")),"build_report":pin(read(NATIVE/"build.json")),"objects":products,"processes":44,"new_objects":43,"objects_reused":False,"all_compile_and_link_streams_matched":True,"link_request_rebuilt_from_all_43_actual_objects":pin(request),"all_47_forward_and_reverse_source_files_equal":True,"source_function_count":3995,"original_limits":B.LIMITS,"external_call_sites":calls,"external_call_limit":32768,"external_calls_remaining":32768-calls,"independent_original_elf_stack_inspection":stack,"original_supervisor_all_descendants_reaped":True}
for path,expected in list(watched.items()):
 assert read(Path(path))is not None and watched[path]==expected
audit["inputs_unchanged"]=True
put(OUT/"inputs-after.json",enc(watched));audit["inputs"]=pin((OUT/"inputs-after.json").read_bytes())
put(OUT/"cold-products.json",enc(audit))
terminals=json.loads("{\"clone16-cold-pipeline\":{\"at_unix_ms\":1798030823103,\"audit_recorded\":true,\"automatic_retry\":false,\"cancelled\":false,\"exit_code\":0,\"job_id\":\"1a2a2fc77e6-d253-1323a\",\"launch_nonce\":\"1b600ff7e1ad2cd217734b0435e7245d\",\"log_bytes\":{\"stderr\":{\"seen\":0,\"stored\":0},\"stdout\":{\"seen\":2938,\"stored\":2938}},\"log_errors\":{\"stderr\":null,\"stdout\":null},\"log_synced\":{\"stderr\":true,\"stdout\":true},\"log_truncated\":{\"stderr\":false,\"stdout\":false},\"output_complete\":true,\"output_durable\":true,\"state\":\"succeeded\",\"terminal_publication_confirmed\":true,\"terminal_publication_protocol\":1,\"timed_out\":false},\"public10\":{\"at_unix_ms\":1798031014382,\"audit_recorded\":true,\"automatic_retry\":false,\"cancelled\":false,\"exit_code\":0,\"job_id\":\"1a2a2ff85e8-d253-1328e\",\"launch_nonce\":\"fc8484965b26966e478fdc9426f48145\",\"log_bytes\":{\"stderr\":{\"seen\":0,\"stored\":0},\"stdout\":{\"seen\":4867,\"stored\":4867}},\"log_errors\":{\"stderr\":null,\"stdout\":null},\"log_synced\":{\"stderr\":true,\"stdout\":true},\"log_truncated\":{\"stderr\":false,\"stdout\":false},\"output_complete\":true,\"output_durable\":true,\"state\":\"succeeded\",\"terminal_publication_confirmed\":true,\"terminal_publication_protocol\":1,\"timed_out\":false},\"frontend-reverse\":{\"at_unix_ms\":1798031220469,\"audit_recorded\":true,\"automatic_retry\":false,\"cancelled\":false,\"exit_code\":0,\"job_id\":\"1a2a3031cc0-d253-132fc\",\"launch_nonce\":\"1febacf35c3d1923d29dc621e1846bb6\",\"log_bytes\":{\"stderr\":{\"seen\":0,\"stored\":0},\"stdout\":{\"seen\":1472,\"stored\":1472}},\"log_errors\":{\"stderr\":null,\"stdout\":null},\"log_synced\":{\"stderr\":true,\"stdout\":true},\"log_truncated\":{\"stderr\":false,\"stdout\":false},\"output_complete\":true,\"output_durable\":true,\"state\":\"succeeded\",\"terminal_publication_confirmed\":true,\"terminal_publication_protocol\":1,\"timed_out\":false}}")
for name,receipt in terminals.items():
 assert receipt["exit_code"]==0 and receipt["state"]=="succeeded"and receipt["output_complete"]is True and receipt["output_durable"]is True and receipt["terminal_publication_confirmed"]is True
 put(OUT/"terminals"/(name+".json"),enc(receipt))
summary={"status":"PASS_COMPLETE_RELEASE_BINDINGS","output":str(OUT),"composition":pin((OUT/"composition/INDEX.json").read_bytes()),"cold":pin((OUT/"cold-products.json").read_bytes()),"inputs":audit["inputs"],"static":{n:{k:v for k,v in p.items()if k!="path"}for n,p in static_members.items()},"all_original_inputs_unchanged":True,"image":pin(image),"qualified_cases":16,"public_regression_groups":10,"full_pytorch_rewrite_complete":False}
put(OUT/"report.json",enc(summary));print(json.dumps(summary,sort_keys=True),flush=True)
