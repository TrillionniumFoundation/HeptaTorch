#!/usr/bin/env python3
"""Restore exact model inputs into an independent root; no model/native call."""
import ast,hashlib,importlib.util,json,os,resource,signal,sys,time
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
start=time.monotonic();cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);signal.alarm(45)
raw=sys.stdin.buffer.read();assert pin(raw)=={"bytes":92016,"sha256":"1590ca2b1a80efa1bfc8d467ab29ebed9b49d2028f46d75a5b5fc8092f5286d2"}
spec=json.loads(raw);root=Path(spec["root"]);assert root==Path("/tmp/heptatorch-where-composed7cd235-v1") and root.is_dir()
rows=[]
for item in spec["files"]:
 dest=root/item["relative"];assert dest.is_relative_to(root) and ".."not in Path(item["relative"]).parts
 b=Path(item["source"]).read_bytes() if item["operation"]=="copy_exact_new_entity" else item["body"].encode()
 assert pin(b)=={"bytes":item["bytes"],"sha256":item["sha256"]},item["relative"]
 dest.parent.mkdir(parents=True,exist_ok=True)
 if item["operation"]=="verify_existing_exact":assert dest.read_bytes()==b
 else:
  with dest.open("xb")as f:f.write(b)
 assert dest.read_bytes()==b
 if dest.suffix==".py":ast.parse(b.decode(),filename=str(dest))
 st=dest.stat();rows.append({"relative":item["relative"],"operation":item["operation"],"source":item.get("source"),**pin(b),"device":st.st_dev,"inode":st.st_ino,"mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns})
model=root/"controls/CHECK_PUBLIC_CASE.composed-v1.py";sp=importlib.util.spec_from_file_location("fixed_composed_preparation",model);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
M,d0,d1,plan,oracle,binding=C.inputs()
assert len(d0)==len(d1)==4483 and len(plan["cases"])==len(oracle["cases"])==22 and len(plan["controls"])==13 and len(oracle["cast_words"])==256
(root/"actual").mkdir(exist_ok=True)
report={"schema":"heptatorch.where.composed.preparation.actual.v1","status":"PASS_EXACT_INPUTS_AST_AND_UNEXECUTED_MODEL_INPUT_CONTRACT","files":rows,"files_count":len(rows),"input":pin(raw),"public_model":pin(model.read_bytes()),"binding":binding,"functions":4483,"fixed_cases":22,"controls":13,"cast_words":256,"models_executed":False,"native_executed":False,"hard_resource_enforcement_claimed":False,"cpu_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
out=enc(report);(root/"preparation/PREPARATION_REPORT.json").write_bytes(out);assert(root/"preparation/PREPARATION_REPORT.json").read_bytes()==out
signal.alarm(0);print(json.dumps({"status":report["status"],"files":len(rows),"report":pin(out),"public_model":report["public_model"],"cpu_seconds":report["cpu_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
