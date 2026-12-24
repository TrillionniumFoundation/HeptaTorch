import base64,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(p):
 q=PurePosixPath(p)
 assert isinstance(p,str)and p and not q.is_absolute()and "\\"not in p and str(q)==p and all(x not in("",".","..")for x in q.parts),p
 return q
def read(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
  fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");a=tuple(getattr(st,k)for k in fields);b=f.read();assert a==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert a==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def put(p,b,mode):
 p=Path(p);assert mode in(0o600,0o644,0o700,0o755)
 p.parent.mkdir(parents=True,exist_ok=True);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode

import argparse,copy,subprocess,sys,types,struct,time
sys.dont_write_bytecode=True
def inventory(ns,name,expected=None):
 raw=read(ns/name,expected);lock=json.loads(raw);entries=lock["files"]
 assert {p.relative_to(ns).as_posix()for p in ns.rglob("*")if p.is_file()}==set(entries)|{name}
 assert not any(p.is_symlink()for p in ns.rglob("*"))
 for rel,e in entries.items():safe(rel);read(ns/rel,e);assert stat.S_IMODE((ns/rel).stat().st_mode)==e["mode"]
 return lock
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(read(path),str(path),"exec"),m.__dict__);return m
def run(stage,argv,root):
 p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=900)
 out=put(root/"processes"/(stage+".stdout"),p.stdout,0o600);err=put(root/"processes"/(stage+".stderr"),p.stderr,0o600)
 put(root/"processes"/(stage+".json"),enc({"argv":argv,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}),0o600)
 assert p.returncode==0 and not p.stderr,stage
 return json.loads(p.stdout)
def verify_inputs(root,C,E,ns,parent_ns):
 lock=inventory(ns,"LOCK.json");inventory(parent_ns,"PUBLIC_MANIFEST.json",lock["parent_manifest"])
 for rel,e in E["after82"].items():read(C/rel,e)
 for rel,e in E["client14"].items():read(root/"client14"/rel,e)
 for name,e in E["toolchain"].items():read(root/"parent-source/toolchain"/name,e)
def prepare(ns,parent_ns,root):
 if sys.flags.optimize:raise RuntimeError("assertions must remain enabled")
 assert not root.exists()and not any(p.is_symlink()for p in root.parents)
 lock=inventory(ns,"LOCK.json");inventory(parent_ns,"PUBLIC_MANIFEST.json",lock["parent_manifest"]);root.mkdir(parents=True)
 parent=root/"parent-source";restore=run("restore-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"restore_source.py"),"--output",str(parent)],root)
 assert restore["status"]=="PASS_EXACT_SOURCE_RESTORE"and restore["files"]==295 and restore["blobs"]==101
 pv=run("verify-parent",[sys.executable,"-I","-B","-S",str(parent_ns/"verify_source.py"),"--root",str(parent)],root)
 assert pv["status"]=="PASS_COMPLETE_PORTABLE_SOURCE_AND_WHOLE_DONOR_PROOFS"and not pv["native_or_Torch_executed"]
 E=json.loads(read(ns/"SOURCE_INDEX.json"));patch=json.loads(read(ns/"PATCH.json"));base=parent/"parent/basis";C=root/"source";client=root/"client14"
 before={r:read(base/r,e)for r,e in E["before82"].items()};assert len(before)==82
 after=dict(before)
 for rel,operations in patch.items():
  assert rel in before
  for op in operations:
   old=op["before"].encode();new=op["after"].encode();assert after[rel].count(old)==1;after[rel]=after[rel].replace(old,new,1)
 assert set(after)==set(E["after82"])and all(pin(b)==E["after82"][r]for r,b in after.items())
 inverse=dict(after)
 for rel,operations in patch.items():
  for op in reversed(operations):
   old=op["before"].encode();new=op["after"].encode();assert inverse[rel].count(new)==1;inverse[rel]=inverse[rel].replace(new,old,1)
 assert inverse==before
 for rel,b in after.items():put(C/rel,b,0o600)
 for rel,e in E["client14"].items():put(client/rel,read(parent/"parent/client14"/rel,e),0o600)
 M=module(base/"tools/current_runtime/build.py","fixed_alias_builder");assert M.LIMITS==E["limits"]and len(M.LIMITS)==14
 runtime="tools/current_runtime/source/runtime.hepta";manifest="tools/current_runtime/source/manifest.json";prefix="tools/current_runtime/source/"
 oldmf=json.loads(before[manifest]);mf=json.loads(after[manifest]);oldraw,oldunits,oldsummary=M.check_sources(oldmf,base/prefix,read);raw,units,summary=M.check_sources(mf,C/prefix,read)
 assert oldraw==before[runtime]and raw==after[runtime]
 old=M.parse_source(oldraw);current=M.parse_source(raw);assert old["functions"]==current["functions"]==4361 and len(units)==64
 G=module(ns/"TRANSFORM.py","complete_f32_alias_transform");required=set(G.ALIASES)|set(G.ALIASES.values());changes,added,proof=G.alias_transform({n:old["definitions"][n]for n in required})
 assert not added and enc(proof)==read(ns/"PROOF.json")and set(current["definitions"])==set(old["definitions"])
 for name,body in old["definitions"].items():assert current["definitions"][name]==changes.get(name,body)and current["signatures"][name]==old["signatures"][name]
 owners={n:e["name"]for e,b,p in oldunits if e["name"]not in M.SUPPORT for n in p["definitions"]};newowners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]};assert owners==newowners
 originals={e["name"]:(e,b,p)for e,b,p in oldunits};calls=0
 for e,b,p in units:
  name=e["name"];oe,ob,op=originals[name]
  assert p["exports"]==op["exports"]and all(p["signatures"][n]==s for n,s in op["signatures"].items())
  assert set(p["imports"])==set(op["imports"])|({"opt_in_round_f32_word"}if name=="scan3920v1_11"else set())
  if name not in("scan3920v1_11","scan3920v1_15"):assert b==ob
  calls+=sum(sum(t.decode()in p["imports"]for t in M.CALL.findall(body))for body in p["definitions"].values())
 assert calls==24046 and summary["module_dependencies"]==oldsummary["module_dependencies"]
 assert set(mf)==set(oldmf)and all(mf[k]==v for k,v in oldmf.items()if k not in("name","runtime","units"))
 assert len(mf["units"])==len(oldmf["units"])==64
 for a,b in zip(mf["units"],oldmf["units"]):assert {k:v for k,v in a.items()if k!="sha256"}=={k:v for k,v in b.items()if k!="sha256"}
 im=copy.deepcopy(mf)
 for k in("name","runtime","units"):im[k]=oldmf[k]
 assert enc(im)==before[manifest]
 result={"status":"PASS_THREE_NAME_ONLY_ALIASES_COMPLETE_SOURCE_INVERSE","functions":4361,"units":64,"external_calls":24046,"complete82_parent_inverse":True,"client14_unchanged":True,"all4361_ABIs_owners_preserved":True,"all14limits_and_module_edges_preserved":True,"whole_three_function_proof_replayed":True,"behavior_qualified":False,"native_or_Torch_executed":False}
 put(root/"SOURCE_VERIFICATION.json",enc(result),0o600);verify_inputs(root,C,E,ns,parent_ns)
 return C,result,E

def rebuild(ns,parent_ns,root):
 ns=Path(ns).resolve();parent_ns=Path(parent_ns).resolve();root=Path(root).resolve()
 C,source_proof,E=prepare(ns,parent_ns,root);e=E;kind="round-sign-alias";tools=root/"parent-source/toolchain";output=root/"cold"
 args=[sys.executable,"-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",str(tools/"stack-module-compiler"),"--linker",str(tools/"stack-linker-session"),"--output",str(output)]
 start=time.monotonic();p=subprocess.run(args,capture_output=True,env={"PATH":""},timeout=600)
 put(output/"portable-build.stdout",p.stdout,0o600);put(output/"portable-build.stderr",p.stderr,0o600)
 b=json.loads(read(output/"build.json"));assert p.returncode==0 and not p.stderr and b["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert b["limits"]==E["limits"]and b["functions"]==e["functions"]and b["complete_core_bodies_matched"]==e["functions"]and not b["objects_reused"]
 assert len(b["units"])==64 and len(b["processes"])==65
 mf=json.loads(read(C/"tools/current_runtime/source/manifest.json"));units={u["name"]:u for u in mf["units"]};records={v["name"]:v for v in b["processes"]};objects=[];relocations=0;products={}
 for u in b["units"]:
  n=u["name"];data=read(output/(n+".o"),e["products"][n+".o"]);src=read(C/"tools/current_runtime/source"/units[n]["path"])
  assert read(output/(n+".hepta"))==src and read(output/(n+".stderr"))==b"";r=records[n]
  assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
  assert r["input_bytes"]==len(src)and r["input_sha256"]==pin(src)["sha256"]and r["stdout_bytes"]==len(data)and r["stdout_sha256"]==pin(data)["sha256"]
  assert {"bytes":u["object_bytes"],"sha256":u["object_sha256"]}==pin(data)
  shoff=struct.unpack_from("<Q",data,40)[0];stride,count=struct.unpack_from("<HH",data,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",data,shoff+i*stride)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relocations+=h[5]//24
  objects.append(data);products[n+".o"]=pin(data)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 assert read(output/"link.request.bin")==request
 native=read(output/"heptatorch",e["native"]);assert pin(native)==e["products"]["heptatorch"]=={"bytes":b["native_bytes"],"sha256":b["native_sha256"]}
 r=records["link"];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(output/"link.stderr")==b""
 assert r["input_bytes"]==len(request)and r["input_sha256"]==pin(request)["sha256"]and r["stdout_bytes"]==len(native)and r["stdout_sha256"]==pin(native)["sha256"]
 assert relocations==e["external_calls"]
 products["heptatorch"]=pin(native);assert products==e["products"]
 for n in("runtime.hepta","manifest.json"):assert read(output/n)==read(C/"tools/current_runtime/source"/n)
 for n,pinned in E["toolchain"].items():assert read(tools/n,pinned)==read(output/"toolchain"/n,pinned)
 verify_inputs(root,C,E,ns,parent_ns)
 result={"status":"PASS_EXACT_COLD65_REBUILD_ONLY","component":kind,"source_proof":source_proof,"functions":e["functions"],"units":64,"products":products,"external_calls":relocations,"native":pin(native),"image_headroom":E["limits"]["image_bytes"]-len(native),"all65_products_equal_original":True,"complete_link_request":pin(request),"seconds":time.monotonic()-start,"native_or_Torch_executed":False,"behavior_qualified":False,"full_pytorch_rewrite_complete":False}
 put(output/"PORTABLE_REBUILD_REPORT.json",enc(result),0o600);return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--parent-namespace");a=p.parse_args();ns=Path(__file__).resolve().parent
 parent=Path(a.parent_namespace).resolve()if a.parent_namespace else ns.parent/"ordinary_f32_capacity_forward_clone_r46_v1"
 r=rebuild(ns,parent,a.output);print(json.dumps({k:v for k,v in r.items()if k not in("products","source_proof")},sort_keys=True))
