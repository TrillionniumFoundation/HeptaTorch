"""Check the original native SSA/declaration/CFG guards on an actual getw25 candidate.
The component and parent semantic records retain their separate scopes.
No compiler, linker, native process or semantic model is executed here.
"""
import argparse,copy,hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback,types,zlib
P=pathlib.Path
FIXED={"NATIVE_SSA_CAPACITY_GUARD.py":{"bytes":3996,"sha256":"20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"},"SSA_DECLARATION_UNIQUENESS.py":{"bytes":6089,"sha256":"327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"},"CFG_EQUIVALENCE.py":{"bytes":7827,"sha256":"ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd"},"SSA_CHECK.original.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},"SSA_PROFILE.json":{"bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"},"ORIGINAL_BUILDER.py":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"SPEC.json":{"bytes":53831,"sha256":"847b429953d39f41c3c14251696fd768827787e574e7711bdcec1bc8efa37cdc"},"TRANSFORM.py":{"bytes":5632,"sha256":"e9db23e70ad94d322df6e0ecc5bdfdfcc70f439db96582e22ca2c8ac964cbe23"},"PARENT_SOURCE_INDEX.json":{"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
UP="tools/current_runtime/source/"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def path(value):
 p=P(value);need(p.is_absolute()and str(p)==os.path.normpath(str(p)),"normalized absolute path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink")
 return p
def rel(value):
 p=pathlib.PurePosixPath(value);need(value and not p.is_absolute()and str(p)==value and ".."not in p.parts and "\\"not in value,"normalized member");return p
def phys(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--inputs",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated assertions")
 here=P(__file__).absolute().parent;out=path(a.output);out.mkdir(parents=True,exist_ok=False);seen={};phase="inputs";start=time.monotonic()
 def read(p,e=None):
  p=path(p)
  with p.open("rb")as f:
   before=phys(os.fstat(f.fileno()));need(stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"single regular input");raw=f.read();after=phys(os.fstat(f.fileno()))
  need(before==after==phys(p.stat()),"stable complete physical read")
  if e is not None:need(pin(raw)==ident(e),"whole input pin "+str(p))
  row=dict(path=str(p),**pin(raw),physical=after)
  need(str(p)not in seen or seen[str(p)]==row,"input identity unchanged");seen[str(p)]=row;return raw
 def write(name,raw):
  p=out/rel(name);p.parent.mkdir(parents=True,exist_ok=True)
  if not isinstance(raw,bytes):raw=enc(raw)
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"complete output readback");return dict(path=str(p),**pin(raw))
 def module(n,filename,raw):
  m=types.ModuleType(n);m.__file__=str(here/filename);sys.modules[n]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  raw=enc(value);z=zlib.compress(raw,9);d=zlib.decompressobj();restored=d.decompress(z)+d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,"complete proof roundtrip")
  return dict(codec="zlib",file=write(name,z),decoded=pin(raw))
 R=dict(schema="r47.getw25.native-source-structure.report.v1",status="STARTING",compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,semantic_models_executed=False,full_SOURCE_qualification=False,old_native_qualification_transferred=False)
 try:
  qraw=read(a.inputs);q=parse(qraw);need(q["schema"]=="r47.getw25.native-source-structure.inputs.v1","input schema")
  need(q["budget"]==dict(timeout_seconds=180,address_space_limit_bytes=2147483648,cgroup_limit_claimed=False),"original structure budget")
  observed=dict(pid=os.getpid(),session=os.getsid(0),rlimit_as=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),cwd=os.getcwd(),env=dict(os.environ))
  need(observed["rlimit_as"]==[2147483648,2147483648]and observed["pid"]==observed["session"]and observed["nice"]==0,"actual resource/session")
  need(observed["env"]==dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0"),"exact environment")
  fixed={n:read(here/n,e)for n,e in FIXED.items()};read(P(__file__).absolute())
  old=parse(fixed["PARENT_SOURCE_INDEX.json"]);spec=parse(fixed["SPEC.json"])
  need(old["actual_source"]is True and old["actual_cold"]is None and old["actual_native"]is None,"exact SOURCE-only parent")
  expected=dict(functions=4459,blocks=44249,instructions=210876,external_calls=25193,unit_count=64)
  raw_index=read(q["component_index"]["path"],q["component_index"]);I=parse(raw_index)
  cr_raw=read(q["component_report"]["path"],q["component_report"]);cr=parse(cr_raw)
  need(cr["status"]==I["status"]=="PASS_GETW25_COMPONENT_APPLY_ONLY"and cr["full_source_qualification"]is False and cr["actual_models_executed"]is False,"actual component scope")
  need(ident(cr["artifacts"]["source_index"])==pin(raw_index)and cr["changed_source_file_count"]==27 and cr["selected_forwarders"]==25,"exact component report binding")
  need(I["schema"]=="r47.getw25.capacity-component.static-source-index.v1"and I["actual_component_apply"]is True and I["actual_source"]is None and I["actual_cold"]is None and I["actual_native"]is None,"component index scope")
  need({k:I[k]for k in expected}==expected==cr["after_counts"]and I["limits"]==old["limits"]and len(I["limits"])==14,"complete actual counts and original fourteen bounds")
  root=path(q["candidate_root"]);bodies={}
  for group,folder,count in GROUPS:
   g=root/folder;need(len(I[group])==count,"whole group population")
   actual={p.relative_to(g).as_posix()for p in g.rglob("*")if p.is_file()}
   need(actual==set(I[group]),"exact candidate membership")
   bodies[group]={}
   for name,e in I[group].items():
    p=g/rel(name);need(str(p)==e["path"],"actual candidate locator")
    bodies[group][name]=read(p,e)
  need(pin(bodies["source82"][BP])==FIXED["ORIGINAL_BUILDER.py"],"unchanged whole original builder")
  M=module("_getw25_original_builder","ORIGINAL_BUILDER.py",fixed["ORIGINAL_BUILDER.py"])
  T=module("_getw25_frozen_transform","TRANSFORM.py",fixed["TRANSFORM.py"]);S=T.validate_spec(fixed["SPEC.json"])
  need(M.LIMITS==old["limits"]and spec["parent_source_index"]==FIXED["PARENT_SOURCE_INDEX.json"],"fixed builder limits and component parent")
  def deny(e,args):
   if e in("subprocess.Popen","os.system","os.fork","os.forkpty")or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("structure-only dispatch boundary")
  sys.addaudithook(deny)
  phase="whole110_refinement"
  current_manifest=parse(bodies["source82"][MP]);parent_manifest_raw=read(old["source82"][MP]["path"],old["source82"][MP]);parent_manifest=parse(parent_manifest_raw)
  old_runtime,inverse=T.apply_bodies(bodies["source82"][RP],S,reverse=True)
  need(pin(old_runtime)==ident(old["source82"][RP]),"full parent runtime obtained by exact25 inverse")
  refinement=T.structural_proof(S,bodies["source82"][RP],old_runtime)
  external=S["canonical"]["whole_utf8"].encode().split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n"
  owner_members={UP+e["path"]:e["name"]for e in parent_manifest["units"]if e["name"]in S["owners"]}
  changed={RP,MP,*owner_members}
  need(len(changed)==27 and set(cr["changed_source_files"])==changed,"exact27 source changes")
  for group,folder,count in GROUPS:
   for name,raw in bodies[group].items():
    if group!="source82"or name not in changed:need(pin(raw)==ident(old[group][name]),"all83 untouched original bytes")
    elif name in owner_members:
     owner=owner_members[name];restored=raw
     if S["owners"][owner]["append_getw_import"]:
      need(restored.endswith(external)and restored.count(external)==1,"exact extra getter import");restored=restored[:-len(external)]
     restored,_=T.apply_bodies(restored,S,owner=owner,reverse=True)
     need(pin(restored)==ident(old["source82"][name]),"whole changed owner inverse")
  target=copy.deepcopy(parent_manifest);target["runtime"].update(sha256=pin(bodies["source82"][RP])["sha256"],**{k:expected[k]for k in("functions","blocks","instructions")})
  for e in target["units"]:
   key=UP+e["path"]
   if key in owner_members:e["sha256"]=pin(bodies["source82"][key])["sha256"]
  need(target==current_manifest,"all manifest changes accounted for")
  phase="complete_original64_envelope"
  def bind(p,digest=None):
   raw=read(p)
   if digest is not None:need(pin(raw)["sha256"]==digest,"complete builder source pin")
   return raw
  runtime,units,summary=M.check_sources(current_manifest,root/"source82"/"tools/current_runtime/source",bind)
  need(runtime==bodies["source82"][RP]and len(units)==64 and summary["units_planned"]==64,"all original units")
  for n,h in M.SUPPORT.items():need(pin(next(b for e,b,_ in units if e["name"]==n))["sha256"]==h,"both original support pins")
  SG=module("_getw25_original_ssa_guard","NATIVE_SSA_CAPACITY_GUARD.py",fixed["NATIVE_SSA_CAPACITY_GUARD.py"])
  DU=module("_getw25_original_declaration_guard","SSA_DECLARATION_UNIQUENESS.py",fixed["SSA_DECLARATION_UNIQUENESS.py"])
  CFG=module("_getw25_original_cfg_guard","CFG_EQUIVALENCE.py",fixed["CFG_EQUIVALENCE.py"])
  phase="original_ssa_capacity"
  ssa=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and not ssa["violations"],"original SSA2047 capacity")
  phase="declaration_uniqueness"
  declarations=DU.scan(M,runtime,units)
  need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and not declarations["violations"],"all native declarations unique")
  phase="complete_cfg"
  cfg=CFG.all_cfg(M,runtime,units)
  need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and not cfg["violations"],"every declared native block reachable")
  for value in(ssa,declarations,cfg):need(value["aggregate_functions"]==4459 and value["unit_function_instances"]==4487,"all8946 function instances inspected")
  proof={"SSA":packed("COMPLETE_SSA_CAPACITY.json.zlib",ssa),"declarations":packed("COMPLETE_DECLARATIONS.json.zlib",declarations),"CFG":packed("COMPLETE_CFG.json.zlib",cfg),"refinement":write("COMPLETE_TYPED_FORWARDING_REFINEMENT.json",refinement)}
  phase="final_input_readback"
  for row in list(seen.values()):read(row["path"],row)
  proof["inputs"]=write("COMPLETE_INPUT_READBACK.json",dict(schema="r47.getw25.native-structure.input-readback.v1",files=seen,all_inputs_unchanged=True))
  R.update(status="PASS_GETW25_ORIGINAL_NATIVE_SOURCE_STRUCTURE",component_index=q["component_index"],component_report=q["component_report"],candidate_root=str(root),parent_index=FIXED["PARENT_SOURCE_INDEX.json"],fixed_original_tools=FIXED,counts=expected,limits=M.LIMITS,observed_process=observed,original_builder_summary=summary,SSA_maximum_highest_slot=ssa["maximum_highest_slot"],aggregate_functions=4459,unit_function_instances=4487,all110_current_files_read=True,all83_unchanged_files_equal=True,exact27_whole_source_inverse=True,actual_native_structure_only=True,proofs=proof,new_wrapper_machine_bytes=None,new_stack_measurement=None)
 except BaseException as error:
  R.update(status="FAIL_GETW25_ORIGINAL_NATIVE_SOURCE_STRUCTURE",phase=phase,error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 R["elapsed_seconds"]=time.monotonic()-start
 report=write("REPORT.json",R);handoff=write("HANDOFF.json",dict(status=R["status"],report=report,proofs=R.get("proofs"),native_executed=False,semantic_models_executed=False,full_SOURCE_qualification=False))
 print(json.dumps(dict(status=R["status"],report=report,handoff=handoff,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
