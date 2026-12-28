"""Compose two exact query-body components above the complete unroll endpoint.
Every physical gate reads the combined candidate. Each semantic projection is
explicit and backed by the unchanged complete component model and whole inverse.
"""
import base64,copy,hashlib,zlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/scan3920v1_27.hepta"
NAME="native_f32_graph_external_owner_r46_v1"
PARENT={"bytes":38145,"sha256":"7ce1dd7140cc4969613f1d9352b1d09b7146aeaef5beafffdb6c6f29847c2973"}
RUNTIME={"bytes":15630338,"sha256":"78f9a5d748391c51783591069207fc2e985020e564dbfc4228680e8a6020e1d2"}
UNIT={"bytes":697806,"sha256":"41b4c51593545b5885cd8c488061a88992b5c8d136f696d1e173a539721ca66e"}
COUNTS=dict(functions=4459,blocks=44228,instructions=210873,external_calls=25196,unit_count=64)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(raw,before,after):
 need(raw.count(before)==1,"one whole exact body")
 out=raw.replace(before,after,1);need(out.count(after)==1 and out.replace(after,before,1)==raw,"complete unique body inverse");return out
def prepare(U,M,G,C32,fixed,QT,Original,Loop,LT,DT,Physical):
 L=Loop.prepare(U,M,G,C32,fixed,QT,Original,LT)
 S=U.parse(fixed["directory/SPEC.json"]);need(S["function"]==NAME and S["owner"]=="scan3920v1_27"and OWNER=="tools/current_runtime/source/units/"+S["owner"]+".hepta","same one physical query owner")
 need(fixed["directory/UNROLL_SPEC.original.json"]==fixed["unroll/SPEC.json"]and fixed["directory/DIRECT_LOOP_SPEC.original.json"]==fixed["loop/SPEC.json"],"complete original two component specifications")
 need(pin(fixed["directory/UNROLL_SPEC.original.json"])==S["reader_specification"]and pin(fixed["directory/DIRECT_LOOP_SPEC.original.json"])==S["direct_loop_specification"],"fixed full reader and loop provenance")
 need(fixed["directory/SOURCE_MODEL.original.py"]==fixed["SOURCE_MODEL.original.py"]and fixed["directory/UNROLL_MODEL.original.py"]==fixed["unroll/MODEL.py"],"original VM and202 controller bytes unchanged")
 structural=DT.verify(S,L["unroll"]["spec"],L["spec"])
 need(S["static_delta"]==dict(instructions=10,blocks=0,functions=0,new_imports=0,external_dptr_call_sites=-1),"exact directory static delta")
 b=S["direct_loop_before"]["whole_utf8"].encode();a=S["direct_loop_after"]["whole_utf8"].encode()
 need(b==L["spec"]["after"]["whole_utf8"].encode()and a==fixed["directory/combined.hepta"],"whole precise loop and combined bodies")
 before=L["before"];middle=L["after"];after=G.copied(middle)
 after["source82"][RP],rr=DT.apply(middle["source82"][RP],S,True)
 after["source82"][OWNER],ur=DT.apply(middle["source82"][OWNER],S,True)
 need(DT.apply(after["source82"][RP],S,True,True)[0]==middle["source82"][RP]and DT.apply(after["source82"][OWNER],S,True,True)[0]==middle["source82"][OWNER],"whole directory-stage runtime and owner inverse")
 published=U.parse(fixed["directory/REPORT.original.json"]);variant=published["variants"]["unroll_direct_loop"]
 need(published["status"]=="PASS_DIRECTORY_FULL_HIA_AND_ORIGINAL_SOURCE_RELATIONS"and rr==variant["runtime"]and ur==variant["unit"],"exact published combined source relations")
 need(pin(after["source82"][RP])==RUNTIME and pin(after["source82"][OWNER])==UNIT,"whole combined physical runtime and owner")
 manifest,mr=G.manifest_for(U,M,middle,after);parsed=M.parse_source(after["source82"][RP])
 need(parsed["signatures"]==L["parsed"]["signatures"]and set(parsed["definitions"])==set(L["parsed"]["definitions"]),"all4459 final ABI and names")
 need({n for n in parsed["definitions"]if parsed["definitions"][n]!=L["parsed"]["definitions"][n]}=={NAME},"one exact additional whole query body")
 need(parsed["definitions"][NAME]==a and L["parsed"]["definitions"][NAME]==b,"actual complete combined query body")
 need(parsed["calls"]==L["parsed"]["calls"],"complete callee sets and static DAG retained")
 calls_before=M.CALL.findall(b);calls_after=M.CALL.findall(a)
 need(len(calls_before)==len(calls_after),"same complete call-site count")
 changed=[i for i in range(len(calls_before))if calls_before[i]!=calls_after[i]]
 need(len(changed)==1 and calls_before[changed[0]]==b"dptr"and calls_after[changed[0]]==S["reader_name"].encode(),"only one ordered dptr call becomes the proven local reader")
 for n in set(parsed["definitions"])-{NAME}:need(parsed["definitions"][n]==L["parsed"]["definitions"][n],"other4458 complete physical bodies unchanged")
 need({k:parsed[k]-L["parsed"][k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=0,instructions=10),"exact second-stage ten instruction increment")
 need({k:parsed[k]for k in("functions","blocks","instructions")}=={k:COUNTS[k]for k in("functions","blocks","instructions")},"whole combined aggregate counts")
 for n,e in {"dptr":S["directory_function"],"getw":L["unroll"]["spec"]["canonical"],**L["unroll"]["spec"]["dependencies"]}.items():
  need(parsed["definitions"][n]==e["whole_utf8"].encode()==L["parsed"]["definitions"][n],"complete original directory and address helper closure")
 reader=S["reader_name"]
 need(parsed["definitions"][reader]==L["unroll"]["spec"]["functions"][reader]["after"]["whole_utf8"].encode(),"exact independently modeled unrolled reader")
 alternate=G.copied(before);alternate_relations={}
 for path in(RP,OWNER):
  raw,r=DT.apply(before["source82"][path],S,False)
  need(r==published["variants"]["unroll"]["runtime"if path==RP else"unit"],"other published complete composition order")
  alternate["source82"][path]=exact(raw,S["after"]["whole_utf8"].encode(),a);alternate_relations[path]=r
 G.manifest_for(U,M,before,alternate)
 need(alternate==after,"both full110 component orders byte-identical")
 need(mr["changed_unit_names"]==["scan3920v1_27"],"one physical owner with unchanged imports")
 changes=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n])
 need(changes==sorted((RP,MP,OWNER)),"only three combined source members")
 for group,_,count in U.GROUPS:
  need(set(before[group])==set(middle[group])==set(after[group])and len(after[group])==count,"each complete110 component population")
  if group!="source82":need(before[group]==middle[group]==after[group],"all28 final clients unchanged")
 control=U.parse(fixed["GETW32_DPTR_PHYSICAL_GATE_INVERSE.json"])
 old=fixed["GETW32_INTEGRATION.py"];new=fixed["GETW32_DPTR_PHYSICAL_GATE.py"]
 need(pin(old)==control["before"]and pin(new)==control["after"]and old==control["whole_before_utf8"].encode()and new==control["whole_after_utf8"].encode(),"whole physical gate controller endpoints")
 need(len(control["edits"])==1,"one explicit physical external-call expected count correction")
 e=control["edits"][0];need(exact(old,e["before_utf8"].encode(),e["after_utf8"].encode())==new,"entire original physical gate control restored")
 need(e["before_utf8"]==' need(external==25197,"physical original external count plus exact four")'and e["after_utf8"]==' need(external==25196,"physical original external count plus exact four minus one directory call")',"exact physical call-site count change only")
 need(Physical.SUPPORT==G.SUPPORT and Physical.FINAL_RUNTIME==G.FINAL_RUNTIME,"all unchanged physical helper constants")
 ctx=dict(L["physical_context"]);ctx.update(after=after,manifest=manifest,physical_parsed=parsed)
 combined_manifest=dict(before=pin(before["source82"][MP]),after=pin(after["source82"][MP]),whole_before_utf8=before["source82"][MP].decode(),whole_after_utf8=after["source82"][MP].decode(),loop_stage=L["manifest_relation"],directory_stage=mr,whole_inverse=True)
 return dict(parent_index=L["parent_index"],before=before,after=after,manifest=manifest,parsed=parsed,physical_context=ctx,relation=dict(loop=L["relation"],directory=dict(runtime=rr,owner=ur),alternate_directory_first=alternate_relations,both_full110_orders_equal=True),manifest_relation=combined_manifest,changed_files=changes,control_inverse=L["control_inverse"],original_controls=L["original_controls"],original_fixed=L["original_fixed"],unroll=L["unroll"],loop=L,Loop=Loop,Physical=Physical,Original=Original,directory_spec=S,DT=DT,directory_structural=structural,physical_gate_control=control)
def physical_gate(Q,G,C32,M,raw,units,summary):
 need(raw==Q["after"]["source82"][RP]and pin(raw)==RUNTIME,"whole combined physical gate input")
 rows,external,original=Q["Physical"].physical_gate(Q["physical_context"],M,raw,units,summary)
 found=[(e,b,p)for e,b,p in units if e["name"]=="scan3920v1_27"];need(len(found)==1,"one physical scan27")
 e,b,p=found[0];parent=M.parse_source(Q["before"]["source82"][OWNER],unit=True);middle=M.parse_source(Q["loop"]["after"]["source82"][OWNER],unit=True)
 need(pin(b)==UNIT and b==Q["after"]["source82"][OWNER],"whole final owner")
 need(len(parent["signatures"])==len(middle["signatures"])==len(p["signatures"])==256 and len(p["definitions"])==116 and len(p["imports"])==140,"all original256 signature constraints")
 need(parent["blocks"]==middle["blocks"]==p["blocks"]==1626 and parent["instructions"]==8095 and middle["instructions"]==8096 and p["instructions"]==8106,"original parser exact two physical increments and8192 bound")
 need(p["definitions"][NAME]==Q["directory_spec"]["direct_loop_after"]["whole_utf8"].encode(),"whole combined physical query")
 expected_before=sum(t.decode()in parent["imports"]for t in M.CALL.findall(Q["before"]["source82"][OWNER]))
 expected_after=sum(t.decode()in p["imports"]for t in M.CALL.findall(b))
 need("dptr"in p["imports"]and Q["directory_spec"]["reader_name"]in p["definitions"]and expected_after==expected_before-1,"one actual external directory call replaces one internal reader call")
 need(external==25196 and external==Q["parent_index"]["external_calls"]-1,"whole64 original external count with exact one-site reduction")
 return rows,external,dict(schema="r47.query96.unroll-loop-directory.complete64-ABI-DAG.v1",parent_index=PARENT,physical_runtime=RUNTIME,physical_owner=UNIT,complete_physical64_gate=original,physical_gate_control_inverse=Q["physical_gate_control"],component_relations=Q["relation"],all_physical_checks_without_projection=True,no_ABI_or_import_changes_from_unroll=True,unit_signatures=256,unit_blocks=1626,unit_instructions=8106,parent_unit_instructions=8095,loop_unit_instructions=8096,remaining_instruction_slots=86,external_call_site_delta=-1,limits=M.LIMITS)
def project(Q,G,C32,M,physical):
 need(physical==Q["after"]["source82"][RP]and pin(physical)==RUNTIME,"whole final physical source")
 middle=Q["DT"].apply(physical,Q["directory_spec"],True,True)[0]
 need(middle==Q["loop"]["after"]["source82"][RP],"whole loop runtime restored before loop projection")
 result,parsed,prior=Q["Loop"].project(Q["loop"],G,C32,M,middle)
 need(result==C32["donor"]["source82"][RP],"whole original ef9b after all explicit complete-body layers")
 S=Q["directory_spec"]
 return result,parsed,dict(schema="r47.query96.unroll-loop-directory.complete-semantic-projection.v1",physical_runtime=RUNTIME,exact_loop_runtime=pin(middle),parent_unroll_index=PARENT,semantic_donor_runtime=pin(result),directory_whole_query=dict(name=NAME,before=ident(S["direct_loop_before"]),after=ident(S["direct_loop_after"]),whole_before_utf8=S["direct_loop_before"]["whole_utf8"],whole_after_utf8=S["direct_loop_after"]["whole_utf8"]),directory_structural=Q["directory_structural"],loop_unroll_original32_projection=prior,all_original_VM_methods_and_primitive_whitelist_unchanged=True,physical110_ABI_DAG_SSA_CFG_never_projected=True,all_component_replays_required=True)
def replay_full_HIA(Q,U,M,Model,fixed):
 raw,b=Q["Loop"].replay_full_HIA(Q["loop"],U,M,Model,fixed);old=copy.deepcopy(b)
 names=[Q["directory_spec"]["reader_name"],"getw",*Q["unroll"]["spec"]["dependencies"]]
 for n in names:need(Q["parsed"]["definitions"][n]==Q["loop"]["parsed"]["definitions"][n],"every actual final202 executed body")
 b.update(schema="r47.query96.unroll-loop-directory.full202-binding.v1",physical_runtime=RUNTIME,original_loop_binding=old,all_current_executed_bodies_and_dependencies_identical=True)
 return raw,b
def bind_seven(Q,C32,G,original):
 b=Q["Loop"].bind_seven(Q["loop"],C32,G,original);old=copy.deepcopy(b)
 names=list(C32["S7"]["functions"])+list(C32["S7"]["dependencies"])+["getw"]
 need(NAME not in names,"query outside original seven closure")
 for n in names:need(Q["parsed"]["definitions"][n]==Q["loop"]["parsed"]["definitions"][n],"every actual final1302 executed body")
 b.update(schema="r47.query96.unroll-loop-directory.seven-binding.v1",physical_runtime=RUNTIME,original_loop_binding=old,all_current_executed_bodies_and_dependencies_identical=True)
 return b
def replay_loop(Q,U,Verifier,fixed):
 raw,b=Q["Loop"].replay_loop(Q["loop"],U,Verifier,fixed);old=copy.deepcopy(b)
 need(Q["DT"].apply(Q["after"]["source82"][RP],Q["directory_spec"],True,True)[0]==Q["loop"]["after"]["source82"][RP],"complete physical inverse for exact loop model input")
 b.update(schema="r47.query96.unroll-loop-directory.loop-cut-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,physical_query_body=pin(Q["parsed"]["definitions"][NAME]),modeled_query_body=old["physical_query_body"],complete_loop_stage_binding=old,explicit_directory_whole_body_projection=True,current_directory_full_HIA_replay_required=True)
 return raw,b
def replay_directory(Q,U,Model,fixed,unroll_model_raw):
 S=Q["directory_spec"];US=Q["unroll"]["spec"]
 need(Q["parsed"]["definitions"][NAME]==S["direct_loop_after"]["whole_utf8"].encode(),"whole physical query bound to exact directory alpha-substitution")
 need(Q["parsed"]["definitions"]["dptr"]==S["directory_function"]["whole_utf8"].encode(),"complete unchanged original directory function")
 names=[S["reader_name"],"getw",*US["dependencies"]]
 for n in names:need(Q["parsed"]["definitions"][n]==Q["unroll"]["parsed"]["definitions"][n],"whole physical directory execution dependency")
 report=U.parse(fixed["directory/REPORT.original.json"]);transport=fixed["directory/COMPLETE_PROOF.original.json.zlib.b64"]
 need(pin(transport)=={"bytes":31313,"sha256":"8d4c3309ff47e390b46fb1e0f604d33034159744bd1328ee90edb179b92b9922"}and transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"whole canonical directory proof transport")
 packed=base64.b64decode(transport[:-1],validate=True);need(pin(packed)==ident(report["proof"]["file"]),"whole original compressed directory proof")
 z=zlib.decompressobj();decoded=z.decompress(packed)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==report["proof"]["decoded"],"strict single complete directory proof stream")
 prior=U.parse(decoded);value=Model.verify(S,US,fixed["SOURCE_MODEL.original.py"]);raw=U.enc(value)
 need(raw==U.enc(prior["directory"])and U.enc(Q["directory_structural"])==U.enc(prior["structural"]),"all complete directory and alpha-substitution proof values reexecuted")
 need(unroll_model_raw==U.enc(prior["original202"]),"same full202/5 executed this SOURCE matches directory proof dependency")
 need(value["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY"and value["cases"]==338 and value["successful"]==192 and value["trapping"]==146 and len(value["negative_controls"])==6,"complete original338/6 directory population")
 for k in("actual_original_dptr_and_read_bodies_executed","all_full_memory_values_errors_and_byte_traces_equal","original_VM_methods_and_primitive_whitelist_unchanged","initial_layout_validation_precedes_explicit_directory_or_length_mutation"):need(value[k]is True,"complete directory semantic predicate "+k)
 need(value["full_query_owner_lifecycle_executed"]is False and value["full_SOURCE_qualification"]is None and value["native_qualification"]is None,"exact finite component scope without inherited qualification")
 relation=prior["source_relation"]
 need(relation["all_four_full_source_inverses"]is True and relation["both_component_orders_equal"]is True,"complete component composition relations")
 v=relation["variants"]["unroll_direct_loop"];need(v["runtime"]==Q["relation"]["directory"]["runtime"]and v["unit"]==Q["relation"]["directory"]["owner"],"actual final source matches complete proof relations")
 return raw,dict(schema="r47.query96.unroll-loop-directory.directory-full-HIA-binding.v1",physical_runtime=RUNTIME,physical_owner=UNIT,physical_query_body=pin(Q["parsed"]["definitions"][NAME]),whole_original_dptr=pin(Q["parsed"]["definitions"]["dptr"]),executed_physical_bodies={n:pin(Q["parsed"]["definitions"][n])for n in ["dptr",*names]},model_controller=pin(fixed["directory/MODEL.py"]),original_VM=pin(fixed["SOURCE_MODEL.original.py"]),complete_model=pin(raw),original_whole_proof=pin(decoded),complete_structural=Q["directory_structural"],cases=338,successful=192,trapping=146,negative_controls=6,all_current_controls_reexecuted=True,all_full_memory_values_errors_and_byte_traces_equal=True,original_VM_and_primitive_whitelist_unchanged=True,complete_current202_and5_also_reexecuted=True,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648),original_standalone_resource_qualification_transferred=False,native_qualification=None,performance_qualification=None)
def inverse(U,Q,index):
 L=Q["loop"];S=Q["directory_spec"];LS=L["spec"]
 inv=dict(schema="r47.query96.unroll-loop-directory.complete110-inverse.v1",before_index=Q["parent_index"],after_index=index,groups={},whole_forward_inverse=True,changed_files=Q["changed_files"],all28_client_bytes_unchanged=True,intermediate_content_index=dict(schema="r47.query96.loop.intermediate110-content-only.v1",actual_SOURCE=None,actual_cold=None,actual_native=None,groups={g:{n:pin(b)for n,b in values.items()}for g,values in L["after"].items()}),complete_component_function_inverses=dict(loop=LS,directory=S),both_full110_component_inverses_verified=True,both_full110_composition_orders_equal=True)
 for group,_,count in U.GROUPS:
  inv["groups"][group]={}
  for name,before in Q["before"][group].items():
   after=Q["after"][group][name];middle=L["after"][group][name]
   if group=="source82"and name in(RP,OWNER):
    restored_middle=Q["DT"].apply(after,S,True,True)[0]
    restored=exact(restored_middle,LS["after"]["whole_utf8"].encode(),LS["before"]["whole_utf8"].encode())
   elif group=="source82"and name==MP:
    mr=Q["manifest_relation"];need(after==mr["directory_stage"]["whole_after_utf8"].encode(),"whole final manifest")
    restored_middle=mr["directory_stage"]["whole_before_utf8"].encode()
    need(restored_middle==mr["loop_stage"]["whole_after_utf8"].encode(),"whole intermediate manifest")
    restored=mr["loop_stage"]["whole_before_utf8"].encode()
   else:restored_middle=after;restored=after
   need(restored_middle==middle and restored==before and pin(before)==ident(Q["parent_index"][group][name])and pin(after)==ident(index[group][name]),"both full110 stages reverse with exact complete index identities")
   inv["groups"][group][name]=dict(before=pin(before),intermediate=pin(middle),after=pin(after),before_utf8=before.decode(),after_utf8=after.decode(),both_component_inverses_exact=True)
 return inv
