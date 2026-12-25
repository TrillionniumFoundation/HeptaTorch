import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore and verify F32 Conv pair sharing after the frozen ten-function CFG parent."""
import argparse,collections,hashlib,json,os,stat,struct,subprocess,types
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
def parent(ns,parent_ns,grand_ns,root,E,restored=None):
 inventory(ns,"LOCK.json")
 assert read(parent_ns/"LOCK.json",E["parent"]["namespace_lock"])==read(ns/"PARENT_LOCK.json")
 inventory(parent_ns,"LOCK.json",E["parent"]["namespace_lock"])
 assert read(grand_ns/"NAMESPACE.json",E["grandparent"]["namespace_lock"])==read(ns/"GRANDPARENT_NAMESPACE.json")
 inventory(grand_ns,"NAMESPACE.json",E["grandparent"]["namespace_lock"])
 for rel,e in E["parent"]["entrypoints"].items():read(parent_ns/safe(rel),e)
 PE=parse(read(parent_ns/"SOURCE_INDEX.json",E["parent"]["entrypoints"]["SOURCE_INDEX.json"]))
 assert PE["parent"]==E["grandparent"]and PE["toolchain"]==E["toolchain"]and PE["limits"]==E["limits"]
 PV=PE["variants"]["ten-transparent-cfg"]
 assert PV["after82"]==E["parent82"]and PE["parent14"]==E["parent14"]
 assert PV["native"]==E["parent"]["native"]and PV["products"]==E["parent"]["products"]
 argv=[sys.executable,"-I","-B","-S",str(parent_ns/"rebuild.py"),"--output",str(root/"parent-chain"),"--parent-namespace",str(grand_ns)]
 if restored is not None:argv.extend(("--parent-restored",str(Path(restored).absolute())))
 result=run(root,"restore-verify-parent-ten",argv,900)
 assert result["status"]=="PASS_PORTABLE_SOURCE_ONLY"and not result["behavior_qualified"]and not result["native_or_Torch_behavior_executed"]
 PC=root/"parent-chain"/"ten-transparent-cfg"
 source={r:read(PC/"source"/safe(r),e)for r,e in E["parent82"].items()}
 client={r:read(PC/"client14"/safe(r),e)for r,e in E["parent14"].items()}
 for path,files in((PC/"source",source),(PC/"client14",client)):
  assert {p.relative_to(path).as_posix()for p in path.rglob("*")if p.is_file()}==set(files)
  assert not any(p.is_symlink()for p in path.rglob("*"))
 assert len(source)==82 and len(client)==14
 P=Path(restored).absolute()if restored is not None else root/"parent-chain"/"parent-source"
 inv=parse(read(P/"RESTORATION.json"));assert inv["bundle"]==E["grandparent"]["source_bundle"]and inv["count"]==E["grandparent"]["restored_files"]
 for name,e in E["toolchain"].items():read(P/safe(e["path"]),e)
 return P,source,client
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def verify_history(ns,V):
 H=parse(get(ns,V["history"]))
 assert len(H["records"])==8 and sum(r["exit_code"]!=0 for r in H["records"])==1
 for row in H["records"]:
  assert row["complete"]and row["durable"]and row["terminal"]
  if "stderr"in row:get(ns,row["stderr"])
 R=parse(get(ns,V["preparation_repair"]));a=get(ns,R["before"]);b=get(ns,R["after"]);work=a
 for e in R["edits"]:
  x=e["before"].encode();y=e["after"].encode();assert work.count(x)==1;work=work.replace(x,y,1)
 assert work==b
 for e in reversed(R["edits"]):
  x=e["before"].encode();y=e["after"].encode();assert work.count(y)==1;work=work.replace(y,x,1)
 assert work==a
 compile(a,"preparation_before.py","exec");compile(b,"preparation_after.py","exec")
 assert H["no_original_failure_erased"]and not H["behavior_qualified"]
def prepare_variant(ns,root,variant,E,before,client):
 assert variant=="conv-pair"
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14"
 patch=parse(get(ns,V["patch"]));after=dict(before);assert set(patch)<=set(before)
 for rel,ops in patch.items():
  safe(rel)
  for z in ops:
   a=get(ns,z["before"]);b=get(ns,z["after"]);at=z["offset"]
   assert type(at)is int and 0<=at<=len(after[rel])and after[rel][at:at+len(a)]==a
   if not a:assert at==len(after[rel])and z["operation"]=="append_complete_private_helper"
   else:assert z["operation"]=="replace_exact_complete_region"
   after[rel]=after[rel][:at]+b+after[rel][at+len(a):]
 assert {r:pin(b)for r,b in after.items()}==V["after82"]
 inverse=dict(after)
 for rel,ops in patch.items():
  for z in reversed(ops):
   a=get(ns,z["before"]);b=get(ns,z["after"]);at=z["offset"]
   assert inverse[rel][at:at+len(b)]==b
   inverse[rel]=inverse[rel][:at]+a+inverse[rel][at+len(b):]
 assert inverse==before
 for rel,b in after.items():put(C/safe(rel),b)
 for rel,b in client.items():compile(b,rel,"exec");put(T/safe(rel),b)
 parent_root=root/variant/"inverse82"
 for rel,b in inverse.items():put(parent_root/safe(rel),b)
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";pre="tools/current_runtime/source/"
 M=module(C/br,"fixed_Conv_pair_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),parent_root/pre,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/pre,read)
 old=M.parse_source(oldraw);new=M.parse_source(raw)
 assert oldraw==before[rr]and raw==after[rr]and old["functions"]==4374 and new["functions"]==V["functions"]==4375 and len(units)==64
 owners=lambda us:{n:u["name"]for u,b,p in us if u["name"]not in M.SUPPORT for n in p["definitions"]}
 oo=owners(oldunits);no=owners(units)
 G=module(ns/V["transform"]["path"],"whole_Conv_pair_transform");get(ns,V["transform"])
 CFG=module(ns/V["cfg_transform"]["path"],"frozen_transparent_CFG");get(ns,V["cfg_transform"])
 changes,added,effect=G.apply(old["definitions"][G.CORE],old["definitions"][G.FIRST],CFG)
 assert set(changes)==set(V["changed"])and set(added)==set(V["added"])=={G.HELPER}
 assert enc(effect)==get(ns,V["effect"])
 assert set(new["definitions"])==set(old["definitions"])|set(added)
 for n,b in old["definitions"].items():
  assert new["definitions"][n]==changes.get(n,b)and new["signatures"][n]==old["signatures"][n]
  assert no[n]==oo[n]
 for n,b in changes.items():
  r=V["changed"][n];assert old["definitions"][n]==get(ns,r["before"])and b==new["definitions"][n]==get(ns,r["after"])
  assert r["owner"]==no[n]=="scan3920v1_19"and r["typed_ABI"]==repr(old["signatures"][n])
 for n,b in added.items():
  r=V["added"][n];assert b==new["definitions"][n]==get(ns,r["function"])
  assert r["owner"]==no[n]=="scan3920v1_19"and r["typed_ABI"]==repr(new["signatures"][n])
 scope=parse(get(ns,V["scope"]))
 calls={n:[]for n in changes}
 for n,b in old["definitions"].items():
  for target in changes:
   if target.encode()in M.CALL.findall(b):calls[target].append(n)
 for target,rs in scope["all_actual_callers"].items():
  assert set(calls[target])=={x.split("::",1)[1]for x in rs}
  for label,e in rs.items():
   n=label.split("::",1)[1];assert pin(old["definitions"][n])==e["function"]and old["definitions"][n]==get(ns,V["scope_functions"][n])and new["definitions"][n]==old["definitions"][n]
 for n,e in scope["guards"].items():
  assert pin(old["definitions"][n])==e and old["definitions"][n]==new["definitions"][n]==get(ns,V["scope_functions"][n])
 actual_helper_callers={n for n,b in new["definitions"].items()if G.HELPER.encode()in M.CALL.findall(b)}
 assert actual_helper_callers==set(changes)
 prefixes={n:G.prove_literal_zero_prefix(old["definitions"][n],n,CFG)for n in changes}
 assert enc(prefixes)==get(ns,V["arbitrary_zero_nonzero_proofs"])
 assert all(effect["fixed_mode_projections"][n]["fixed_mode"]==i for i,n in enumerate((G.CORE,G.FIRST)))
 oldus={u["name"]:(b,p)for u,b,p in oldunits};changed_units=[]
 for u,b,p in units:
  ob,op=oldus[u["name"]];assert p["imports"]==op["imports"]
  for n,sig in op["signatures"].items():assert p["signatures"][n]==sig
  if u["name"]=="scan3920v1_19":assert p["exports"]==op["exports"]+[G.HELPER]
  else:assert p["exports"]==op["exports"]and p["signatures"]==op["signatures"]and b==ob
  if b!=ob:changed_units.append(u["name"])
 assert changed_units==["scan3920v1_19"]and summary["module_dependencies"]==oldsum["module_dependencies"]
 count=lambda us:sum(t.decode()in p["imports"]for u,b,p in us for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert count(oldunits)==24042 and count(units)==V["external_calls"]==24010
 assert {r:pin(read(T/r))for r in client}==E["parent14"]
 verify_history(ns,V)
 put(root/variant/"ARBITRARY_ZERO_NONZERO_PREFIX_PROOFS.json",enc(prefixes))
 result={"status":"PASS_COMPLETE_SOURCE_INVERSE_AND_WHOLE_EFFECT_PROOF","variant":variant,"source_files":82,"client_files":14,"functions":4375,"units":64,"external_calls":24010,"changed_functions":2,"new_helper_functions":1,"all4374_old_ABIs_and_owners_preserved":True,"all4372_other_functions63_units_unchanged":True,"all14limits_imports_and_module_dependencies_preserved":True,"all14clients_unchanged":True,"whole_parent82_inverse_exact":True,"two_literal_mode_projections_exact":True,"all_three_original_divergences_preserved":True,"original_prefixes_arbitrary_u64_zero_nonzero_verified":True,"preparation_metadata_repair_and_all8_original_H_histories_preserved":True,"behavior_qualified":False,"old1394_3918_or_other_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
 put(root/variant/"SOURCE_VERIFICATION.json",enc(result));return C,result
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--variant",choices=("conv-pair",),default="conv-pair");ap.add_argument("--parent-namespace");ap.add_argument("--grandparent-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute()
 assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"))
 parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 grand_ns=Path(a.grandparent_namespace).absolute()if a.grandparent_namespace else ns.parent/E["grandparent"]["namespace"]
 inverse=parse(get(ns,E["rebuild_inverse"]));original=read(parent_ns/"rebuild.py",inverse["before"]);current=read(ns/"rebuild.py",inverse["after"]);work=original
 for e in inverse["edits"]:
  x=e["before"].encode();y=e["after"].encode();assert work.count(x)==1;work=work.replace(x,y,1)
 assert work==current
 for e in reversed(inverse["edits"]):
  x=e["before"].encode();y=e["after"].encode();assert work.count(y)==1;work=work.replace(y,x,1)
 assert work==original
 root.mkdir(parents=True,mode=0o700);P,source,client=parent(ns,parent_ns,grand_ns,root,E,a.parent_restored)
 assert set(E["variants"])=={"conv-pair"}
 C,proof=prepare_variant(ns,root,a.variant,E,source,client);result={a.variant:{"source":proof}}
 if a.build_native:result[a.variant]["cold"]=cold(ns,root,a.variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"LOCK.json",E["parent"]["namespace_lock"]);inventory(grand_ns,"NAMESPACE.json",E["grandparent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else ""),"variants":result,"behavior_qualified":False,"old1394_3918_or_other_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
