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
LOCK=js(read(ROOT/"LOCK.json"));assert LOCK["schema"]=="r46-sum-mean-shared-constructor-local-static-v1"
for name,p in LOCK["files"].items():
 b=read(inside(ROOT,name));assert pin(b)=={k:p[k]for k in("bytes","sha256")}
 assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==p["git_blob"]
assert set(LOCK["files"])=={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}-{"LOCK.json"}
CTX=js(read(ROOT/"REPLAY_CONTEXT.json"));ROLES=CTX["roles"];data={k:restore(d)for k,d in ROLES.items()}
T=mod("TRANSFORM",data["transform"]);V=mod("INDEPENDENT_VERIFIER",data["verifier"]);P=mod("READBUF_TYPED_PARSER",data["parser"]);M=mod("build",data["builder"])
ub=data["before_owner"];ua=data["after_owner"]
computed,owner_pair=T.transform(ub.decode())
assert computed.encode()==ua and enc(owner_pair)==data["function_owner_inverse"]
before={n:data["before_"+n].decode()for n in T.KINDS}
after={n:data["after_"+n].decode()for n in T.KINDS}
assert owner_pair["before_functions"]==before and owner_pair["after_functions"]==after and owner_pair["new_helper"].encode()==data["new_helper"]
effect=V.complete(P,before,after,data["new_helper"].decode());assert enc(effect)==data["effects"]
assert all(len(v["blocks"])==11 and v["static_ordered_events"]==17 for v in effect["wrappers"].values())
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
assert b["exports"]==a["exports"]+[T.HELPER]and set(b["exports"])==set(b["definitions"])
assert set(b["definitions"])-set(a["definitions"])=={T.HELPER}
assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}==set(T.KINDS)
assert len(a["definitions"])==113 and len(b["definitions"])==114 and len(a["signatures"])==241 and len(b["signatures"])==242
assert b["definitions"][T.HELPER]==data["new_helper"]
assert sum(a["definitions"][n]==b["definitions"][n]for n in a["definitions"])==111
for n in T.KINDS:assert a["definitions"][n].decode()==before[n]and b["definitions"][n].decode()==after[n]
counts={s:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(ub if s=="before"else ua))for s,p in parsed.items()}
report=js(data["measurement_report"]);contract=js(data["source_contract"]);scope=js(data["scope"]);static=js(data["static_report"])
assert report["status"]=="PASS_SUM_MEAN_SHARED_OWNER27_ABI_COMPILE_ONLY"
assert static["status"]=="PASS_FINITE_SUM_MEAN_WHOLE_BODY_SHARING_STATIC_ONLY"
assert M.LIMITS==LOCK["original14_limits"]==report["original14_limits"]==contract["limits"]==static["original14limits"]
assert contract["before"]["counts"]==counts["before"]==static["counts_before"]
assert contract["after"]["counts"]==counts["after"]==static["counts_after"]
assert pin(ub)==contract["before"]["whole"]and pin(ua)==contract["after"]["whole"]
assert set(contract["changed_functions"])==set(T.KINDS)and set(contract["new_functions"])=={T.HELPER}
expected={"sd_sum_tensor":{"sf_sum_f32":1,"si_dispatch_sum":1,"f32_multiaxis_reduce_nograd_r46_v1":1},"sd_mean_tensor_r46_v1":{"f32_multiaxis_reduce_nograd_r46_v1":1}}
assert set(scope["complete_caller_functions"])=={"sf_sum_f32","si_dispatch_sum","f32_multiaxis_reduce_nograd_r46_v1"}
for n,body in scope["complete_caller_functions"].items():assert body.encode()==a["definitions"][n]==b["definitions"][n]
for target,wanted in expected.items():
 rows=scope["complete_runtime_incoming_calls"][target];assert {r["caller"]:r["count"]for r in rows}==wanted
 for row in rows:assert pin(a["definitions"][row["caller"]])==row["whole"]
 needle=('{"function":"'+target+'"}').encode()
 assert {n:v.count(needle)for n,v in a["definitions"].items()if needle in v}==wanted
new_sites={n:v.count(('{"function":"'+T.HELPER+'"}').encode())for n,v in b["definitions"].items()if ('{"function":"'+T.HELPER+'"}').encode()in v}
assert new_sites=={"sd_sum_tensor":1,"sd_mean_tensor_r46_v1":1}
assert scope["all3_caller_bodies_unchanged"]and scope["original_rank_le4_guard_and_geometry_admission_opaque_unchanged"]
for n,body in scope["complete_original_guards"].items():P.parse_whole(body)
assert '{"function":"valid"}'in scope["complete_original_guards"]["valid_f32"]
assert '{"value":4}'in scope["complete_original_guards"]["valid"]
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
  target_symbols=[r for r in metrics["symbols"]if r["name"]in set(T.KINDS)|{T.HELPER}])
historical=js(data["baseline_measurement_report"])
assert products["before"]["object"]==request["baseline_object"]=={k:historical["products"]["after"]["object"][k]for k in("bytes","sha256")}
assert products["after"]["text_bytes"]-products["before"]["text_bytes"]==report["text_bytes_delta"]==-3600
assert products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]==report["object_bytes_delta"]==-3352
for n in a["definitions"]:
 if n not in T.KINDS:assert metrics_all["before"][n]["bytes"]==metrics_all["after"][n]["bytes"]
assert sum(metrics_all["before"][n]["bytes"]for n in T.KINDS)==8974
assert sum(metrics_all["after"][n]["bytes"]for n in set(T.KINDS)|{T.HELPER})==5374
history=js(read(ROOT/"HISTORY.json"));history_blobs=[]
assert len(history["jobs"])==4 and history["original_failed_job_count"]==0
for row in history["jobs"]:
 job={name:restore(desc)for name,desc in row["files"].items()};history_blobs.extend((row["role"]+"/"+name,raw)for name,raw in job.items())
 assert set(job)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 req=js(job["request.json"]);ex=js(job["exit.json"]);wit=js(job["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wit["job_id"]==row["job_id"]
 assert req["launch_nonce"]==ex["launch_nonce"]==wit["launch_nonce"]==row["launch_nonce"]
 assert ex["exit_code"]==row["exit_code"]==0 and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"]
 assert wit["exit_sha256"]==row["files"]["exit.json"]["original"]["sha256"]
 for stream in("stdout","stderr"):assert ex["log_bytes"][stream]["stored"]==ex["log_bytes"][stream]["seen"]==row["files"][stream+".log"]["original"]["bytes"]
 if row["role"]=="actual_owner27_measurement":
  assert req["timeout_seconds"]==330 and req["memory_max_bytes"]==4294967296 and req["nice"]==0 and req["env"]=={}
  assert js(job["stdin.bin"])==request
  actual=js(job["stdout.log"]);assert actual["products"]==report["products"]and actual["text_bytes_delta"]==-3600 and actual["object_bytes_delta"]==-3352
deny=(bytes([47,104,111,109,101,47]),b"\\b"+bytes([97,105,51,57,53])+b"\\b",b"\\b"+bytes([100,101,115,107,116,111,112])+b"(?:-ts)?\\b",rb"\b1a2[0-9a-f]{8}(?:-[0-9a-f]{4}-[0-9a-f]{5})?\b",rb"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
for name,raw in list(data.items())+history_blobs:
 if name.endswith("_object"):continue
 for pattern in deny:assert not re.search(pattern,raw),("unprojected identity",name,pattern)
outputs={n:local_write("functions/"+n+".hepta",after[n].encode())for n in T.KINDS}
outputs["helper"]=local_write("functions/"+T.HELPER+".hepta",data["new_helper"])
outputs["owner"]=local_write("owner/scan3920v1_27.hepta",ua)
outputs["effects"]=local_write("COMPLETE_22_BLOCK_ORDERED_EFFECTS.json",enc(effect))
result=dict(status="PASS_LOCAL_STATIC_SUM_MEAN_SHARED_CONSTRUCTOR_REPLAY",
 original_measurement_only=True,original_host_and_jobs_preserved_by_consistent_public_identity_projection=True,
 immutable_original_transform_verifier_parser_HIA_effect_bytes=True,counts=counts,recorded_objects=products,
 all22_original_blocks_and_both_record_kinds_replayed=True,complete3_callers_4_original_sites_preserved=True,
 unchanged111_source_functions_and_symbol_sizes=True,whole_owner_and_control_inverses_replayed=True,
 original14_limits=M.LIMITS,original_failed_job_count=0,original_jobs=4,
 compiler_executed=False,source_admission=False,full65_cold=False,native_executed=False,Torch=False,GC=False,link=False,
 whole_image_capacity_closed=False,composed_with_other_optimizations=False,outputs=outputs)
rp=local_write("REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,recorded_text_delta=-3600,recorded_object_delta=-3352),sort_keys=True))
