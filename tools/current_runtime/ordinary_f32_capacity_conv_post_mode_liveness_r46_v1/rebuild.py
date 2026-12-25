import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore the complete F32 Conv block-parameter projection after the frozen Mode parent."""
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
def parent(ns,parent_ns,pair_ns,ten_ns,base_ns,root,E,restored=None):
 inventory(ns,"LOCK.json")
 expected=[(parent_ns,"LOCK.json","PARENT_LOCK.json",E["parent"]["namespace_lock"]),(pair_ns,"LOCK.json","PAIR_PARENT_LOCK.json",E["pair_parent"]["namespace_lock"]),(ten_ns,"LOCK.json","TEN_PARENT_LOCK.json",E["ten_parent"]["namespace_lock"]),(base_ns,"NAMESPACE.json","BASE_NAMESPACE.json",E["base_parent"]["namespace_lock"])]
 for path,name,copyname,e in expected:
  assert read(path/name,e)==read(ns/copyname);inventory(path,name,e)
 PE=parse(read(parent_ns/"SOURCE_INDEX.json",E["parent"]["entrypoints"]["SOURCE_INDEX.json"]))
 assert PE["parent"]==E["pair_parent"]and PE["ten_parent"]==E["ten_parent"]and PE["base_parent"]==E["base_parent"]and PE["toolchain"]==E["toolchain"]and PE["limits"]==E["limits"]
 PV=PE["variants"]["conv-mode"];assert PV["after82"]==E["parent82"]and PE["parent14"]==E["parent14"]
 assert PV["native"]==E["parent"]["native"]and PV["products"]==E["parent"]["products"]
 for rel,e in E["parent"]["entrypoints"].items():read(parent_ns/safe(rel),e)
 argv=[sys.executable,"-I","-B","-S",str(parent_ns/"rebuild.py"),"--output",str(root/"parent-chain"),"--parent-namespace",str(pair_ns),"--ten-namespace",str(ten_ns),"--base-namespace",str(base_ns)]
 if restored is not None:argv.extend(("--base-restored",str(Path(restored).absolute())))
 result=run(root,"restore-verify-parent-Conv-Mode",argv,900)
 assert result["status"]=="PASS_PORTABLE_SOURCE_ONLY"and not result["behavior_qualified"]and not result["native_or_Torch_behavior_executed"]
 PC=root/"parent-chain"/"conv-mode"
 source={r:read(PC/"source"/safe(r),e)for r,e in E["parent82"].items()}
 client={r:read(PC/"client14"/safe(r),e)for r,e in E["parent14"].items()}
 for path,files in((PC/"source",source),(PC/"client14",client)):
  assert {p.relative_to(path).as_posix()for p in path.rglob("*")if p.is_file()}==set(files)
  assert not any(p.is_symlink()for p in path.rglob("*"))
 assert len(source)==82 and len(client)==14
 P=Path(restored).absolute()if restored is not None else root/"parent-chain"/"parent-chain"/"parent-chain"/"parent-source"
 inv=parse(read(P/"RESTORATION.json"));assert inv["bundle"]==E["base_parent"]["source_bundle"]and inv["count"]==E["base_parent"]["restored_files"]==2113
 for name,e in E["toolchain"].items():read(P/safe(e["path"]),e)
 return P,source,client
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def verify_history(ns,V):
 H=parse(get(ns,V["history"]));assert len(H["records"])==9 and sum(r["exit_code"]!=0 for r in H["records"])==1
 for row in H["records"]:
  assert row["complete"]and row["durable"]and row["terminal"]and not row["truncated"]
  assert set(row["original_streams"])=={"stdout","stderr"}
  for p in row["original_streams"].values():assert isinstance(p["bytes"],int)and len(p["sha256"])==64
 assert H["no_original_failure_erased"]and H["original_complete_control_and_logs_preserved_privately"]and not H["behavior_qualified"]
 assert H["original_failed_handoff_error"]=="KeyError: 'parent'"and H["product_source_and_cold_unchanged_by_handoff_correction"]
 R=parse(get(ns,V["root_independent_review"]));assert R["status"]==V["root_review_status"]and R["status"].startswith("PASS")
 C=parse(get(ns,V["cold_measurements"]));assert C["actual_text_delta"]==-1008 and C["actual_image_delta"]==-4096 and C["image_headroom"]==32768
 assert C["root_review"]=={k:V["root_independent_review_original"][k]for k in("bytes","sha256")}and C["source"]==V["original_source"]and C["cold"]==V["original_cold"]
 assert not C["behavior_qualified"]and not C["cumulative_capacity_blocker_closed"]
def prepare_variant(ns,root,variant,E,before,client):
 assert variant=="conv-post-mode"
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14"
 patch=parse(get(ns,V["patch"]));after=dict(before);assert set(patch)<=set(before)
 for rel,ops in patch.items():
  safe(rel)
  for z in ops:
   a=get(ns,z["before"]);b=get(ns,z["after"]);at=z["offset"]
   assert a and type(at)is int and 0<=at<=len(after[rel])and after[rel][at:at+len(a)]==a and z["operation"]=="replace_exact_complete_region"
   after[rel]=after[rel][:at]+b+after[rel][at+len(a):]
 assert {r:pin(b)for r,b in after.items()}==V["after82"]
 inverse=dict(after)
 for rel,ops in patch.items():
  for z in reversed(ops):
   a=get(ns,z["before"]);b=get(ns,z["after"]);at=z["offset"];assert inverse[rel][at:at+len(b)]==b
   inverse[rel]=inverse[rel][:at]+a+inverse[rel][at+len(b):]
 assert inverse==before
 for rel,b in after.items():put(C/safe(rel),b)
 for rel,b in client.items():compile(b,rel,"exec");put(T/safe(rel),b)
 parent_root=root/variant/"inverse82"
 for rel,b in inverse.items():put(parent_root/safe(rel),b)
 for rel,b in client.items():put(root/variant/"inverse14"/safe(rel),b)
 br="tools/current_runtime/build.py";rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";pre="tools/current_runtime/source/"
 M=module(C/br,"fixed_Conv_post_mode_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),parent_root/pre,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/pre,read)
 old=M.parse_source(oldraw);new=M.parse_source(raw)
 assert oldraw==before[rr]and raw==after[rr]and old["functions"]==new["functions"]==V["functions"]==4375 and len(units)==64
 owners=lambda us:{n:u["name"]for u,b,p in us if u["name"]not in M.SUPPORT for n in p["definitions"]}
 oo=owners(oldunits);no=owners(units);assert oo==no and set(no)==set(old["definitions"])==set(new["definitions"])
 name="capacity_f32_conv2d_forward_body_r46_v1";row=V["changed"][name]
 assert set(V["changed"])=={name}and row["owner"]==no[name]=="scan3920v1_19"
 assert old["signatures"]==new["signatures"]and row["typed_ABI"]==repr(old["signatures"][name])
 assert old["definitions"][name]==get(ns,row["before"])and new["definitions"][name]==get(ns,row["after"])
 for n,b in old["definitions"].items():
  if n!=name:assert b==new["definitions"][n]
 G=module(ns/V["transform"]["path"],"exact_admitted_complete_post_mode_projection");get(ns,V["transform"])
 def local_read(path,e=None):
  safe(str(path));return read(ns/path,e)
 generated,D=G.post_mode_projection(local_read,V["projection"],old["definitions"][name],M)
 assert generated==new["definitions"][name]and D["removed_edge_arguments"]==32 and D["removed_parameter_count"]==11
 assert not any(v.startswith("cap_mode_")for vs in D["removed_parameters"].values()for v in vs)
 CFG=module(ns/V["cfg_transform"]["path"],"unchanged_typed_CFG");get(ns,V["cfg_transform"])
 hh,entry,OB=CFG.parse(old["definitions"][name],name);nh,ne,NB=CFG.parse(generated,name)
 assert hh==nh and entry==ne=="b4"and list(OB)==list(NB)and len(OB)==36
 CFG.typed(OB);CFG.typed(NB);CFG.dominators(OB,entry);CFG.dominators(NB,ne)
 removed_edges=0
 for bn,block in OB.items():
  nb=NB[bn];gone=set(D["removed_parameters"].get(bn,[]))
  assert nb["params"]==[(v,t)for v,t in block["params"]if v not in gone]
  assert block["lines"][:-1]==nb["lines"][:-1]
  def edge_pair(a,b):
   nonlocal removed_edges
   if "return"in a:assert a==b;return
   if "condition"in a:
    assert a["condition"]==b["condition"];edge_pair(a["true"],b["true"]);edge_pair(a["false"],b["false"]);return
   assert a["edge"]==b["edge"];dest=a["edge"];drop=set(D["removed_parameters"].get(dest,[]))
   mask=[v not in drop for v,t in OB[dest]["params"]]
   assert b["args"]==[v for v,k in zip(a["args"],mask)if k];removed_edges+=mask.count(False)
  edge_pair(CFG.term(block["lines"][-1]),CFG.term(nb["lines"][-1]))
 assert removed_edges==32
 recovered=nh+"".join(OB[n]["header"]+"".join(NB[n]["lines"][:-1])+OB[n]["lines"][-1]for n in NB)+"end\n"
 assert recovered.encode()==old["definitions"][name]and M.CALL.findall(generated)==M.CALL.findall(old["definitions"][name])
 assert old["blocks"]==new["blocks"]and old["instructions"]==new["instructions"]
 scope=parse(get(ns,V["projection"]["scope"]));calls=[]
 for u,b,p in units:
  for n,body in p["definitions"].items():
   count=M.CALL.findall(body).count(name.encode())
   if count:calls.append(dict(owner=u["name"],function=n,count=count,whole=pin(body),ABI=repr(p["signatures"][n])))
 assert calls==scope["all_actual_helper_callers"]and len(calls)==2
 assert {r["function"]:r["count"]for r in calls}=={"conv2d_tracking_core_r46_v1":1,"conv_first_geometry":1}
 for n,e in V["wrappers"].items():
  assert old["definitions"][n]==new["definitions"][n]==get(ns,e)and pin(old["definitions"][n])=={k:scope["wrappers"][n][k]for k in("bytes","sha256")}
 assert scope["literal_modes"]=={"conv2d_tracking_core_r46_v1":0,"conv_first_geometry":1}
 oldus={u["name"]:(b,p)for u,b,p in oldunits};changed_units=[]
 for u,b,p in units:
  ob,op=oldus[u["name"]];assert p["imports"]==op["imports"]and p["exports"]==op["exports"]and p["signatures"]==op["signatures"]
  if b!=ob:changed_units.append(u["name"])
  if u["name"]!="scan3920v1_19":assert b==ob
 assert changed_units==["scan3920v1_19"]and summary["module_dependencies"]==oldsum["module_dependencies"]
 count=lambda us:sum(t.decode()in p["imports"]for u,b,p in us for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert count(oldunits)==count(units)==V["external_calls"]==24010
 assert {r:pin(read(T/r))for r in client}==E["parent14"]
 verify_history(ns,V)
 result={"status":"PASS_COMPLETE_SOURCE_INVERSE_AND_POST_MODE_FIXED_POINT","variant":variant,"source_files":82,"client_files":14,"functions":4375,"units":64,"external_calls":24010,"changed_functions":1,"new_helper_functions":0,"all4375_ABIs_and_owners_preserved":True,"all4374_other_functions63_units_unchanged":True,"all14limits_imports_exports_and_module_dependencies_preserved":True,"all14clients_unchanged":True,"whole_parent82_and14_inverse_exact":True,"all36_blocks_original_operations_and_conditions_preserved":True,"removed_dead_nonmode_parameters":11,"removed_edge_arguments":32,"previous_mode10_edges29_independently_verified_and_not_counted_again":True,"independent_complete_fixed_point_and_original_parameter_verifier_passed":True,"original_two_fixed_F32_callers_preserved":True,"all_original_failures_preserved":True,"behavior_qualified":False,"old_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--variant",choices=("conv-post-mode",),default="conv-post-mode");ap.add_argument("--parent-namespace");ap.add_argument("--pair-namespace");ap.add_argument("--ten-namespace");ap.add_argument("--base-namespace");ap.add_argument("--base-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute()
 assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"))
 parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 pair_ns=Path(a.pair_namespace).absolute()if a.pair_namespace else ns.parent/E["pair_parent"]["namespace"]
 ten_ns=Path(a.ten_namespace).absolute()if a.ten_namespace else ns.parent/E["ten_parent"]["namespace"]
 base_ns=Path(a.base_namespace).absolute()if a.base_namespace else ns.parent/E["base_parent"]["namespace"]
 inverse=parse(get(ns,E["rebuild_inverse"]));original=read(parent_ns/"rebuild.py",inverse["before"]);current=read(ns/"rebuild.py",inverse["after"]);work=original
 for e in inverse["edits"]:
  x=e["before"].encode();y=e["after"].encode();assert work.count(x)==1;work=work.replace(x,y,1)
 assert work==current
 for e in reversed(inverse["edits"]):
  x=e["before"].encode();y=e["after"].encode();assert work.count(y)==1;work=work.replace(y,x,1)
 assert work==original
 root.mkdir(parents=True,mode=0o700);P,source,client=parent(ns,parent_ns,pair_ns,ten_ns,base_ns,root,E,a.base_restored)
 assert set(E["variants"])=={"conv-post-mode"}
 C,proof=prepare_variant(ns,root,a.variant,E,source,client);result={a.variant:{"source":proof}}
 if a.build_native:result[a.variant]["cold"]=cold(ns,root,a.variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"LOCK.json",E["parent"]["namespace_lock"]);inventory(pair_ns,"LOCK.json",E["pair_parent"]["namespace_lock"]);inventory(ten_ns,"LOCK.json",E["ten_parent"]["namespace_lock"]);inventory(base_ns,"NAMESPACE.json",E["base_parent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else ""),"variants":result,"behavior_qualified":False,"old_behavior_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
