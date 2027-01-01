#!/usr/bin/env python3
"""New CI execution of the complete canonical current110 original65 build.

The original H job remains unknown. This controller grants no runtime qualification.
"""
import argparse,ast,hashlib,json,os,resource,stat,struct,sys,time,traceback,types,zlib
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
def need(ok,message):
 if not ok:raise AssertionError(message)
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def module(name,raw,path):
 ast.parse(raw,filename=path);m=types.ModuleType(name);m.__file__=path
 exec(compile(raw,path,"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def fresh_image_stack(read,q,image,maximum_path,required):
 """Re-execute the actual fixed linker's complete HIA header emitter in its original model."""
 need(type(maximum_path)is int and type(required)is int and 0<=maximum_path<=8384512 and required==maximum_path+4096 and required<=8388608,'unchanged exact current stack proof and original upper bounds')
 rounded=(required+4095)&~4095
 need(required<=rounded<=8388608 and rounded%4096==0,'overflow-safe proved stack page rounding under the original8MiB cap')
 need(type(image)is bytes and 4096<=len(image)<=16777216,'entire current image under the original16MiB cap')
 need({k:q[k]for k in FRESH_STARTUP_FROZEN}==FRESH_STARTUP_FROZEN,'complete fixed original source model and actual linker sources')
 originals={k:read(q[k])for k in FRESH_STARTUP_FROZEN}
 need(all(pin(b)==ident(q[k])for k,b in originals.items()),'whole current header proof inputs')
 S=module('_actual_page_stack_linker_source_derivation',originals['header_source_derivation'],q['header_source_derivation']['path'])
 M=module('_original_complete_page_stack_source_model',originals['header_model'],q['header_model']['path'])
 current,source_relation=S.derive(originals['header_parent_source'])
 need(current==originals['header_candidate_source']and pin(current)==ident(EXPECTED_FILES['CANDIDATE_SOURCE.hepta']),'entire source of the actual9bfa linker independently reconstructed')
 need(pin(originals['header_parent_source'])==ident(EXPECTED_FILES['PARENT_SOURCE.hepta'])and pin(originals['header_source_derivation'])==ident(EXPECTED_FILES['page_stack_source.py']),'same complete53-output actual linker authority sources')
 functions={name:M.parse(body)for name,body in S.functions(current).items()};typed=M.validate(functions)
 need(len(functions)==len(typed)==44,'all44 complete HIA functions and typed CFG/callee ABI')
 relocations=[];targets={}
 for role,offset in(('step',875),('close',1357)):
  need(image[offset-1]==0xe8,'actual original direct-call opcode')
  delta=struct.unpack_from('<i',image,offset)[0];target=offset+4+delta
  need(4096<=target and target+4<=len(image)and image[target:target+4]==b'\x55\x48\x89\xe5','current direct-call target inside complete compiled image')
  targets[role]=target
  relocations.append(dict(role=role,offset=offset,bytes_hex=image[offset:offset+4].hex(),signed_rel32=delta,target_file_offset=target,target_prologue_hex=image[target:target+4].hex()))
 status,prefix,trace=M.header(functions,maximum_path,len(image),targets['step'],targets['close'])
 need(type(status)is int and status==0 and len(prefix)==4096 and prefix==image[:4096],'entire current4096-byte startup equals execution of the complete actual HIA emitter')
 M.check_layout(prefix,maximum_path)
 need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62)and struct.unpack_from('<Q',image,372)[0]==required,'current ELF target and exact embedded proved stack')
 immediates={248:rounded+8192,305:rounded+8192,317:rounded,353:rounded+4096}
 need(all(struct.unpack_from('<I',image,at)[0]==value for at,value in immediates.items()),'exact four current page-rounded stack immediates')
 need((rounded+8192)-(rounded+4096)==4096 and (rounded+4096)-rounded==4096 and (rounded+4096)%16==0,'both4096-byte guard pages and original16-byte stack alignment')
 for k,b in originals.items():need(read(q[k])==b,'whole source model and linker input unchanged after verification')
 return dict(schema='r54.logical-not.complete-current-image-startup-stack.v1',current_native=pin(image),maximum_path_bytes=maximum_path,required_stack_bytes=required,reserved_usable_bytes=rounded,guard_bytes_each=4096,stack_mapping_bytes=rounded+8192,stack_top_offset=rounded+4096,maximum_stack_bytes=8388608,maximum_image_bytes=16777216,complete_original_model=q['header_model'],complete_actual_linker_sources={k:q[k]for k in FRESH_STARTUP_FROZEN if k!='header_model'},source_relation=pin(enc(source_relation)),all44_typed_SSA_CFG=typed,complete_header=pin(prefix),complete_header_hex=prefix.hex(),complete_header_execution=trace,current_callsite_relocations=relocations,current_immediates=[dict(offset=at,value=value)for at,value in sorted(immediates.items())],whole_actual_HIA_header_executed=True,all_original_error_guard_cleanup_bytes_checked=True,old_image_equality_required=False,old_object_equality_required=False,actual_callee_identity_claimed=False,complete64_machine_replay_required=True,application_executed=False,resource_test_qualification=None)

assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)or sys.flags.optimize:raise RuntimeError("isolated assertion-enabled Python required")
EXPECTED_ENTRY = {"bytes":11422,"sha256":"394eaf39111b8d700e5914239d7d550d826a6cdfcd8a81c167e5204239938fb0"}
ENTRY=Path(os.path.abspath(__file__)).with_name("ENTRY.py")
entry_raw=read(dict(path=str(ENTRY),**EXPECTED_ENTRY))
E=types.ModuleType("fixed_canonical_current110_entry");E.__file__=str(ENTRY)
exec(compile(entry_raw,str(ENTRY),"exec",dont_inherit=True,optimize=0),E.__dict__)
parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
for name in("package","compiler","linker","output"):parser.add_argument("--"+name,type=Path,required=True)
args=parser.parse_args()
PACKAGE=E.clean(args.package);O=E.clean(args.output)
assert not O.exists()and O!=PACKAGE and PACKAGE not in O.parents and O not in PACKAGE.parents
assert not ENTRY.is_relative_to(O)and not E.clean(args.compiler).is_relative_to(O)and not E.clean(args.linker).is_relative_to(O)
O.mkdir(parents=True,exist_ok=False)
self_path=Path(os.path.abspath(__file__));self_raw=self_path.read_bytes()
controller_row=dict(path=str(self_path),**pin(self_raw))
put(O/"CONTROLLER.py",read(controller_row));put(O/"current110.py",entry_raw)
request=dict(schema="heptatorch.current110.ci-original65-request.v1",package=str(PACKAGE),compiler=str(E.clean(args.compiler)),linker=str(E.clean(args.linker)),output=str(O),controller=controller_row,entry=dict(path=str(ENTRY),**EXPECTED_ENTRY),argv=list(sys.argv),execution_origin="new-independent-CI-execution",historical_H_job_completion_claimed=False,outer_resource_policy=dict(authority="external-systemd-driver",memory_max_bytes=4294967296,timeout_seconds=600,nice=0,cpu_quota=None),qualification=None)
put(O/"REQUEST.json",request)
started=time.monotonic();cpu=time.process_time();children=[];error=None;result={};context=None;tool_versions=[];header_versions=[];control_versions=[];build_before=None
try:
 for row,raw in((dict(path=str(ENTRY),**EXPECTED_ENTRY),entry_raw),(controller_row,self_raw)):
  checked,v=E.read(Path(row["path"]),row);assert checked==raw
  control_versions.append((Path(row["path"]),raw,v,row))
 context=E.load(PACKAGE);profile=context["profile"];M=context["builder"]
 assert profile["source_counts"]==dict(functions=4540,blocks=44504,instructions=210332,units_planned=64)
 assert profile["original_supervised_gate"]==dict(timeout_seconds=600,memory_max_bytes=4294967296)
 assert profile["original_tool_calls"]==dict(compiler=64,linker=1,per_call_timeout_seconds=120)
 assert profile["expected_native_sha256"]is None and profile["runtime_qualified"]is False and profile["full_pytorch_rewrite_complete"]is False
 assert len(profile["original14_limits"])==14 and M.LIMITS==profile["original14_limits"]
 assert os.getpriority(os.PRIO_PROCESS,0)==0
 rows={};groups={}
 for g,prefix,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  rows[g]={};groups[g]={}
  for full,identity in profile["files"].items():
   if full.startswith(prefix+"/"):
    name=full[len(prefix)+1:];relative(name)
    row=dict(path=str(E.relative(PACKAGE,full)),**identity)
    raw=read(row);assert raw==context["data"][full]
    rows[g][name]=row;groups[g][name]=raw
  assert len(rows[g])==len(groups[g])==count
 assert sum(map(len,rows.values()))==110
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";patches={}
 manifest=parse(source[mr]);assert len(manifest["units"])==64
 original_builder_raw=source["tools/current_runtime/build.py"]
 builder_raw=context["data"][profile["builder"]["path"]]
 old_constant=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
 new_constant=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
 assert pin(original_builder_raw)==dict(bytes=18797,sha256="96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051")
 assert pin(builder_raw)==dict(bytes=18797,sha256="6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251")
 old_compiler_constant=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
 new_compiler_constant=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
 assert original_builder_raw.count(old_constant)==builder_raw.count(new_constant)==1
 assert original_builder_raw.count(old_compiler_constant)==builder_raw.count(new_compiler_constant)==1
 original_linker_bound=original_builder_raw.replace(old_constant,new_constant,1)
 assert original_linker_bound.replace(old_compiler_constant,new_compiler_constant,1)==builder_raw
 assert builder_raw.replace(new_compiler_constant,old_compiler_constant,1).replace(new_constant,old_constant,1)==original_builder_raw
 builder_edits=[dict(role="linker",before_utf8=old_constant.decode(),after_utf8=new_constant.decode(),offset=original_builder_raw.index(old_constant)),
                dict(role="compiler",before_utf8=old_compiler_constant.decode(),after_utf8=new_compiler_constant.decode(),offset=original_linker_bound.index(old_compiler_constant))]
 assert source["tools/stack_budget/inspect_stack.py"]==context["data"][profile["stack_inspector"]["path"]]
 assert Path(M.__file__)==E.relative(PACKAGE,profile["builder"]["path"])and M.ROOT==PACKAGE
 q=dict(limits=profile["original14_limits"])
 for role,path in(("compiler",args.compiler),("linker",args.linker)):
  path=E.clean(path);raw,v=E.read(path,profile["toolchain"][role])
  q[role]=dict(path=str(path),**pin(raw));assert read(q[role])==raw
  tool_versions.append((path,raw,v,q[role]))
 source_root=Path(rows["source82"][mr]["path"]).parent
 def bound(p,sha):
  n="tools/current_runtime/source/"+str(Path(p).relative_to(source_root));b=source[n];assert pin(b)["sha256"]==sha;return b
 checked_runtime,checked_units,checked_summary=M.check_sources(manifest,source_root,bound)
 assert checked_runtime==source[runtime]and len(checked_units)==64 and checked_summary["complete_core_bodies_matched"]==4540
 assert all(checked_summary[k]==v for k,v in profile["source_counts"].items())
 imported_calls=sum(sum(t.decode()in u["imports"]for t in M.CALL.findall(body))for e,r,u in checked_units for body in u["definitions"].values())
 assert imported_calls==26768
 del checked_runtime,checked_units
 E.recheck(context)
 source_binding=put(O/"COMPLETE110_INPUT_BINDING.json",dict(schema="heptatorch.current110.ci-original65.complete110-binding.v1",profile=dict(path=str(PACKAGE/"PROFILE.json"),**E.EXPECTED_PROFILE),source_origin_index=profile["source_origin_index"],rows=rows,original14_limits=q["limits"],source_summary=checked_summary,all64_imported_call_occurrences=imported_calls,versions_before=context["versions"],ignored_generated_bytecode_caches=context["ignored"],runtime_qualified=False,qualification=None))
 builder_relation=put(O/"COMPLETE_EXECUTED_BUILDER_RELATION.json",dict(original=pin(original_builder_raw),derived=pin(builder_raw),edits=builder_edits,before_complete_utf8=original_builder_raw.decode(),after_complete_utf8=builder_raw.decode(),forward_complete_bytes_equal=True,reverse_complete_bytes_equal=True,stack_inspector=pin(source["tools/stack_budget/inspect_stack.py"])))
 result.update(source_binding=source_binding,source_counts=profile["source_counts"],source_origin_index=profile["source_origin_index"],all110_source_pins_verified=True,all14_limits_unchanged=True,all64_original_source_checks=True,all64_imported_call_occurrences=imported_calls,executed_builder_relation=builder_relation,executed_builder=dict(path=str(M.__file__),**pin(builder_raw)))
 tool_root=Path(q["linker"]["path"]).parent
 assert Path(q["compiler"]["path"])==tool_root/"inputs"/"mov32-module-compiler"
 EXPECTED_FILES={"PARENT_SOURCE.hepta":dict(bytes=307129,sha256="cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"),"CANDIDATE_SOURCE.hepta":dict(bytes=309879,sha256="0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"),"page_stack_source.py":dict(bytes=7824,sha256="d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c")}
 FRESH_STARTUP_FROZEN={
  "header_parent_source":dict(path=str(tool_root/"sources"/"parent-linker.hepta"),**EXPECTED_FILES["PARENT_SOURCE.hepta"]),
  "header_candidate_source":dict(path=str(tool_root/"sources"/"candidate-linker.hepta"),**EXPECTED_FILES["CANDIDATE_SOURCE.hepta"]),
  "header_source_derivation":dict(path=str(tool_root/"sources"/"page_stack_source.py"),**EXPECTED_FILES["page_stack_source.py"]),
  "header_model":dict(path=str(self_path.with_name("CHECK_COMPLETE_ORIGINAL_HEADER.py")),bytes=24974,sha256="039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c")}
 q.update(FRESH_STARTUP_FROZEN)
 for entry in FRESH_STARTUP_FROZEN.values():
  raw,v=E.read(Path(entry["path"]),entry);assert read(entry)==raw
  header_versions.append((Path(entry["path"]),raw,v,entry))
 def audit(event,args):
  if event=="subprocess.Popen":
   i=len(children);p=str(O/"cold"/"toolchain"/("stack-module-compiler"if i<64 else"stack-linker-session"))
   assert i<65 and args[0]==p and list(args[1])==[p]and args[3]=={"PATH":""}and str(args[2])==str(O/"cold")
   children.append(dict(executable=p,argv=list(args[1]),cwd=str(args[2]),env=args[3]))
  if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("unlisted build side effect")
 sys.addaudithook(audit)
 root=Path(rows["source82"][mr]["path"]).parent
 rc=M.main(["--manifest",str(root/"manifest.json"),"--source-root",str(root),"--compiler",q["compiler"]["path"],"--linker",q["linker"]["path"],"--output",str(O/"cold")]);assert rc==0
 bp=O/"cold"/"build.json";br=bp.read_bytes();J=parse(br);build_before=br
 assert J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False
 assert len(J["processes"])==len(children)==65 and len(J["units"])==J["units_planned"]==64
 assert J["limits"]==q["limits"]and J["complete_core_bodies_matched"]==4540 and J["instructions"]==210332 and J["blocks"]==44504 and J["link_exit"]==0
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
 assert J["processes"][-1]["name"]=="link"
 assert all(J[k]==checked_summary[k]for k in checked_summary)
 expected_build_inputs={str(M.__file__):pin(builder_raw),rows["source82"][mr]["path"]:pin(source[mr]),rows["source82"][runtime]["path"]:pin(source[runtime]),str(E.relative(PACKAGE,profile["stack_inspector"]["path"])):pin(source["tools/stack_budget/inspect_stack.py"]),q["compiler"]["path"]:ident(q["compiler"]),q["linker"]["path"]:ident(q["linker"])}
 for unit in manifest["units"]:
  rel="tools/current_runtime/source/"+unit["path"]
  expected_build_inputs[rows["source82"][rel]["path"]]=pin(source[rel])
 assert len(expected_build_inputs)==70 and J["inputs"]==expected_build_inputs
 image_relation=fresh_image_stack(read,q,nb,J["stack"]["maximum_path_bytes"],J["stack"]["required_stack_bytes"])
 image_relation_entry=put(O/"COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",image_relation)
 product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",dict(units=products,link_payload=pin(link),native=native,all65_original_records=J["processes"],children=children))
 result.update(native=native,build=dict(path=str(bp),**pin(br)),product_readback=product,all65_products_fully_read=True,all65_children_completed=True,all28_clients_bound=True,original65_child_argv_cwd_env_runtime_observed=True,new_native_identity_observed=True,previous_native_identity_inherited=False,complete_current_image_startup_stack=image_relation_entry,complete64_machine_replay_required=True,all70_builder_inputs_exactly_bound=True)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
readback_error=None
try:
 for e in list(WATCH.values()):read(e)
 if context is not None:
  E.recheck(context)
  for p,b,v,row in tool_versions+header_versions+control_versions:
   again,after=E.read(p,row);assert again==b and after==v
  result["all_canonical_input_versions_unchanged"]=True
except BaseException as e:
 readback_error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 if error is None:error=readback_error
try:
 bp=O/"cold"/"build.json"
 if bp.exists():
  assert not bp.is_symlink();br=bp.read_bytes();J=parse(br)
  assert build_before is None or br==build_before
  result["build"]=dict(path=str(bp),**pin(br))
  result["preserved_build_status"]=J.get("status")
  result["preserved_original_process_records"]=J.get("processes",[])
except BaseException as e:
 if error is None:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
input_readback=put(O/"COMPLETE_INPUT_READBACK.json",dict(schema="heptatorch.current110.ci-original65.input-readback.v1",watched_inputs=WATCH,canonical_versions_before=context["versions"]if context is not None else None,all_watched_rechecks_completed=readback_error is None,readback_error=readback_error))
report=dict(schema="heptatorch.current110.ci-original65-build.v1",status="PASS_CI_FRESH_ORIGINAL65_BUILD"if error is None else"FAIL_CI_FRESH_ORIGINAL65_BUILD",**result,error=error,children=children,watched_inputs=WATCH,complete_input_readback=input_readback,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,execution_origin="new-independent-CI-execution",ci_identifiers={k:os.environ[k]for k in("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA","GITHUB_REPOSITORY")if k in os.environ},outer_resource_policy=request["outer_resource_policy"],outer_cgroup_verified_by_this_controller=False,historical_H_job_completion_claimed=False,full_SOURCE_admission=None,qualification=None,native_execution=False,torch_execution=False,whole_machine_readback=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",report)
handoff=put(O/"HANDOFF.json",dict(schema="heptatorch.current110.ci-original65-handoff.v1",status=report["status"],report=rp,native=result.get("native"),build=result.get("build"),product_readback=result.get("product_readback"),error=error,execution_origin=report["execution_origin"],historical_H_job_completion_claimed=False,native_execution=False,qualification=None))
print(json.dumps(dict(status=report["status"],report=rp,handoff=handoff,native=result.get("native"),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
