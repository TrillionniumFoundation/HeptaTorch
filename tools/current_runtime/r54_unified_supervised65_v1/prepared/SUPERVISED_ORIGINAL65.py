"""Fresh original65 on genuine unified110; full original gates and whole prior-native comparison."""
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
assert q["ready"]is True and q["schema"]=="r54.unified-page-stack.complete110.supervised-original65-request.v1"
assert q["resource"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)
assert q["full_SOURCE_admission"]is None and q["qualification"]is None
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 original_controller=read(q["original_controller"]);adapt=parse(read(q["controller_adaptation"]))
 assert pin(original_controller)==dict(bytes=19396,sha256="fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b")
 current_controller=read(q["controller"]);assert current_controller==Path(__file__).read_bytes()
 assert adapt["schema"]=="r54.page-stack.original65.whole-controller-inverse.v1"and adapt["before"]==pin(original_controller)and adapt["after"]==pin(current_controller)
 transformed=original_controller
 for e in adapt["edits"]:
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();assert transformed.count(a)==1 and transformed.index(a)==e["offset"]and pin(transformed)==e["input"]
  transformed=transformed.replace(a,b,1);assert pin(transformed)==e["output"]
 assert transformed==current_controller
 for e in reversed(adapt["edits"]):
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];assert pin(transformed)==e["output"]and transformed[at:at+len(b)]==b
  transformed=transformed[:at]+a+transformed[at+len(b):];assert pin(transformed)==e["input"]
 assert transformed==original_controller
 binding_raw=read(q["source_binding"]);assert pin(binding_raw)=={'bytes': 22110, 'sha256': 'd568377db8819a2225306d528ffcf8e9d6bffbf7d3c1d80a21f88069ac12877f'}
 SB=types.ModuleType("unified_complete_source_binding");SB.__file__=q["source_binding"]["path"];exec(compile(binding_raw,SB.__file__,"exec"),SB.__dict__)
 P=SB.verify(read,q);I=P["index"];parent=P["origin"];rows=P["rows"];groups=P["groups"];source=groups["source82"]
 runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";manifest=P["manifest"];patches={}
 si=q["source_index"];composition=q["composition_index"]
 original_preparation=P["actual_preparation"];source_relation=P["source_relation"]
 source_relation_entry=put(O/"COMPLETE110_SOURCE_RELATION.json",source_relation)
 preparation_entry=put(O/"COMPLETE_ACTUAL_SOURCE_PREPARATION.json",original_preparation)
 numeric_preparation_entry=put(O/"COMPLETE_NUMERIC_PARENT_PREPARATION.json",P["numeric_parent_actual_preparation"])
 input_binding_entry=put(O/"COMPLETE110_SOURCE_READBACK.json",dict(schema="r54.unified-page-stack.supervised65.complete-input-binding.v1",source_index=si,origin_index=q["origin_index"],member_path_map=q["member_path_map"],composition_index=composition,source_relation=source_relation_entry,actual_source_preparation=preparation_entry,whole_input_rows=P["watched_inputs"],ordered_readback=P["ordered_readback"],source_only=True,full_SOURCE_admission=None,qualification=None))
 result.update(source_binding=q["source_binding"],complete_source_relation=source_relation_entry,actual_source_preparation=preparation_entry,complete_input_binding=input_binding_entry,source_counts=q["expected_source_counts"],all6_source_changes_and104_unchanged_checked=True,all2_function_changes_replayed=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,all82_physical_members_byte_identical=True,unified_matching_client_changed_and109_unchanged=True)
 original_builder_raw=source["tools/current_runtime/build.py"];assert pin(original_builder_raw)==q["builder"]
 tool_authority_raw=read(q["tool_authority_module"]);assert pin(tool_authority_raw)=={'bytes': 27481, 'sha256': 'eed5e48eea3d8bb5e6ebfb7c0457190186f4338eab0c32a783ef84adce11d84a'}
 TB=types.ModuleType("complete_actual_new_linker_authority");TB.__file__=q["tool_authority_module"]["path"];exec(compile(tool_authority_raw,TB.__file__,"exec"),TB.__dict__)
 tool_authority=TB.verify(read,q["tool_authority"]);assert q["linker"]==tool_authority["candidate"]
 tool_authority_entry=put(O/"COMPLETE_ACTUAL_LINKER_AUTHORITY.json",tool_authority)
 builder_raw,builder_relation=TB.builder_relation(read,q,original_builder_raw,source["tools/stack_budget/inspect_stack.py"])
 builder_relation_entry=put(O/"COMPLETE_EXECUTED_BUILDER_RELATION.json",builder_relation)
 builder_path=Path(q["derived_builder"]["path"])
 M=types.ModuleType("one_constant_derived_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LINKER==q["linker"]["sha256"] and str(M.ROOT)==str(builder_path.parents[2])
 result.update(actual_linker_authority=tool_authority_entry,executed_builder_relation=builder_relation_entry,executed_builder=q["derived_builder"],all_original_builder_algorithms_unchanged=True)
 assert M.LIMITS==parent["limits"]==q["limits"]and len(M.LIMITS)==14
 read(q["compiler"]);read(q["linker"])
 source_root=Path(rows["source82"][mr]["path"]).parent
 def bound(p,sha):
  n="tools/current_runtime/source/"+str(Path(p).relative_to(source_root));b=source[n];assert pin(b)["sha256"]==sha;return b
 checked_runtime,checked_units,checked_summary=M.check_sources(manifest,source_root,bound)
 assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4470
 assert checked_summary==source_relation["current_summary"]
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4470,blocks=44359,instructions=211317)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==I["external_calls"]==q["expected_source_counts"]["external_calls"]==26477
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
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4470 and J["instructions"]==211317 and J["blocks"]==44359 and J["link_exit"]==0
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
 prior_build=parse(read(q["prior_build"]));prior_image=read(q["prior_native"])
 assert prior_build["status"]=="PASS_NATIVE_BUILD_ONLY" and prior_build["all_inputs_unchanged"]is True and prior_build["objects_reused"]is False
 assert prior_build["units"]==J["units"] and len(J["units"])==64 and prior_build["stack"]==J["stack"] and prior_build["limits"]==J["limits"]
 assert pin(prior_image)==dict(bytes=prior_build["native_bytes"],sha256=prior_build["native_sha256"])==dict(bytes=16773120,sha256="a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b")
 image_relation=TB.image_transition(prior_image,nb,J["stack"]["maximum_path_bytes"],J["stack"]["required_stack_bytes"])
 image_relation_entry=put(O/"COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json",image_relation)
 unified_relation=TB.identical_page_stack_products(read,q["previous_page_stack"],J,objects,link,nb)
 unified_relation_entry=put(O/"COMPLETE_PRIOR_DA4398_BYTE_RELATION.json",unified_relation)
 result.update(whole_prior_da4398_byte_relation=unified_relation_entry,fresh64_objects_all_byte_equal=True,whole_prior_native_byte_equal=True,prior_native_execution_qualification_inherited=False)
 assert J["inputs"][q["derived_builder"]["path"]]==pin(builder_raw) and J["inputs"][q["derived_inspector"]["path"]]==pin(source["tools/stack_budget/inspect_stack.py"])
 result.update(prior_build=q["prior_build"],prior_native=q["prior_native"],all64_object_records_identical=True,complete_image_relation=image_relation_entry,actual_reserved_usable_stack_bytes=image_relation["reserved_usable_bytes"],original_24MiB_test_unchanged=True)
 product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",dict(units=products,link_payload=pin(link),native=native,all65_original_records=J["processes"],children=children))
 result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=2,unchanged_client_files=26,original65_child_argv_cwd_env_runtime_observed=True,new_native_identity_observed=True,previous_native_identity_inherited=False)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:
 error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r54.unified-page-stack.supervised-original65-build.v1",status="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"if error is None else"FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD",**result,error=error,children=children,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
