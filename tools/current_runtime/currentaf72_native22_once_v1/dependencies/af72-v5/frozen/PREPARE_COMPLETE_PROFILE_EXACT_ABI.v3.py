#!/usr/bin/env python3
"""Compose the exact final96 unit onto a separately pinned complete4483 parent; all original14 limits and complete inverses."""
import copy,gc,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
started=time.monotonic();cpu=time.process_time()
costs={k:{"calls":0,"cpu_seconds":0.0,"wall_seconds":0.0,"bytes":0}for k in("pin","json","aggregate_parse","unit_parse")}
phases=[]
def phase(label):
 row={"stage":label,"cpu_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,"maxrss_native_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 phases.append(row)
 with (D/"PHASE_TIMINGS.jsonl").open("ab") as stream:
  stream.write((json.dumps(row,sort_keys=True)+"\n").encode());stream.flush();os.fsync(stream.fileno())
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):
 start=time.monotonic();cp=time.process_time()
 result=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
 row=costs["pin"];row["calls"]+=1;row["bytes"]+=len(b);row["cpu_seconds"]+=time.process_time()-cp;row["wall_seconds"]+=time.monotonic()-start
 return result
def enc(x):
 start=time.monotonic();cp=time.process_time()
 result=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 row=costs["json"];row["calls"]+=1;row["bytes"]+=len(result);row["cpu_seconds"]+=time.process_time()-cp;row["wall_seconds"]+=time.monotonic()-start
 return result
def abi_json(value):
 if isinstance(value,bytes):return {"bytes_hex":value.hex(),"ascii":value.decode("ascii")}
 if isinstance(value,(list,tuple)):return [abi_json(x)for x in value]
 if isinstance(value,dict):return {k:abi_json(v)for k,v in value.items()}
 return value
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def obj(b):return json.loads(b,object_pairs_hook=unique)
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular complete input")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p,w=None):
 s=physical(p);b=p.read_bytes();need(physical(p)==s,"stable complete read")
 if w:
  a=pin(b)
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(a[k]==w[k],"exact input "+str(p)+" "+k)
 return b,s
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete saved readback");return dict(**pin(b),physical=physical(p))
def once(b,a,z):
 need(b.count(a)==1,"unique exact whole replacement");return b.replace(a,z)
request=sys.stdin.buffer.read(1048577);need(len(request)<=1048576,"bounded complete request");q=obj(request)
need(read(Path(__file__))[0]==q["controller"].encode(),"actual full controller equals frozen request source")
parent=Path(q["parent_package"]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);D=out/"evidence";D.mkdir();PK=out/"package"
save(D/"REQUEST.json",request);save(D/"PREPARE_SHARED_SOURCE_PROFILE.py",q["controller"].encode())
report=dict(schema="heptatorch.sgd.final96-on-fixed4483.full113-source-profile.v1",status="FAIL",native_executed=False,source_VM_executed=False,Torch_executed=False,whole_Owner_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,parent_native_qualification_inherited=False,exported_generic_modes_or_widths_independently_qualified=False,source_proofs=q["source_proofs"])
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"exact isolated assertion-enabled source observer")
 pr,pphys=read(parent/"PROFILE.json",q["parent_profile"]);P=obj(pr)
 br,bphys=read(parent/P["builder"]["path"],P["builder"]);need(pin(br)==q["builder"],"fixed original full builder")
 B=types.ModuleType("original_complete_builder");B.__file__=str(parent/P["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==P["original14_limits"]==q["original14_limits"],"all original14 unchanged")
 cache_source=q["aggregate_parse_cache"].encode()
 need(pin(cache_source)==dict(bytes=4020,sha256="b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8",git_blob_sha="9c76014845573b9c3f17b357c371f2abe6902407"),"exact shared cache complete source")
 cache_module=types.ModuleType("exact_aggregate_cache");cache_module.__file__=str(D/"AGGREGATE_PARSE_CACHE.py")
 exec(compile(cache_source,cache_module.__file__,"exec"),cache_module.__dict__)
 aggregate_cache=cache_module.AggregateParseCache(br,B.LIMITS)
 aggregate_cache.install(B,br,"complete-source64-parent-and-candidate")
 cached_parse=B.parse_source
 def measured_parse(raw,unit=False):
  start=time.monotonic();cp=time.process_time()
  try:return cached_parse(raw,unit=unit)
  finally:
   row=costs["unit_parse" if unit else "aggregate_parse"];row["calls"]+=1;row["bytes"]+=len(raw);row["cpu_seconds"]+=time.process_time()-cp;row["wall_seconds"]+=time.monotonic()-start
 B.parse_source=measured_parse
 save(D/"AGGREGATE_PARSE_CACHE.py",cache_source)
 abi_encoder_source=q["abi_json_encoder"].encode()
 need(pin(abi_encoder_source)==dict(bytes=2122,sha256="c283f5a874e44f3b897400905c7f28b1cdf821562c40472e9d7b39660564a297",git_blob_sha="8f1db82268f199b3d9b22cc277fb4bd3edc05e33"),"exact complete ABI serializer source")
 ABI=types.ModuleType("exact_retained_ABI_encoder");ABI.__file__=str(D/"EXACT_RETAINED_ABI_JSON.v1.py")
 exec(compile(abi_encoder_source,ABI.__file__,"exec"),ABI.__dict__)
 save(D/"EXACT_RETAINED_ABI_JSON.v1.py",abi_encoder_source)
 phase("controls_and_parent_profile")
 rp="source82/tools/current_runtime/source/runtime.hepta";up="source82/tools/current_runtime/source/units/scan3920v1_24.hepta";mp=P["source_manifest"]
 rb,rphys=read(parent/rp,q["parent_runtime"]);rb_identity=pin(rb);need(rb_identity["sha256"]==P["files"][rp]["sha256"] and len(rb)==P["files"][rp]["bytes"],"parent runtime full profile binding")
 ub,uphys=read(parent/up,P["files"][up]);mb,mphys=read(parent/mp,P["files"][mp]);M0=obj(mb)
 need(pin(ub)==q["pre_SGD_complete_unit_pin"],"exact frozen55 whole original unit in this parent")
 final=q["final_complete_unit"].encode();need(pin(final)==q["candidate_unit_expected"],"exact complete final96 source")
 need(pin(final)["git_blob_sha"]=="06304096f2b77005efc4f128aafc2ab81e3b8cbe","specific source-proved and separately native-observed final unit")
 parsed=B.parse_source(rb);pu=B.parse_source(ub,unit=True);fu=B.parse_source(final,unit=True)
 need(parsed["functions"]==4483 and len(pu["definitions"])==55 and len(fu["definitions"])==96,"complete fixed4483/55/final96 populations")
 phase("first_parent_and_two_unit_parses")
 need(len(pu["imports"])==53 and len(fu["imports"])==89 and len(fu["signatures"])==185,"exact53 retained plus36 added imports and185 declarations")
 need(set(pu["definitions"])<=fu["definitions"].keys() and set(pu["imports"])<=fu["imports"].keys(),"no original defined or imported name removed")
 changed={n:dict(before=b,after=fu["definitions"][n]) for n,b in pu["definitions"].items() if fu["definitions"][n]!=b}
 added={n:b for n,b in fu["definitions"].items() if n not in pu["definitions"]}
 changed_names=["sgd_scalar64_command_v1","r43_sgd_add_new_v2","r43_sgd_add_tensor_v2","r43_sgd_command_v2","r43_sgd_fill_v2","r43_sgd_scale_tensor_v2","r43_sgd_step_v2","r43_sgd_command_v3"]
 need(list(changed)==changed_names and len(added)==41,"exact8 replacements and41 complete additions")
 need([n for n in fu["definitions"]if n in pu["definitions"]]==list(pu["definitions"]),"original55 definition order preserved")
 need([n for n in fu["imports"]if n in pu["imports"]]==list(pu["imports"]),"original53 import order preserved")
 need([n for n in fu["exports"]if n in pu["exports"]]==pu["exports"],"original55 public export order preserved")
 need(all(fu["signatures"][n]==s for n,s in pu["signatures"].items()),"all108 original complete declared ABIs preserved")
 def import_lines(raw):return {m[1].decode():m[0] for m in B.HEADER.finditer(raw) if m[5]==b"external()"}
 old_import_lines=import_lines(ub);new_import_lines=import_lines(final)
 need(all(new_import_lines[n]==line for n,line in old_import_lines.items()),"all53 original complete import lines byte-identical")
 need(not set(added)&parsed["signatures"].keys(),"all41 helper names fresh in whole parent")
 before_bindings={}
 def bind_before(p,sha=None):
  data,ph=read(p);need(sha is None or pin(data)["sha256"]==sha,"complete original builder old binding")
  before_bindings[p.relative_to(parent).as_posix()]=dict(**pin(data),physical=ph);return data
 oldwhole,oldunits,oldsummary=B.check_sources(M0,parent/"source82/tools/current_runtime/source",bind_before)
 need(oldwhole==rb and len(oldunits)==64 and oldsummary["complete_core_bodies_matched"]==4483,"all original64 gates on complete parent")
 phase("parent_complete64_gates")
 units_census=[];public_callers=[]
 for entry,data,unit in oldunits:
  need(not set(added)&unit["signatures"].keys(),"new helper names absent from every old64 declaration")
  refs=[dict(caller=n,target=match[1].decode(),body_offset=match.start(),exact_line=body[body.rfind(b"\n",0,match.start())+1:body.find(b"\n",match.end())].decode())for n,body in unit["definitions"].items()for match in B.CALL.finditer(body)if match[1].decode()in changed]
  public_callers.extend(dict(unit=entry["name"],**x)for x in refs)
  units_census.append(dict(name=entry["name"],whole_source=pin(data),definitions=len(unit["definitions"]),imports=len(unit["imports"]),changed_public_imports=sorted(set(unit["imports"])&set(changed)),changed_public_exports=sorted(set(unit["exports"])&set(changed)),complete_changed_public_call_sites=refs))
 need(len(units_census)==64,"whole64 parent references")
 del oldwhole,oldunits;gc.collect()
 phase("parent_call_census")
 runtime_edits=[]
 def edit(data,a,b,log,kind,name):
  need(data.count(a)==1,"unique whole edit "+name);at=data.index(a);result=data[:at]+b+data[at+len(a):]
  log.append(dict(kind=kind,name=name,offset=at,full_before=a.decode(),full_after=b.decode()));return result
 nr=rb
 for name,row in changed.items():
  a=row["before"];b=row["after"];need(parsed["definitions"][name]==a,"complete original body equals owning unit "+name)
  need(B.signature(B.HEADER.match(a))==B.signature(B.HEADER.match(b)),"complete retained public signature "+name)
  nr=edit(nr,a,b,runtime_edits,"whole_retained_function_replace",name)
 addition=b"".join(added.values());need(nr.endswith(b"\nend\n")and addition.startswith(b"fn "),"strict original no-extra-LF append boundary")
 runtime_edits.append(dict(kind="whole41_helpers_append",name="all41_final_unit_additions",offset=len(nr),full_before="",full_after=addition.decode()));nr+=addition
 def inverse(data,log):
  for e in reversed(log):
   at=e["offset"];a=e["full_before"].encode();b=e["full_after"].encode();need(data[at:at+len(b)]==b,"complete inverse slice")
   data=data[:at]+a+data[at+len(b):]
  return data
 need(inverse(nr,runtime_edits)==rb,"entire runtime inverse")
 nr_identity=pin(nr)
 np=B.parse_source(nr);need(np["functions"]==4524,"exact complete4524 runtime")
 phase("whole_runtime_edits_and_candidate_parse")
 need(np["definitions"].keys()==parsed["definitions"].keys()|set(added),"whole4524 definition population")
 retained=set(parsed["definitions"])
 for name in retained:
  expected=changed[name]["after"] if name in changed else parsed["definitions"][name]
  need(np["definitions"][name]==expected,"all4483 complete retained bodies or exact8 replacements")
  need(np["signatures"][name]==parsed["signatures"][name],"all4483 original ABI tuples")
 for name,body in added.items():need(np["definitions"][name]==fu["definitions"][name]==body,"every41 complete body matches actual owning unit")
 for name,body in fu["definitions"].items():
  h=B.HEADER.match(body);en=re.search(rb"entry\((\w+)\)\n",h[0]);bh=re.search(rb"^block "+en[1]+rb"\(([^\n]*)\)$",body,re.M)
  need(bh and h[2]==bh[1],"all96 exact named typed header/entry tuples")
  names=[]
  for line in re.findall(rb"^block \w+\(([^\n]*)\)$",body,re.M):names.extend(v.split(b":")[0]for v in line.split(b",")if v)
  names.extend(re.findall(rb"^  (\w+):\w+ = ",body,re.M));need(len(names)==len(set(names)),"all96 unique global SSA names")
 new_refs={n:[]for n in added}
 for caller,targets in np["calls"].items():
  for target in targets&set(added):new_refs[target].append(caller)
 need(all(set(cs)<=set(added)|set(changed) for cs in new_refs.values()),"all41 new helper callers covered by complete changed/addition bodies")
 phase("all_source_body_ABI_SSA_and_calls")
 M1=copy.deepcopy(M0);M1["name"]=q["new_profile"];M1["runtime"].update(sha256=nr_identity["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
 hit=[u for u in M1["units"]if u["name"]=="scan3920v1_24"];need(len(hit)==1 and "expected_object_sha256"not in hit[0],"one affected source unit without inherited ELF pin")
 hit[0]["sha256"]=pin(final)["sha256"];nm=enc(M1)
 NP=copy.deepcopy(P);NP["name"]=M1["name"]
 need(NP["expected_native_sha256"]is None and "expected_native_sha256"not in M1,"no inherited complete image pin")
 for p,data in((rp,nr),(up,final),(mp,nm)):NP["files"][p]=dict(bytes=len(data),sha256=pin(data)["sha256"])
 NP["source_counts"]={k:np[k]for k in("functions","blocks","instructions")};NP["source_counts"]["units_planned"]=64
 NP["source_derivation"]=dict(schema="heptatorch.public-SGD-final96-on-complete4483.source.v1",parent_profile=pin(pr),parent_runtime=rb_identity,parent_source_derivation=P["source_derivation"],all_original14_limits_unchanged=True,changed_original_function_names=changed_names,new_function_names=list(added),original_function_ABIs_retained=4483,original_unit_defined_ABIs_retained=55,original_unit_imports_retained=53,new_existing_provider_imports=36,public_wire_versions_preserved=[1,2,3,4],baseline_unit=pin(ub),final_unit=pin(final),generic_physical_exports_not_independently_qualified=True,source_proofs=q["source_proofs"],whole_Owner_preconditions_proven=False,parent_native_qualification_inherited=False,native_qualification=None,full_SOURCE_admission=False,Core_gate_grant_issued=False)
 npr=enc(NP)
 revp=copy.deepcopy(NP)
 for k in("name","source_derivation","source_counts"):revp[k]=P[k]
 for p in(rp,up,mp):revp["files"][p]=P["files"][p]
 need(enc(revp)==pr,"complete profile inverse")
 revm=copy.deepcopy(M1)
 for k in("name","runtime","units"):revm[k]=M0[k]
 need(enc(revm)==mb,"complete manifest inverse")
 phase("manifest_profile_full_inverse")
 expected=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]}
 need(len(expected)==113 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==expected,"exact original113 physical inventory")
 changed_files={rp:nr,up:final,mp:nm,"PROFILE.json":npr};census=[]
 for p in sorted(expected):
  w=q["parent_profile"]if p=="PROFILE.json"else P["builder"]if p==P["builder"]["path"]else P["stack_inspector"]if p==P["stack_inspector"]["path"]else P["files"][p]
  raw,oldphys=read(parent/p,w);data=changed_files.get(p,raw);newpin=save(PK/p,data)
  census.append(dict(path=p,parent=pin(raw),candidate=pin(data),changed=raw!=data,parent_physical_before=oldphys,parent_physical_after=physical(parent/p),candidate_physical=newpin["physical"]))
 need(len(census)==113 and sum(x["changed"]for x in census)==4,"all113 only runtime/unit24/manifest/profile changed")
 phase("all113_write_full_readback")
 call_relation=dict(schema="heptatorch.complete64-final96-on4483-call-import-export-relation.v1",original55_unit=pin(ub),final96_unit=pin(final),original_complete_declared_signatures=abi_json(pu["signatures"]),new36_imports={n:line.decode()for n,line in new_import_lines.items()if n not in old_import_lines},retained53_imports={n:line.decode()for n,line in old_import_lines.items()},whole_original64=units_census,aggregate_parent_runtime=rb_identity,aggregate_parent_function_population=4483,complete_parent_changed_public_call_sites=public_callers,new_runtime=nr_identity,new_function_population=4524,complete_new41_helper_callers=new_refs,scope=dict(physical_exports_changed_only_for_new_profile=True,old_frozen_profiles_unchanged=True,arbitrary_generic_exported_modes_and_widths_not_qualified=True,original_public_wire_versions=[1,2,3,4],full_Owner_preconditions_not_proven=True))
 save(D/"COMPLETE64_CALL_IMPORT_EXPORT_RELATION.json",enc(call_relation))
 complete_ABI_bytes,complete_ABI_serialization_stats=ABI.encode_all_retained(parsed["signatures"],np["signatures"],sorted(retained))
 save(D/"ALL4483_RETAINED_ABI.json",complete_ABI_bytes)
 relation=dict(schema="heptatorch.complete-final96-on4483-source-profile-inverses.v1",runtime=dict(parent=rb_identity,candidate=nr_identity,edits=runtime_edits,whole_reverse_equal=True),unit=dict(full_before=ub.decode(),full_after=final.decode(),whole_replace_forward_equal=True,whole_replace_reverse_equal=True,retained55_complete_ABIs=abi_json(pu["signatures"]),retained53_full_import_lines={n:line.decode()for n,line in old_import_lines.items()}),manifest=dict(full_before=mb.decode(),full_after=nm.decode(),whole_inverse_equal=True),profile=dict(full_before=pr.decode(),full_after=npr.decode(),whole_inverse_equal=True),all_other_complete_runtime_bodies_unchanged=4475,new41_physically_exported_names=list(added),all_original4483_public_ABIs_preserved=True,source_profiles_not_equated=True)
 save(D/"COMPLETE_SOURCE_PROFILE_INVERSES.json",enc(relation));save(D/"ALL113_BINDINGS.json",enc(census));save(D/"PARENT_UNIT55.hepta",ub);save(D/"CANDIDATE_UNIT96.hepta",final)
 source_counts={k:np[k]for k in("functions","blocks","instructions")}
 del parsed,np,pu,fu,rb,ub;gc.collect()
 phase("complete_evidence_ABI_JSON_and_inverse")
 bindings={}
 def bind(p,sha=None):
  data,ph=read(p);need(sha is None or pin(data)["sha256"]==sha,"complete original builder new binding")
  bindings[p.relative_to(PK).as_posix()]=dict(**pin(data),physical=ph);return data
 whole,units,summary=B.check_sources(M1,PK/"source82/tools/current_runtime/source",bind)
 need(whole==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4524,"all original64 source gates after complete propagation")
 need(all(not set(unit["imports"])&set(added)for entry,_,unit in units if entry["name"]!="scan3920v1_24"),"no cross-unit imported new41 generic helper")
 need(len(nr)<=33554432 and len(final)<=B.LIMITS["source_bytes"],"original aggregate transport and unit source cap")
 providers={name:dict(unit=entry["name"],signature=abi_json(unit["signatures"][name]),complete_body=pin(unit["definitions"][name]))for entry,_,unit in units for name in unit["exports"]}
 import_binding={n:dict(full_import=line.decode(),provider=providers[n])for n,line in new_import_lines.items()}
 need(len(import_binding)==89,"all89 complete actual provider roles")
 save(D/"ALL89_ACTUAL_IMPORT_PROVIDERS.json",enc(import_binding))
 phase("candidate_complete64_and_provider_proof")
 zpath=D/"complete-package.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(expected):z.writestr(p,(PK/p).read_bytes())
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==sorted(expected),"all113 ZIP paths")
  for row in census:need(pin(z.read(row["path"]))==row["candidate"],"all113 complete member CRC/SHA/Git/EOF")
 for row in census:need(physical(parent/row["path"])==row["parent_physical_before"],"final original physical identities unchanged")
 phase("complete113_ZIP_CRC_and_final_read")
 need(read(Path(__file__))[0]==q["controller"].encode(),"actual complete source controller unchanged")
 report.update(parent_profile=pin(pr),candidate_profile=pin(npr),source=nr_identity,unit24=pin(final),source_counts=source_counts,original14_limits=B.LIMITS,old_source_summary=oldsummary,source_summary=summary,old_all64_source_bindings=before_bindings,all64_source_bindings=bindings,all113_file_count=113,unchanged_complete_files=109,complete_package_zip=pin(zpath.read_bytes()),all_other_complete_function_bodies_unchanged=4475,retained_runtime_ABIs=4483,new_helper_functions=41,removed_old_functions=0,changed_retained_whole_functions=8,original_unit55_ABIs_retained=True,original53_imports_retained=True,all89_actual_providers_bound=True,whole_old64_and_new64_source_checks=True,old_public_wire_versions_preserved=[1,2,3,4])
 need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual original10CPU15wall source budget")
 report["status"]="PASS_COMPLETE_FINAL96_ON_FIXED4483_SOURCE_PROFILE_ORIGINAL64_GATES_ONLY"
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
if "aggregate_cache" in globals():report.update(aggregate_parse_cache=aggregate_cache.snapshot(),aggregate_cache_source=pin(cache_source),actual_source_constructor=pin(q["controller"].encode()),historical_source_constructor=dict(bytes=18499,sha256="e9ddb12556671e562b1a51514dfa22155e52d4171c9fc6974cc2e21231afbcd2",git_blob_sha="e2c4eb2bfae1fb94a982714218658e1ab15d0257"))
report.update(phase_timings=phases,unchanged_operation_costs=copy.deepcopy(costs),stage_diagnostic_added=True)
if "complete_ABI_serialization_stats" in globals():report.update(exact_ABI_JSON_source=pin(abi_encoder_source),complete_ABI_serialization_stats=complete_ABI_serialization_stats,complete_ABI_witness=pin(complete_ABI_bytes))
report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,python=sys.version,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
report_raw=enc(report);save(D/"REPORT.json",report_raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],error=report.get("error"),report=pin(report_raw),source=report.get("source"),candidate_profile=report.get("candidate_profile")),sort_keys=True))
sys.exit(0 if report["status"].startswith("PASS_")else 1)
