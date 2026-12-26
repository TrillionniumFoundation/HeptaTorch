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
LOCK=js(read(ROOT/"LOCK.json"));assert LOCK["schema"]=="r46-owned-graph-query-fixed-trip-local-static-v1"
for name,p in LOCK["files"].items():
 b=read(inside(ROOT,name));assert pin(b)=={k:p[k]for k in("bytes","sha256")}
 assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==p["git_blob"]
assert set(LOCK["files"])=={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}-{"LOCK.json"}
CTX=js(read(ROOT/"REPLAY_CONTEXT.json"));ROLES=CTX["roles"];data={k:restore(d)for k,d in ROLES.items()}
T=mod("TRANSFORM",data["transform"]);V=mod("INDEPENDENT_VERIFIER",data["verifier"]);P=mod("READBUF_TYPED_PARSER",data["parser"]);M=mod("build",data["builder"])
before=data["before_function"];after=data["after_function"]
assert T.transform(before.decode()).encode()==after and T.reverse(after.decode()).encode()==before
effect=V.verify(P,before.decode(),after.decode());assert enc(effect)==data["effects"]
ub=data["before_owner"];ua=data["after_owner"];assert ub.count(before)==ua.count(after)==1
assert ub.replace(before,after,1)==ua and ua.replace(after,before,1)==ub
parsed={s:M.parse_source(b,unit=True)for s,b in(("before",ub),("after",ua))};a=parsed["before"];b=parsed["after"]
assert a["signatures"]==b["signatures"]and list(a["signatures"])==list(b["signatures"])
assert a["imports"]==b["imports"]and list(a["imports"])==list(b["imports"])and a["exports"]==b["exports"]
assert set(a["definitions"])==set(b["definitions"])and len(a["definitions"])==113 and len(a["signatures"])==241
assert [n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]]==[T.TARGET]
assert a["definitions"][T.TARGET]==before and b["definitions"][T.TARGET]==after
pair=js(data["function_owner_inverse"]);assert pair["whole_before_function_utf8"].encode()==before and pair["whole_after_function_utf8"].encode()==after
assert pair["whole_before_owner_utf8"].encode()==ub and pair["whole_after_owner_utf8"].encode()==ua
x=before.decode()
for e in pair["function_edits"]:
 assert x==e["whole_before"]and x[e["start"]:e["before_end"]]==e["before"]
 x=x[:e["start"]]+e["after"]+x[e["before_end"]:]
 assert x==e["whole_after"]
assert x.encode()==after
for e in reversed(pair["function_edits"]):
 assert x[e["start"]:e["after_end"]]==e["after"]
 x=x[:e["start"]]+e["before"]+x[e["after_end"]:]
assert x.encode()==before
own=js(data["owner_inverse"]);assert own["whole_before"].encode()==ub and own["whole_after"].encode()==ua
x=own["whole_before"]
for e in own["edits"]:
 o=e["offset"];assert x[o:o+len(e["before"])]==e["before"];x=x[:o]+e["after"]+x[o+len(e["before"]):]
assert x==own["whole_after"]
for e in reversed(own["edits"]):
 o=e["offset"];assert x[o:o+len(e["after"])]==e["after"];x=x[:o]+e["before"]+x[o+len(e["after"]):]
assert x==own["whole_before"]
counts={s:dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(ub if s=="before"else ua))for s,p in parsed.items()}
correction=js(data["instruction_erratum"]);assert counts==correction["fixed_builder_complete_counts"]
assert correction["old_report_unchanged"]and correction["whole_HIA_transform_and_effect_unchanged"]
report=js(data["measurement_report"]);contract=js(data["source_contract"])
assert M.LIMITS==LOCK["original14_limits"]==report["original14_limits"]==contract["limits"]
for name in("pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols"):
 assert full_function(data["measurement_template"].decode(),name)==full_function(data["measurement_controller"].decode(),name)
controls=js(data["public_control_inverses"])
for row in controls["items"].values():verify_inverse(row)
assert controls["items"]["controller"]["whole_before"].encode()==data["measurement_template"]
assert controls["items"]["controller"]["whole_after"].encode()==data["measurement_controller"]
assert controls["items"]["request"]["whole_after"].encode()==data["measurement_request"]
assert controls["items"]["launch"]["whole_after"].encode()==data["measurement_launch"]
assert controls["items"]["source_contract"]["whole_after"].encode()==data["source_contract"]
repairs=js(data["public_failure_repair_inverses"])
for row in repairs["items"].values():verify_inverse(row)
publication_repair=js(data["public_publication_repair_inverses"])
for row in publication_repair["items"].values():verify_inverse(row)
assert publication_repair["items"]["runner_inverse"]["whole_after"].encode()==read(ROOT/"replay_local_static.py")
env={"struct":struct};exec(compile(full_function(data["measurement_controller"].decode(),"elf_section_symbols"),"<unchanged original ELF inspector>","exec"),env)
products={}
for side in("before","after"):
 raw=data[side+"_object"];assert pin(raw)=={k:report["products"][side]["object"][k]for k in("bytes","sha256")}
 assert len(raw)<=M.LIMITS["object_bytes"]and raw[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",raw,16)==(1,62)
 metrics=env["elf_section_symbols"](raw,contract["symbol_names"]);assert metrics==report["products"][side]["elf"]
 off=struct.unpack_from("<Q",raw,40)[0];stride,n=struct.unpack_from("<HH",raw,58);relas=0
 for i in range(n):
  sh=struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)
  if sh[1]==4:assert sh[9]==24 and sh[5]%24==0;relas+=sh[5]//24
 expected=sum(x.decode()in parsed[side]["imports"]for x in M.CALL.findall(ub if side=="before"else ua))
 assert relas==expected==contract["external_call_sites"][side]==report["products"][side]["external_relocations"]
 products[side]=dict(object=pin(raw),text_bytes=metrics["text_bytes"],target_symbol=next(x for x in metrics["symbols"]if x["name"]==T.TARGET),external_relocations=relas)
assert products["before"]["object"]==contract["baseline_object"]
assert products["after"]["text_bytes"]-products["before"]["text_bytes"]==report["text_bytes_delta"]==-2952
assert products["after"]["object"]["bytes"]-products["before"]["object"]["bytes"]==report["object_bytes_delta"]==-2736
history=js(read(ROOT/"HISTORY.json"));history_blobs=[]
for row in history["jobs"]:
 job={name:restore(desc)for name,desc in row["files"].items()};history_blobs.extend((row["role"]+"/"+name,blob)for name,blob in job.items())
 assert set(job)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 req=js(job["request.json"]);ex=js(job["exit.json"]);wit=js(job["exit.witness.json"])
 assert req["job_id"]==ex["job_id"]==wit["job_id"]==row["job_id"]
 assert req["launch_nonce"]==ex["launch_nonce"]==wit["launch_nonce"]==row["launch_nonce"]
 assert ex["exit_code"]==row["exit_code"]and ex["output_complete"]and ex["output_durable"]and not ex["cancelled"]and not ex["timed_out"]
 assert wit["exit_sha256"]==row["files"]["exit.json"]["original"]["sha256"]
 for stream in("stdout","stderr"):assert ex["log_bytes"][stream]["stored"]==ex["log_bytes"][stream]["seen"]==row["files"][stream+".log"]["original"]["bytes"]
 if row["role"]=="actual_owner27_measurement":
  assert req["timeout_seconds"]==330 and req["memory_max_bytes"]==4294967296 and req["nice"]==0 and req["env"]=={}
  assert js(job["stdin.bin"])==js(data["measurement_request"])
  actual=js(job["stdout.log"]);assert actual["products"]==report["products"]and actual["text_bytes_delta"]==-2952 and actual["object_bytes_delta"]==-2736
assert history["original_failed_preparation_count"]==1 and history["publication_preparation_failure_count"]==1
assert sum(x["exit_code"]!=0 and x["role"]!="publication_v1_failure"for x in history["jobs"])==1
assert sum(x["exit_code"]!=0 and x["role"]=="publication_v1_failure"for x in history["jobs"])==1
deny=(bytes([47,104,111,109,101,47]),b"\\b"+bytes([97,105,51,57,53])+b"\\b",b"\\b"+bytes([100,101,115,107,116,111,112])+b"(?:-ts)?\\b",rb"\b1a2[0-9a-f]{8}(?:-[0-9a-f]{4}-[0-9a-f]{5})?\b",rb"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
for name,blob in list(data.items())+history_blobs:
 if name.endswith("_object"):continue
 for pattern in deny:assert not re.search(pattern,blob),("unprojected identity",name,pattern)
outputs=dict(after_function=local_write("functions/"+T.TARGET+".hepta",after),after_owner=local_write("owner/scan3920v1_27.hepta",ua),effect=local_write("COMPLETE_ALL_U64_FIXED_TRIP_EFFECT_PROOF.json",enc(effect)))
result=dict(status="PASS_LOCAL_STATIC_OWNED_GRAPH_QUERY_FIXED_TRIP_REPLAY",original_measurement_only=True,
 original_host_and_job_preserved_by_consistent_public_identity_projection=True,
 immutable_original_transform_verifier_HIA_effect_bytes=True,counts=counts,recorded_objects=products,
 static_all_u64_and_whole_inverses_replayed=True,original14_limits=M.LIMITS,
 original_historical_failure_count=1,publication_preparation_failure_count=1,original_instruction_erratum_preserved=True,
 compiler_executed=False,source_admission=False,full65_cold=False,native_executed=False,Torch=False,GC=False,link=False,
 whole_image_capacity_closed=False,outputs=outputs)
rp=local_write("REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,recorded_text_delta=-2952,recorded_object_delta=-2736),sort_keys=True))
