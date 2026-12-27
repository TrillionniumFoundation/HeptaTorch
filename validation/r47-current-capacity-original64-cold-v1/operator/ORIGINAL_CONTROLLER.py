import hashlib,json,os,stat,struct,sys,traceback,types,zlib
from pathlib import Path
raw_request=sys.stdin.buffer.read();q=json.loads(raw_request);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def obj(n,x):return put(n,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
def module(n,b,p):
 m=types.ModuleType(n);m.__file__=p;sys.modules[n]=m;exec(compile(b,p,"exec"),m.__dict__);return m
put("CONTROLLER.py",sys.orig_argv[-1].encode());put("REQUEST.raw.json",raw_request)
space=os.statvfs(O);assert space.f_bavail*space.f_frsize>500000000
children=[];R={"status":"CHECKING_COLD_INPUTS","native_executed":False,"Torch_executed":False,"compiler_executed":False}
try:
 BM=module("exact_cumulative_source_operator_binding",read(q["binding"]),q["binding"]["path"])
 verified=BM.source(read,q);I=verified["index"];source=verified["groups"]["source82"];M=verified["builder"];H=verified["handoff"]
 assert {k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==q["source_counts"]==verified["fact"]["counts"]
 assert H["source_index"]==q["source_index"]and I["schema"]=="r47.leaf.capacity.static-source-index.v1"
 MR="tools/current_runtime/source/manifest.json"
 R["complete_readonly_source_binding"]=obj("COMPLETE_READONLY_SOURCE_BINDING.json",verified["fact"])
 def audit(event,args):
  if event=="subprocess.Popen":
   i=len(children);p=str(O/"cold"/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
   assert i<65 and args[0]==p and list(args[1])==[p]and args[3]=={"PATH":""}and str(args[2])==str(O/"cold")
   children.append(dict(executable=p,argv=list(args[1]),cwd=str(args[2]),env=args[3]))
  if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("unexpected cold side effect")
 sys.addaudithook(audit)
 R.update(status="RUNNING_ORIGINAL64_COLD",source_index=q["source_index"],static_handoff=q["static_handoff"],all14limits=M.LIMITS,compiler_executed=True)
 root=Path(I["source82"][MR]["path"]).parent
 rc=M.main(["--manifest",str(root/"manifest.json"),"--source-root",str(root),"--compiler",q["compiler"]["path"],"--linker",q["linker"]["path"],"--output",str(O/"cold")]);assert rc==0
 bp=O/"cold"/"build.json";br=bp.read_bytes();J=json.loads(br)
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(children)==65 and len(J["units"])==J["units_planned"]==64
 assert J["limits"]==M.LIMITS and J["complete_core_bodies_matched"]==I["functions"]==q["source_counts"]["functions"] and J["link_exit"]==0
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0 for p in J["processes"])
 assert J["stack"]["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]
 products=[];objects=[];changed_objects=[]
 for row,proc in zip(J["units"],J["processes"][:64]):
  name=row["name"];assert proc["name"]==name
  src=source["tools/current_runtime/source/units/"+name+".hepta"]
  assert pin(src)=={"bytes":proc["input_bytes"],"sha256":proc["input_sha256"]}and row["source_sha256"]==pin(src)["sha256"]
  assert(O/"cold"/(name+".hepta")).read_bytes()==src
  ob=(O/"cold"/(name+".o")).read_bytes();err=(O/"cold"/(name+".stderr")).read_bytes()
  assert pin(ob)=={"bytes":row["object_bytes"],"sha256":row["object_sha256"]}=={"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]}
  assert pin(err)=={"bytes":proc["stderr_bytes"],"sha256":proc["stderr_sha256"]}and err==b""
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62
  objects.append(ob);products.append(dict(name=name,source=pin(src),object=pin(ob),stderr=pin(err)))
 assert verified["fact"]["changed_source_owners"]==q["changed_source_owners"]
 link=(O/"cold"/"link.request.bin").read_bytes();expected=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 assert link==expected and pin(link)=={"bytes":J["processes"][-1]["input_bytes"],"sha256":J["processes"][-1]["input_sha256"]}
 native_path=O/"cold"/"heptatorch";nb=native_path.read_bytes();native=dict(path=str(native_path),**pin(nb))
 assert pin(nb)=={"bytes":J["native_bytes"],"sha256":J["native_sha256"]}=={"bytes":J["processes"][-1]["stdout_bytes"],"sha256":J["processes"][-1]["stdout_sha256"]}
 assert len(nb)<=M.LIMITS["image_bytes"]
 assert (O/"cold"/"link.stderr").read_bytes()==b""and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",nb,16)[0]==2
 for p,e in J["inputs"].items():read(dict(path=p,**e))
 reread=obj("ORIGINAL65_PRODUCT_READBACK.json",dict(units=products,link_payload=pin(link),native=native,all65_original_records=J["processes"],children=children))
 R.update(status="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY",native=native,original65=dict(path=str(bp),**pin(br)),product_readback=reread,
  counts={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},changed_objects=None,unchanged_objects=None,historical_parent_object_comparison="not asserted: old822e build record is not in this portable relay",
  all65_original_child_records_preserved=True,all65_products_fully_reread=True,all_clients_unchanged=True)
except BaseException as e:R.update(status="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
R["children"]=children
for e in list(WATCH.values()):read(e)
R["watched_inputs"]=WATCH;rp=obj("REPORT.json",R)
hp=obj("HANDOFF.json",dict(status=R["status"],report=rp,native=R.get("native"),original65=R.get("original65"),
 source_index=q["source_index"],static_handoff=q["static_handoff"],static_authority=q["static_authority"],
 controller=dict(path=str(O/"CONTROLLER.py"),**pin(sys.orig_argv[-1].encode())),request=dict(path=str(O/"REQUEST.raw.json"),**pin(raw_request)),
 actual_native=None,full_SOURCE_admission=None))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,native=R.get("native"),error=R.get("error")),sort_keys=True))
raise SystemExit(0 if R["status"]=="PASS_CUMULATIVE_SOURCE_ORIGINAL64_COLD_BUILD_ONLY"else 1)
