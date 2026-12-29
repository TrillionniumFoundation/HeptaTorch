"""Fresh original65 build including canonical complex channels-last layouts; full SOURCE acceptance remains separate."""
import ast,hashlib,json,os,stat,struct,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
WATCH={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def relative(n):
 p=Path(n);assert str(p)==n and not p.is_absolute()and ".."not in p.parts;return p
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
stdin=sys.stdin.buffer.read();q=parse(stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",sys.orig_argv[-1].encode())
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert pin(index_raw)==dict(bytes=44162,sha256="c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f")
 assert I["status"]=="PASS_FP8_QUERY8106_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS"
 physical=parse(read(q["physical_inputs"]));groups={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(physical[g])==set(I[g]);groups[g]={}
  for n,e in physical[g].items():
   assert {k:e[k]for k in("bytes","sha256")}=={k:I[g][n][k]for k in("bytes","sha256")}
   groups[g][n]=read(e)
 assert sum(map(len,groups.values()))==110
 def inverse(control):
  before=read(control["before"]);after=read(control["after"]);iv=parse(read(control["inverse"]))
  assert before.decode()==iv["whole_before_utf8"]and after.decode()==iv["whole_after_utf8"]
  assert pin(before)==iv["before"]and pin(after)==iv["after"]
  forward=before
  for e in iv["edits"]:
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();assert forward.count(a)==1;forward=forward.replace(a,b,1)
  assert forward==after;back=after
  for e in reversed(iv["edits"]):
   a=e["after_utf8"].encode();b=e["before_utf8"].encode();assert back.count(a)==1;back=back.replace(a,b,1)
  assert back==before
  return before,after
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 assert [p["function"]for p in q["functions"]]==["cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor","normalization_cast_layout_valid_r46_v1"]
 original_runtime=source[runtime];original_manifest=source[mr];patches={runtime:original_runtime};total_extra=0;total_blocks=0;total_calls=0;function_evidence=[]
 for control in q["functions"]:
  before,after=inverse(control);unit=control["unit"]
  assert unit in source and b"fn "+control["function"].encode()+b"("in before
  assert after.count(b"block ")-before.count(b"block ")==control["block_delta"]
  assert after.count(b" = call(")-before.count(b" = call(")==control["call_delta"]
  assert after.count(b" = ")-before.count(b" = ")==control["instruction_delta"]
  total_extra+=control["instruction_delta"];total_blocks+=control["block_delta"];total_calls+=control["call_delta"]
  for n in(unit,runtime):
   previous=patches.get(n,source[n]);assert previous.count(before)==1
   current=previous.replace(before,after,1);assert current.count(after)==1 and current.replace(after,before,1)==previous
   patches[n]=current
  function_evidence.append(dict(function=control["function"],unit=unit,before=pin(before),after=pin(after),inverse=control["inverse"],instruction_delta=control["instruction_delta"],block_delta=control["block_delta"],call_delta=control["call_delta"]))
 assert total_extra==46 and total_blocks==3 and total_calls==4 and len(patches)==5
 manifest=parse(original_manifest);assert set(manifest)=={"schema","name","runtime","units"}and len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(original_runtime)["sha256"],functions=4460,blocks=44254,instructions=211151)
 for unit in set(patches)-{runtime}:
  name=Path(unit).stem;owner=[r for r in manifest["units"]if r["name"]==name];assert len(owner)==1
  assert owner[0]["sha256"]==pin(source[unit])["sha256"];owner[0]["sha256"]=pin(patches[unit])["sha256"]
 manifest["name"]+="-complex-export-copy-format-ingress-channels-layout-diagnostic-r47-v1"
 manifest["runtime"].update(sha256=pin(patches[runtime])["sha256"],blocks=44257,instructions=211197)
 patches[mr]=enc(manifest);client_patches={};client_evidence=[]
 assert [c["role"]for c in q["clients"]]==["canonical_client14","client14"]
 for control in q["clients"]:
  before,after=inverse(control);g=control["role"];name="heptatorch/_tensor.py"
  assert groups[g][name]==before;ast.parse(before);ast.parse(after);client_patches[g]=after
  client_evidence.append(dict(group=g,name=name,before=pin(before),after=pin(after),inverse=control["inverse"]))
 rows={};changed=[]
 for g,members in groups.items():
  rows[g]={}
  for n,b in members.items():
   actual=patches[n]if g=="source82"and n in patches else client_patches[g]if g in client_patches and n=="heptatorch/_tensor.py"else b
   rows[g][n]=put(O/"candidate"/g/relative(n),actual)
   if actual!=b:changed.append(dict(group=g,name=n,before=pin(b),after=pin(actual)))
 assert len(changed)==8 and sum(r["group"]=="source82"for r in changed)==6
 composition=put(O/"COMPOSITION.json",dict(schema="r47.complex-channels-layout-exact-composition.v1",original_index=q["source_index"],physical_inputs=q["physical_inputs"],functions=function_evidence,clients=client_evidence,changed=changed,all110_inputs_fully_read=True,unchanged_files=102,all28_clients_bound=True,unchanged_client_files=26,whole_function_replacements=10,complete_inverse_equal_original=True,new_functions=0,new_blocks=3,new_calls=4,new_instructions=46,qualification=None))
 put(O/"MANIFEST.before.json",original_manifest);put(O/"MANIFEST.after.json",patches[mr])
 for n in set(patches)-{runtime,mr}:
  put(O/("UNIT."+Path(n).stem+".before.hepta"),source[n]);put(O/("UNIT."+Path(n).stem+".after.hepta"),patches[n])
 si=put(O/"DIAGNOSTIC_SOURCE_INDEX.json",dict(schema="r47.complex-channels-layout-diagnostic-source-index.v1",original_index=q["source_index"],physical_inputs=q["physical_inputs"],composition=composition,**rows,functions=4460,blocks=44257,instructions=211197,external_calls=25249,unit_count=64,limits=I["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None))
 builder_raw=source["tools/current_runtime/build.py"];assert pin(builder_raw)==q["builder"]
 builder_path=Path(rows["source82"]["tools/current_runtime/build.py"]["path"])
 M=types.ModuleType("unchanged_original_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LIMITS==I["limits"]==q["limits"]
 read(q["compiler"]);read(q["linker"])
 def audit(event,args):
  if event=="subprocess.Popen":
   i=len(children);p=str(O/"cold"/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
   assert i<65 and args[0]==p and list(args[1])==[p]and args[3]=={"PATH":""}and str(args[2])==str(O/"cold")
   children.append(dict(executable=p,argv=list(args[1]),cwd=str(args[2]),env=args[3]))
  if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("unlisted build side effect")
 sys.addaudithook(audit)
 root=Path(rows["source82"][mr]["path"]).parent
 rc=M.main(["--manifest",str(root/"manifest.json"),"--source-root",str(root),"--compiler",q["compiler"]["path"],"--linker",q["linker"]["path"],"--output",str(O/"cold")]);assert rc==0
 bp=O/"cold"/"build.json";br=bp.read_bytes();J=parse(br)
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(children)==65 and len(J["units"])==J["units_planned"]==64
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4460 and J["instructions"]==211197 and J["blocks"]==44257 and J["link_exit"]==0
 assert all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0 for p in J["processes"])
 objects=[];products=[]
 for row,proc in zip(J["units"],J["processes"][:64]):
  name=row["name"];assert proc["name"]==name
  rel="tools/current_runtime/source/units/"+name+".hepta"
  src=patches.get(rel,source[rel]);assert pin(src)==dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"])and row["source_sha256"]==pin(src)["sha256"]
  assert(O/"cold"/(name+".hepta")).read_bytes()==src
  ob=(O/"cold"/(name+".o")).read_bytes();err=(O/"cold"/(name+".stderr")).read_bytes()
  assert pin(ob)==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])==dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"])
  assert pin(err)==dict(bytes=proc["stderr_bytes"],sha256=proc["stderr_sha256"])and not err
  assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62
  objects.append(ob);products.append(dict(name=name,source=pin(src),object=pin(ob),stderr=pin(err)))
 link=(O/"cold"/"link.request.bin").read_bytes();expected=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 assert link==expected and pin(link)==dict(bytes=J["processes"][-1]["input_bytes"],sha256=J["processes"][-1]["input_sha256"])
 native_path=O/"cold"/"heptatorch";nb=native_path.read_bytes();native=dict(path=str(native_path),**pin(nb))
 assert pin(nb)==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=J["processes"][-1]["stdout_bytes"],sha256=J["processes"][-1]["stdout_sha256"])
 assert len(nb)<=M.LIMITS["image_bytes"]and nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",nb,16)[0]==2
 assert not(O/"cold"/"link.stderr").read_bytes()
 for p,e in J["inputs"].items():read(dict(path=p,**e))
 for g,members in rows.items():
  for e in members.values():read(e)
 product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",dict(units=products,link_payload=pin(link),native=native,all65_original_records=J["processes"],children=children))
 result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=2,unchanged_client_files=26)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:
 error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r47.complex-channels-layout-original65-diagnostic-build.v1",status="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"if error is None else"FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD",**result,error=error,children=children,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
