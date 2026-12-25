import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore and verify ten F32 transparent CFG changes; cold build is opt-in."""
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
 inv=parse(read(P/"RESTORATION.json"))
 assert inv["bundle"]==E["parent"]["source_bundle"]and inv["count"]==E["parent"]["restored_files"]
 result=run(root,"verify-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"verify_source.py"),"--package",str(P),"--inverse-output",str(root/"parent-inverse9")])
 assert result["status"]=="PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES"and result["functions"]==4374 and result["external_calls"]==24053 and not result["native_or_Torch_executed"]
 I=parse(read(P/"SOURCE_INDEX.json"));Q=parse(read(P/"PACKAGE.json"))
 assert Q["native"]==E["parent"]["native"]and Q["cold_products"]==E["parent"]["products"]and Q["limits"]==E["limits"]
 source={r:read(P/e["path"],E["parent82"][r])for r,e in I["candidate"]["source"].items()}
 client={r:read(P/e["path"],E["parent14"][r])for r,e in I["candidate"]["client"].items()}
 assert len(source)==82 and len(client)==14 and set(source)==set(E["parent82"])and set(client)==set(E["parent14"])
 for name,e in E["toolchain"].items():read(P/e["path"],e)
 return P,source,client
def get(ns,e):
 safe(e["path"]);return read(ns/e["path"],e)
def arbitrary_prefix(T,before,after,effect):
 import itertools
 name=effect["target"];head,entry,blocks=T.parse(before,name);h2,e2,new=T.parse(after,name)
 assert head==h2 and entry==e2
 gp=effect["F32_gate"];gate=gp["gate"];required=gp["required_original_tensor_arguments"];rows=[];allprefix=set();comparisons={}
 for flags in itertools.product((False,True),repeat=len(required)):
  truth=dict(zip(required,flags));env={n:("argument",n)for n,t in blocks[entry]["params"]};node=entry;visited=[];calls=[]
  while node!=gate:
   assert node not in visited
   visited.append(node);allprefix.add(node)
   for line in blocks[node]["lines"][:-1]:
    dest,dtype,op,args,ann=T.operation(line);vals=[env[a]for a in args]
    if op=="const":env[dest]=("constant",json.loads(ann)["value"])
    elif op=="call":
     assert json.loads(ann)=={"function":"valid_f32"}and len(vals)==2 and vals[1][0]=="argument"and vals[1][1]in truth
     arg=vals[1][1];assert arg not in calls;calls.append(arg);env[dest]=("guard",arg)
    elif op in("compare.eq","compare.ne"):
     a,b=vals
     if a[0]=="guard"and b==("constant",0):equal=not truth[a[1]]
     elif b[0]=="guard"and a==("constant",0):equal=not truth[b[1]]
     elif a[0]==b[0]=="constant":equal=a[1]==b[1]
     else:raise AssertionError(("incomplete zero partition",name,node,line,vals))
     env[dest]=equal if op=="compare.eq"else not equal;comparisons[node+"::"+dest]=line
    else:raise AssertionError(("unexpected prefix operation",name,node,line))
   tr=T.term(blocks[node]["lines"][-1])
   if "return"in tr:node=None;break
   if "condition"in tr:
    assert type(env[tr["condition"]])is bool
    tr=tr["true"]if env[tr["condition"]]else tr["false"]
   vals=[env[a]for a in tr["args"]];node=tr["edge"];env=dict(zip((n for n,t in blocks[node]["params"]),vals))
  assert (node==gate)==all(flags)
  rows.append({"zero_nonzero_assignment":truth,"original_prefix_path":visited,"guard_calls_in_order":calls,"gate_reached":node==gate})
 assert sorted(allprefix)==gp["prefix_blocks"]
 for bn in allprefix:assert new[bn]==blocks[bn]
 return {"before":pin(before),"after":pin(after),"gate":gate,"required_arguments":required,"whole_zero_comparisons":comparisons,"rows":rows,"arbitrary_u64_guard_results_partitioned_only_by_zero":True,"no_numeric_memory_native_execution":True}
def verify_repair_history(ns,V):
 for key in("reader_repair","measurement_repair"):
  repair=parse(get(ns,V[key]));a=get(ns,repair["before"]);b=get(ns,repair["after"]);work=a
  for row in repair["edits"]:
   x=row["before"].encode();y=row["after"].encode();assert work.count(x)==1;work=work.replace(x,y,1)
  assert work==b
  for row in reversed(repair["edits"]):
   x=row["before"].encode();y=row["after"].encode();assert work.count(y)==1;work=work.replace(y,x,1)
  assert work==a
  compile(a,repair["before"]["path"],"exec");compile(b,repair["after"]["path"],"exec")
 hist=parse(get(ns,V["history"]));assert len(hist["records"])==6 and sum(r["exit_code"]!=0 for r in hist["records"])==2
 for r in hist["records"]:
  assert r["complete"]and r["durable"]and r["terminal"]
  for field in("public_stdout","public_stderr"):
   if field in r:get(ns,r[field])
 assert hist["no_original_failure_erased"]and not hist["behavior_qualified"]
def prepare_variant(ns,root,variant,E,before,client):
 assert variant=="ten-transparent-cfg"
 V=E["variants"][variant];C=root/variant/"source";T=root/variant/"client14";patch=parse(get(ns,V["patch"]));after=dict(before)
 assert set(patch)<=set(before)
 for rel,ops in patch.items():
  safe(rel)
  for op in ops:
   a=get(ns,op["before"]);b=get(ns,op["after"]);at=op["offset"]
   assert type(at)is int and 0<=at<=len(after[rel])and after[rel][at:at+len(a)]==a and a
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
 M=module(C/br,"fixed_ten_CFG_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 parent_root=root/variant/"inverse82"
 for rel,b in inverse.items():put(parent_root/safe(rel),b)
 oldraw,oldunits,oldsum=M.check_sources(parse(before[mr]),parent_root/prefix,read)
 raw,units,summary=M.check_sources(parse(after[mr]),C/prefix,read)
 old=M.parse_source(oldraw);new=M.parse_source(raw);assert oldraw==before[rr]and raw==after[rr]and old["functions"]==new["functions"]==V["functions"]==4374 and len(units)==64
 oldowners={n:e["name"]for e,b,p in oldunits if e["name"]not in M.SUPPORT for n in p["definitions"]}
 owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 assert oldowners==owners and old["signatures"]==new["signatures"]and set(new["definitions"])==set(old["definitions"])
 read(ns/V["transform"]["path"],V["transform"]);G=module(ns/V["transform"]["path"],"original_ten_CFG_transform")
 specs=parse(get(ns,V["specifications"]));assert len(specs)==10 and {s["name"]for s in specs}==set(V["changed"])
 effects={};prefixes={};removed_calls=0;pure=0;aliases=0;before_blocks=0;after_blocks=0
 originals={e["name"]:p for e,b,p in oldunits}
 for spec in specs:
  n=spec["name"];row=V["changed"][n];body=old["definitions"][n];assert body==get(ns,row["before"])
  projected,effect=G.apply(body,spec);assert projected==get(ns,row["after"])==new["definitions"][n]
  assert enc(effect)==get(ns,row["effect"]);effects[n]=effect
  scope=parse(get(ns,row["scope"]));assert scope["target"]==n and scope["owner"]==owners[n]==row["owner"]and scope["typed_ABI"]==repr(old["signatures"][n])
  assert scope["complete_before"]==pin(body)and scope["complete_after"]==pin(projected)and scope["gate_proof"]==effect["F32_gate"]
  actual={}
  for u,ub,up in oldunits:
   for cn,cb in up["definitions"].items():
    calls=M.CALL.findall(cb)
    if n.encode()in calls:actual[u["name"]+"::"+cn]={"function":pin(cb),"call_count":calls.count(n.encode()),"typed_ABI":repr(up["signatures"][cn])}
  assert actual==scope["all_actual_unit_callers"]
  for gn,e in scope["original_guard_helpers"].items():assert pin(old["definitions"][gn])==e and old["definitions"][gn]==new["definitions"][gn]==get(ns,V["guards"][gn])
  prefixes[n]=arbitrary_prefix(G,body,projected,effect)
  pure+=len(effect["pure_removed_blocks"]);aliases+=len(effect["duplicate_terminal_aliases"]);before_blocks+=effect["before_blocks"];after_blocks+=effect["after_blocks"]
  imported=originals[owners[n]]["imports"]
  removed_calls+=sum(t.decode()in imported for line in effect["shared_terminal_call_lines"]for t in M.CALL.findall(line.encode()))
 for n,b in old["definitions"].items():
  if n not in V["changed"]:assert new["definitions"][n]==b
 assert (pure,aliases,before_blocks,after_blocks,removed_calls)==(21,24,202,157,11)
 assert enc(prefixes)==get(ns,V["arbitrary_zero_nonzero_proofs"])
 assert not V["added"]and not V["removed_imports"]
 calls=0;changed_units=[];old_unit_bodies={e["name"]:b for e,b,p in oldunits}
 for e,b,p in units:
  prior=originals[e["name"]]
  assert p["imports"]==prior["imports"]and p["exports"]==prior["exports"]and p["signatures"]==prior["signatures"]
  if b!=old_unit_bodies[e["name"]]:changed_units.append(e["name"])
  calls+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 old_calls=sum(t.decode()in p["imports"]for u,ub,p in oldunits for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert old_calls==24053 and calls==V["external_calls"]==24042 and calls==old_calls-removed_calls
 assert sorted(changed_units)==V["changed_units"]and len(changed_units)==4 and summary["module_dependencies"]==oldsum["module_dependencies"]
 assert set(after)==set(before)and {r:pin(read(T/r))for r in client}==E["parent14"]
 verify_repair_history(ns,V)
 put(root/variant/"ARBITRARY_ZERO_NONZERO_PREFIX_PROOFS.json",enc(prefixes))
 result={"status":"PASS_COMPLETE_SOURCE_INVERSE_AND_WHOLE_EFFECT_PROOF","variant":variant,"source_files":82,"client_files":14,"functions":4374,"units":64,"external_calls":calls,"changed_functions":10,"changed_units":4,"all4374_old_ABIs_and_owners_preserved":True,"all4364_other_functions60_units_unchanged":True,"all14limits_imports_exports_and_module_dependencies_preserved":True,"all14clients_unchanged":True,"whole_parent82_inverse_exact":True,"ten_complete_effect_proofs_replayed":True,"all_ten_prefixes_arbitrary_u64_zero_nonzero":True,"whole_reader_and_measurement_function_repairs_verified":True,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_Torch_compiler_linker_executed":False}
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--variant",choices=("ten-transparent-cfg",),default="ten-transparent-cfg");ap.add_argument("--parent-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute();assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"));parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 root.mkdir(parents=True,mode=0o700);P,source,client=parent(ns,parent_ns,root,E,a.parent_restored)
 variants=[a.variant];assert set(E["variants"])=={"ten-transparent-cfg"};result={}
 for variant in variants:
  C,proof=prepare_variant(ns,root,variant,E,source,client);result[variant]={"source":proof}
  if a.build_native:result[variant]["cold"]=cold(ns,root,variant,E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 report={"status":"PASS_PORTABLE_SOURCE_ONLY"+("_AND_REQUESTED_COLD65"if a.build_native else ""),"variants":result,"behavior_qualified":False,"old3918_not_inherited":True,"cumulative_capacity_blocker_closed":False,"native_or_Torch_behavior_executed":False}
 put(root/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
