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
LOCK=js(read(ROOT/"LOCK.json"));assert LOCK["schema"]=="r46-graph-classification-shared-local-static-v1"
for name,p in LOCK["files"].items():
 b=read(inside(ROOT,name));assert pin(b)=={k:p[k]for k in("bytes","sha256")}
 assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==p["git_blob"]
assert set(LOCK["files"])=={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}-{"LOCK.json"}
CTX=js(read(ROOT/"REPLAY_CONTEXT.json"));ROLES=CTX["roles"];data={k:restore(d)for k,d in ROLES.items()}
T=mod("TRANSFORM",data["transform"]);V=mod("INDEPENDENT_VERIFIER",data["verifier"]);P=mod("TYPED_PARSER",data["parser"]);M=mod("build",data["builder"])
ub=data["before_owner"];ua=data["after_owner"]
changed=T.transform_owner(ub);assert changed["after"].encode()==ua
pair=js(data["function_owner_inverse"])
assert enc(dict(whole_before=changed["before"],whole_after=changed["after"],edits=changed["edits"]))==data["function_owner_inverse"]
x=pair["whole_before"]
for e in pair["edits"]:
 at=e["offset"];assert x[at:at+len(e["before"])]==e["before"];x=x[:at]+e["after"]+x[at+len(e["before"]):]
assert x==pair["whole_after"]
for e in reversed(pair["edits"]):
 at=e["offset"];assert x[at:at+len(e["after"])]==e["after"];x=x[:at]+e["before"]+x[at+len(e["after"]):]
assert x==pair["whole_before"]
for n in T.TARGETS:
 assert data["before_"+n].decode()==changed["old_functions"][n]
 assert data["after_"+n].decode()==changed["new_functions"][n]
assert changed["helper"].encode()==data["new_helper"]
effect=V.verify_owner(ub,ua,M,P);assert enc(effect)==data["effects"]
assert len(effect["full_boolean_domain"])==8
assert sum(r["blocks_before"]for r in effect["records"])==154
assert sum(len(r["unchanged_blocks"])for r in effect["records"])==152
pd=js(data["parser_derivation"]);assert pin(data["original_parser"])==pd["original"]
assert data["original_parser"].decode().startswith(pd["selected_original_prefix"])
x=pd["selected_original_prefix"]
for e in pd["edits"]:assert x.count(e["before"])==1;x=x.replace(e["before"],e["after"],1)
assert x==pd["new_parser"]==data["parser"].decode()
for e in reversed(pd["edits"]):assert x.count(e["after"])==1;x=x.replace(e["after"],e["before"],1)
assert x==pd["selected_original_prefix"]
repair=js(data["verifier_repair"]);assert repair["whole_after"].encode()==data["verifier"]
assert repair["whole_before"].count(repair["before"])==1
assert repair["whole_before"].replace(repair["before"],repair["after"],1)==repair["whole_after"]
assert repair["whole_after"].count(repair["after"])==1
assert repair["whole_after"].replace(repair["after"],repair["before"],1)==repair["whole_before"]
assert repair["whole_before"].encode()==data["original_verifier"]
parsed={s:M.parse_source(b,unit=True)for s,b in(("before",ub),("after",ua))}
a=parsed["before"];b=parsed["after"]
assert all(b["signatures"][n]==sig for n,sig in a["signatures"].items())
assert list(b["signatures"])==list(a["signatures"])+[T.HELPER]
assert a["imports"]==b["imports"]and list(a["imports"])==list(b["imports"])
assert b["exports"]==a["exports"]+[T.HELPER]and set(b["exports"])==set(b["definitions"])
assert set(b["definitions"])-set(a["definitions"])=={T.HELPER}
assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}==set(T.TARGETS)
assert len(a["definitions"])==113 and len(b["definitions"])==114 and len(a["signatures"])==241 and len(b["signatures"])==242
assert b["definitions"][T.HELPER]==data["new_helper"]
assert sum(a["definitions"][n]==b["definitions"][n]for n in a["definitions"])==111
counts={s:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(ub if s=="before"else ua))for s,p in parsed.items()}
report=js(data["measurement_report"]);contract=js(data["source_contract"]);scope=js(data["scope"]);static=js(data["static_report"])
assert report["status"]=="PASS_GRAPH_CLASSIFICATION_SHARED_OWNER27_ABI_COMPILE_ONLY"
assert static["status"]=="PASS_FINITE_GRAPH_CLASSIFICATION_SHARED_STATIC_ONLY"
assert M.LIMITS==LOCK["original14_limits"]==report["original14_limits"]==contract["limits"]==static["original14limits"]
assert counts==static["counts"]==effect["counts"]
for side in("before","after"):
 assert contract[side]["counts"]==counts[side]and contract[side]["whole"]==pin(ub if side=="before"else ua)
assert set(contract["changed_functions"])==set(T.TARGETS)and set(contract["new_functions"])=={T.HELPER}
for n in T.TARGETS:
 assert repr(a["signatures"][n])==repr(b["signatures"][n])==contract["changed_function_abis"][n]
assert contract["new_function_abis"]=={T.HELPER:repr(b["signatures"][T.HELPER])}
assert contract["exports_before"]==a["exports"]and contract["exports_after"]==b["exports"]
assert contract["new_imports"]==[]and contract["new_import_providers"]=={}
slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
assert slots==contract["unchanged_external_import_slots"]
assert contract["symbol_names"]==sorted(set(a["definitions"])|set(b["definitions"]))
assert len(scope["source82"])==82 and len(scope["client14"])==14
assert scope["targets"]==list(T.TARGETS)and scope["all_original_caller_bodies_unchanged"]and scope["new_helper_exactly_two_local_callers"]
assert scope["all96_current_source_client_bytes_freshly_read"] is True
# The preceding flag is preserved original static evidence; this local CLI does not reread all 96 private paths.
expected={"publicinspect_scalar_dispatch_v1":["publicinspect_typed_body_v1"],"publicinspect_typed_dispatch_v1":["native_f32_owned_graph_query_r46_v1"]}
assert len(scope["callers"])==2 and {r["function"]:r["target_occurrences"]for r in scope["callers"]}==expected
for row in scope["callers"]:
 body=row["whole_body_utf8"].encode();name=row["function"]
 assert body==a["definitions"][name]==b["definitions"][name]and pin(body)==row["whole_body"]
 assert [v.decode()for v in M.CALL.findall(body)if v.decode()in set(T.TARGETS)]==row["target_occurrences"]
for target in T.TARGETS:
 needle=('{"function":"'+target+'"}').encode()
 found={n:raw.count(needle)for n,raw in a["definitions"].items()if needle in raw}
 want={r["function"]:r["target_occurrences"].count(target)for r in scope["callers"]if target in r["target_occurrences"]}
 assert found==want
needle=('{"function":"'+T.HELPER+'"}').encode()
assert {n:raw.count(needle)for n,raw in b["definitions"].items()if needle in raw}=={n:1 for n in T.TARGETS}
parent=js(data["parent_index"]);assert parent["functions"]==4410 and parent["unit_count"]==64
assert parent["source82"]==scope["source82"]and parent["client14"]==scope["client14"]
owner_key="tools/current_runtime/source/units/scan3920v1_27.hepta"
assert pin(ub)=={k:parent["source82"][owner_key][k]for k in("bytes","sha256")}
# The original constants and opaque operations remain literal source; no sample read value is substituted.
appendix=js(data["independent_appendix"]);assert appendix["before"]==pin(ub)and appendix["after"]==pin(ua)
frames={}
for name in T.TARGETS:
 row={}
 for side in("before","after"):
  pp=P.parse_whole(parsed[side]["definitions"][name].decode());names={n for n,t in pp["params"]}
  for block in pp["blocks"].values():
   names.update(n for n,t in block["params"])
   for op in block["ops"]:names.update(n for n,t in op["outputs"])
  row[side]=dict(ssa_names=len(names),frame_bytes=(len(names)+1)*16+576)
 frames[name]=row
hp=P.parse_whole(data["new_helper"].decode());hn={n for n,t in hp["params"]}
for z in hp["blocks"].values():
 hn.update(n for n,t in z["params"])
 for op in z["ops"]:hn.update(n for n,t in op["outputs"])
helper_frame=(len(hn)+1)*16+576
assert helper_frame==4608 and len(hn)==251
for name,row in frames.items():assert row["after"]["frame_bytes"]+helper_frame+16-row["before"]["frame_bytes"]==992
assert frames==appendix["caller_frames"]
assert appendix["classification_path_stack_delta_formula_only"]==992 and not appendix["whole_runtime_stack_qualified"]
for name in("pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols"):
 assert full_function(data["measurement_template"].decode(),name)==full_function(data["measurement_controller"].decode(),name)
controls=js(data["public_control_inverses"])
for row in controls["items"].values():verify_inverse(row)
assert controls["items"]["controller"]["whole_before"].encode()==data["measurement_template"]
assert controls["items"]["controller"]["whole_after"].encode()==data["measurement_controller"]
assert controls["items"]["request"]["whole_after"].encode()==data["measurement_request"]
assert controls["items"]["static_controller"]["whole_after"].encode()==data["static_controller"]
archive=js(data["control_inverses_archive"])
x=archive["controller"]["whole_before"]
for e in archive["controller"]["edits"]:
 at=e["offset"]
 # Archival offsets remain those of the private endpoints; projected endpoints use the rederived full inverse above.
 assert isinstance(at,int)and isinstance(e["before"],str)and isinstance(e["after"],str)
assert len(archive["controller"]["edits"])==6 and set(archive["controller"]["original11_functions"])=={"pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols"}
launch=js(data["measurement_launch"]);request=js(data["measurement_request"])
assert archive["launch"]==launch and js(launch["stdin"])==request
assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==0 and launch["env"]=={}
assert request["limits"]==M.LIMITS and request["timeout_seconds_per_tool"]==120
assert len(request["requests"])==2 and [r["label"]for r in request["requests"]]==["before","after"]
for row in request["requests"]:
 assert row["timeout_seconds"]==120 and row["env"]=={"PATH":""}
 assert row["argv"]==[request["output"]+"/toolchain/stack-module-compiler"]and row["cwd"]==request["output"]
 assert {k:row["stdin"][k]for k in("bytes","sha256")}==pin(ub if row["label"]=="before"else ua)
env={"struct":struct}
exec(compile(full_function(data["measurement_controller"].decode(),"elf_section_symbols"),"<unchanged original ELF inspector>","exec"),env)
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
 assert set(parsed[side]["definitions"])<=set(metrics_all[side])
 products[side]=dict(object=pin(raw),text_bytes=metrics["text_bytes"],external_relocations=relas,
  target_symbols=[r for r in metrics["symbols"]if r["name"]in set(T.TARGETS)|{T.HELPER}])
historical=js(data["baseline_measurement_report"])
assert products["before"]["object"]==request["baseline_object"]=={k:historical["products"]["after"]["object"][k]for k in("bytes","sha256")}
assert products["after"]["text_bytes"]-products["before"]["text_bytes"]==report["text_bytes_delta"]==-5576
assert products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]==report["object_bytes_delta"]==-5184
assert (products["before"]["external_relocations"],products["after"]["external_relocations"])==(958,957)
for n in a["definitions"]:
 if n not in T.TARGETS:assert metrics_all["before"][n]["bytes"]==metrics_all["after"][n]["bytes"]
assert sum(metrics_all["before"][n]["bytes"]for n in T.TARGETS)==137479
assert sum(metrics_all["after"][n]["bytes"]for n in set(T.TARGETS)|{T.HELPER})==131903
for side,rec in zip(("before","after"),report["processes"]):
 assert rec["name"]==side and rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0
 assert {"bytes":rec["input_bytes"],"sha256":rec["input_sha256"]}==pin(ub if side=="before"else ua)
 assert {"bytes":rec["stdout_bytes"],"sha256":rec["stdout_sha256"]}==products[side]["object"]
 assert pin(data[side+"_stderr"])=={"bytes":0,"sha256":rec["stderr_sha256"]}
assert len(report["exact_subprocess_stdin_FIFO_write_opens"])==2
history=js(read(ROOT/"HISTORY.json"));history_blobs=[]
assert len(history["jobs"])==3 and history["original_failed_job_count"]==1
for row in history["jobs"]:
 job={name:restore(desc)for name,desc in row["files"].items()}
 history_blobs.extend((row["role"]+"/"+name,raw)for name,raw in job.items())
 assert set(job)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 req=js(job["request.json"]);ex=js(job["exit.json"]);wit=js(job["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wit["job_id"]==row["job_id"]
 assert req["launch_nonce"]==ex["launch_nonce"]==wit["launch_nonce"]==row["launch_nonce"]
 expected_code=1 if row["role"]=="original_static_v1_failure"else 0
 assert ex["exit_code"]==row["exit_code"]==expected_code and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"]
 assert wit["exit_sha256"]==row["files"]["exit.json"]["original"]["sha256"]
 for stream in("stdout","stderr"):
  assert ex["log_bytes"][stream]["stored"]==ex["log_bytes"][stream]["seen"]==row["files"][stream+".log"]["original"]["bytes"]
 if row["role"]=="original_static_v1_failure":
  assert row["files"]["stdout.log"]["original"]["bytes"]==0 and row["files"]["stderr.log"]["original"]["bytes"]==609
  assert b"AssertionError"in job["stderr.log"]
  q=js(job["stdin.bin"]);assert q["programs"]["INDEPENDENT_VERIFIER.py"]["utf8"]==data["original_verifier"].decode()
 elif row["role"]=="original_static_v2":
  q=js(job["stdin.bin"])
  assert q["controller"].encode()==data["static_controller"]and q["programs"]["TRANSFORM.py"]["utf8"].encode()==data["transform"]
  assert q["programs"]["INDEPENDENT_VERIFIER.py"]["utf8"].encode()==data["verifier"]
  assert q["programs"]["TYPED_PARSER.py"]["utf8"].encode()==data["parser"]
  assert js(job["stdout.log"])["status"]==static["status"]
 elif row["role"]=="actual_owner27_measurement":
  assert req["timeout_seconds"]==330 and req["memory_max_bytes"]==4294967296 and req["nice"]==0 and req["env"]=={}
  assert js(job["stdin.bin"])==request
  actual=js(job["stdout.log"])
  assert actual["products"]==report["products"]and actual["text_bytes_delta"]==-5576 and actual["object_bytes_delta"]==-5184
 else:raise AssertionError("unrecognized historical job")
deny=(bytes([47,104,111,109,101,47]),b"\\b"+bytes([97,105,51,57,53])+b"\\b",b"\\b"+bytes([100,101,115,107,116,111,112])+b"(?:-ts)?\\b",rb"\b1a2[0-9a-f]{8}(?:-[0-9a-f]{4}-[0-9a-f]{5})?\b",rb"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
for name,raw in list(data.items())+history_blobs:
 if name.endswith("_object"):continue
 for pattern in deny:assert not re.search(pattern,raw),("unprojected identity",name,pattern)
outputs={n:local_write("functions/"+n+".hepta",data["after_"+n])for n in T.TARGETS}
outputs["helper"]=local_write("functions/"+T.HELPER+".hepta",data["new_helper"])
outputs["owner"]=local_write("owner/scan3920v1_27.hepta",ua)
outputs["effects"]=local_write("COMPLETE_154_BLOCK_CLASSIFICATION_EQUIVALENCE.json",enc(effect))
result=dict(status="PASS_LOCAL_STATIC_GRAPH_CLASSIFICATION_SHARED_REPLAY",
 original_measurement_only=True,original_host_and_jobs_preserved_by_consistent_public_identity_projection=True,
 immutable_original_transform_verifier_parser_HIA_effect_bytes=True,counts=counts,recorded_objects=products,
 all154_original_block_contexts_replayed=True,all152_other_blocks_unchanged=True,
 original239_operations_and_four_opaque_calls_plus_checked_shift_preserved=True,
 all8_boolean_transport_assignments_replayed=True,complete2_original_caller_bodies_and_edges_preserved=True,
 unchanged111_source_functions_and_symbol_sizes=True,whole_owner_and_control_inverses_replayed=True,
 original_parser_prefix_full_inverse_replayed=True,original_verifier_bytes_string_repair_full_inverse_replayed=True,
 parent82_client14_historical_identity_maps_bound=True,all96_private_parent_files_freshly_read_by_this_CLI=False,
 stack_frames_formula_only=frames,helper_frame_formula_only=helper_frame,classification_path_stack_delta_formula_only=992,
 whole_runtime_stack_qualified=False,original14_limits=M.LIMITS,original_failed_job_count=1,original_jobs=3,
 compiler_executed=False,source_admission=False,full65_cold=False,native_executed=False,Torch=False,GC=False,link=False,
 whole_image_capacity_closed=False,composed_with_other_optimizations=False,outputs=outputs)
rp=local_write("REPORT.json",enc(result))
print(json.dumps(dict(status=result["status"],report=rp,recorded_text_delta=-5576,recorded_object_delta=-5184),sort_keys=True))
