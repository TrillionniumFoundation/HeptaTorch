"""Exact complete32 source composition and explicit original-model donor view.
Physical source, ABI, DAG, SSA and CFG are never projected. No native qualification.
"""
import base64,copy,contextlib,hashlib,io,json,re,sys,types,zlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
PREFIX="tools/current_runtime/source/"
EF9B={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
I25={"bytes":37677,"sha256":"f774b5acfd11bdeacd0eb37eca6d37406defb42797ec3ed778b4d1d5faff0d1d"}
FINAL_RUNTIME={"bytes":15627348,"sha256":"9a7ad540cbfd7c338be8249ae9663ccb3968e232568f787d0c5b594eee05e54a"}
CONTROLS7={"bytes":1292625,"sha256":"1c7a9d1c4e6ae4fd3a120113404ff9b39098db972df25bf12bcb729a24b12d74"}
SUPPORT={"rng03":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865","owners":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"complete bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def plain(v):
 if isinstance(v,bytes):return {"complete_bytes_hex":v.hex()}
 if isinstance(v,dict):return {str(k):plain(x)for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [plain(x)for x in v]
 if isinstance(v,set):return [plain(x)for x in sorted(v)]
 return v
def copied(groups):return {g:dict(files)for g,files in groups.items()}
def check_groups(U,groups,index):
 for group,directory,count in U.GROUPS:
  need(len(groups[group])==count and set(groups[group])==set(index[group]),"exact110 membership "+group)
  for name,raw in groups[group].items():need(pin(raw)==ident(index[group][name]),"complete110 identity "+group+"/"+name)
def manifest_for(U,M,previous,after):
 old_raw=previous["source82"][MP];old=U.parse(old_raw);new=copy.deepcopy(old)
 need(U.enc(old)==old_raw and "expected_native_sha256"not in old,"canonical unqualified original manifest")
 parsed=M.parse_source(after["source82"][RP])
 new["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 changes=[]
 for entry in new["units"]:
  path=PREFIX+entry["path"]
  if previous["source82"][path]!=after["source82"][path]:
   need("expected_object_sha256"not in entry,"no inherited selected object identity")
   entry["sha256"]=pin(after["source82"][path])["sha256"];changes.append(entry["name"])
 raw=U.enc(new);back=copy.deepcopy(new);back["runtime"]=copy.deepcopy(old["runtime"])
 for entry,prior in zip(back["units"],old["units"]):
  need(set(entry)==set(prior)and entry["name"]==prior["name"]and entry["path"]==prior["path"],"exact ordered manifest fields")
  entry["sha256"]=prior["sha256"]
 need(U.enc(back)==old_raw,"whole complete manifest inverse")
 after["source82"][MP]=raw
 return new,dict(before=pin(old_raw),after=pin(raw),whole_before_utf8=old_raw.decode(),whole_after_utf8=raw.decode(),changed_unit_names=changes,whole_inverse=True)
def original_gate(M,groups,base):
 manifest=json.loads(groups["source82"][MP]);root=base/"source82"/"tools/current_runtime/source"
 mapping={str(base/"source82"/name):raw for name,raw in groups["source82"].items()}
 def read(path,digest=None):
  need(str(path)in mapping,"complete donor82 parser boundary")
  raw=mapping[str(path)];need(digest is None or pin(raw)["sha256"]==digest,"exact donor parser input")
  return raw
 return M.check_sources(manifest,root,read)
def build25(U,M,donor,S,T):
 after=copied(donor);body_proofs={}
 after["source82"][RP],body_proofs["runtime"]=T.apply_bodies(donor["source82"][RP],S)
 old_manifest=U.parse(donor["source82"][MP]);entries={e["name"]:e for e in old_manifest["units"]}
 can=S["canonical"]["whole_utf8"].encode()
 external=can.split(b"\n",1)[0].replace(b"entry(b0)",b"external()")+b"\n";imports=[]
 for owner,e in sorted(S["owners"].items()):
  path=PREFIX+entries[owner]["path"];old=donor["source82"][path]
  need(pin(old)==e["before"],"whole25 owner preimage")
  body,proof=T.apply_bodies(old,S,owner=owner);body_proofs[owner]=proof
  if e["append_getw_import"]:
   need(external not in body,"no preexisting canonical declaration")
   body+=external;imports.append(dict(owner=owner,path=path,whole_added_utf8=external.decode()))
  back=body
  if e["append_getw_import"]:
   need(back.endswith(external)and back.count(external)==1,"complete appended import inverse");back=back[:-len(external)]
  back,_=T.apply_bodies(back,S,owner=owner,reverse=True)
  need(back==old,"complete25 owner inverse");after["source82"][path]=body
 need(len(imports)==16,"exact16 canonical imports")
 manifest,mp=manifest_for(U,M,donor,after)
 return after,dict(body_proofs=body_proofs,imports=imports,manifest=mp)
def build7(U,M,donor,S,T):
 after=copied(donor);after["source82"][RP],rp=T.apply_runtime(donor["source82"][RP],S)
 entries={e["name"]:e for e in U.parse(donor["source82"][MP])["units"]};owners={}
 for name,e in S["functions"].items():
  owner=e["owner"];path=PREFIX+entries[owner]["path"];raw=donor["source82"][path]
  changed=T.apply_unit(raw,owner,S)
  need(T.apply_unit(changed,owner,S,reverse=True)==raw,"complete7 owner inverse")
  after["source82"][path]=changed;owners[owner]=dict(before=pin(raw),after=pin(changed))
 manifest,mp=manifest_for(U,M,donor,after)
 return after,dict(runtime=rp,owners=owners,manifest=mp)
def prepare(U,M,base,donor,fixed,T25,T7):
 need(pin(fixed["GETW32_EF9B_INDEX.original.json"])==EF9B and pin(fixed["GETW32_ACTUAL25_INDEX.original.json"])==I25,"fixed complete donor identities")
 I=U.parse(fixed["GETW32_EF9B_INDEX.original.json"]);J25=U.parse(fixed["GETW32_ACTUAL25_INDEX.original.json"])
 check_groups(U,donor,I)
 need(I["status"]=="PASS_INTEGRAL_LEAF_DIAGNOSTICS_AND_GRAPH_REQUEST_SOURCE_ONLY"and I["actual_source"]is True and I["actual_cold"]is None and I["actual_native"]is None,"exact semantic donor scope")
 need(J25["status"]=="PASS_GETW25_COMPONENT_APPLY_ONLY"and J25["actual_component_apply"]is True and J25["actual_source"]is None and J25["actual_cold"]is None and J25["actual_native"]is None,"exact actual25 component scope")
 S25=T25.validate_spec(fixed["GETW25_SPEC.json"]);S7=T7.validate_spec(fixed["GETW7_SPEC.json"])
 need(M.SUPPORT==SUPPORT and M.LIMITS==I["limits"]==J25["limits"]==S25["original_limits"]==S7["original_limits"]and len(M.LIMITS)==14,"original supports and14 limits")
 names25=set(S25["functions"]);names7=set(S7["functions"])
 need(len(names25)==25 and len(names7)==7 and not(names25&names7)and set(S25["owners"]).isdisjoint({e["owner"]for e in S7["functions"].values()}),"exact independent32 bodies and owners")
 need({e["name"]for e in S25["kept_aliases"]}==names7,"the original seven refused owners handled only by exact7 component")
 raw,units,summary=original_gate(M,donor,base);need(raw==donor["source82"][RP]and len(units)==64,"complete ef9b donor64")
 donor_p=M.parse_source(raw);need({k:donor_p[k]for k in("functions","blocks","instructions")}=={k:I[k]for k in("functions","blocks","instructions")},"donor aggregate")
 middle,p25=build25(U,M,donor,S25,T25);check_groups(U,middle,J25)
 physical,p7=build7(U,M,middle,S7,T7)
 alternative7,a7=build7(U,M,donor,S7,T7);alternative,a25=build25(U,M,alternative7,S25,T25)
 need(physical==alternative,"both complete110 composition orders")
 need(pin(physical["source82"][RP])==FINAL_RUNTIME,"published complete32 runtime")
 p=M.parse_source(physical["source82"][RP]);names=names25|names7
 need(p["signatures"]==donor_p["signatures"]and set(p["definitions"])==set(donor_p["definitions"]),"all original aggregate ABI and declarations")
 changed={n for n in donor_p["definitions"]if donor_p["definitions"][n]!=p["definitions"][n]}
 need(changed==names and len(changed)==32 and len(p["definitions"])-len(names)==4427,"exact32 complete bodies and4427 unchanged")
 for name in names:
  e=S25["functions"].get(name)
  before=e["before_utf8"].encode()if e else S7["functions"][name]["before"]["whole_utf8"].encode()
  after=e["after_utf8"].encode()if e else S7["functions"][name]["after"]["whole_utf8"].encode()
  need(donor_p["definitions"][name]==before and p["definitions"][name]==after,"complete32 exact function pin")
  need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"full original prototype and effects")
 for name in set(donor_p["definitions"])-names:
  need(p["definitions"][name]==donor_p["definitions"][name]and p["calls"][name]==donor_p["calls"][name],"all4427 complete other bodies/calls unchanged")
 need({k:p[k]for k in("functions","blocks","instructions")}==dict(functions=4459,blocks=44228,instructions=210797),"exact physical32 aggregate")
 for name,e in S7["dependencies"].items():need(p["definitions"][name]==e["whole_utf8"].encode(),"physical32 complete dependency")
 need(p["definitions"]["getw"]==S7["canonical"]["whole_utf8"].encode()==S25["canonical"]["whole_utf8"].encode(),"one physical canonical getter")
 owners=set(S25["owners"])|{e["owner"]for e in S7["functions"].values()};entries={e["name"]:e for e in U.parse(donor["source82"][MP])["units"]}
 changed_files={RP,MP}|{PREFIX+entries[n]["path"]for n in owners}
 actual={n for n in donor["source82"]if donor["source82"][n]!=physical["source82"][n]}
 need(actual==changed_files and len(actual)==34,"exact34 source files changed from ef9b")
 actual25={n for n in middle["source82"]if middle["source82"][n]!=physical["source82"][n]}
 need(actual25=={RP,MP}|{PREFIX+entries[e["owner"]]["path"]for e in S7["functions"].values()}and len(actual25)==9,"exact9 source files changed from actual25")
 for group,_,count in U.GROUPS:
  if group!="source82":need(physical[group]==middle[group]==donor[group],"all28 physical clients unchanged from ef9b")
 return dict(donor=copied(donor),donor_index=I,middle=middle,index25=J25,after=physical,manifest=U.parse(physical["source82"][MP]),donor_units=units,donor_summary=summary,donor_parsed=donor_p,physical_parsed=p,S25=S25,S7=S7,T25=T25,T7=T7,names=names,owners=owners,changed_files=sorted(changed_files),changed_from25=sorted(actual25),composition=dict(schema="r47.getw32.complete110.composition.v1",donor_index=EF9B,actual25_index=I25,physical_runtime=FINAL_RUNTIME,order25_then7=dict(first=p25,second=p7),order7_then25=dict(first=a7,second=a25),all110_both_orders_equal=True,changed_source_files=len(actual),unchanged_files=110-len(actual),changed_from_actual25=len(actual25),other101_files_equal_actual25=True,all28_clients_unchanged=True,original14_limits=M.LIMITS,old_SOURCE_cold_native_qualification_transferred=False))
def physical_gate(C,M,physical_runtime,units,summary):
 need(M.SUPPORT==SUPPORT and physical_runtime==C["after"]["source82"][RP]and len(units)==64,"whole physical final64")
 old_by={e["name"]:(e,b,p)for e,b,p in C["donor_units"]};new_by={e["name"]:(e,b,p)for e,b,p in units}
 need(list(old_by)==list(new_by)and summary["global_exports"]==C["donor_summary"]["global_exports"],"complete64 original ordered owners and exports")
 providers={name:e["name"]for e,b,p in units for name in p["exports"]};need(len(providers)==summary["global_exports"],"unique complete physical providers")
 rows=[];external=0;edges=[];removed_edges=[]
 for owner,(entry,old,p)in old_by.items():
  ae,new,z=new_by[owner];need(ae["name"]==entry["name"]and ae["path"]==entry["path"],"owner original path")
  need(p["exports"]==z["exports"]and set(p["definitions"])==set(z["definitions"]),"complete original owner exports and definitions")
  expected=dict(p["imports"]);added=[];removed=[]
  if owner in C["S25"]["owners"]and C["S25"]["owners"][owner]["append_getw_import"]:
   need("getw"not in expected,"exact new getter import");expected["getw"]=C["donor_parsed"]["signatures"]["getw"];added.append("getw")
  name="r43_local_getw_"+owner
  if name in C["S7"]["functions"]and C["S7"]["functions"][name]["removed_import"]is not None:
   e=C["S7"]["functions"][name];r=re.match(r"fn (\w+)\(",e["removed_import"]["whole_utf8"])[1]
   need(r in expected and "getw"not in expected,"one exact replaced unused declaration")
   del expected[r];expected["getw"]=C["donor_parsed"]["signatures"]["getw"];removed.append(r);added.append("getw")
  need(z["imports"]==expected and set(z["signatures"])==set(z["definitions"])|set(expected),"only exact declared external changes")
  for n,sig in p["signatures"].items():
   if n not in removed:need(z["signatures"][n]==sig,"all retained full signatures")
  for n,body in p["definitions"].items():
   expected_body=body if owner in SUPPORT else C["physical_parsed"]["definitions"][n]
   need(z["definitions"][n]==expected_body,"all whole physical owner bodies")
   if n not in C["names"]:need(z["calls"][n]==p["calls"][n],"all unchanged function calls")
  if owner not in C["owners"]:need(old==new,"other32 complete owners unchanged")
  if owner in C["S25"]["owners"]:need(len(z["signatures"])==C["S25"]["owners"][owner]["conservative_signatures_after"],"original25 signature count")
  if name in C["S7"]["functions"]:need(len(z["signatures"])==256,"all seven original signature limits")
  deps={providers[n]for n in expected}
  need(set(summary["module_dependencies"][owner])==deps,"exact physical declared-import DAG")
  prior=set(C["donor_summary"]["module_dependencies"][owner]);edges.extend([[owner,n]for n in sorted(deps-prior)]);removed_edges.extend([[owner,n]for n in sorted(prior-deps)])
  external+=sum(target.decode()in z["imports"]for target in M.CALL.findall(new))
  rows.append(dict(name=owner,before=pin(old),after=pin(new),imports_before=plain(p["imports"]),imports_after=plain(z["imports"]),original_signatures=plain(p["signatures"]),physical_signatures=plain(z["signatures"]),definitions_before={n:pin(b)for n,b in p["definitions"].items()},definitions_after={n:pin(b)for n,b in z["definitions"].items()},exports=plain(p["exports"]),added_imports=added,removed_unused_imports=removed,counts={k:z[k]for k in("functions","blocks","instructions")},complete_original_exports_ABI_and_exact_body_edits=True))
 need(external==25195,"physical original external count plus exact four minus directory and address calls")
 need(sum(len(e["added_imports"])for e in rows)==19 and sum(len(e["removed_unused_imports"])for e in rows)==3,"16 additions and3 exact import substitutions")
 return rows,external,dict(schema="r47.getw32.complete64-ABI-DAG.v1",before=C["donor_summary"],after=summary,all64=rows,new_edges=edges,removed_edges=removed_edges,support=SUPPORT,limits=M.LIMITS,physical_original64_builder_executed=True,all_original_exports_and_retained_ABI_preserved=True,exact19_added_three_removed_declarations=True,physical_source_not_projected=True)
def project(C,M,physical):
 t7=C["T7"];t25=C["T25"]
 middle,p7=t7.model_projection(physical,C["S7"]);restored,p25=t25.project_model_runtime(middle,C["S25"])
 need(middle==C["middle"]["source82"][RP]and restored==C["donor"]["source82"][RP],"entire actual25 and ef9b runtime reverse")
 first,_=t25.apply_bodies(physical,C["S25"],reverse=True);alternate,_=t7.apply_runtime(first,C["S7"],reverse=True)
 need(alternate==restored,"both complete32 runtime reverse orders")
 p=M.parse_source(restored);need(p==C["donor_parsed"],"entire parsed donor unchanged")
 rows=[]
 for name in sorted(C["names"]):
  rows.append(dict(name=name,before=pin(p["definitions"][name]),after=pin(C["physical_parsed"]["definitions"][name]),whole_before_utf8=p["definitions"][name].decode(),whole_after_utf8=C["physical_parsed"]["definitions"][name].decode()))
 proof=dict(schema="r47.getw32.explicit-whole-body-model-projection.v1",physical_runtime=pin(physical),intermediate_actual25_runtime=pin(middle),semantic_donor_runtime=pin(restored),semantic_donor_index=EF9B,whole_functions=rows,other4427_bodies_and_every_other_byte_unchanged=True,complete_parent_runtime_reconstructed=True,both_full_inverse_orders_equal=True,original_VM_code_unchanged=True,physical_source_SSA_CFG_ABI_not_projected=True,projection_for_original_semantic_model_execution_only=True,seven_full_body_model_required=True,projection25=p25,projection7=p7)
 return restored,p,proof
def replay7(C,U,here,out,fixed,write,read):
 model_old=fixed["GETW7_MODEL.original.py"];model=fixed["GETW7_MODEL_REPLAY.py"];proof=U.parse(fixed["GETW7_MODEL_CONTROL_INVERSE.json"])
 need(pin(model_old)==proof["before"]and pin(model)==proof["after"],"complete7 replay control endpoints")
 x=model_old
 for e in proof["edits"]:
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(a)==1,"one complete7 wrapper change");x=x.replace(a,b,1)
 need(x==model,"complete7 forward control inverse")
 for e in reversed(proof["edits"]):
  a=e["before_utf8"].encode();b=e["after_utf8"].encode();need(x.count(b)==1,"one complete7 inverse wrapper change");x=x.replace(b,a,1)
 need(x==model_old,"whole original7 controller restored")
 core=proof["whole_original_predicate_core"].encode();need(pin(core)==proof["predicate_core"]and model_old.count(core)==model.count(core)==1,"complete unchanged7 semantic core")
 oq=U.parse(fixed["GETW7_INPUTS.original.json"]);q=copy.deepcopy(oq);q["root"]=str(out/"seven-body-model")
 basis=out/"seven-model-donor";q["basis"]=str(basis)
 write(basis/"candidate/source82"/RP,C["donor"]["source82"][RP])
 q["index"]=dict(path=str(here/"GETW32_EF9B_INDEX.original.json"),**EF9B)
 q["spec"]=dict(path=str(here/"GETW7_SPEC.json"),**pin(fixed["GETW7_SPEC.json"]))
 q["owner_inverse"]["transport"]=dict(path=str(here/"GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64"),**pin(fixed["GETW7_COMPLETE_OWNER_INVERSE.json.zlib.b64"]))
 need(ident(q["original_vm"])==pin(fixed["SOURCE_MODEL.original.py"])and q["original_vm"]["whole_utf8"].encode()==fixed["SOURCE_MODEL.original.py"],"original7 VM exact current SOURCE VM")
 for name,e in C["S7"]["functions"].items():
  need(C["physical_parsed"]["definitions"][name]==e["after"]["whole_utf8"].encode(),"all7 actual physical candidates are executed")
 for name,e in C["S7"]["dependencies"].items():need(C["physical_parsed"]["definitions"][name]==e["whole_utf8"].encode(),"all actual physical complete reader dependencies")
 need(C["physical_parsed"]["definitions"]["getw"]==C["S7"]["canonical"]["whole_utf8"].encode(),"actual physical complete canonical getter")
 qraw=U.enc(q);write(out/"SEVEN_MODEL_INPUTS.json",qraw)
 write(out/"SEVEN_MODEL_REQUEST_INVERSE.json",dict(before=pin(fixed["GETW7_INPUTS.original.json"]),after=pin(qraw),whole_before_utf8=fixed["GETW7_INPUTS.original.json"].decode(),whole_after_utf8=qraw.decode(),changed_locator_fields=["root","basis","index/path","spec/path","owner_inverse/transport/path"],all_semantic_values_unchanged=True))
 mapped=copy.deepcopy(q);mapped["root"]=oq["root"];mapped["basis"]=oq["basis"];mapped["index"]["path"]=oq["index"]["path"];mapped["spec"]["path"]=oq["spec"]["path"];mapped["owner_inverse"]["transport"]["path"]=oq["owner_inverse"]["transport"]["path"]
 need(mapped==oq,"only exact five model path locations changed")
 m=types.ModuleType("_getw32_unchanged_full_seven_model");m.__file__=str(here/"GETW7_MODEL_REPLAY.py");sys.modules[m.__name__]=m
 argv=sys.argv;capture=io.StringIO();code=None
 try:
  sys.argv=[m.__file__,qraw.decode(),model.decode()]
  try:
   with contextlib.redirect_stdout(capture):exec(compile(model,m.__file__,"exec"),m.__dict__)
  except SystemExit as e:code=e.code
 finally:sys.argv=argv
 write(out/"SEVEN_MODEL_STDOUT.log",capture.getvalue().encode())
 need(code==0,"complete original7 core terminal")
 report_path=out/"seven-body-model/REPORT.json";rr=read(report_path);r=U.parse(rr)
 need(r["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and r["cases_per_function"]==186 and r["functions"]==7 and r["total_controls"]==1302 and r["mutation_controls"]==8,"all1302 and8 original complete predicates")
 for key in("all_owner_sources_complete_inverse","full_runtime_dependency_pins","all_return_error_memory_and_ordered_byte_reads_equal","added_call_and_block_per_path_explicit","all_original_VM_methods_unchanged"):need(r[key]is True,"original7 predicate "+key)
 controls=read(r["controls"]["path"]);need(pin(controls)==CONTROLS7==ident(r["controls"]),"exact complete deterministic1302/8 original result")
 transport=fixed["GETW7_COMPLETE_CONTROLS.original.json.zlib.b64"]
 need(transport.endswith(b"\n")and b"\n"not in transport[:-1],"canonical complete7 original controls transport")
 packed=base64.b64decode(transport[:-1],validate=True);z=zlib.decompressobj();old=z.decompress(packed)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(old)==CONTROLS7 and old==controls,"all old and current complete7 model values equal")
 return dict(schema="r47.getw32.original7-semantic-replay-binding.v1",report=dict(path=str(report_path),**pin(rr)),controls=r["controls"],original_controller=pin(model_old),replay_controller=pin(model),original_VM=pin(fixed["SOURCE_MODEL.original.py"]),physical_runtime=FINAL_RUNTIME,executed_physical_bodies={n:pin(C["physical_parsed"]["definitions"][n])for n in C["S7"]["functions"]},executed_physical_dependencies={n:pin(C["physical_parsed"]["definitions"][n])for n in list(C["S7"]["dependencies"])+["getw"]},all1302_and8_executed=True,complete_original_predicate_core_unchanged=True,all_original_VM_methods_unchanged=True,native_resource_qualification=False,outer_source_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648))
def inverse(U,C,index,which):
 donor=C["donor"]if which=="ef9b"else C["middle"];prior=C["donor_index"]if which=="ef9b"else C["index25"]
 inv=dict(schema="r47.getw32.complete110-inverse.v1",before_index=prior,after_index=index,groups={},whole_forward_inverse=True,exact_parent=which,all28_client_bytes_unchanged=True)
 for group,directory,count in U.GROUPS:
  inv["groups"][group]={}
  for name,b in donor[group].items():
   a=C["after"][group][name];inv["groups"][group][name]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
 return inv
