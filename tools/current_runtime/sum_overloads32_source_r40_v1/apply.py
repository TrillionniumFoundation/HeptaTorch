#!/usr/bin/env python3
"""Rebuild the fixed sum-overload source layer; no compiler or runtime is started."""
import argparse,base64,collections,gzip,hashlib,json,os,stat,sys,types
from pathlib import Path
if not __debug__ or not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
 raise SystemExit("use unoptimized python3 -I -S -B")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watched={}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {"bytes":len(b),"sha256":sha(b)}
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(p):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink path required")
def rel(base,name):
 p=Path(name);need(not p.is_absolute()and bool(p.parts)and ".."not in p.parts,"safe relative member")
 return base/p
def read(p,expected=None):
 safe(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  st=os.fstat(f.fileno());a={k:str(getattr(st,k))for k in P};need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular source")
  b=f.read();need(a=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"opened source changed")
 need(a=={k:str(getattr(p.lstat(),k))for k in P},"source path identity changed")
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"exact input bytes "+str(p))
 row={**pin(b),"physical":a};need(str(p)not in watched or watched[str(p)]==row,"input changed")
 watched[str(p)]=row;return b
def output(p,b):
 safe(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:need(f.write(b)==len(b),"complete output");f.flush();os.fsync(f.fileno())
 got=read(p);need(got==b,"complete output readback");return watched[str(p)]
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--reverse",action="store_true");a=ap.parse_args()
 package=Path(__file__).absolute().parent;basis=a.basis.absolute();out=a.output.absolute()
 safe(package);safe(basis);safe(out);need(not out.exists(),"output must be absent")
 need(basis!=out and basis not in out.parents and out not in basis.parents,"separate source and output")
 indexraw=read(package/"INPUTS.json");need(sha(indexraw)==a.inputs_sha256,"fixed INPUTS digest")
 index=json.loads(indexraw);need(index["schema"]=="heptatorch.sum-overloads32-source-inputs.r40.v1","input schema")
 payload={n:read(rel(package,n),p)for n,p in index["files"].items()}
 need("apply.py"in payload and payload["apply.py"]==Path(__file__).read_bytes(),"running apply source bound")
 contract=json.loads(payload["CONTRACT.json"]);need(contract["schema"]=="heptatorch.sum-overloads32-source.r40.v1","contract schema")
 carrier=payload[contract["layouts"]["carrier"]]
 packed=base64.b64decode(carrier.strip(),validate=True);need(pin(packed)==contract["layouts"]["gzip"],"compressed layout pin")
 decoded=gzip.decompress(packed);need(pin(decoded)==contract["layouts"]["decoded"],"decoded layout pin")
 layouts=json.loads(decoded);need(set(layouts)=={"parent","target"},"two complete layouts")
 forward=not a.reverse;srcside="parent"if forward else"target";dstside="target"if forward else"parent"
 src=contract[srcside];dst=contract[dstside]
 before={n:read(rel(basis,n),p)for n,p in src["files"].items()}
 builder=payload["reference_build.py"];need(pin(builder)==contract["builder"],"fixed official builder")
 m=types.ModuleType("fixed_gradfn_source_builder");m.__file__=str(package/"reference_build.py");exec(compile(builder,m.__file__,"exec"),m.__dict__)
 need(m.LIMITS==contract["limits"],"fourteen fixed limits")
 source_rel="tools/current_runtime/source";sr=basis/source_rel
 def bind_before(p,expected=None):
  n=str(p.relative_to(basis));need(n in before,"closed source member")
  raw=before[n]
  if expected is not None:need(sha(raw)==expected,"manifest member pin")
  return raw
 mr=before[source_rel+"/manifest.json"];manifest=json.loads(mr,object_pairs_hook=m.unique_object)
 raw,units,summary=m.check_sources(manifest,sr,bind_before)
 need({k:summary[k]for k in("functions","blocks","instructions","units_planned")}==src["summary"],"complete source census")
 parsed=m.parse_source(raw);functions=dict(parsed["definitions"]);changed=contract["changed_functions"];need(len(changed)==5,"five source changes")
 runtime=raw
 for name,row in changed.items():
  old=payload[row["old"]];new=payload[row["new"]]
  x,y=(old,new)if forward else(new,old)
  need(functions[name]==x and runtime.count(x)==1,"exact complete function parent "+name)
  runtime=runtime.replace(x,y,1);functions[name]=y
 targetparsed=m.parse_source(runtime);need(targetparsed["definitions"]==functions and targetparsed["signatures"]==parsed["signatures"],"complete body and signature closure")
 files={source_rel+"/runtime.hepta":runtime,source_rel+"/manifest.json":payload["manifests/"+dstside+".json"]}
 target_manifest=json.loads(files[source_rel+"/manifest.json"],object_pairs_hook=m.unique_object)
 for entry in target_manifest["units"]:
  path=source_rel+"/"+entry["path"]
  if entry["name"]in m.SUPPORT:
   need(path in before and src["files"][path]==dst["files"][path],"pinned support pass-through")
   files[path]=before[path]
  else:
   layout=layouts[dstside][entry["name"]]
   need(layout["path"]==entry["path"],"exact unit layout path")
   files[path]=layout["prefix"].encode()+b"".join(functions[n]for n in layout["functions"])
 for n in("tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"):
  need(src["files"][n]==dst["files"][n],"fixed support helper pass-through");files[n]=before[n]
 need(set(files)==set(dst["files"])and all(pin(b)==dst["files"][n]for n,b in files.items()),"exact complete target file table")
 def bind_memory(p,expected=None):
  n=str(p.relative_to(out));need(n in files,"closed generated source")
  b=files[n]
  if expected is not None:need(sha(b)==expected,"generated manifest pin")
  return b
 checked,final_units,final=m.check_sources(target_manifest,out/source_rel,bind_memory)
 need(checked==runtime and {k:final[k]for k in("functions","blocks","instructions","units_planned")}==dst["summary"],"target parser and module DAG")
 actual_calls=sum(1 for e,ur,u in final_units for body in u["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in u["definitions"])
 need(actual_calls==dst["source_calls_including_support"]and actual_calls<=32768,"fixed support-inclusive call cap")
 providers={n:(e["name"],n)for e,ur,u in final_units for n in u["exports"]};deps={}
 for e,ur,u in final_units:
  for n,body in u["definitions"].items():deps[(e["name"],n)]={(e["name"],t.decode())if t.decode()in u["definitions"]else providers[t.decode()]for t in m.CALL.findall(body)}
 waiting={n:len(v)for n,v in deps.items()};incoming={n:set()for n in deps}
 for n,targets in deps.items():
  for t in targets:need(t in deps,"scoped target");incoming[t].add(n)
 ready=collections.deque(n for n,k in waiting.items()if not k);seen=[]
 while ready:
  n=ready.popleft();seen.append(n)
  for p in incoming[n]:
   waiting[p]-=1
   if waiting[p]==0:ready.append(p)
 need(len(seen)==len(deps)==dst["scoped_functions"]and sum(map(len,deps.values()))==dst["distinct_call_edges"],"complete scoped function DAG")
 os.umask(0o077);out.mkdir(mode=0o700);outputs={}
 for n,b in files.items():outputs[n]=output(rel(out,n),b)
 observed=list(out.rglob("*"));need(all(not p.is_symlink()for p in observed),"no output symlinks");members=sorted(str(p.relative_to(out))for p in observed if p.is_file());need(members==sorted(files),"exact output file membership")
 for path,state in list(watched.items()):read(Path(path),state);need(watched[path]==state,"all bytes and nine physical fields stable")
 report={"schema":"heptatorch.sum-overloads32-exact-source-reconstruction.r40.v1","status":"PASS_EXACT_SOURCE_RECONSTRUCTION","direction":"forward"if forward else"reverse","source_side":srcside,"target_side":dstside,"files":outputs,"source_census":summary,"target_census":final,"source_external_calls_including_support":actual_calls,"scoped_functions":len(deps),"distinct_call_edges":sum(map(len,deps.values())),"limits":m.LIMITS,"input_watch":watched.copy(),"all_bytes_and_nine_physical_fields_unchanged":True,"native_compiler_executed":False,"runtime_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False,"all17_gates":"HOLD"}
 rp=output(out/"source-reconstruction-report.json",js(report))
 print(json.dumps({"status":report["status"],"direction":report["direction"],"files":len(outputs),"runtime_sha256":sha(runtime),"report":{"path":str(out/"source-reconstruction-report.json"),**{k:rp[k]for k in("bytes","sha256")}}},sort_keys=True))
if __name__=="__main__":main()
