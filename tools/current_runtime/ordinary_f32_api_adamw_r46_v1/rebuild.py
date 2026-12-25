import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Restore the qualified AdamW source increment and verify exact parent inverses."""
import argparse,collections,copy,hashlib,json,lzma,os,re,stat,struct,subprocess,types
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
def typed_whole(M,raw,body):
 parsed=M.parse_source(raw);sig=parsed["signatures"];head,tail=body.decode().split("\nblock ",1);assert tail.endswith("end\n");tail="block "+tail[:-4]
 blocks={re.match(r"block (\w+)\(",x)[1]:x for x in re.split(r"(?=^block )",tail,flags=re.M)if x}
 ps={n:[tuple(x.split(":"))for x in re.fullmatch(r"block \w+\(([^)]*)\)",b.splitlines()[0])[1].split(",")if x]for n,b in blocks.items()}
 entry=re.search(r"entry\((\w+)\)",head)[1];assert entry in ps
 edges={};calls=[]
 for n,b in blocks.items():
  ts=dict(ps[n]);lines=b.splitlines();assert lines[-1].strip().startswith(("jump ","branch ","ret(")),n
  for line in lines[1:-1]:
   a=re.fullmatch(r'  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?',line);assert a,(n,line)
   dst,ty,op,args,attrs=a.groups();aa=args.split(",")if args else[];assert dst not in ts and all(v in ts for v in aa),(n,line)
   if op=="call":
    target=json.loads(attrs)["function"];p,r,e=sig[target];assert tuple(ts[v].encode()for v in aa)==p and r==(ty.encode(),),(n,target);calls.append((n,target,aa))
   ts[dst]=ty
  t=lines[-1].strip();ed=[]
  if t.startswith("ret("):assert tuple(ts[v].encode()for v in t[4:-1].split(",")if v)==sig["reduce"][1]
  else:
   if t.startswith("branch "):assert ts[t.split()[1]]=="bool"
   for target,aa in re.findall(r"(\w+)\(([^()]*)\)",t):
    aa=aa.split(",")if aa else[];assert target in ps and [ts[v]for v in aa]==[v[1]for v in ps[target]],(n,target);ed.append(target)
  edges[n]=ed
 predecessors={n:set()for n in blocks}
 for n,dsts in edges.items():
  for dst in dsts:predecessors[dst].add(n)
 reach={entry}
 while True:
  nxt=reach|{dst for n in reach for dst in edges[n]}
  if nxt==reach:break
  reach=nxt
 dom={n:({entry}if n==entry else set(reach))for n in reach}
 while True:
  old=copy.deepcopy(dom)
  for n in reach-{entry}:dom[n]={n}|set.intersection(*(dom[p]for p in predecessors[n]&reach))
  if old==dom:break
 assert {"sum_legacy","b2","r43_f32_refresh_mode","b4","b6","sum32_scalar_rank","sum32_scalar_layout"}<=dom["sum32_scalar_calculate"]
 return dict(blocks=len(blocks),entry=entry,calculate_dominators=sorted(dom["sum32_scalar_calculate"]),complete_local_SSA_and_edge_types=True,all_calls_typed_against_runtime=True)

def inflate(ns,e):
 raw=get(ns,e["stored"]);data=lzma.decompress(raw)
 assert pin(data)==e["content"]
 return data
def materialize(ns,view,base,which):
 out={}
 for rel,e in view[which].items():
  safe(rel)
  b=base[rel]if e["base"]else inflate(ns,e["blob"])
  assert pin(b)==e["content"];out[rel]=b
 assert set(out)==set(base)
 return out
def sources(ns,root,E,before,clients):
 V=E["current"];views={};R="tools/current_runtime/source/runtime.hepta";MF="tools/current_runtime/source/manifest.json";BR="tools/current_runtime/build.py";UP="tools/current_runtime/source/"
 for label,v in E["views"].items():
  src=materialize(ns,v,before,"source");cl=materialize(ns,v,clients,"client");views[label]=(src,cl)
  for rel,b in src.items():put(root/label/"source"/safe(rel),b)
  for rel,b in cl.items():compile(b,rel,"exec");put(root/label/"client14"/safe(rel),b)
 after,ac=views["candidate"];common,cc=views["common"];su,sc=views["sum"];ca,capc=views["capacity"]
 assert common==before and cc==clients and capc==clients and ac==sc
 append=get(ns,E["adamw_append"]);cn="heptatorch/optim.py";assert len(append)==934
 assert set(ac)==set(clients)and ac[cn]==clients[cn]+append and all(ac[n]==clients[n]for n in clients if n!=cn)
 M=module(root/"candidate/source"/BR,"adamw_fixed_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 parsed={};unitsets={};summaries={}
 for label,(src,cl)in views.items():
  raw,units,summary=M.check_sources(parse(src[MF]),root/label/"source"/UP,read)
  assert raw==src[R];parsed[label]=M.parse_source(raw);unitsets[label]=units;summaries[label]=summary
 old=parsed["common"];new=parsed["candidate"];assert len(old["definitions"])==4374 and len(new["definitions"])==4375
 oldowners={n:u["name"]for u,b,p in unitsets["common"]if u["name"]not in M.SUPPORT for n in p["definitions"]}
 owners={n:u["name"]for u,b,p in unitsets["candidate"]if u["name"]not in M.SUPPORT for n in p["definitions"]}
 changes={}
 for n,e in E["changed"].items():
  b=get(ns,e["before"]);a=get(ns,e["after"]);assert b==old["definitions"][n]and a==new["definitions"][n]and owners[n]==oldowners[n]==e["owner"];changes[n]=a
 added={}
 for n,e in E["added"].items():added[n]=get(ns,e["definition"]);assert added[n]==new["definitions"][n]and owners[n]==e["owner"]
 assert set(added)=={"capacity_f32_pointwise_forward_r46_v1"}and set(changes)==set(E["forward_names"])|{"reduce"}
 assert set(new["definitions"])==set(old["definitions"])|set(added)
 for n,b in old["definitions"].items():assert new["definitions"][n]==changes.get(n,b)and new["signatures"][n]==old["signatures"][n]and owners[n]==oldowners[n]
 assert summaries["candidate"]["module_dependencies"]==summaries["common"]["module_dependencies"]
 external=sum(sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))for u,b,p in unitsets["candidate"]);assert external==24021==V["external_calls"]
 oldum={u["name"]:(u,b,p)for u,b,p in unitsets["common"]};newum={u["name"]:(u,b,p)for u,b,p in unitsets["candidate"]}
 assert set(oldum)==set(newum)and len(oldum)==64
 for n,(u,b,p)in oldum.items():
  nu,nb,np=newum[n];removed=set(p["imports"])-set(np["imports"]);add=set(np["imports"])-set(p["imports"])
  assert removed==set(E["removed_imports"].get(n,[]))and add==set(E["added_imports"].get(n,[]))
  for t in set(p["imports"])&set(np["imports"]):assert p["signatures"][t]==np["signatures"][t]
  if n not in("scan3920v1_19","silu_inplace_f32_forward_v1"):assert b==nb
  for t in removed:assert not any(t.encode()in M.CALL.findall(z)for z in p["definitions"].values())
 T=module(ns/E["forward_transform"]["path"],"adamw_forward_effects");get(ns,E["forward_transform"])
 bodies={n:old["definitions"][n].decode()for n in E["forward_names"]}
 helper,wrappers,proof=T.transform_shared(bodies)
 assert helper.encode()==added["capacity_f32_pointwise_forward_r46_v1"]and {n:b.encode()for n,b in wrappers.items()}=={n:changes[n]for n in E["forward_names"]}
 assert enc(proof)==get(ns,E["forward_effect_proof"])
 scope=parse(get(ns,E["forward_scope"]));assert scope["all_unique_real_callers_verified"]and scope["complete_valid_F32_gates"]and set(scope["functions"])==set(E["forward_names"])
 for n,row in scope["functions"].items():
  actual=sorted(k for k,body in old["definitions"].items()if n.encode()in M.CALL.findall(body))
  assert actual==row["actual_callers"]and len(actual)==1 and get(ns,row["complete_gate"])==old["definitions"][actual[0]]==new["definitions"][actual[0]]
  assert get(ns,row["function"])==old["definitions"][n]and owners[n]==row["owner"]
 b0=get(ns,E["sum_block_before"]);b1=get(ns,E["sum_block_after"]);oldred=old["definitions"]["reduce"];newred=new["definitions"]["reduce"]
 assert oldred.count(b0)==1 and oldred.replace(b0,b1,1)==newred and newred.replace(b1,b0,1)==oldred
 assert typed_whole(M,after[R],newred)==E["reduce_typed_control_proof"]
 callers=sorted(n for n,b in old["definitions"].items()if b'"function":"reduce"'in b)
 assert callers==E["reduce_callers"]
 for n,e in E["unchanged_helpers"].items():assert get(ns,e)==old["definitions"][n]==new["definitions"][n]
 for n,e in E["reduce_caller_bodies"].items():assert get(ns,e)==old["definitions"][n]==new["definitions"][n]
 assert E["sum_scope"]=={"count_exclusive_max":8,"dense":"whole existing is_dense == 1","dtype":"existing valid_f32 success","final_positive_zero_add":True,"lane":0,"level_step":16,"operation":7,"rank_max":4,"rows":"count // 4","width":1}
 suunit=UP+"units/scan3920v1_19.hepta";fwunit=UP+"units/silu_inplace_f32_forward_v1.hepta"
 inv=dict(after)
 for n in E["forward_names"]:
  a=changes[n];b=old["definitions"][n];assert inv[R].count(a)==1;inv[R]=inv[R].replace(a,b,1)
 helper=next(iter(added.values()));assert inv[R].endswith(helper);inv[R]=inv[R][:-len(helper)]
 inv[fwunit]=common[fwunit];inv[MF]=su[MF];assert inv==su
 invca=dict(after);assert invca[R].count(newred)==1;invca[R]=invca[R].replace(newred,oldred,1)
 imports=get(ns,E["sum_imports"]);assert invca[suunit].count(newred)==1 and invca[suunit].count(imports)==1
 invca[suunit]=invca[suunit].replace(newred,oldred,1).replace(imports,b"",1);invca[MF]=ca[MF];assert invca==ca
 invco=dict(inv);invco[R]=invco[R].replace(newred,oldred,1);invco[suunit]=invca[suunit];invco[MF]=common[MF];assert invco==common
 assert ac[cn][:-len(append)]==cc[cn]==capc[cn]and sc==ac
 proof={"status":"PASS_COMPLETE_ADAMW_SOURCE_AND_THREE_PARENT82_CLIENT14_INVERSES","functions":4375,"old_functions":4374,"source_files":82,"client_files":14,"units":64,"external_calls":external,"changed_whole_functions":sorted(changes),"new_function":sorted(added),"all_old_ABI_owners_preserved":True,"other4367_old_bodies_unchanged":True,"other62_units_unchanged":True,"all14_limits_unchanged":True,"sum_typed_CFG":E["reduce_typed_control_proof"],"sum_scope":E["sum_scope"],"forward_complete_effect_proof_recomputed":True,"three_complete_parent_source_and_client_inverses":True,"client_change_only_934_byte_AdamW_append":True,"native_or_Torch_executed":False}
 put(root/"SOURCE_VERIFICATION.json",enc(proof));return root/"candidate/source",proof
def cold(ns,root,variant,E,P,C):
 V=E["current"];O=root/variant/"cold"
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
 result={"status":"PASS_EXACT_ALL65_COLD_PRODUCTS_ONLY","variant":variant,"functions":V["functions"],"external_calls":relocations,"native":pin(native),"products":65,"native_or_Torch_behavior_executed":False,"behavior_qualified":False,"full_pytorch_rewrite_complete":False}
 put(root/variant/"COLD_VERIFICATION.json",enc(result));return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);ap.add_argument("--parent-namespace");ap.add_argument("--parent-restored");ap.add_argument("--build-native",action="store_true");a=ap.parse_args()
 ns=Path(__file__).absolute().parent;root=Path(a.output).absolute();assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 inventory(ns,"LOCK.json");E=parse(read(ns/"SOURCE_INDEX.json"));parent_ns=Path(a.parent_namespace).absolute()if a.parent_namespace else ns.parent/E["parent"]["namespace"]
 root.mkdir(parents=True,mode=0o700);P,before,client=parent(ns,parent_ns,root,E,a.parent_restored)
 C,proof=sources(ns,root,E,before,client);result={"source":proof}
 if a.build_native:result["cold"]=cold(ns,root,"candidate",E,P,C)
 inventory(ns,"LOCK.json");inventory(parent_ns,"NAMESPACE.json",E["parent"]["namespace_lock"])
 result.update(status="PASS_PORTABLE_ADAMW_SOURCE"+("_AND_COLD65"if a.build_native else ""),native_or_Torch_behavior_executed=False,records_recomparison_is_not_new_behavior_execution=True,full_pytorch_rewrite_complete=False)
 put(root/"REPORT.json",enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
