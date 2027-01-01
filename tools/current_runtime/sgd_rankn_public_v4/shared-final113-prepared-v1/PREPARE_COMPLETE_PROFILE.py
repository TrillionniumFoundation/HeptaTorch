#!/usr/bin/env python3
"""Full113 final shared loops, mode-first accessors, pure NaN and dead parameters; all original14 limits and complete inverses."""
import copy,gc,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
started=time.monotonic();cpu=time.process_time()
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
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
parent=Path(q["parent_package"]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);D=out/"evidence";D.mkdir();PK=out/"package"
save(D/"REQUEST.json",request);save(D/"PREPARE_SHARED_SOURCE_PROFILE.py",q["controller"].encode())
report=dict(schema="heptatorch.sgd.shared-loops-nan-dce.full113-source-profile.v1",status="FAIL",native_executed=False,source_VM_executed=False,Torch_executed=False,whole_Owner_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,parent_native_qualification_inherited=False,exported_generic_modes_or_widths_independently_qualified=False,source_proofs=q["source_proofs"])
try:
 pr,pphys=read(parent/"PROFILE.json",q["parent_profile"]);P=obj(pr)
 br,bphys=read(parent/P["builder"]["path"],P["builder"]);need(pin(br)==q["builder"],"fixed original fullbuilder")
 B=types.ModuleType("original_complete_builder");B.__file__=str(parent/P["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==P["original14_limits"]==q["original14_limits"],"all original14 unchanged")
 rp="source82/tools/current_runtime/source/runtime.hepta";up="source82/tools/current_runtime/source/units/scan3920v1_24.hepta";mp=P["source_manifest"]
 rb,rphys=read(parent/rp,P["files"][rp]);ub,uphys=read(parent/up,P["files"][up]);mb,mphys=read(parent/mp,P["files"][mp]);M0=obj(mb)
 parsed=B.parse_source(rb);pu=B.parse_source(ub,unit=True);baseline=q["pre_SGD_complete_unit"].encode()
 need(pin(baseline)==q["pre_SGD_complete_unit_pin"],"whole frozen pre-SGD unit");base=B.parse_source(baseline,unit=True)
 need(parsed["functions"]==4523 and len(pu["definitions"])==95 and len(base["definitions"])==55,"exact fixed parent and original baseline populations")
 removed=set(q["remove_names"]);changed=q["changed_whole_functions"];added=q["new_whole_functions"];covered_old_callers=removed|set(changed)
 need(len(removed)==7 and len(set(q["remove_names"]))==7,"all seven enumerated private names")
 need(len(changed)==10 and len(added)==8 and not (set(changed)|removed)&set(added) and not set(changed)&removed,"whole ten replacements and eight fresh helpers")
 need(removed<=pu["definitions"].keys()-base["definitions"].keys(),"every removed name introduced after original55-function unit")
 need(not removed&base["signatures"].keys(),"no original pre-SGD declared name removed")
 need(not set(added)&parsed["signatures"].keys() and not set(added)&pu["signatures"].keys(),"all eight new names fresh globally")
 need(all(pu["signatures"][n]==sig for n,sig in base["signatures"].items()),"every frozen baseline ABI retained before changes")
 before_bindings={}
 def bind_before(p,sha=None):
  data,ph=read(p);need(sha is None or pin(data)["sha256"]==sha,"complete original builder old binding");before_bindings[p.relative_to(parent).as_posix()]=dict(**pin(data),physical=ph);return data
 oldwhole,oldunits,oldsummary=B.check_sources(M0,parent/"source82/tools/current_runtime/source",bind_before)
 need(oldwhole==rb and len(oldunits)==64 and oldsummary["complete_core_bodies_matched"]==4523,"all original64 source gates before derivation")
 references=[];units_census=[]
 for entry,data,unit in oldunits:
  refs=[dict(caller=n,target=match[1].decode(),body_offset=match.start(),exact_line=body[body.rfind(b"\n",0,match.start())+1:body.find(b"\n",match.end())].decode())for n,body in unit["definitions"].items()for match in B.CALL.finditer(body)if match[1].decode()in removed]
  imports=sorted(set(unit["imports"])&removed);exports=sorted(set(unit["exports"])&removed)
  need(not imports,"no removed internal name is an import in any of64 complete units")
  need(not exports or entry["name"]=="scan3920v1_24","removed names exported only by their owning unit")
  for r in refs:
   need(r["caller"]in covered_old_callers,"every original removed-name reference is covered by the complete changed or removed body")
   references.append(dict(unit=entry["name"],**r))
  units_census.append(dict(name=entry["name"],whole_source=pin(data),definitions=len(unit["definitions"]),imports=len(unit["imports"]),removed_name_imports=imports,removed_name_exports=exports,removed_name_call_sites=refs))
 need(len(references)>0 and len(units_census)==64,"complete observed old references and64 census")
 for name,body in parsed["definitions"].items():
  targets=parsed["calls"][name]&removed
  need(not targets or name in covered_old_callers,"all4523 aggregate removed-name callers are covered by complete source relations")
 del oldunits,oldwhole;gc.collect()
 runtime_edits=[];unit_edits=[]
 def edit(data,a,b,log,kind,name):
  need(data.count(a)==1,"unique complete edit "+name);at=data.index(a);result=data[:at]+b+data[at+len(a):]
  log.append(dict(kind=kind,name=name,offset=at,full_before=a.decode(),full_after=b.decode()));return result
 nr=rb;nu=ub
 for name,row in changed.items():
  a=row["before"].encode();b=row["after"].encode()
  need(parsed["definitions"][name]==pu["definitions"][name]==a,"exact original whole changed function "+name)
  need(B.signature(B.HEADER.match(a))==B.signature(B.HEADER.match(b)),"original public or retained private ABI "+name)
  nr=edit(nr,a,b,runtime_edits,"whole_function_replace",name);nu=edit(nu,a,b,unit_edits,"whole_function_replace",name)
 for name in q["remove_names"]:
  body=parsed["definitions"][name];need(pu["definitions"][name]==body,"removed full body identical in both representations")
  nr=edit(nr,body,b"",runtime_edits,"unqualified_private_whole_function_remove",name)
  nu=edit(nu,body,b"",unit_edits,"unqualified_private_whole_function_remove",name)
 addition="".join(added.values()).encode()
 need(nr.endswith(b"\nend\n")and nu.endswith(b"\nend\n")and addition.startswith(b"fn "),"strict no-extra-LF append boundary")
 for data,log in((nr,runtime_edits),(nu,unit_edits)):
  log.append(dict(kind="whole_new_helpers_append",name="eight_shared_loop_nan_helpers",offset=len(data),full_before="",full_after=addition.decode()))
 nr+=addition;nu+=addition
 old_exports=re.search(rb"^exports\([^\n]*\)\n",ub,re.M);need(old_exports,"one complete old exports")
 new_exports=[n for n in pu["exports"]if n not in removed]+list(added)
 nex=b"exports("+b",".join(n.encode()for n in new_exports)+b")\n"
 nu=edit(nu,old_exports[0],nex,unit_edits,"complete_physical_exports","unit24_exports")
 def inverse(data,log):
  for e in reversed(log):
   at=e["offset"];a=e["full_before"].encode();b=e["full_after"].encode()
   need(data[at:at+len(b)]==b,"exact full inverse slice");data=data[:at]+a+data[at+len(b):]
  return data
 need(inverse(nr,runtime_edits)==rb and inverse(nu,unit_edits)==ub,"whole runtime and wholeunit exact reverse")
 need(pin(nu)==q["candidate_unit_expected"],"exact complete already-frozen final unit bytes including import/export order")
 np=B.parse_source(nr);nup=B.parse_source(nu,unit=True)
 need(np["functions"]==4524 and len(nup["definitions"])==96 and len(nup["imports"])==89 and len(nup["signatures"])==185,"derived4524 and96+89 exact populations")
 retained=set(parsed["definitions"])-removed
 need(np["definitions"].keys()==retained|set(added),"complete runtime body census")
 need(nup["definitions"].keys()==set(pu["definitions"])-removed|set(added),"complete unit body census")
 need(nup["imports"]==pu["imports"]and nup["exports"]==new_exports,"all89 import ABIs unchanged; exact new physical export list")
 for name in retained:
  expected=changed[name]["after"].encode()if name in changed else parsed["definitions"][name]
  need(np["definitions"][name]==expected,"whole unchanged/replaced runtime body "+name)
  need(np["signatures"][name]==parsed["signatures"][name],"all4516 retained runtime ABIs unchanged")
 for name,body in added.items():need(np["definitions"][name]==nup["definitions"][name]==body.encode(),"exact fresh shared body "+name)
 need(all(nup["signatures"][n]==sig for n,sig in base["signatures"].items()),"all baseline unit55 and original declared ABIs retained")
 for name,body in np["definitions"].items():
  need(not np["calls"][name]&removed,"no stale removed-name caller anywhere in4524 functions")
 for name,body in nup["definitions"].items():
  h=B.HEADER.match(body);en=re.search(rb"entry\((\w+)\)\n",h[0]);bh=re.search(rb"^block "+en[1]+rb"\(([^\n]*)\)$",body,re.M)
  need(bh and h[2]==bh[1],"all96 exact named typed header/entry tuples")
  names=[]
  for line in re.findall(rb"^block \w+\(([^\n]*)\)$",body,re.M):names.extend(v.split(b":")[0]for v in line.split(b",")if v)
  names.extend(re.findall(rb"^  (\w+):\w+ = ",body,re.M));need(len(names)==len(set(names)),"all96 unique global SSA names")
 new_refs={n:[]for n in added}
 for caller,targets in np["calls"].items():
  for target in targets&set(added):new_refs[target].append(caller)
 allowed_callers=set(added)|set(changed)
 need(all(set(cs)<=allowed_callers for cs in new_refs.values()),"all new helper callers enumerated within transformed functions")
 need(not set(added)&base["signatures"].keys(),"none of new generic helper names was original baseline ABI")
 M1=copy.deepcopy(M0);M1["name"]=q["new_profile"];M1["runtime"].update(sha256=pin(nr)["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
 hit=[u for u in M1["units"]if u["name"]=="scan3920v1_24"];need(len(hit)==1 and "expected_object_sha256"not in hit[0],"one affected unit without inherited machine pin")
 hit[0]["sha256"]=pin(nu)["sha256"];nm=enc(M1)
 NP=copy.deepcopy(P);NP["name"]=M1["name"]
 need(NP["expected_native_sha256"]is None and "expected_native_sha256"not in M1,"no inherited native result pin")
 for p,data in((rp,nr),(up,nu),(mp,nm)):NP["files"][p]=dict(bytes=len(data),sha256=pin(data)["sha256"])
 NP["source_counts"]={k:np[k]for k in("functions","blocks","instructions")};NP["source_counts"]["units_planned"]=64
 NP["source_derivation"]=dict(schema="heptatorch.public-SGD-shared-loops-nan-dce.source.v1",parent_profile=pin(pr),parent_source_derivation=P["source_derivation"],all_original14_limits_unchanged=True,changed_function_names=list(changed),removed_private_names=q["remove_names"],new_private_names=list(added),public_wire_versions_preserved=[1,2,3,4],baseline_unit=pin(baseline),generic_physical_exports_not_independently_qualified=True,source_proofs=q["source_proofs"],whole_Owner_preconditions_proven=False,parent_native_qualification_inherited=False,native_qualification=None,full_SOURCE_admission=False,Core_gate_grant_issued=False)
 npr=enc(NP)
 revp=copy.deepcopy(NP)
 for k in("name","source_derivation","source_counts"):revp[k]=P[k]
 for p in(rp,up,mp):revp["files"][p]=P["files"][p]
 need(enc(revp)==pr,"complete profile inverse")
 revm=copy.deepcopy(M1)
 for k in("name","runtime","units"):revm[k]=M0[k]
 need(enc(revm)==mb,"complete manifest inverse")
 expected=set(P["files"])|{"PROFILE.json",P["builder"]["path"],P["stack_inspector"]["path"]}
 need(len(expected)==113 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==expected,"full exact original113 physical inventory")
 changed_files={rp:nr,up:nu,mp:nm,"PROFILE.json":npr};census=[]
 for p in sorted(expected):
  w=q["parent_profile"]if p=="PROFILE.json"else P["builder"]if p==P["builder"]["path"]else P["stack_inspector"]if p==P["stack_inspector"]["path"]else P["files"][p]
  raw,oldphys=read(parent/p,w);data=changed_files.get(p,raw);newpin=save(PK/p,data)
  census.append(dict(path=p,parent=pin(raw),candidate=pin(data),changed=raw!=data,parent_physical_before=oldphys,parent_physical_after=physical(parent/p),candidate_physical=newpin["physical"]))
 need(len(census)==113 and sum(x["changed"]for x in census)==4,"all113 onlyfour complete files changed")
 call_relation=dict(schema="heptatorch.complete64-private-name-census.v1",pre_SGD_complete_unit=pin(baseline),pre_SGD_defined_names=list(base["definitions"]),pre_SGD_complete_declared_signatures=abi_json(base["signatures"]),all_removed_names_absent_from_pre_SGD_declarations=True,whole_original64=units_census,aggregate_runtime=pin(rb),aggregate_old_function_population=4523,complete_old_removed_name_call_sites=references,all_removed_name_callers_covered_by_whole_transformed_bodies=True,new_runtime=pin(nr),new_function_population=4524,complete_new_helper_callers=new_refs,scope=dict(physical_exports_changed_in_new_profile_only=True,old_frozen_profiles_unchanged=True,arbitrary_generic_exported_modes_and_widths_not_qualified=True,original_public_wire_versions=[1,2,3,4],full_Owner_preconditions_not_proven=True))
 save(D/"COMPLETE64_PRIVATE_CALL_IMPORT_EXPORT_RELATION.json",enc(call_relation))
 save(D/"ALL4516_RETAINED_ABI.json",enc([dict(name=n,parent=abi_json(parsed["signatures"][n]),candidate=abi_json(np["signatures"][n]),equal=True)for n in sorted(retained)]))
 relation=dict(schema="heptatorch.complete-shared-source-profile-inverses.v1",runtime=dict(parent=pin(rb),candidate=pin(nr),edits=runtime_edits,whole_reverse_equal=True),unit=dict(full_before=ub.decode(),full_after=nu.decode(),edits=unit_edits,whole_reverse_equal=True),manifest=dict(full_before=mb.decode(),full_after=nm.decode(),whole_inverse_equal=True),profile=dict(full_before=pr.decode(),full_after=npr.decode(),whole_inverse_equal=True),all_other_complete_runtime_bodies_unchanged=len(retained)-len(changed),new_private_exported_names=list(added),removed_private_exported_names=q["remove_names"],removed_old_names_absent_from_baseline_declarations=True,all_original_public_ABIs_preserved=True)
 save(D/"COMPLETE_SOURCE_PROFILE_INVERSES.json",enc(relation));save(D/"ALL113_BINDINGS.json",enc(census));save(D/"PRE_SGD_UNIT24.hepta",baseline)
 source_counts={k:np[k]for k in("functions","blocks","instructions")}
 del parsed,np,pu,nup,rb,ub;gc.collect()
 bindings={}
 def bind(p,sha=None):
  data,ph=read(p);need(sha is None or pin(data)["sha256"]==sha,"complete original builder new binding");bindings[p.relative_to(PK).as_posix()]=dict(**pin(data),physical=ph);return data
 whole,units,summary=B.check_sources(M1,PK/"source82/tools/current_runtime/source",bind)
 need(whole==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4524,"full original64 source gates after propagation")
 need(all(not set(unit["imports"])&removed for _,_,unit in units),"no dangling internal import in complete new64 units")
 need(all(not set(unit["imports"])&set(added)for entry,_,unit in units if entry["name"]!="scan3920v1_24"),"new generic helpers have no cross-unit importer")
 need(len(nr)<=33554432 and len(nu)<=B.LIMITS["source_bytes"],"original total transport and unit source cap")
 zpath=D/"complete-package.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in sorted(expected):z.writestr(p,(PK/p).read_bytes())
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==sorted(expected),"all113 ZIP paths")
  for row in census:need(pin(z.read(row["path"]))==row["candidate"],"all113 complete member CRC/SHA/Git/EOF")
 for row in census:need(physical(parent/row["path"])==row["parent_physical_before"],"final original physical identities unchanged")
 report.update(parent_profile=pin(pr),candidate_profile=pin(npr),source=pin(nr),unit24=pin(nu),original14_limits=B.LIMITS,old_source_summary=oldsummary,source_summary=summary,old_all64_source_bindings=before_bindings,all64_source_bindings=bindings,all113_file_count=113,unchanged_complete_files=109,complete_package_zip=pin(zpath.read_bytes()),all_other_complete_function_bodies_unchanged=4506,retained_runtime_ABIs=4516,new_helper_functions=8,removed_new_private_helpers=7,changed_retained_whole_functions=10,whole_old64_and_new64_source_checks=True,old_public_wire_versions_preserved=[1,2,3,4])
 need(time.process_time()-cpu<=10 and time.monotonic()-started<=15,"actual original10CPU15wall source budget")
 report["status"]="PASS_COMPLETE_SHARED_FINAL_SOURCE_PROFILE_ORIGINAL64_GATES_ONLY"
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,python=sys.version,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
save(D/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],error=report.get("error"),report=pin(enc(report)),source=report.get("source"),candidate_profile=report.get("candidate_profile")),sort_keys=True))
sys.exit(0 if report["status"].startswith("PASS_")else 1)
