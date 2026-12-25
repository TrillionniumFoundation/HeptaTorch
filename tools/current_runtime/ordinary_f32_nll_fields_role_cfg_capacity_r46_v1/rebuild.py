import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore the ordered NLL field/role/CFG source composition; cold reproduction is opt-in."""
import argparse,collections,hashlib,json,os,re,stat,struct,subprocess,types
from pathlib import Path,PurePosixPath
sys.dont_write_bytecode=True
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(s):
 p=PurePosixPath(s)
 assert isinstance(s,str)and s and not p.is_absolute()and p.as_posix()==s and "\\"not in s and "\x00"not in s and all(x not in("",".","..")for x in p.parts)
 return p
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  identity=tuple(getattr(a,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def put(p,b,mode=0o600):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
 assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode
def inventory(ns,name,expected=None):
 lock=parse(read(ns/name,expected));files=lock["files"]
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(files)|{name}
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 for rel,e in files.items():safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return lock
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def run(root,label,argv,timeout=900,parse_output=True):
 p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=timeout)
 put(root/"processes"/(label+".stdout"),p.stdout);put(root/"processes"/(label+".stderr"),p.stderr)
 put(root/"processes"/(label+".json"),enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}))
 assert p.returncode==0 and not p.stderr,label
 return parse(p.stdout)if parse_output else {"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr)}
def parent(ns,parent_ns,root,E,restored=None):
 inventory(ns,"LOCK.json")
 assert read(parent_ns/"NAMESPACE.json",E["parent"]["namespace_lock"])==read(ns/"PARENT_NAMESPACE.json")
 inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 for rel,e in E["parent"]["entrypoints"].items():read(parent_ns/rel,e)
 if restored is None:
  P=root/"parent-source"
  result=run(root,"restore-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"restore_source.py"),"--output",str(P)])
  assert result["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"and result["count"]==E["parent"]["restored_files"]and result["bytes"]==E["parent"]["restored_bytes"]
 else:P=Path(restored).absolute()
 inv=parse(read(P/"RESTORATION.json",E["parent"]["restoration"]))
 assert inv["bundle"]==E["parent"]["source_bundle"]and inv["count"]==E["parent"]["restored_files"]
 result=run(root,"verify-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"verify_source.py"),"--package",str(P),"--inverse-output",str(root/"parent-inverse8")])
 assert result["status"]=="PASS_COMPLETE_SOURCE_AND_EIGHT_PARENT_INVERSES"and result["functions"]==4368 and result["external_calls"]==24157 and result["no_native_or_Torch_executed"]
 I=parse(read(P/"SOURCE_INDEX.json"));Q=parse(read(P/"PACKAGE.json"))
 assert Q["native"]==E["parent"]["native"]and Q["cold_products"]==E["parent"]["products"]and Q["limits"]==E["limits"]
 source={r:read(P/e["path"],E["parent82"][r])for r,e in I["candidate"]["source"].items()}
 client={r:read(P/e["path"],E["parent14"][r])for r,e in I["candidate"]["client"].items()}
 assert len(source)==82 and len(client)==14 and set(source)==set(E["parent82"])and set(client)==set(E["parent14"])
 for name,e in E["toolchain"].items():read(P/e["path"],e)
 return P,source,client
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def verify_scope(ns,V,old,owners,M,G):
 scope=parse(get(ns,V["scope"]));defs=old["definitions"];callers=collections.defaultdict(set)
 for n,b in defs.items():
  for t in M.CALL.findall(b):callers[t.decode()].add(n)
 for n,row in scope["complete_support"].items():assert pin(defs[n])==row["whole"]and owners[n]==row["owner"]
 for n,expected in scope["actual_callers"].items():assert sorted(callers[n])==expected
 target="classnll3410_backward_check";_,rows=G.split_function(defs[target].decode());blocks={n:"\n".join(ls)+"\n"for n,ps,ls in rows}
 chosen=set(scope["classnll_scoped_blocks"]);assert chosen=={"nll_order_axis","nll_order_compare","nll_order_outer","nll_order_swap","nll_order_tie"}
 gate=blocks["nll_contiguous_start"];assert gate==scope["classnll_guard"]
 for line in ('nv16:u64 = const() {"value":63270}','nv18:u64 = const() {"value":0}','nv20:u64 = const() {"value":4}','nv17:bool = compare.eq(nv4,nv16)','nv19:bool = compare.eq(nv12,nv18)','nv21:bool = compare.eq(nv9,nv20)','nv23:bool = compare.ne(nv15,nv22)','nv24:bool = bool.and(nv17,nv19)','nv25:bool = bool.and(nv24,nv21)','nv26:bool = bool.and(nv25,nv23)'):assert line in gate
 edges={n:[m[1]for m in re.finditer(r"(\w+)\([^()]*\)",ls[-1])]if not ls[-1].startswith("  ret(")else[]for n,ps,ls in rows}
 assert edges["nll_contiguous_start"]==["nll_order_outer","done"]
 seen=set();todo=["start"]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(t for t in edges[n]if(n,t)!=("nll_contiguous_start","nll_order_outer"))
 assert not(chosen&seen)
 _,owner_rows=G.split_function(defs["nll_saved_failure_owner32_r46_v1"].decode())
 owner_gate={n:"\n".join(ls)+"\n"for n,ps,ls in owner_rows}["select"];assert owner_gate==scope["owner_kind63270_dtype0_gate"]
 for line in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert line in owner_gate
 return scope
def prepare_variant(ns,root,variant,E,before,client):
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14";patch=parse(get(ns,V["patch"]));after=dict(before)
 assert set(patch)<=set(before)
 for rel,ops in patch.items():
  safe(rel)
  for op in ops:
   a=get(ns,op["before"]);b=get(ns,op["after"]);at=op["offset"]
   assert type(at)is int and 0<=at<=len(after[rel])and after[rel][at:at+len(a)]==a
   if not a:assert at==len(after[rel])
   after[rel]=after[rel][:at]+b+after[rel][at+len(a):]
 assert {r:pin(b)for r,b in after.items()}==V["after82"]
 inverse=dict(after)
 for rel,ops in patch.items():
  for op in reversed(ops):
   a=get(ns,op["before"]);b=get(ns,op["after"]);at=op["offset"];assert inverse[rel][at:at+len(b)]==b
   inverse[rel]=inverse[rel][:at]+a+inverse[rel][at+len(b):]
 assert inverse==before
 for rel,b in after.items():put(C/safe(rel),b)
 for rel,b in client.items():compile(b,rel,"exec");put(T/safe(rel),b)
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";prefix="tools/current_runtime/source/"
 M=module(C/br,"fixed_capacity_builder_"+variant.replace("-","_"));assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 parent_root=root/variant/"inverse82"
 for rel,b in inverse.items():put(parent_root/safe(rel),b)
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),parent_root/prefix,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/prefix,read)
 old=M.parse_source(oldraw);new=M.parse_source(raw);assert oldraw==before[rr]and raw==after[rr]and old["functions"]==4368 and new["functions"]==V["functions"]and len(units)==64
 oldowners={n:e["name"]for e,b,p in oldunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 G=module(ns/V["transform"]["path"],"complete_nll_fields_role_cfg");read(ns/V["transform"]["path"],V["transform"])
 mods={}
 for name,e in V["modules"].items():get(ns,e);mods[name]=module(ns/e["path"],"complete_nll_"+name)
 scope=verify_scope(ns,V,old,oldowners,M,mods["cfg"])
 assert variant=="nll-fields-role-cfg"and len(V["added"])==2 and not V["removed_imports"]
 text_before={n:old["definitions"][n].decode()for n in V["changed"]}
 root_after=get(ns,V["changed"]["classnll3410_backward_check"]["after"]).decode()
 final,new_helpers,proof,stats=G.produce(text_before,mods["fields"],mods["role"],mods["cfg"],root_after)
 changes={n:b.encode()for n,b in final.items()};added={n:b.encode()for n,b in new_helpers.items()}
 assert stats==V["stage_statistics"]and set(changes)==set(V["changed"])and set(added)==set(V["added"])
 for n,row in V["changed"].items():assert old["definitions"][n]==get(ns,row["before"])and changes[n]==get(ns,row["after"])
 for n in old["definitions"]:
  assert new["signatures"][n]==old["signatures"][n]
  if n not in changes:assert new["calls"][n]==old["calls"][n]
 assert new["calls"][mods["fields"].HELPER]=={"getw"}
 assert enc(proof)==get(ns,V["effect_proof"])
 assert set(new["definitions"])==set(old["definitions"])|set(added)
 for n,b in old["definitions"].items():assert new["definitions"][n]==changes.get(n,b)and new["signatures"][n]==old["signatures"][n]and owners[n]==oldowners[n]
 for n,b in added.items():assert b==get(ns,V["added"][n]["definition"])==new["definitions"][n]and owners[n]==V["added"][n]["owner"]
 assert set(changes)==set(V["changed"])and set(added)==set(V["added"])
 for n,row in V["changed"].items():assert old["definitions"][n]==get(ns,row["before"])and changes[n]==get(ns,row["after"])and owners[n]==row["owner"]
 originals={e["name"]:p for e,b,p in oldunits};calls=0
 for e,b,p in units:
  prior=originals[e["name"]];removed=set(V["removed_imports"].get(e["name"],[]))
  assert set(p["imports"])==set(prior["imports"])-removed
  assert p["exports"]==prior["exports"]+[n for n,row in V["added"].items()if row["owner"]==e["name"]]
  for n in prior["definitions"]:assert p["calls"][n]==(new["calls"][n]if n in changes else prior["calls"][n])
  assert all(p["signatures"][n]==sig for n,sig in prior["signatures"].items())
  for n,sig in prior["signatures"].items():
   if n not in removed:assert p["signatures"][n]==sig
  for n in removed:assert n in prior["imports"]and all(n.encode()not in M.CALL.findall(body)for body in prior["definitions"].values())and n in old["definitions"]
  calls+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert calls==V["external_calls"]and summary["module_dependencies"]==oldsum["module_dependencies"]
 assert set(after)==set(before)and {r:pin(read(T/r))for r in client}==E["parent14"]
 result={"status":"PASS_COMPLETE_SOURCE_INVERSE_AND_WHOLE_EFFECT_PROOF","variant":variant,"source_files":82,"client_files":14,"functions":V["functions"],"units":64,"external_calls":calls,"all4368_old_ABIs_and_owners_preserved":True,"all14limits_and_module_dependencies_preserved":True,"all14clients_unchanged":True,"whole_parent82_inverse_exact":True,"effect_proof_replayed":True,"behavior_qualified":False,"parent_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
 put(root/variant/"SOURCE_VERIFICATION.json",enc(result))
 return C,result
def cold(ns,root,variant,E,P,C):
 V=E["variants"][variant];O=root/variant/"cold"
 argv=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(P/E["toolchain"]["compiler"]["path"]),"--linker",str(P/E["toolchain"]["linker"]["path"]),"--output",str(O)]
 run(root,variant+"-cold",argv,900,False)
 B=parse(read(O/"build.json"));assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["limits"]==E["limits"]and B["functions"]==B["complete_core_bodies_matched"]==V["functions"]and not B["objects_reused"]and len(B["units"])==64 and len(B["processes"])==65
 procs={r["name"]:r for r in B["processes"]};entries={u["name"]:u for u in parse(read(C/"tools/current_runtime/source/manifest.json"))["units"]};objects=[];relocations=0;products={}
 for u in B["units"]:
  n=u["name"];b=read(O/(n+".o"),V["products"][n+".o"]);raw=read(C/"tools/current_runtime/source"/entries[n]["path"]);assert read(O/(n+".hepta"))==raw and read(O/(n+".stderr"))==b""
  r=procs[n];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
  assert r["input_bytes"]==len(raw)and r["input_sha256"]==pin(raw)["sha256"]and r["stdout_bytes"]==len(b)and r["stdout_sha256"]==pin(b)["sha256"]
  assert pin(b)=={"bytes":u["object_bytes"],"sha256":u["object_sha256"]}
  shoff=struct.unpack_from("<Q",b,40)[0];stride,count=struct.unpack_from("<HH",b,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",b,shoff+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  objects.append(b);products[n+".o"]=pin(b)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);assert read(O/"link.request.bin")==request
 native=read(O/"heptatorch",V["native"]);products["heptatorch"]=pin(native);assert products==V["products"]and relocations==V["external_calls"]
 r=procs["link"];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(O/"link.stderr")==b""
 assert r["input_bytes"]==len(request)and r["input_sha256"]==pin(request)["sha256"]and r["stdout_bytes"]==len(native)and r["stdout_sha256"]==pin(native)["sha256"]
 for name,e in E["toolchain"].items():assert read(P/e["path"],e)==read(O/"toolchain"/Path(e["path"]).name,e)
 result={"status":"PASS_EXACT_ALL65_COLD_PRODUCTS_ONLY","variant":variant,"functions":V["functions"],"external_calls":relocations,"native":pin(native),"products":65,"native_or_Torch_behavior_executed":False,"behavior_qualified":False,"cumulative_capacity_blocker_closed":False}
 put(root/variant/"COLD_VERIFICATION.json",enc(result));return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--variant",choices=("nll-fields-role-cfg","all"),default="all");ap.add_argument("--parent-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute();assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"));parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 root.mkdir(parents=True,mode=0o700);P,source,client=parent(ns,parent_ns,root,E,a.parent_restored)
 variants=list(E["variants"])if a.variant=="all"else[a.variant];result={}
 for variant in variants:
  C,proof=prepare_variant(ns,root,variant,E,source,client);result[variant]={"source":proof}
  if a.build_native:result[variant]["cold"]=cold(ns,root,variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else ""),"variants":result,"behavior_qualified":False,"parent_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
