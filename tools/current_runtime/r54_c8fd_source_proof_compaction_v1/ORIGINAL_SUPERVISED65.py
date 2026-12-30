"""Fresh original65 supervised build of the complete c8fd canonical110; SOURCE admission remains separate."""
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
stdin=sys.stdin.buffer.read();q=parse(stdin)
assert q["ready"]is True and q["schema"]=="r54.c8fd.canonical110.supervised-original65-request.v1"
assert q["resource"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)
assert q["full_SOURCE_admission"]is None and q["qualification"]is None
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 original_controller=read(q["original_controller"]);adapt=parse(read(q["controller_adaptation"]))
 assert pin(original_controller)==dict(bytes=19396,sha256="fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b")
 controller_raw=read(q["controller"]);assert controller_raw==Path(__file__).read_bytes()
 assert adapt["schema"]=="r54.c8fd.supervised65.whole-controller-adaptation.v1"and adapt["before"]==pin(original_controller)and adapt["after"]==pin(controller_raw)
 transformed=original_controller
 for edit in adapt["edits"]:
  a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert transformed.count(a)==1 and pin(transformed)==edit["input"];transformed=transformed.replace(a,b,1);assert pin(transformed)==edit["output"]
 assert transformed==controller_raw
 for edit in reversed(adapt["edits"]):
  a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert transformed.count(b)==1 and pin(transformed)==edit["output"];transformed=transformed.replace(b,a,1);assert pin(transformed)==edit["input"]
 assert transformed==original_controller
 binding_raw=read(q["source_binding"]);assert pin(binding_raw)==dict(bytes=25720,sha256="9f0d21d07b5bee403aca41de0d3fe131f5036a71b93ce765b213955c86796223")
 hd=adapt["source_binding_derivation"];hb=hd["original_utf8"].encode("utf-8")
 assert pin(hb)==hd["before"]==dict(bytes=17744,sha256="8f04dc5a57905660972ae334efd666e0aa8fefb867987cff9e2dff2e75533dee")and pin(binding_raw)==hd["after"]
 hv=hb
 for e in hd["edits"]:
  x,y=e["before_utf8"].encode("utf-8"),e["after_utf8"].encode("utf-8");assert hv.count(x)==1 and pin(hv)==e["input"];hv=hv.replace(x,y,1);assert pin(hv)==e["output"]
 assert hv==binding_raw and binding_raw[:len(hb)]==hb
 for e in reversed(hd["edits"]):
  x,y=e["before_utf8"].encode("utf-8"),e["after_utf8"].encode("utf-8");assert hv.count(y)==1 and pin(hv)==e["output"];hv=hv.replace(y,x,1);assert pin(hv)==e["input"]
 assert hv==hb
 SB=types.ModuleType("current_canonical110_binding");SB.__file__=q["source_binding"]["path"];exec(compile(binding_raw,SB.__file__,"exec"),SB.__dict__)
 codec_controls=SB.evidence_codec_controls()
 P=SB.verify(read,q)
 I=P["index"];parent=P["origin"];rows=P["rows"];groups=P["groups"];source=groups["source82"]
 runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";manifest=P["manifest"];patches={}
 si=q["source_index"];composition=q["complete_input_readback"]
 put(O/"CANONICAL_SOURCE_INDEX.original.json",read(si));put(O/"ORIGIN_SOURCE_INDEX.original.json",read(q["origin_index"]))
 put(O/"MEMBER_PATH_MAP.original.json",read(q["member_path_map"]))
 builder_raw=source["tools/current_runtime/build.py"];assert pin(builder_raw)==q["builder"]
 builder_path=Path(rows["source82"]["tools/current_runtime/build.py"]["path"])
 M=types.ModuleType("unchanged_original_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LIMITS==parent["limits"]==q["limits"]and len(M.LIMITS)==14
 read(q["compiler"]);read(q["linker"])
 source_root=Path(rows["source82"][mr]["path"]).parent
 def bound(p,sha):
  n="tools/current_runtime/source/"+str(Path(p).relative_to(source_root));b=source[n];assert pin(b)["sha256"]==sha;return b
 checked_runtime,checked_units,checked_summary=M.check_sources(manifest,source_root,bound)
 assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4470
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4470,blocks=44361,instructions=211340)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==I["external_calls"]==q["expected_source_counts"]["external_calls"]==26478
 source_relation=SB.parsed_relation(M,P,checked_runtime,checked_units,checked_summary);source_relation_raw=SB.encode_evidence(source_relation);source_relation_packed=zlib.compress(source_relation_raw,9)
 assert zlib.decompress(source_relation_packed)==source_relation_raw
 source_relation_entry=dict(compressed=put(O/"COMPLETE110_SOURCE_RELATION.json.zlib",source_relation_packed),decoded=pin(source_relation_raw))
 result.update(complete_source_relation=source_relation_entry,source_relation_encoding=SB.EVIDENCE_SCHEMA,evidence_encoding_controls=codec_controls,source_binding=q["source_binding"],current_endpoint=dict(source_index=si,original_index=q["origin_index"],member_path_map=q["member_path_map"]),original_candidate_index=q["original_source_index"],current_counts=q["expected_source_counts"])
 del checked_runtime,checked_units,P,source_relation,source_relation_raw,source_relation_packed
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
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4470 and J["instructions"]==211340 and J["blocks"]==44361 and J["link_exit"]==0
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
 assert pin(nb)==q["expected_native"],"new supervised cold must reproduce the full a49 image bytes"
 recorded_relations=[]
 assert len(q["recorded_cold"])==2
 for recorded in q["recorded_cold"]:
  old_build_raw=read(recorded["build"]);old_build=parse(old_build_raw);old_process=parse(read(recorded["process"]));old_custody=parse(read(recorded["custody"]))
  old_root=Path(recorded["build"]["path"]).parent;old_output=old_root.parent
  assert old_build["status"]=="PASS_NATIVE_BUILD_ONLY"and old_build["all_inputs_unchanged"]is True and old_build["objects_reused"]is False and old_build["limits"]==q["limits"]
  assert old_build["units_planned"]==64 and len(old_build["units"])==64 and len(old_build["processes"])==65 and old_build["units"]==J["units"]and old_build["stack"]==J["stack"]
  assert old_process["schema"]=="heptatorch.unified-r54.exact-cold.v1"and old_process["status"]=="PASS_MODULE80_R54_ORIGINAL_COLD_ONLY"
  assert old_process["build"]==pin(old_build_raw)and old_process["source_index"]=={k:q["original_source_index"][k]for k in("bytes","sha256")}
  assert old_process["all65_complete"]is True and old_process["all_inputs_unchanged"]is True and old_process["objects_reused"]is False and old_process["native_executed"]is False
  assert old_process["inputs_before"]==old_process["inputs_after"]and len(old_process["inputs_before"])==115 and len(old_build["inputs"])==70
  assert old_process["original_tool_wall_seconds"]==120 and old_process["controller_wall_seconds"]==900 and old_process["outer_timeout_seconds"]==1100 and old_process["outer_memory_max_bytes"]==4294967296
  assert old_process["exit_code"]==0 and old_process["timed_out"]is False and old_process["stdout_EOF"]is True and old_process["stderr_EOF"]is True
  for path,value in old_process["inputs_before"].items():read(dict(path=path,**value))
  for path,value in old_build["inputs"].items():read(dict(path=path,**value))
  assert old_custody["all_inputs_unchanged"]is True and old_custody["objects_reused"]is False and old_custody["native_executed"]is False and old_custody["source_index"]==old_process["source_index"]and len(old_custody["files"])==205
  for name,value in old_custody["files"].items():read(dict(path=str(old_output/relative(name)),**value))
  assert old_custody["files"]["native/build.json"]==pin(old_build_raw)and old_custody["files"]["COLD_PROCESS.json"]=={k:recorded["process"][k]for k in("bytes","sha256")}
  assert old_custody["files"]["native/heptatorch"]==q["expected_native"]==old_process["native"]=={k:recorded["native"][k]for k in("bytes","sha256")}
  old_native=read(recorded["native"]);assert old_native==nb
  pairs=[]
  for number,(old_unit,new_unit,old_tool,new_tool)in enumerate(zip(old_build["units"],J["units"],old_build["processes"][:64],J["processes"][:64])):
   assert old_unit==new_unit and old_tool["name"]==new_tool["name"]==old_unit["name"]
   assert old_tool["started"]is True and old_tool["exit_code"]==0 and old_tool["stdout_EOF"]is True and old_tool["stderr_EOF"]is True and not old_tool.get("timed_out",False)and old_tool["stderr_bytes"]==0
   assert {k:old_tool[k]for k in("input_bytes","input_sha256","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256")}=={k:new_tool[k]for k in("input_bytes","input_sha256","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256")}
   old_object=dict(path=str(old_root/(old_unit["name"]+".o")),bytes=old_unit["object_bytes"],sha256=old_unit["object_sha256"])
   assert read(old_object)==objects[number];pairs.append(dict(name=old_unit["name"],previous_object=old_object,new_object=dict(path=str(O/"cold"/(old_unit["name"]+".o")),**pin(objects[number])),whole_bytes_equal=True))
  old_link=old_build["processes"][-1];assert old_link["name"]=="link"and old_link["started"]is True and old_link["exit_code"]==0 and old_link["stdout_EOF"]is True and old_link["stderr_EOF"]is True and not old_link.get("timed_out",False)and old_link["stderr_bytes"]==0
  assert read(dict(path=str(old_root/"link.request.bin"),bytes=old_link["input_bytes"],sha256=old_link["input_sha256"]))==link
  assert old_link["stdout_bytes"]==len(nb)and old_link["stdout_sha256"]==pin(nb)["sha256"]
  recorded_relations.append(dict(original_build=recorded["build"],original_process=recorded["process"],original_custody=recorded["custody"],original_native=recorded["native"],new_native=native,whole_native_bytes_equal=True,all64_object_bytes_equal=True,complete64_object_pairs=pairs,all65_recorded_terminals_checked=True,all70_original_build_inputs_read=True,all115_before_after_inputs_read=True,all205_custody_members_read=True,whole_link_request_bytes_equal=True,previous_child_environment_observations_invented=False))
 assert q["recorded_cold"][0]["build"]["path"]!=q["recorded_cold"][1]["build"]["path"]
 recorded_entry=put(O/"COMPLETE_TWO_PRIOR_COLD_TO_SUPERVISED_RELATION.json",recorded_relations)
 result.update(previous_cold_full_byte_relation=recorded_entry,new_native_reproduces_both_independent_colds=True,original65_child_argv_cwd_env_runtime_observed=True,client_comparison_basis="Original c8fd candidate to current canonical110; the complete prior38d byte/function relationship is recorded separately.")
 product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",dict(units=products,link_payload=pin(link),native=native,all65_original_records=J["processes"],children=children))

 result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:
 error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r54.c8fd.canonical110.supervised-original65-diagnostic-build.v1",status="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"if error is None else"FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD",**result,error=error,children=children,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
