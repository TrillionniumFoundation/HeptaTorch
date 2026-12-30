"""Fresh original65 build after the page-cursor HIA function change; complete SOURCE remains separate."""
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
assert q["ready"]is True and q["schema"]=="r47.page-cursor.current110.original65-request.v1"
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.raw.json",stdin);put(O/"CONTROLLER.py",read(q["controller"]))
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={}
try:
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert I["schema"]=="r47.page-cursor-on-current110.index.v1"and I["parent_index"]==q["parent_index"]
 parent_raw=read(q["parent_index"]);parent=parse(parent_raw)
 assert pin(parent_raw)==dict(bytes=41555,sha256="2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b")
 assert I["actual_source"]is False and I["full_SOURCE_admission"]is None and I["native"]is None
 S=parse(read(q["source_preparation_report"]));C=parse(read(q["complete_source_custody"]))
 assert S["status"]=="PASS_SOURCE_PREPARATION_ONLY"and S["source_index"]==q["source_index"]and S["complete_custody"]==q["complete_source_custody"]
 assert S["all110_files_read_and_copied"]and S["all64_units_fully_checked"]and S["all4461_function_bodies_matched"]and S["all_inputs_unchanged"]and S["all_candidate_files_exact"]
 assert S["compiled"]is False and S["native_executed"]is False and S["model_executed"]is False and S["full_SOURCE_admission"]is None and S["full3043_qualification"]is None
 assert S["original_14_limits"]==I["limits"]==parent["limits"]==q["limits"]and len(q["limits"])==14
 assert C["parent_index"]==q["parent_index"]and C["candidate_index"]==q["source_index"]and len(C["all_110_entries"])==110 and len(C["complete_64_unit_occurrences"])==64
 assert C["full_runtime_inverse"]and C["full_unit_inverse"]and C["full_manifest_inverse"]and C["twelve_edit_inverse"]and C["all_owner_and_entry_sources_unchanged"]
 expected_changes=dict(source82=sorted(["tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_27.hepta","tools/current_runtime/source/manifest.json"]),canonical_client14=[],client14=[])
 assert S["source_changed"]==C["source_changed"]==expected_changes
 assert {k:S["original_summary"][k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44269,instructions=211637)
 assert {k:S["candidate_summary"][k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44272,instructions=211637)
 launch=parse(read(q["structure_execution"]["launch"]));beg=parse(read(q["structure_execution"]["start"]));fin=parse(read(q["structure_execution"]["status"]));streams=parse(read(q["structure_execution"]["streams"]))
 assert launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296
 assert beg["reused"]is False and beg["job"]["args"]==launch["args"]and beg["job"]["idempotency_key"]==launch["idempotency_key"]
 assert fin["job_id"]==streams["job_id"]==beg["job"]["id"]and fin["exit_code"]==0 and fin["timed_out"]is False and fin["output_complete"]and fin["output_durable"]
 assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
 actual=parse(streams["stdout"]["text"].encode());assert actual["source_index"]==q["source_index"]and actual["status"]==S["status"]and actual["compiled"]is False and actual["native_executed"]is False
 integration=read(q["structure_execution"]["controller"]);assert launch["args"][3]==q["structure_execution"]["controller"]["path"]
 assert pin(integration)==dict(bytes=17792,sha256="e016758f2b0bf0ce29bbfd871a42f6f42671ac18ffd3573bfb1eafe162d3a772")
 prep_request_raw=read(q["structure_execution"]["request"]);prep=parse(prep_request_raw)
 assert launch["args"][4]=="--request"and launch["args"][5]==q["structure_execution"]["request"]["path"]and launch["args"][6]=="--request-sha256"and launch["args"][7]==pin(prep_request_raw)["sha256"]
 assert prep["source_index"]==q["parent_index"]and prep["controller"]==q["structure_execution"]["controller"]
 assert prep["original_14_limits"]==q["limits"]and prep["allow_native_execution"]is False and prep["allow_compilation"]is False
 original_controller=read(q["original_controller"]);adapt=parse(read(q["controller_adaptation"]))
 assert pin(original_controller)==dict(bytes=16870,sha256="c6516c1e3971337f0586d16793002b81160feb74e050587671b3f61c80e125ad")
 current=original_controller
 for edit in adapt["edits"]:
  a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert current.count(a)==1;current=current.replace(a,b)
 assert current==read(q["controller"])
 for edit in reversed(adapt["edits"]):
  a,b=edit["before_utf8"].encode(),edit["after_utf8"].encode();assert current.count(b)==1;current=current.replace(b,a)
 assert current==original_controller
 model=parse(read(q["whole_function_model_report"]))
 assert model["status"]=="PASS_MODEL_ONLY"and model["full_function_cases"]==67 and model["complete_upper_bound_scan_descriptors"]==65535 and model["page_tail_continuations"]==256
 assert model["byte_reader_comparisons"]==822 and model["original_inline_dptr_comparisons"]==117 and model["negative_mutants_detected"]==6 and model["all_inputs_unchanged"]
 assert model["compiled"]is False and model["native_executed"]is False and model["source_qualification"]is None and model["full3043_qualification"]is None
 model_packed=read(model["complete_details"]);model_raw=zlib.decompress(model_packed);assert pin(model_raw)==model["complete_details"]["decoded"]
 target_before=read(q["function_before"]);target_after=read(q["function_after"]);derivation=parse(read(q["function_derivation"]))
 assert model["source_custody"]["full_target_before"]==pin(target_before)and model["source_custody"]["full_target_after"]==pin(target_after)and model["source_custody"]["twelve_step_forward_and_reverse"]
 assert pin(target_before)==dict(bytes=12943,sha256="3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7")and pin(target_after)==dict(bytes=13750,sha256="ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6")
 assert prep["before"]==q["function_before"]and prep["after"]==q["function_after"]and prep["derivation"]==q["function_derivation"]
 assert C["target_original"]==pin(target_before)and C["target_candidate"]==pin(target_after)and len(derivation["edits"])==12
 current=target_before
 for edit in derivation["edits"]:
  a,b=edit["before"].encode(),edit["after"].encode();assert current.count(a)==1;current=current.replace(a,b)
 assert current==target_after
 for edit in reversed(derivation["edits"]):
  a,b=edit["before"].encode(),edit["after"].encode();assert current.count(b)==1;current=current.replace(b,a)
 assert current==target_before
 model_pin=dict(report=q["whole_function_model_report"],compressed=model["complete_details"],decoded=pin(model_raw),full_function_model_only=True)
 del model_packed,model_raw
 members={(r["group"],r["name"]):r for r in C["all_110_entries"]};assert len(members)==110
 rows={};groups={};before_groups={};changed=[]
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(I[g])==set(parent[g]);groups[g]={};rows[g]={};before_groups[g]={}
  for n,e in I[g].items():
   relative(n);record=members[(g,n)];assert record["parent"]==parent[g][n]and record["candidate"]==e
   before=read(parent[g][n]);after=read(e);assert record["byte_identical"]==(before==after)
   groups[g][n]=after;rows[g][n]=dict(e);before_groups[g][n]=before
   if before!=after:changed.append(g+"/"+n)
 assert sorted(changed)==["source82/"+n for n in expected_changes["source82"]]and len(changed)==3
 assert groups["canonical_client14"]==before_groups["canonical_client14"]and groups["client14"]==before_groups["client14"]
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";unit="tools/current_runtime/source/units/scan3920v1_27.hepta";patches={}
 for n in(runtime,unit):
  old,new=before_groups["source82"][n],source[n]
  assert old.count(target_before)==1 and new.count(target_after)==1 and old.replace(target_before,target_after)==new and new.replace(target_after,target_before)==old
 assert pin(before_groups["source82"][runtime])==dict(bytes=15691888,sha256="43f021a8e770ce7741d5e7a473975915ef4b2e539cc3a31d4a46b4244fa3083a")
 assert len(source[runtime])==15692695 and len(source[unit])==699213
 assert model["source_custody"]["complete_runtime"]==pin(before_groups["source82"][runtime])and len(model["source_custody"]["complete_static_call_closure"])==390
 assert (I["functions"],I["blocks"],I["instructions"])==(4461,44272,211637)
 old_manifest=parse(before_groups["source82"][mr]);manifest=parse(source[mr]);assert len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(source[runtime])["sha256"],functions=4461,blocks=44272,instructions=211637)
 manifest_edits=[(old_manifest["runtime"]["sha256"].encode(),pin(source[runtime])["sha256"].encode()),(next(u["sha256"]for u in old_manifest["units"]if u["name"]=="scan3920v1_27").encode(),pin(source[unit])["sha256"].encode()),(b'"blocks": 44269',b'"blocks": 44272')]
 current=before_groups["source82"][mr]
 for a,b in manifest_edits:assert current.count(a)==1;current=current.replace(a,b)
 assert current==source[mr]
 for a,b in reversed(manifest_edits):assert current.count(b)==1;current=current.replace(b,a)
 assert current==before_groups["source82"][mr]
 assert source["tools/current_runtime/source/units/owners.hepta"]==before_groups["source82"]["tools/current_runtime/source/units/owners.hepta"]
 assert source["client/heptatorch/_tensor.py"]==before_groups["source82"]["client/heptatorch/_tensor.py"]
 assert [row["unit"]for row in C["complete_64_unit_occurrences"]]==[u["name"]for u in manifest["units"]]
 for row in C["complete_64_unit_occurrences"]:
  n="tools/current_runtime/source/"+row["path"]
  assert row["before"]["source"]==pin(before_groups["source82"][n])and row["after"]["source"]==pin(source[n])
  assert row["before"]["signatures"]==row["after"]["signatures"]and row["before"]["imports"]==row["after"]["imports"]
  if row["unit"]!="scan3920v1_27":assert row["before"]==row["after"]
 assert sum(row["before"]["imported_call_occurrences"]for row in C["complete_64_unit_occurrences"])==parent["external_calls"]==26485
 assert sum(row["after"]["imported_call_occurrences"]for row in C["complete_64_unit_occurrences"])==I["external_calls"]==26487
 for g in("client14","canonical_client14"):
  for n,b in groups[g].items():
   if n.endswith(".py"):ast.parse(b)
 inverse_pin=dict(complete110_custody=q["complete_source_custody"],full_function_derivation=q["function_derivation"],all110_actual_before_after_bytes_checked=True,full_runtime_and_unit_inverse=True,full_manifest_inverse=True,all28_current_clients_unchanged=True)
 composition=put(O/"FROZEN_PHYSICAL110_READBACK.json",dict(schema="r47.page-cursor.frozen-physical110-readback.v1",source_index=q["source_index"],parent_index=q["parent_index"],source_preparation_report=q["source_preparation_report"],complete_source_custody=q["complete_source_custody"],actual_structure_execution=q["structure_execution"],full_inverse=inverse_pin,whole_function_model=model_pin,all110_inputs_fully_read=True,changed_from_parent=changed,changed_files=3,unchanged_files=107,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28,original_index_external_calls_field=I["external_calls"],all64_imported_call_occurrences=I["external_calls"],selected_client_changes=[],source82_historical_rankn_client_unchanged=True,source82_historical_tensor_client_unchanged=True,full_SOURCE_admission=None,qualification=None))
 si=put(O/"DIAGNOSTIC_SOURCE_INDEX.json",dict(schema="r47.page-cursor.frozen-physical110-diagnostic-source-index.v1",original_index=q["source_index"],parent_index=q["parent_index"],composition=composition,**rows,functions=4461,blocks=44272,instructions=211637,external_calls=I["external_calls"],unit_count=64,limits=parent["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None))
 del members,before_groups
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
 assert {k:checked_summary[k]for k in("functions","blocks","instructions")}==dict(functions=4461,blocks=44272,instructions=211637)
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==I["external_calls"]==sum(row["after"]["imported_call_occurrences"]for row in C["complete_64_unit_occurrences"])==26487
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
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4461 and J["instructions"]==211637 and J["blocks"]==44272 and J["link_exit"]==0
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
 result.update(source_index=si,composition=composition,native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,changed_client_files=0,unchanged_client_files=28)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
try:
 for e in list(WATCH.values()):read(e)
except BaseException as e:
 error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r47.page-cursor.original65-diagnostic-build.v1",status="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"if error is None else"FAIL_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD",**result,error=error,children=children,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False)
rp=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
