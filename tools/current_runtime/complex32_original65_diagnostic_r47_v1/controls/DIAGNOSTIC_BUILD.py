"""Fresh original65 build of the frozen C32 physical110; complete SOURCE acceptance remains separate."""
import ast,hashlib,json,os,stat,struct,sys,time,traceback,types,zlib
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
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert pin(index_raw)==dict(bytes=39940,sha256="91ab9dc37b394364203dfb93bfb13aa8af0e2dc51af9ffc9d5492a47dd1e3e24")
 parent_raw=read(q["parent_index"]);parent=parse(parent_raw)
 assert pin(parent_raw)==dict(bytes=44162,sha256="c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f")
 R=parse(read(q["component_report"]));H=parse(read(q["component_handoff"]))
 S=parse(read(q["structure_report"]));SH=parse(read(q["structure_handoff"]))
 assert R["status"]==H["status"]=="PASS_C32_PHYSICAL110_EXACT_BODY_LAYOUT_AND_ORIGINAL64_CHECKS_COMPONENT_ONLY"
 assert R["source_index"]==H["source_index"]==q["source_index"]and H["report"]==q["component_report"]
 assert S["status"]==SH["status"]=="PASS_C32_PHYSICAL110_ORIGINAL64_14_SSA2047_UNIQUE_DECLARATIONS_AND_ALL_CFGS_STRUCTURE_ONLY"
 assert S["component_index"]==q["source_index"]and S["component_report"]==q["component_report"]and SH["report"]==q["structure_report"]
 assert S["whole110_inverse_checked"]and S["all64_units"]==64 and len(S["original14limits"])==14
 assert S["counts"]==dict(functions=4461,blocks=44278,instructions=211465)and S["unit_function_instances"]==4489 and S["maximum_ssa_slot"]==2046
 assert S["compiler_executed"]is False and S["native_executed"]is False and S["semantic_models_executed"]is False and S["full_SOURCE_gate_executed"]is False
 assert S["original14limits"]==q["limits"]==parent["limits"]
 packed=read(H["full_source_inverse"]["compressed"]);raw=zlib.decompress(packed)
 assert pin(raw)==H["full_source_inverse"]["decoded"]and H["full_source_inverse"]==R["full_source_inverse"]
 inv=parse(raw);assert inv["before_index"]==parent and inv["after_index"]==I
 assert set(inv["groups"])=={"source82","client14","canonical_client14"}
 rows={};groups={};changed=[]
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(I[g])==set(parent[g])==set(inv["groups"][g]);groups[g]={};rows[g]={}
  for n,e in I[g].items():
   relative(n);r=inv["groups"][g][n];before=r["before_utf8"].encode();after=r["after_utf8"].encode();actual=read(e)
   assert pin(before)==r["before"]=={k:parent[g][n][k]for k in("bytes","sha256")}
   assert pin(after)==r["after"]=={k:e[k]for k in("bytes","sha256")}and actual==after
   groups[g][n]=actual;rows[g][n]=dict(e)
   if before!=after:changed.append(g+"/"+n)
 assert changed==inv["changed_members"]and len(changed)==12 and sum(n.startswith("source82/")for n in changed)==10
 assert sum(map(len,groups.values()))==110
 inverse_pin=dict(compressed=H["full_source_inverse"]["compressed"],decoded=pin(raw))
 del packed,raw,inv
 proof_packed=read(S["full_proof"]["compressed"]);proof_raw=zlib.decompress(proof_packed)
 assert pin(proof_raw)==S["full_proof"]["decoded"]and SH["full_proof"]==S["full_proof"]
 structure_proof_pin=dict(compressed=S["full_proof"]["compressed"],decoded=pin(proof_raw))
 del proof_packed,proof_raw
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";patches={}
 assert pin(source[runtime])==dict(bytes=15669215,sha256="1301fec9a0d0a73cc4b5cc2f95687d12a8c7aee41469e0f1f010646470a6027f")
 manifest=parse(source[mr]);assert len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],functions=4461,blocks=44278,instructions=211465)
 for g in("client14","canonical_client14"):
  for n,b in groups[g].items():
   if n.endswith(".py"):ast.parse(b)
 composition=put(O/"FROZEN_PHYSICAL110_READBACK.json",dict(schema="r47.complex32.frozen-physical110-readback.v1",source_index=q["source_index"],parent_index=q["parent_index"],component_report=q["component_report"],component_handoff=q["component_handoff"],structure_report=q["structure_report"],structure_handoff=q["structure_handoff"],full_inverse=inverse_pin,full_structure_proof=structure_proof_pin,all110_inputs_fully_read=True,changed_from_parent=changed,changed_files=12,unchanged_files=98,all28_clients_bound=True,changed_client_files=2,unchanged_client_files=26,original_index_external_calls_field=51904,all64_imported_call_occurrences=26467,full_SOURCE_admission=None,qualification=None))
 si=put(O/"DIAGNOSTIC_SOURCE_INDEX.json",dict(schema="r47.complex32.frozen-physical110-diagnostic-source-index.v1",original_index=q["source_index"],parent_index=q["parent_index"],composition=composition,**rows,functions=4461,blocks=44278,instructions=211465,external_calls=26467,unit_count=64,limits=parent["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None))
 builder_raw=source["tools/current_runtime/build.py"];assert pin(builder_raw)==q["builder"]
 builder_path=Path(rows["source82"]["tools/current_runtime/build.py"]["path"])
 M=types.ModuleType("unchanged_original_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LIMITS==parent["limits"]==q["limits"]and len(M.LIMITS)==14
 read(q["compiler"]);read(q["linker"])
 source_root=Path(rows["source82"][mr]["path"]).parent
 def bound(p,sha):
  n="tools/current_runtime/source/"+str(Path(p).relative_to(source_root));b=source[n];assert pin(b)["sha256"]==sha;return b
 checked_runtime,checked_units,checked_summary=M.check_sources(manifest,source_root,bound)
 assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4461
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44278,instructions=211465)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==26467
 del checked_runtime,checked_units
 result.update(source_index=si,composition=composition,all110_source_pins_verified=True,all14_limits_unchanged=True,all64_original_source_checks=True,all64_imported_call_occurrences=imported_calls)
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
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4461 and J["instructions"]==211465 and J["blocks"]==44278 and J["link_exit"]==0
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
report=dict(schema="r47.complex32-frozen110-original65-diagnostic-build.v1",status="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"if error is None else"FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD",**result,error=error,children=children,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
