#!/usr/bin/env python3
"""Replay this package's finite static checks and inspect the recorded objects."""
import argparse,ast,base64,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 out={}
 for k,v in pairs:
  assert k not in out,("duplicate JSON key",k);out[k]=v
 return out
def js(b):return json.loads(b,object_pairs_hook=unique)
def read(path):
 assert not path.is_symlink() and not any(p.is_symlink()for p in path.parents)
 with path.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno());assert tuple(getattr(a,k)for k in FIELDS)==tuple(getattr(z,k)for k in FIELDS)
 assert tuple(getattr(z,k)for k in FIELDS)==tuple(getattr(path.lstat(),k)for k in FIELDS)
 return b
def inside(root,name):
 p=PurePosixPath(name);assert not p.is_absolute()and ".."not in p.parts and str(p)==name
 return root.joinpath(*p.parts)
def mod(name,raw):
 m=types.ModuleType(name);m.__file__=str(ROOT/(name+".py"));exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def full_function(code,name):
 lines=code.splitlines(True);n=next(x for x in ast.parse(code).body if isinstance(x,ast.FunctionDef)and x.name==name)
 return "".join(lines[n.lineno-1:n.end_lineno])
def verify_inverse(row):
 before=row["whole_before"];after=row["whole_after"];x=before
 for e in reversed(row["edits"]):
  assert x[e["before_start"]:e["before_end"]]==e["before"]
  x=x[:e["before_start"]]+e["after"]+x[e["before_end"]:]
 assert x==after
 for e in reversed(row["edits"]):
  assert x[e["after_start"]:e["after_end"]]==e["after"]
  x=x[:e["after_start"]]+e["before"]+x[e["after_end"]:]
 assert x==before
def restore(desc):
 b=read(inside(ROOT,desc["file"]));assert pin(b)==desc["stored"]
 if desc["encoding"]=="zlib-base64":
  packed=base64.b64decode(b.strip(),validate=True);d=zlib.decompressobj()
  b=d.decompress(packed,desc["decoded"]["bytes"]+1)
  assert d.eof and not d.unused_data and not d.unconsumed_tail
 elif desc["encoding"]!="raw":raise AssertionError("unsupported encoding")
 assert pin(b)==desc["decoded"];return b
def local_write(name,b):
 p=inside(OUTPUT,name);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=name,**pin(b))
if sys.flags.optimize:raise SystemExit("Run with Python assertions enabled")
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
ROOT=Path(__file__).resolve().parent;OUTPUT=args.output.absolute()
assert not OUTPUT.exists()and OUTPUT!=ROOT and ROOT not in OUTPUT.parents,("fresh output outside package required",str(OUTPUT))
OUTPUT.mkdir(parents=True,exist_ok=False)
def audit(event,args):
 if event=="subprocess.Popen"or event.startswith(("socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):
  raise PermissionError("local static replay cannot execute compilers, runtime, Torch, or network")
 if event=="open":
  p,m,f=args;w=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(OUTPUT)
 if event in("os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):raise PermissionError("no existing file changes")
 if event=="os.mkdir":assert Path(os.fsdecode(args[0])).absolute().is_relative_to(OUTPUT)
sys.addaudithook(audit)
LOCK=js(read(ROOT/"LOCK.json"));assert LOCK["schema"]=="r46-nll-shared-cascade-local-static-v1"
for name,p in LOCK["files"].items():
 b=read(inside(ROOT,name));assert pin(b)=={k:p[k]for k in("bytes","sha256")}
 assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==p["git_blob"]
assert set(LOCK["files"])=={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}-{"LOCK.json"}
CTX=js(read(ROOT/"REPLAY_CONTEXT.json"));ROLES=CTX["roles"];data={k:restore(d)for k,d in ROLES.items()}
assert CTX["schema"]=="r46-nll-shared-cascade-local-replay-context-v1"
T=mod("TRANSFORM",data["transform"]);V=mod("INDEPENDENT_VERIFIER",data["verifier"]);P=mod("READBUF_TYPED_PARSER",data["parser"]);M=mod("build",data["builder"])
ub=data["before_owner"];ua=data["after_owner"]
computed,owner_pair=T.transform(ub.decode())
assert computed.encode()==ua and enc(owner_pair)==data["function_owner_inverse"]
before={n:data["before_"+n].decode()for n in T.MODES}
after={n:data["after_"+n].decode()for n in T.MODES}
new={n:data["new_"+n].decode()for n in(T.SHARED,T.COUNT)}
assert owner_pair["before_functions"]==before and owner_pair["after_functions"]==after and owner_pair["new_functions"]==new
scope=js(data["scope"])
whole=scope["complete_original_functions"];incoming=scope["complete_current_runtime_incoming"]
for n,body in whole.items():assert body.encode()==data["existing_"+n]
effect=V.complete(P,before,after,new,whole["capacity_f32_nll_dimensions_r46_v1"])
assert enc(effect)==data["effects"]
assert all(len(r["blocks"])==22 for r in effect["wrappers"].values())
assert {n:r["ordered_events"]for n,r in effect["wrappers"].items()}=={"classnd3595_cascade":45,"classweight3471_cascade":76}
assert all(r["count_helper_sites"]==8 for r in effect["wrappers"].values())
assert effect["wrappers"]["classweight3471_cascade"]["dimensions_sites"]==9
assert effect["wrappers"]["classnd3595_cascade"]["dimensions_sites"]==0
replayed_scope=V.scope(P,whole,incoming)
for key,value in replayed_scope.items():assert enc(value)==enc(scope[key]),("complete original scope",key)
assert scope["all_other113_owner_functions_unchanged"]and scope["new_shared_mode0_weighted_mode1_nd_only"]
assert scope["original_ordinary_F32_success_gates_and_rank_partitions_unchanged"]
assert scope["original_nd_rank3_or4_geometry_callee_opaque_and_unchanged"]and scope["no_new_dtype_rank_or_failure_scope"]
assert pin(whole["classnd3595_admit"].encode())==scope["current_admit_is4789_bytes_not_historical4887"]
x=owner_pair["whole_before"]
for e in owner_pair["edits"]:
 at=e["offset"];assert x[at:at+len(e["before"])]==e["before"];x=x[:at]+e["after"]+x[at+len(e["before"]):]
assert x==owner_pair["whole_after"]
for e in reversed(owner_pair["edits"]):
 at=e["offset"];assert x[at:at+len(e["after"])]==e["after"];x=x[:at]+e["before"]+x[at+len(e["after"]):]
assert x==owner_pair["whole_before"]
parsed={s:M.parse_source(b,unit=True)for s,b in(("before",ub),("after",ua))};a=parsed["before"];b=parsed["after"]
assert all(b["signatures"][n]==sig for n,sig in a["signatures"].items())
assert [n for n in b["signatures"]if n in a["signatures"]]==list(a["signatures"])
assert a["imports"]==b["imports"]and list(a["imports"])==list(b["imports"])
assert b["exports"]==a["exports"]+[T.SHARED,T.COUNT]and set(b["exports"])==set(b["definitions"])
assert set(b["definitions"])-set(a["definitions"])=={T.SHARED,T.COUNT}
assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}==set(T.MODES)
assert len(a["definitions"])==115 and len(b["definitions"])==117 and len(a["signatures"])==227 and len(b["signatures"])==229
for n in new:assert b["definitions"][n]==new[n].encode()
assert sum(a["definitions"][n]==b["definitions"][n]for n in a["definitions"])==113
for n in T.MODES:assert a["definitions"][n].decode()==before[n]and b["definitions"][n].decode()==after[n]
for n,body in whole.items():
 if n in a["definitions"]:assert body.encode()==a["definitions"][n]==b["definitions"][n]
expected={"classnd3595_cascade":{"classnd3595_forward_reduced":2},"classweight3471_cascade":{"classweight3471_forward_reduced":2},"classnd3595_forward_reduced":{"classnd3595_nll":1},"classweight3471_forward_reduced":{"classnd3595_previous_classweight3471_nll":1}}
assert set(incoming)==set(expected)
for target,wanted in expected.items():
 assert {n:r["count"]for n,r in incoming[target].items()}==wanted
 needle=('{"function":"'+target+'"}').encode()
 for owner in(a,b):assert {n:raw.count(needle)for n,raw in owner["definitions"].items()if needle in raw}==wanted
 for name,row in incoming[target].items():assert pin(whole[name].encode())==row["whole"]
for target,wanted in((T.SHARED,{n:1 for n in T.MODES}),(T.COUNT,{T.SHARED:8})):
 needle=('{"function":"'+target+'"}').encode()
 assert {n:raw.count(needle)for n,raw in b["definitions"].items()if needle in raw}==wanted
counts={s:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(ub if s=="before"else ua))for s,p in parsed.items()}
report=js(data["measurement_report"]);contract=js(data["source_contract"]);static=js(data["static_report"])
assert report["status"]=="PASS_TWO_NLL_CASCADE_SHARED_OWNER19_ABI_COMPILE_ONLY"
assert static["status"]=="PASS_FINITE_TWO_NLL_CASCADE_SHARED_BODY_STATIC_ONLY"
assert M.LIMITS==LOCK["original14_limits"]==report["original14_limits"]==contract["limits"]==static["original14limits"]
assert contract["before"]["counts"]==counts["before"]==static["counts_before"]
assert contract["after"]["counts"]==counts["after"]==static["counts_after"]
assert pin(ub)==contract["before"]["whole"]and pin(ua)==contract["after"]["whole"]
assert set(contract["changed_functions"])==set(T.MODES)and set(contract["new_functions"])==set(new)
assert static["expanded_ordered_event_counts"]=={"classnd3595_cascade":45,"classweight3471_cascade":76}
assert static["shared_helper_parameters7_count_helper_parameters4_max_block16"]
for name in("pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols"):
 assert full_function(data["measurement_template"].decode(),name)==full_function(data["measurement_controller"].decode(),name)
controls=js(data["public_control_inverses"])
for row in controls["items"].values():verify_inverse(row)
assert controls["items"]["controller"]["whole_before"].encode()==data["measurement_template"]
assert controls["items"]["controller"]["whole_after"].encode()==data["measurement_controller"]
assert controls["items"]["request"]["whole_after"].encode()==data["measurement_request"]
assert controls["items"]["launch"]["whole_after"].encode()==data["measurement_launch"]
assert controls["items"]["source_contract"]["whole_after"].encode()==data["source_contract"]
launch=js(data["measurement_launch"]);request=js(data["measurement_request"])
assert js(launch["stdin"])==request
assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==0 and launch["env"]=={}
assert request["limits"]==M.LIMITS and request["timeout_seconds_per_tool"]==120
assert len(request["requests"])==2
for row in request["requests"]:assert row["timeout_seconds"]==120 and row["env"]=={"PATH":""}
repair=js(data["public_static_failure_inverses"])
for row in repair["items"].values():verify_inverse(row)
assert repair["items"]["controller"]["whole_before"].encode()==data["original_static_controller"]
assert repair["items"]["controller"]["whole_after"].encode()==data["corrected_static_controller"]
assert repair["items"]["request"]["whole_before"].encode()==data["original_static_request"]
assert repair["items"]["request"]["whole_after"].encode()==data["corrected_static_request"]
oldq=js(data["original_static_request"]);newq=js(data["corrected_static_request"])
assert oldq["transform_utf8"]==newq["transform_utf8"]==data["transform"].decode()
assert oldq["verifier_utf8"]==newq["verifier_utf8"]==data["verifier"].decode()
assert oldq["controller_utf8"]==data["original_static_controller"].decode()and newq["controller_utf8"]==data["corrected_static_controller"].decode()
assert oldq["expected_candidate"]=={"bytes":399107,"sha256":"4013deabf6da7335f5cdb4c76e306c204ef2ce69da46ccbb6817ec55a1ffb3ce"}
assert newq["expected_candidate"]==pin(ua)
correction=js(data["helper_order_correction"])
assert correction["actual_transform_output"]==pin(ua)and correction["earlier_in_session_expected_order"]==oldq["expected_candidate"]
draft=ua.decode()
for e in correction["actual_to_expected_complete_edits"]:
 at=e["offset"];assert draft[at:at+len(e["before"])]==e["before"];draft=draft[:at]+e["after"]+draft[at+len(e["before"]):]
assert pin(draft.encode())==oldq["expected_candidate"]
for e in reversed(correction["actual_to_expected_complete_edits"]):
 at=e["offset"];assert draft[at:at+len(e["after"])]==e["after"];draft=draft[:at]+e["before"]+draft[at+len(e["after"]):]
assert draft.encode()==ua
env={"struct":struct};exec(compile(full_function(data["measurement_controller"].decode(),"elf_section_symbols"),"<unchanged original ELF inspector>","exec"),env)
products={};metrics_all={}
for side in("before","after"):
 raw=data[side+"_object"];assert pin(raw)=={k:report["products"][side]["object"][k]for k in("bytes","sha256")}
 assert len(raw)<=M.LIMITS["object_bytes"]and raw[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",raw,16)==(1,62)
 metrics=env["elf_section_symbols"](raw,contract["symbol_names"]);assert metrics==report["products"][side]["elf"]
 metrics_all[side]={r["name"]:r for r in metrics["symbols"]if r["section"]!=0}
 off=struct.unpack_from("<Q",raw,40)[0];stride,n=struct.unpack_from("<HH",raw,58);relas=0
 for i in range(n):
  sh=struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)
  if sh[1]==4:assert sh[9]==24 and sh[5]%24==0;relas+=sh[5]//24
 expected_relas=sum(x.decode()in parsed[side]["imports"]for x in M.CALL.findall(ub if side=="before"else ua))
 assert relas==expected_relas==contract["external_call_sites"][side]==report["products"][side]["external_relocations"]
 products[side]=dict(object=pin(raw),text_bytes=metrics["text_bytes"],external_relocations=relas,
  target_symbols=[r for r in metrics["symbols"]if r["name"]in set(T.MODES)|set(new)])
historical=js(data["baseline_measurement_report"])
assert products["before"]["object"]==request["baseline_object"]=={k:historical["products"]["after"]["object"][k]for k in("bytes","sha256")}
assert products["after"]["text_bytes"]-products["before"]["text_bytes"]==report["text_bytes_delta"]==-14751
assert products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]==report["object_bytes_delta"]==-14552
for n in a["definitions"]:
 if n not in T.MODES:assert metrics_all["before"][n]["bytes"]==metrics_all["after"][n]["bytes"]
assert sum(metrics_all["before"][n]["bytes"]for n in T.MODES)==36899
assert sum(metrics_all["after"][n]["bytes"]for n in set(T.MODES)|set(new))==22148
history=js(read(ROOT/"HISTORY.json"));history_blobs=[];job_data={}
assert len(history["jobs"])==4 and history["original_failed_job_count"]==1 and history["original_succeeded_job_count"]==3
assert {r["role"]:r["exit_code"]for r in history["jobs"]}=={"original_static_v1":1,"corrected_static_v2":0,"measurement_preparation":0,"actual_owner19_measurement":0}
for row in history["jobs"]:
 job={name:restore(desc)for name,desc in row["files"].items()};job_data[row["role"]]=job
 history_blobs.extend((row["role"]+"/"+name,raw)for name,raw in job.items())
 assert set(job)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 req=js(job["request.json"]);ex=js(job["exit.json"]);wit=js(job["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wit["job_id"]==row["job_id"]
 assert req["launch_nonce"]==ex["launch_nonce"]==wit["launch_nonce"]==row["launch_nonce"]
 assert ex["exit_code"]==row["exit_code"]and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"]
 assert wit["exit_sha256"]==row["files"]["exit.json"]["original"]["sha256"]
 for stream in("stdout","stderr"):assert ex["log_bytes"][stream]["stored"]==ex["log_bytes"][stream]["seen"]==row["files"][stream+".log"]["original"]["bytes"]
 if row["role"]=="original_static_v1":
  assert row["files"]["stdout.log"]["original"]["bytes"]==0 and row["files"]["stderr.log"]["original"]["bytes"]==192
  assert job["stderr.log"].endswith(b"AssertionError\n")and js(job["stdin.bin"])==oldq
 elif row["role"]=="corrected_static_v2":
  assert js(job["stdin.bin"])==newq and row["files"]["stderr.log"]["original"]["bytes"]==0
 elif row["role"]=="actual_owner19_measurement":
  assert req["timeout_seconds"]==330 and req["memory_max_bytes"]==4294967296 and req["nice"]==0 and req["env"]=={}
  assert js(job["stdin.bin"])==request
  actual=js(job["stdout.log"]);assert actual["products"]==report["products"]and actual["text_bytes_delta"]==-14751 and actual["object_bytes_delta"]==-14552
failure=js(data["original_static_failure"])
assert failure["status"]=="FAIL_FINITE_TWO_NLL_CASCADE_STATIC_PREPARATION"and failure["error_type"]=="AssertionError"
arch=js(data["static_failure_archive"])
assert arch["immutable_transform_and_verifier_same"]and arch["original_failure_not_a_source_or_compiler_failure"]
assert bytes.fromhex(arch["original_failure_complete_hex"])==data["original_static_failure"]
for name,row in arch["all6_complete_runtime_records"].items():
 assert bytes.fromhex(row["raw_hex"])==job_data["original_static_v1"][name]
deny=(bytes([47,104,111,109,101,47]),b"\\b"+bytes([97,105,51,57,53])+b"\\b",b"\\b"+bytes([100,101,115,107,116,111,112])+b"(?:-ts)?\\b",rb"\b1a2[0-9a-f]{8}(?:-[0-9a-f]{4}-[0-9a-f]{5})?\b",rb"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
for name,raw in list(data.items())+history_blobs:
 if name.endswith("_object"):continue
 for pattern in deny:assert not re.search(pattern,raw),("unprojected identity",name,pattern)
outputs={n:local_write("functions/"+n+".hepta",after[n].encode())for n in T.MODES}
for n in new:outputs[n]=local_write("functions/"+n+".hepta",new[n].encode())
outputs["owner"]=local_write("owner/scan3920v1_19.hepta",ua)
outputs["effects"]=local_write("COMPLETE_44_BLOCK_ORDERED_EFFECTS.json",enc(effect))
result=dict(status="PASS_LOCAL_STATIC_NLL_SHARED_CASCADE_REPLAY",
 original_measurement_only=True,original_host_and_jobs_preserved_by_consistent_public_identity_projection=True,
 immutable_original_transform_verifier_parser_HIA_effect_bytes=True,counts=counts,recorded_objects=products,
 all44_original_blocks_replayed=True,expanded_ordered_events={"classnd3595_cascade":45,"classweight3471_cascade":76},
 original_count_positions_per_mode=8,original_weighted_dimensions_positions=9,each_weighted_dimensions_has_five_independent_reads=True,
 complete_original_callers_and_admission_paths_replayed=True,unchanged113_source_functions_and_symbol_sizes=True,
 whole_owner_and_control_and_static_failure_inverses_replayed=True,
 original14_limits=M.LIMITS,original_failed_job_count=1,original_succeeded_job_count=3,original_jobs=4,
 shared_helper_parameters=7,count_helper_parameters=4,max_block_parameters=16,
 compiler_executed=False,source_admission=False,full65_cold=False,native_executed=False,Torch=False,GC=False,link=False,
 whole_image_capacity_closed=False,whole_runtime_stack_path_qualified=False,composed_with_other_optimizations=False,outputs=outputs)
rp=local_write("REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,recorded_text_delta=-14751,recorded_object_delta=-14552),sort_keys=True))
