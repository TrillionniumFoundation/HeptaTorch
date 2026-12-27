"""Apply the fixed real/half channels-last cast source increment.

Runs Python AST and original source-builder checks only; never executes a
compiler, linker, native image, Torch, or a historical job.
"""
import argparse,ast,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
NAMESPACE="tools/current_runtime/half_channels_last_direct_cast_source_r47_v1"
HELPER="tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py"
HELPER_PIN={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
SPEC_PIN={"bytes":127482,"sha256":"8892fde21e52d82e0f8073586a62c9a9a631343bf7b67d473dbce54b2d0e1eaf"}
ENDPOINTS="tools/current_runtime/unified_public_interfaces_r47_v1/SOURCE_ENDPOINTS.json"
ENDPOINT_PIN={"bytes":13728,"sha256":"65ac31ce299acf2d6fc5e6896b1229c80f06692d183a4cb6a694bd747abcfb9b"}
BUILDER_PIN={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
SCHEMAS={"r47.combined-source-unified-half-clients.v1","r47.bf16-cast-nograd-fill-source.v1"}
OUTPUT_SCHEMA="r47.half-channels-last-direct-cast-source.v1"
MEMBER="heptatorch/_tensor.py"
SCAN19="tools/current_runtime/source/units/scan3920v1_19.hepta"
HELPER_NAME="native_memory_format_clone_channels_last"
LOCAL_GETW="r43_local_getw_scan3920v1_19"
FUNCTION_OWNERS={
 "cast_public_to_copy_r48_v1":"tools/current_runtime/source/units/normalization_cast_forward_r46_v1.hepta",
 "to_tensor":"tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta",
 "normalization_cast_layout_valid_r46_v1":"tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta"}
ROLE_GROUPS=(("matching","client14"),("canonical","canonical_client14"))
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
 "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
 "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
 "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def ident(row):return {key:row[key]for key in("bytes","sha256")}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for key,value in rows:need(key not in result,"duplicate JSON key: "+key);result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def absolute(path):return Path(os.path.abspath(os.fspath(path)))
def no_links(path):
 need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"absolute non-symlink path: "+str(path))
def relative(name):
 path=Path(name)
 need(bool(name)and name!="."and path.as_posix()==name and not path.is_absolute()and".."not in path.parts,"normalized relative member: "+str(name))
 return path
def read(path,expected=None):
 no_links(path)
 with path.open("rb")as source:
  before=os.fstat(source.fileno());need(stat.S_ISREG(before.st_mode),"regular input: "+str(path))
  raw=source.read();after=os.fstat(source.fileno())
 current=path.lstat()
 need(all(getattr(before,k)==getattr(after,k)==getattr(current,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input: "+str(path))
 if expected is not None:need(pin(raw)==ident(expected),"complete input identity: "+str(path))
 return raw
def members(root):
 no_links(root);need(root.is_dir(),"directory required: "+str(root));names=set()
 for path in root.rglob("*"):
  no_links(path);mode=path.lstat().st_mode;need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"ordinary member: "+str(path))
  if stat.S_ISREG(mode):names.add(path.relative_to(root).as_posix())
 return names
def write(path,raw):
 no_links(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as destination:destination.write(raw);destination.flush();os.fsync(destination.fileno())
 need(read(path)==raw,"complete output readback: "+str(path));return dict(path=str(path),**pin(raw))
def load_module(name,raw,path):
 ast.parse(raw,filename=str(path));module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec"),module.__dict__);return module
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","pty.spawn"):
  raise RuntimeError("source-only entry forbids process and network execution")
def whole_inverse(before,after,count,label):
 need(len(before)==len(after)==count and set(before)==set(after),"complete membership: "+label)
 changed={name:dict(before=pin(before[name]),after=pin(after[name]),whole_before_utf8=before[name].decode(),whole_after_utf8=after[name].decode())for name in sorted(before)if before[name]!=after[name]}
 forward=dict(before)
 for name,row in changed.items():
  need(forward[name]==row["whole_before_utf8"].encode(),"forward preimage: "+label);forward[name]=row["whole_after_utf8"].encode()
 need(forward==after,"complete forward: "+label);backward=dict(after)
 for name,row in reversed(list(changed.items())):
  need(backward[name]==row["whole_after_utf8"].encode(),"reverse preimage: "+label);backward[name]=row["whole_before_utf8"].encode()
 need(backward==before,"complete inverse: "+label)
 return dict(before={n:pin(b)for n,b in sorted(before.items())},after={n:pin(b)for n,b in sorted(after.items())},changed=changed,complete_forward_inverse=True)
def import_edges(units,owners):
 return {(owner,owners[name])for owner,unit in units.items()for name in unit["imports"]if name in owners and owners[name]!=owner}
def check_spec(S):
 need(S["schema"]=="r47.half-channels-last-direct-cast-complete-source.v1","fixed specification schema")
 need(set(S["functions"])==set(FUNCTION_OWNERS),"exact three functions")
 for name,owner in FUNCTION_OWNERS.items():need(S["functions"][name]["owner"]==owner,"fixed function owner: "+name)
 need(S["functions"]["cast_public_to_copy_r48_v1"]["before"]["bytes"]==4799,"real-only4799 public predecessor")
 need(S["frontend"]["parent_commit"]=="4b793dc815462478c1f22fd5e82b61195be98d39","published half-client parent")
 need(set(S["frontend"]["roles"])=={"matching","canonical"},"both complete clients")
 need(S["frontend"]["complex_target_extension_enabled"]is False and S["entry_scope"]["frontend_complex_extension_enabled"]is False,"complex frontend extension disabled")
 need(set(S["entry_scope"]["accepted_source_schemas"])==SCHEMAS,"exact two supported source schemas")
 need(S["original_modes0and1_preserved"]is True and S["original_nonhalf_mode_domain_preserved"]is True and S["no_extra_clone_node"]is True and S["new_half_modes_require_force_copy"]is True and S["entry_scope"]["force_copy_for_new_modes"]is True,"fixed public mode and record scope")
 need(S["helper_projection"]["external_scan19_call_added"]is False and S["helper_projection"]["new_functions"]==0 and S["helper_projection"]["forward_external_scan19_call_absent"]is True,"inline projection without scan19 call")
 need(S["required_layout_validator_extension"]["implemented"]is True and S["required_layout_validator_extension"]["complete_function"]=="normalization_cast_layout_valid_r46_v1","complete layout consumer included")
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--repository",type=Path,required=True);parser.add_argument("--base-assembly",type=Path,required=True)
 parser.add_argument("--base-index",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B without optimization")
 repo,base,index_path,out=map(absolute,(args.repository,args.base_assembly,args.base_index,args.output));here=absolute(__file__).parent
 need(here==repo/NAMESPACE,"invoke package within declared checkout")
 for path in(repo,base,index_path,here,out):no_links(path)
 need(repo.is_dir()and base.is_dir()and here.is_dir()and not out.exists(),"existing inputs and fresh output")
 for path in(repo,base,index_path):need(path!=out and path not in out.parents and out not in path.parents,"output separate from every input")
 out.mkdir(parents=True,exist_ok=False);start=time.time_ns();sys.addaudithook(audit)
 try:
  lock_raw=read(here/"LOCK.json");lock=parse(lock_raw)
  manifest_raw=read(here/"PACKAGE_MANIFEST.json",lock["manifest"]);package_manifest=parse(manifest_raw)
  need(package_manifest["namespace"]==NAMESPACE and lock["namespace"]==NAMESPACE,"exact package namespace")
  need(members(here)==set(package_manifest["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"complete exact package membership")
  package_bytes={name:read(here/relative(name),row)for name,row in package_manifest["files"].items()}
  need("APPLY_SOURCE.py"in package_bytes and"PATCH_SPEC.json"in package_bytes,"entry and complete specification included")
  spec_raw=package_bytes["PATCH_SPEC.json"];need(pin(spec_raw)==SPEC_PIN,"fixed full specification identity");S=parse(spec_raw);check_spec(S)
  helper_raw=read(repo/HELPER,HELPER_PIN);endpoint_raw=read(repo/ENDPOINTS,ENDPOINT_PIN)
  H=load_module("_format_exact_shared_source_helper",helper_raw,repo/HELPER)
  need(H.LIMITS==LIMITS and H.BUILDER==BUILDER_PIN,"fixed original builder and limits")
  index_raw=read(index_path);I=parse(index_raw)
  need(I["schema"]in SCHEMAS,"supported complete source index schema")
  need(I["unit_count"]==64 and I["limits"]==LIMITS and len(I["limits"])==14,"original64 and all14 limits")
  before=H.assembly(base,I);source=before["source82"]
  need(pin(source[H.BP])==BUILDER_PIN,"whole original18797 builder")
  M=load_module("_format_original_source_builder",source[H.BP],base/"source82"/H.BP)
  first=H.check(M,source,base/"source82"/H.PREFIX);D,owners,units=H.source_maps(M,source)
  for key in("functions","blocks","instructions"):need(D[key]==I[key]==first[key],"complete parent count: "+key)
  need(first["external_calls"]==I["external_calls"],"parent external call count")
  endpoints=parse(endpoint_raw);clients={};client_steps={}
  for role,group in ROLE_GROUPS:
   expected=endpoints["after"][group];row=S["frontend"]["roles"][role]
   need(len(expected)==len(before[group])==14 and set(expected)==set(before[group]),"whole original client membership: "+role)
   for name,raw in before[group].items():
    target=row["parent_file"]if name==MEMBER else expected[name]
    need(pin(raw)==ident(target),"whole published client preimage: "+role+"/"+name);ast.parse(raw,filename=group+"/before/"+name)
   old,new=(row[key].encode()for key in("whole_before_method_utf8","whole_after_method_utf8"))
   need(pin(old)==ident(row["before"])and pin(new)==ident(row["after"]),"complete .to method pins: "+role)
   need(len(old)==5021 and len(new)==6230,"fixed method populations")
   need(H.edits(old,row["edits"],role+".to")==new,"complete frontend edits and inverse: "+role)
   candidate=dict(before[group]);candidate[MEMBER]=H.once(candidate[MEMBER],old,new,role+" whole .to replacement")
   need(pin(candidate[MEMBER])==ident(row["candidate_file"]),"whole candidate client identity: "+role)
   need(H.once(candidate[MEMBER],new,old,role+" full client inverse")==before[group][MEMBER],"whole client reverse: "+role)
   for name,raw in candidate.items():
    ast.parse(raw,filename=group+"/after/"+name)
    if name!=MEMBER:need(raw==before[group][name],"other13 clients unchanged: "+role)
   clients[group]=candidate
   client_steps[group]=dict(role=role,file=MEMBER,before_file=pin(before[group][MEMBER]),after_file=pin(candidate[MEMBER]),before_method=pin(old),after_method=pin(new),complete_method_edits=row["edits"],complete_file_inverse=True,other13_unchanged=True,AST_all14_parsed=True,complex_target_extension_enabled=False)
  # Bind complete helper/readers without installing a scan19 import.
  dependency=S["dependencies"][HELPER_NAME];helper_body=dependency["whole_before_utf8"].encode()
  need(pin(helper_body)==ident(dependency)and D["definitions"][HELPER_NAME]==helper_body and owners[HELPER_NAME]==dependency["owner"]==SCAN19,"whole unchanged channels-last dependency")
  equivalent=S["helper_projection"]["complete_getw_equivalence"]
  local_body=equivalent["local"]["whole_utf8"].encode();global_body=equivalent["global"]["whole_utf8"].encode()
  need(pin(local_body)==ident(equivalent["local"])and pin(global_body)==ident(equivalent["global"]),"complete local/global reader pins")
  need(D["definitions"][LOCAL_GETW]==local_body and D["definitions"]["getw"]==global_body,"actual input readers match complete projection")
  need(local_body.replace(("fn "+LOCAL_GETW+"(").encode(),b"fn getw(",1)==global_body and equivalent["only_function_name_differs"]is True,"complete eight-byte reader equivalence")
  complex_sibling=S["complex_composition"]["whole_after_utf8"].encode()
  need(pin(complex_sibling)==ident(S["complex_composition"]["after"])and len(complex_sibling)==9174,"preserved complex sibling evidence identity")
  final=dict(source);function_steps={};block_delta=0;instruction_delta=0;call_delta=0;previous_counts=D
  for name,owner in FUNCTION_OWNERS.items():
   row=S["functions"][name];old=row["whole_before_utf8"].encode();new=row["whole_after_utf8"].encode()
   need(owners[name]==owner and D["definitions"][name]==old and units[owner]["definitions"][name]==old,"whole aggregate/owner preimage: "+name)
   need(pin(old)==ident(row["before"])and pin(new)==ident(row["after"]),"complete function pins: "+name)
   need(old.split(b"\n",1)[0]==new.split(b"\n",1)[0],"complete ABI unchanged: "+name)
   need(H.edits(old,row["edits"],name)==new,"whole function forward/inverse: "+name)
   old_calls={x.decode()for x in M.CALL.findall(old)};new_calls={x.decode()for x in M.CALL.findall(new)}
   need(HELPER_NAME not in new_calls and LOCAL_GETW not in new_calls,"no scan19 helper/local-reader call")
   old_external=sum(x.decode()not in units[owner]["definitions"]for x in M.CALL.findall(old))
   new_external=sum(x.decode()not in units[owner]["definitions"]for x in M.CALL.findall(new))
   for path in(H.RT,owner):final[path]=H.once(final[path],old,new,"native replacement "+name)
   np=M.parse_source(final[H.RT])
   need(np["signatures"]==D["signatures"],"complete aggregate ABI unchanged: "+name)
   blocks=np["blocks"]-previous_counts["blocks"];instructions=np["instructions"]-previous_counts["instructions"]
   previous_counts=np;block_delta+=blocks;instruction_delta+=instructions;call_delta+=new_external-old_external
   function_steps[name]=dict(owner=owner,before=pin(old),after=pin(new),edits=row["edits"],whole_before_utf8=old.decode(),whole_after_utf8=new.decode(),blocks_added=blocks,instructions_added=instructions,external_call_sites_added=new_external-old_external,called_before=sorted(old_calls),called_after=sorted(new_calls),complete_function_inverse=True)
  need(block_delta==9 and instruction_delta==117,"exact three-function source increment")
  import_steps={}
  for owner in sorted(set(FUNCTION_OWNERS.values())):
   unit=units[owner];calls={name.decode()for name in M.CALL.findall(final[owner])}
   missing=sorted(calls-set(unit["signatures"]));new_body_calls=set()
   for name,target_owner in FUNCTION_OWNERS.items():
    if owner==target_owner:new_body_calls.update(function_steps[name]["called_after"])
   need(set(missing)<=new_body_calls,"imports only for calls in edited bodies")
   declarations=[]
   for name in missing:
    need(name in D["definitions"]and name in owners,"existing complete aggregate ABI: "+name)
    need(owners[name]!=SCAN19,"no new import edge into scan19")
    head=D["definitions"][name].split(b"\n",1)[0]
    declaration=re.sub(rb" entry\([^)\n]*\)$",b" external()",head)+b"\n"
    need(declaration!=head+b"\n"and declaration.endswith(b" external()\n"),"exact external ABI: "+name)
    need(declaration.startswith(("fn "+name+"(").encode()),"known exact declaration name: "+name)
    declarations.append(declaration)
   prefix=b"".join(declarations);insertion=None
   if prefix:
    match=M.HEADER.search(final[owner]);need(match is not None,"existing first declaration");insertion=match.start();old_owner=final[owner]
    final[owner]=old_owner[:insertion]+prefix+old_owner[insertion:]
    need(final[owner][:insertion]+final[owner][insertion+len(prefix):]==old_owner,"exact import insertion inverse")
   complete_unit=M.parse_source(final[owner],unit=True)
   for name in missing:need(complete_unit["imports"][name]==D["signatures"][name],"full parameter/result/effect ABI: "+name)
   import_steps[owner]=dict(names=missing,declarations=[b.decode()for b in declarations],prefix_utf8=prefix.decode(),offset=insertion,exact_aggregate_ABIs=True)
  final=H.manifest(M,final,"half_channels_last_direct_cast_r47_v1");ND,NO,NU=H.source_maps(M,final)
  need(set(ND["definitions"])==set(D["definitions"])and ND["signatures"]==D["signatures"]and NO==owners,"all definitions/full ABIs/owners unchanged")
  need({name for name in D["definitions"]if D["definitions"][name]!=ND["definitions"][name]}==set(FUNCTION_OWNERS),"only three native functions changed")
  expected_changed={H.RT,H.MR,*FUNCTION_OWNERS.values()};changed={name for name in source if source[name]!=final[name]}
  need(changed==expected_changed and len(changed)==5,"only runtime/manifest/three owners changed")
  for owner,unit in NU.items():
   need(unit["definitions"].keys()==units[owner]["definitions"].keys(),"all unit local definitions retained")
   for name,signature in units[owner]["imports"].items():need(unit["imports"][name]==signature,"all original imports retained")
   for name,signature in unit["imports"].items():
    if name in D["signatures"]:need(signature==D["signatures"][name],"existing full import ABI: "+name)
  original_edges,current_edges=import_edges(units,owners),import_edges(NU,owners)
  need(original_edges<=current_edges,"no original module edge removed");added_edges=current_edges-original_edges
  need(not any(target==SCAN19 for _,target in added_edges),"no new scan19 dependency edge")
  need(final[SCAN19]==source[SCAN19]and ND["definitions"][HELPER_NAME]==helper_body and ND["definitions"]["getw"]==global_body and ND["definitions"][LOCAL_GETW]==local_body,"scan19 and projected reader definitions unchanged")
  need(ND["definitions"]["cast_public_to_copy_r48_v1"]!=complex_sibling,"complex sibling disabled")
  restored=dict(final);restored[H.MR]=source[H.MR]
  for owner,row in import_steps.items():
   prefix=row["prefix_utf8"].encode()
   if prefix:
    offset=row["offset"];need(restored[owner][offset:offset+len(prefix)]==prefix,"exact inserted import region")
    restored[owner]=restored[owner][:offset]+restored[owner][offset+len(prefix):]
  for name in reversed(list(FUNCTION_OWNERS)):
   row=function_steps[name]
   for path in(H.RT,row["owner"]):restored[path]=H.once(restored[path],row["whole_after_utf8"].encode(),row["whole_before_utf8"].encode(),"native inverse "+name)
  need(restored==source,"all82 native forward/inverse by operations")
  product=dict(source82=final,**clients)
  whole={group:whole_inverse(before[group],product[group],count,group)for group,_,count in H.GROUPS}
  need(set(whole["client14"]["changed"])==set(whole["canonical_client14"]["changed"])=={MEMBER},"exact two Tensor files; other26 unchanged")
  metrics=H.unit_metrics(final);metrics_pin=write(out/"PRE_GATE_UNIT_METRICS.json",encode(metrics))
  proof=dict(schema="r47.half-format.complete82-client28-forward-inverse.v1",whole=whole,native_function_steps=function_steps,client_steps=client_steps,import_steps=import_steps,
   original_module_edges=[list(e)for e in sorted(original_edges)],new_module_edges=[list(e)for e in sorted(added_edges)],complete_parent_index=I,fixed_specification=S,
   all82_and28_forward_inverse=True,all_ABIs_preserved=True,complex_sibling_not_enabled=True,complex_frontend_extension_enabled=False,
   input_mapping=dict(base_assembly=str(base),source_index=str(index_path),historical_physical_identity_inherited=False))
  raw_proof=encode(proof);packed=zlib.compress(raw_proof,9);decoder=zlib.decompressobj()
  need(decoder.decompress(packed)+decoder.flush()==raw_proof and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"single complete lossless inverse stream")
  inverse_pin=write(out/"COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib",packed)
  inverse_identity=write(out/"INVERSE_IDENTITY.json",encode(dict(file=inverse_pin,decoded=pin(raw_proof),records=110,single_zlib_stream=True)))
  maps={}
  for group,directory,count in H.GROUPS:
   need(len(product[group])==count,"complete output population")
   maps[group]={name:write(out/"candidate"/directory/relative(name),body)for name,body in sorted(product[group].items())}
  second=H.check(M,final,out/"candidate"/"source82"/H.PREFIX)
  need(second["functions"]==first["functions"]and second["blocks"]==first["blocks"]+block_delta and second["instructions"]==first["instructions"]+instruction_delta,"original source gate exact counts")
  need(second["external_calls"]==first["external_calls"]+call_delta,"original gate exact external-call delta")
  need(second["limits"]==first["limits"]==LIMITS and M.LIMITS==LIMITS,"original14 limits unmodified")
  for group,directory,_ in H.GROUPS:
   need(members(out/"candidate"/directory)==set(product[group]),"exact whole candidate membership")
   for name,body in product[group].items():
    need(read(out/"candidate"/directory/relative(name),maps[group][name])==body,"full final candidate readback")
    if group!="source82":ast.parse(body,filename=group+"/terminal/"+name)
  need(H.assembly(base,I)==before and read(index_path)==index_raw,"all original82+28 and index unchanged")
  need(read(repo/HELPER,HELPER_PIN)==helper_raw and read(repo/ENDPOINTS,ENDPOINT_PIN)==endpoint_raw,"fixed helper/endpoints unchanged")
  need(members(here)==set(package_bytes)|{"PACKAGE_MANIFEST.json","LOCK.json"},"package membership unchanged")
  for name,body in package_bytes.items():need(read(here/relative(name),package_manifest["files"][name])==body,"package input unchanged: "+name)
  need(read(here/"LOCK.json")==lock_raw and read(here/"PACKAGE_MANIFEST.json")==manifest_raw,"package lock/manifest unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"Torch not imported")
  counts={key:ND[key]for key in("functions","blocks","instructions")};counts.update(external_calls=second["external_calls"],unit_count=64)
  index_pin=write(out/"STATIC_SOURCE_INDEX.json",encode(dict(schema=OUTPUT_SCHEMA,status="PASS_ORIGINAL_SOURCE_GATES_ONLY",**maps,**counts,limits=LIMITS,parent_index=dict(path=str(index_path),**pin(index_raw)),actual_cold=None,actual_native=None,actual_full_SOURCE=None)))
  report=dict(schema="r47.half-channels-last-direct-cast-source-report.v1",status="PASS_EXACT_HALF_CHANNELS_LAST_DIRECT_CAST_SOURCE_ONLY",source_index=index_pin,
   original_parent_gate=first,original64_source_gate=second,source_files=82,client_files=28,changed_functions=sorted(FUNCTION_OWNERS),changed_source_members=sorted(changed),
   changed_client_files={group:[MEMBER]for _,group in ROLE_GROUPS},original14limits=LIMITS,complete82_and28_forward_inverse=True,all26_other_clients_unchanged=True,all28_Python_AST_parsed=True,
   original18797_builder_source_gate_executed=True,instructions_added=instruction_delta,blocks_added=block_delta,external_call_sites_added=call_delta,
   no_new_functions=True,no_added_scan19_edge=True,imports=import_steps,added_module_edges=[list(e)for e in sorted(added_edges)],
   inverse=inverse_pin,inverse_identity=inverse_identity,metrics=metrics_pin,input_source_schema=I["schema"],input_source_index=dict(path=str(index_path),**pin(index_raw)),
   specification=dict(path=str(here/"PATCH_SPEC.json"),**SPEC_PIN),source_helper=dict(path=str(repo/HELPER),**HELPER_PIN),unified_endpoints=dict(path=str(repo/ENDPOINTS),**ENDPOINT_PIN),
   complex_sibling_enabled=False,complex_frontend_extension_enabled=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,historical_job_replayed=False,
   actual_cold=None,actual_native=None,full_SOURCE_admission=None,original2819_qualification=None,original3043_qualification=None,image_size_unmeasured=True,
   started_time_ns=start,finished_time_ns=time.time_ns())
  report_pin=write(out/"REPORT.json",encode(report))
  handoff_pin=write(out/"HANDOFF.json",encode(dict(schema="r47.half-channels-last-direct-cast-source-handoff.v1",status=report["status"],index=index_pin,report=report_pin,
   inverse=inverse_pin,inverse_identity=inverse_identity,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)))
  print(json.dumps(dict(status=report["status"],handoff=handoff_pin,index=index_pin,report=report_pin),sort_keys=True),flush=True);return 0
 except BaseException as error:
  write(out/"FAILURE.json",encode(dict(status="HALF_CHANNELS_LAST_DIRECT_CAST_SOURCE_FAILED",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
   compiler_executed=False,linker_executed=False,native_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,started_time_ns=start,finished_time_ns=time.time_ns())))
  raise
if __name__=="__main__":raise SystemExit(main())
