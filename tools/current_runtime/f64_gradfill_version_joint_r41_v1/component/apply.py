#!/usr/bin/env python3
"""Apply the bounded owned-grad reset/fill delta; reverse every source byte."""
import argparse,hashlib,json,os,stat,sys,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");WATCH={}
def require(v,message):
 if not v:raise ValueError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def relative(name):
 p=Path(name);require(not p.is_absolute()and p.parts and all(x not in(".","..")for x in p.parts),"safe relative component path");return p
def read(path,expected=None):
 p=Path(path);require(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute direct source")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());require(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single source");ph={k:str(getattr(s,k))for k in F};b=f.read();require(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open source unchanged")
 require(ph=={k:str(getattr(p.lstat(),k))for k in F},"source path unchanged")
 if expected:require(pin(b)=={k:expected[k]for k in("bytes","sha256")},"source bytes match index")
 v={**pin(b),"physical":ph}
 if str(p)in WATCH:require(WATCH[str(p)]==v,"all nine input fields unchanged")
 WATCH[str(p)]=v;return b
def members(root):
 rows=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  require(not any((Path(d)/n).is_symlink()for n in ds),"direct source directories");rows.extend(str((Path(d)/n).relative_to(root))for n in fs)
 return sorted(rows)
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:require(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 require(read(path)==b,"complete output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--report",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--reverse",action="store_true");a=ap.parse_args()
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"run unoptimized python3 -I -S -B")
 H=Path(__file__).resolve().parent;ib=read(H/"COMPONENT_INPUTS.json");require(pin(ib)["sha256"]==a.inputs_sha256,"explicit component inputs pin");index=json.loads(ib);files=index["files"];require(members(H)==sorted(list(files)+["COMPONENT_INPUTS.json"]),"complete component membership")
 for name,p in files.items():read(H/relative(name),p)
 contract=json.loads(read(H/"CONTRACT.json"));src,dst=("after","before")if a.reverse else("before","after");before,after=contract[src],contract[dst];B=a.basis.absolute();O=a.output.absolute();require(members(B)==sorted(before["files"])and len(before["files"])==60,"exact parent source60")
 raw={n:read(B/relative(n),p)for n,p in before["files"].items()};bp=B/"tools/current_runtime/build.py";m=types.ModuleType("owned_delta_builder");m.__file__=str(bp);exec(compile(raw["tools/current_runtime/build.py"],str(bp),"exec"),m.__dict__);require(m.LIMITS==contract["limits"],"all original14 limits")
 S=B/"tools/current_runtime/source";man=json.loads(raw[contract["manifest_path"]])
 def source_bind(path,expected=None):
  value=read(path)
  if expected:require(pin(value)["sha256"]==expected,"manifest source SHA")
  return value
 runtime,units,summary=m.check_sources(man,S,source_bind);old=m.parse_source(runtime)["definitions"];require(len(old)==3966 and len(units)==42,"complete original function and unit population");changed=runtime
 for item in contract["changes"]:
  n=item["function"];u=read(H/relative(item[src]));v=read(H/relative(item[dst]));require(old[n]==u and changed.count(u)==1,"whole unique original function");require(m.signature(m.HEADER.match(u))==m.signature(m.HEADER.match(v)),"unchanged native ABI");changed=changed.replace(u,v,1)
 defs=m.parse_source(changed)["definitions"];require(set(defs)==set(old)and{n for n in old if old[n]!=defs[n]}=={r["function"]for r in contract["changes"]},"only three exact existing functions")
 owners={e["name"]:list(p["definitions"])for e,b,p in units if e["name"]not in m.SUPPORT};planned=json.loads(json.dumps(owners));move=contract["owner_move"];n=move["function"];fr=move[src];to=move[dst];require(planned[fr["owner"]][fr["index"]]==n and pin(old[n])==move["body"]and defs[n]==old[n],"unchanged whole migrated function");planned[fr["owner"]].pop(fr["index"]);require(n not in planned[to["owner"]]and to["index"]<=len(planned[to["owner"]]),"exact migration destination");planned[to["owner"]].insert(to["index"],n)
 where_before={n:u for u,ns in owners.items()for n in ns};where_after={n:u for u,ns in planned.items()for n in ns};require({n for n in old if where_before[n]!=where_after[n]}=={move["function"]},"only one exact owner migration")
 cap=json.loads(read(H/"capacity-ownership.json"));retained={v["function"]for v in cap["moves"]};require(len(retained)==934 and all(where_before[n]==where_after[n]for n in retained),"all original934 owner positions retained")
 values=dict(raw);values[contract["runtime_path"]]=changed;newman=json.loads(enc(man));newman["name"]=after["manifest_name"];parsed=m.parse_source(changed)
 for k in("functions","blocks","instructions"):newman["runtime"][k]=parsed[k]
 newman["runtime"]["sha256"]=pin(changed)["sha256"];external=0;changed_units=[]
 for e,b,p in units:
  value=b
  if e["name"]in contract["unit_prefixes"]:
   prefix=read(H/relative(contract["unit_prefixes"][e["name"]][dst]));value=prefix+b"".join(defs[n]for n in planned[e["name"]])
  current=m.parse_source(value,unit=True)
  if e["name"]not in m.SUPPORT:require(list(current["definitions"])==planned[e["name"]],"exact complete owner plan")
  external+=sum(c.decode()in current["imports"]for c in m.CALL.findall(value))
  name="tools/current_runtime/source/"+e["path"];values[name]=value
  if value!=b:changed_units.append(e["name"])
  for ne in newman["units"]:
   if ne["name"]==e["name"]:ne["sha256"]=pin(value)["sha256"]
 require(set(changed_units)==set(contract["unit_prefixes"])and external==after["external_calls"]and external<=32768,"exact source census and affected units");values[contract["manifest_path"]]=enc(newman);require(set(values)==set(after["files"])and all(pin(b)==after["files"][n]for n,b in values.items()),"all60 derived bytes match full frozen target")
 O.mkdir(parents=True,exist_ok=False)
 for name,b in values.items():write(O/relative(name),b)
 nr,nu,ns=m.check_sources(newman,O/"tools/current_runtime/source",source_bind);require(nr==changed and len(nu)==42,"complete target source validation")
 require(members(B)==sorted(before["files"])and members(O)==sorted(after["files"])and members(H)==sorted(list(files)+["COMPONENT_INPUTS.json"]),"all source and component membership unchanged")
 for path,state in list(WATCH.items()):read(path,state)
 report={"schema":"heptatorch.owned-grad-reset-fill.source-transform.r41.v1","status":"PASS_SOURCE_REVERSE"if a.reverse else"PASS_SOURCE_FORWARD","direction":"reverse"if a.reverse else"forward","source":str(B),"output":str(O),"source_files":60,"functions":3966,"units":42,"external_calls":external,"headroom":32768-external,"limits":m.LIMITS,"source_summary":ns,"changed_functions":[x["function"]for x in contract["changes"]],"owner_move":move,"all_original934_positions_retained":True,"all_other_functions_unchanged":True,"all13_client_modules_unchanged":all(values[n]==raw[n]for n in values if n.startswith("client/heptatorch/")),"all_inputs_and_nine_fields_unchanged":True,"inputs":WATCH,"native_executed":False,"full_pytorch_rewrite_complete":False}
 report_raw=enc(report);write(a.report.absolute(),report_raw);print(json.dumps({"status":report["status"],"output":str(O),"report":{"path":str(a.report.absolute()),**pin(report_raw)},"files":60,"external_calls":external}),flush=True)
if __name__=="__main__":main()
