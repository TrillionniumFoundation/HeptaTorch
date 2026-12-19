function integrateAutograd533Legacy(input,U){
 "use strict";
 const rows=[]; function need(v,label,detail){if(!v)throw new Error("autograd533 integration: "+label);rows.push({label,...(detail===undefined?{}:{detail})});}
 const clone=v=>JSON.parse(JSON.stringify(v)), eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), id=s=>U.identity(s), out=v=>JSON.stringify(v,null,2)+"\n";
 const TP="tools/public_tensor_autograd_frontend_v1/",XP="tests/public_tensor_autograd_frontend_v1/",RP="tests/public_tensor_autograd_reference_v1/";
 const runtime=TP+"package/heptatorch/tensors.py",profile=TP+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json";
 const dp=TP+"source-derivations.json",cp=TP+"contract.json",wp=".github/workflows/hia-public-tensor-autograd-frontend.yml";
 need(input.schema==="heptatorch.autograd533.legacy-integration-input.v1","exact input schema");
 need(input.parent_commit==="533c3ab9903ba4b53e119f7e506fa488bb9cf63b","exact failed original publication");
 const before=input.complete_before, C=JSON.parse(before[cp]),D=JSON.parse(before[dp]),W=before[wp],core=input.complete_core,consumer=input.complete_consumers;
 for(const p of [dp,cp])need(out(JSON.parse(before[p]))===before[p],"entire original JSON serialization: "+p);
 need(Object.keys(D.complete_file_derivations).length===21,"all twenty-one original source derivations");
 need(core.actual_Python_executed===false&&consumer.actual_Python_executed===false,"source stages do not claim Python execution");
 const current={...core.complete_files,...consumer.complete_files};
 need(Object.keys(current).length===11,"five core plus six consumer production paths");
 const eds={};for(const[p,x]of Object.entries(core.complete_derivations))eds[p]=clone(x.complete_edits);
 for(const[p,x]of Object.entries(consumer.complete_edits))eds[p]=clone(x);
 function apply(text,edits,inverse,label){
  const order=inverse?[...edits].reverse():edits;
  for(const e of order){const at=e.offset===undefined?e.character_offset:e.offset;const a=inverse?e.after:e.before,b=inverse?e.before:e.after;
   need(Number.isSafeInteger(at)&&at>=0&&typeof a==="string"&&typeof b==="string"&&text.slice(at,at+a.length)===a,label+" exact coordinate",{offset:at,before_bytes:id(a).bytes,after_bytes:id(b).bytes});
   text=text.slice(0,at)+b+text.slice(at+a.length);
  }return text;
 }
 const completeBefore={};
 for(const[p,raw]of Object.entries(current)){
  const old=apply(raw,eds[p],true,"new inverse "+p);completeBefore[p]=old;
  need(eq(id(old),C.production_files[p]),"original production identity "+p);
  need(apply(old,eds[p],false,"new forward "+p)===raw,"entire new output "+p);
 }
 const journalOld=D.complete_journal_composition;
 const nextD=clone(D), nextC=clone(C), ledgers={}; let changes=[];
 function replace(obj,path,value,label){
  let target=obj;for(const k of path.slice(0,-1)){need(target!==null&&typeof target==="object"&&Object.prototype.hasOwnProperty.call(target,k),"field parent "+path.join("/"));target=target[k];}
  const key=path.at(-1), existed=Object.prototype.hasOwnProperty.call(target,key),old=existed?clone(target[key]):null;
  need(!existed||!eq(old,value),"field changes exactly "+path.join("/"));
  changes.push({path:clone(path),existed,before:old,after:clone(value),label}); target[key]=clone(value);
 }
 for(const[p,raw]of Object.entries(current)){
  if(!Object.prototype.hasOwnProperty.call(D.complete_file_derivations,p))continue;
  const old=D.complete_file_derivations[p],now=clone(old);
  need(old.complete_current===completeBefore[p],"original historical current equals exact current publication "+p);
  now.complete_current=raw;now.current_identity=id(raw);now.complete_edits.push(...clone(eds[p]));
  need(eq(now.complete_edits.slice(0,old.complete_edits.length),old.complete_edits),"all historical edit entries unchanged "+p);
  replace(nextD,["complete_file_derivations",p],now,"append current correction to complete original lineage");
 }
 replace(nextD,["complete_current_profile"],current[profile],"current complete source-owned profile");
 replace(nextD,["complete_journal_composition","current_runtime"],id(current[runtime]),"current runtime identity in unchanged journal composition");
 replace(nextD,["complete_journal_composition","current_profile"],id(current[profile]),"current profile identity in unchanged journal composition");
 for(const[name,branch]of Object.entries(journalOld.complete_runtime_branches)){
  const updated=clone(branch);updated.complete_edits.push(...clone(eds[runtime]));
  replace(nextD,["complete_journal_composition","complete_runtime_branches",name],updated,"append same runtime correction to original composition branch");
 }
 for(const[name,branch]of Object.entries(journalOld.complete_profile_branches)){
  const updated=clone(branch),last=branch.at(-1);
  need(last.after===completeBefore[profile]&&eq(last.output,id(completeBefore[profile])),"previous whole profile branch "+name);
  updated.push({ordinal:branch.length,label:"canonical low-rank matmul publication correction",
   character_offset:0,before_byte_offset:0,before:completeBefore[profile],after:current[profile],
   input:id(completeBefore[profile]),output:id(current[profile])});
  replace(nextD,["complete_journal_composition","complete_profile_branches",name],updated,"append whole profile correction to exact original branch");
 }
 const fixture=JSON.parse(current[XP+"autograd-fixtures.json"]);
 need(fixture.cases.length===32,"unchanged thirty-two autograd cases");
 replace(nextD,["matmul_ownership_extension","complete_added_cases"],fixture.cases.slice(28),"same four appended cases with single exact legacy refusal correction");
 replace(nextD,["matmul_ownership_extension","current_complete_ABI"],id(current[TP+"current-ABI.json"]),"complete current ABI identity");
 replace(nextD,["matmul_ownership_extension","current_admitted_matmul_getter"],"legacy canonical publication; selected getter balance retained outside the admitted rank0..4 domain","explicit current route without rewriting old source history");
 const correction={schema:"heptatorch.public.autograd533.legacy-route-correction.v1",
  previous_publication:input.parent_commit,
  complete_previous_runtime:completeBefore[runtime],previous_runtime_identity:id(completeBefore[runtime]),
  complete_previous_fixture:completeBefore[XP+"autograd-fixtures.json"],previous_fixture_identity:id(completeBefore[XP+"autograd-fixtures.json"]),
  complete_source_route:clone(core.complete_source_route),
  original_failure_retained:true,actual_repaired_native_executed:false,actual_case30_through32_received:false};
 replace(nextD,["legacy_matmul_route_correction"],correction,"full fixed route and exact original failed inputs");
 ledgers[dp]=changes;changes=[];
 for(const[p,row]of Object.entries(nextD.complete_file_derivations)){
  need(apply(row.complete_parent,row.complete_edits,false,"historical forward "+p)===row.complete_current,"complete historical forward output "+p);
  need(apply(row.complete_current,row.complete_edits,true,"historical inverse "+p)===row.complete_parent,"complete historical inverse parent "+p);
  need(eq(id(row.complete_parent),row.parent_identity)&&eq(id(row.complete_current),row.current_identity)&&row.whole_inverse_equal===true,"historical full identities "+p);
  if(current[p]!==undefined)need(row.complete_current===current[p],"exact new source row "+p);
  else need(eq(row,D.complete_file_derivations[p]),"unchanged complete source row "+p);
 }
 for(const[name,branch]of Object.entries(nextD.complete_journal_composition.complete_runtime_branches)){
  need(apply(branch.complete_parent,branch.complete_edits,false,"runtime branch "+name)===current[runtime],"whole current runtime from original branch "+name);
  need(apply(current[runtime],branch.complete_edits,true,"runtime branch inverse "+name)===branch.complete_parent,"whole runtime parent recovered "+name);
  need(eq(id(branch.complete_parent),branch.parent_identity),"unchanged branch original identity "+name);
 }
 for(const[name,branch]of Object.entries(nextD.complete_journal_composition.complete_profile_branches)){
  let text=branch[0].before;
  for(const e of branch){need(eq(id(text),e.input),"whole profile branch input "+name);text=apply(text,[e],false,"profile forward "+name);need(eq(id(text),e.output),"whole profile branch output "+name);}
  need(text===current[profile],"entire profile from both branches "+name);
  need(apply(text,branch,true,"profile reverse "+name)===branch[0].before,"whole original profile branch inverse "+name);
 }
 current[dp]=out(nextD);
 for(const[p,raw]of Object.entries(current))replace(nextC,["production_files",p],id(raw),"current entire production source identity");
 for(const[p,raw]of Object.entries(current))if(p.startsWith(TP+"package/"))replace(nextC,["installed_package",p.slice((TP+"package/").length)],id(raw),"entire installed source identity");
 replace(nextC,["autograd_fixture"],id(current[XP+"autograd-fixtures.json"]),"complete source and reference fixture identity");
 replace(nextC,["reference_contract"],id(current[RP+"source-contract.json"]),"entire unchanged-numerics reference contract");
 replace(nextC,["source_derivations"],id(current[dp]),"entire source lineage identity");
 replace(nextC,["planned_reference","reference_contract"],id(current[RP+"source-contract.json"]),"same reference identity in complete execution plan");
 const refusals=fixture.cases.flatMap(c=>c.actions.filter(a=>Object.prototype.hasOwnProperty.call(a,"native_status")).map(a=>a.native_status));
 need(eq(refusals,[5,2,5,2,2,10]),"six exact original native refusal fields");
 need(current[XP+"qualify.py"].includes("actual_native_validation_refusals=[5, 2, 5, 2, 2, 10]"),"qualifier complete output preserves the six exact already-validated statuses");
 replace(nextC,["planned_finite_application","native_validation_refusals_per_side"],refusals,"only legacy freed refusal is status10");
 replace(nextC,["planned_finite_application","selected_same_handle_acquires_balanced_per_side"],0,"no extra public41 in admitted canonical getter domain");
 replace(nextC,["planned_finite_application","explicit_non_native_ownership_controls_per_side"],12,"all original ten plus two labelled production-method fixtures");
 replace(nextC,["planned_finite_application","source_scope"],"CPU F32 rank0..4 creation/add/sum/mul/relu and source-owned tracked public32 matmul, original public57/91/92/93; admitted low-rank matmul uses canonical publication","source-owned closed low-rank scope");
 replace(nextC,["canonical_publication_scope","selected_matmul_DAG_getter_not_admitted"],true,"selected acquisition route excluded by complete source induction");
 replace(nextC,["canonical_publication_scope","admitted_matmul_uses_canonical_getter"],true,"normal low-rank matmul returns canonical published gradients");
 replace(nextC,["canonical_publication_scope","retained_selected_balance_branch_outside_current_domain"],true,"existing selected defensive branches unchanged and not newly admitted");
 replace(nextC,["matmul_ownership_extension","selected_balancing_frames_per_side"],0,"exact current native command plan");
 replace(nextC,["matmul_ownership_extension","explicit_non_native_ownership_fixture","identity"],id(current[XP+"ownership_controls.py"]),"entire twelve-case control program identity");
 replace(nextC,["matmul_ownership_extension","explicit_non_native_ownership_fixture","cases"],12,"twelve explicitly non-native controls");
 replace(nextC,["legacy_matmul_route_correction"],{
  schema:"heptatorch.public.autograd533.legacy-route-contract.v1",failed_publication:input.parent_commit,
  source_route:clone(core.complete_source_route),original_failed_fixture:id(completeBefore[XP+"autograd-fixtures.json"]),
  original_failed_Runtime:id(completeBefore[runtime]),full_source_lineage:id(current[dp]),
  native_HIA_Owner_Session_and_journal_unchanged:true,all_original_numerical_assertions_unchanged:true,
  exact_freed_refusal:10,selected_extra_public41_per_side:0,actual_repaired_Python_or_native_executed:false,
  complete_222_file_diagnostic_reception_claimed:false,unknown_interrupted_eleven_file_batch_retained:true
 },"explicit actual failure and pending repaired execution");
 ledgers[cp]=changes;changes=[];
 const protectedFields=["source","native","Owner","complete_original_dtype_files","process_owner","process_owner_origin","environment","qualification_seconds","cleanup_seconds","unchanged_native_limits","unchanged_public_frame_limits","dependency_checkouts","planned_original_baseline","planned_complete_execution","request_journal","workflow"];
 for(const key of protectedFields)need(eq(nextC[key],C[key]),"unchanged full original contract boundary "+key);
 for(const[p,pin]of Object.entries(C.production_files))if(current[p]===undefined)need(eq(nextC.production_files[p],pin),"unchanged complete production pin "+p);
 need(Object.keys(nextC.production_files).length===31&&Object.keys(nextC.installed_package).length===7,"same complete production and installation population");
 need(nextC.full_frontend_qualified===false&&nextC.public_Tensor_API_executed===false&&nextC.actual_native_autograd_executed===false&&nextC.actual_Torch_reference_executed===false,"no new actual qualification");
 current[cp]=out(nextC);
 const matches=Array.from(W.matchAll(/(?:[A-Za-z0-9_]*PINS|[A-Za-z0-9_]*pins)\s*=\s*(\{[^\n]+\})/g));
 need(eq(matches.map(m=>Object.keys(JSON.parse(m[1])).length),[108,165,39,9,14,32,8]),"all seven original one-line pin maps and exact populations");
 let wf=W;const workflowEdits=[],edges=[];
 const originalContractPin=id(before[cp]);
 for(const match of [...matches].reverse()){
  const oldMap=JSON.parse(match[1]),newMap=clone(oldMap);let changed=0;
  for(const[p,pin]of Object.entries(oldMap)){
   if(current[p]===undefined)continue;
   need(eq(pin,p===cp?originalContractPin:C.production_files[p]),"workflow original whole input identity "+p);
   newMap[p]=id(current[p]);changed++;edges.push({path:p,before:pin,after:newMap[p]});
  }
  if(changed){
   need(Object.keys(oldMap).length===32,"only current thirty-two file source map changes");
   const at=match.index+match[0].indexOf(match[1]),after=JSON.stringify(newMap),edit={label:"current complete Autograd source pins only",offset:at,before:match[1],after};
   need(wf.slice(at,at+edit.before.length)===edit.before,"exact whole workflow map coordinate");
   wf=wf.slice(0,at)+after+wf.slice(at+edit.before.length);workflowEdits.push(edit);
  }
 }
 need(workflowEdits.length===1&&edges.length===13,"one exact map replacement for thirteen changed pinned inputs");
 need(apply(wf,workflowEdits,true,"workflow full inverse")===W,"entire original fifty-seven-step workflow recovered");
 const steps=s=>s.split("\n").filter(l=>/^      -(?:\s+(?:name:|id:)|\s*$)/.test(l));
 need(steps(W).length===57&&eq(steps(wf),steps(W)),"all fifty-seven original steps retained");
 const oldCommands=W.replace(matches[5][1],"CURRENT_COMPLETE_PINS"),newCommands=wf.replace(workflowEdits[0].after,"CURRENT_COMPLETE_PINS");
 need(oldCommands===newCommands,"every workflow byte except current source pin map unchanged");
 current[wp]=wf;
 for(const p of [dp,cp]){
  let reversed=JSON.parse(current[p]);
  for(const e of [...ledgers[p]].reverse()){
   let t=reversed;for(const k of e.path.slice(0,-1))t=t[k];const k=e.path.at(-1);
   need(eq(t[k],e.after),"JSON exact inverse field "+p+" "+e.path.join("/"));
   if(e.existed)t[k]=clone(e.before);else delete t[k];
  }
  need(out(reversed)===before[p],"entire original JSON recovered through field inverse "+p);
 }
 const abi=JSON.parse(current[TP+"current-ABI.json"]);
 need(eq(abi.canonical_matmul_route,core.complete_source_route),"same complete current ABI route");
 need(eq(nextD.legacy_matmul_route_correction.complete_source_route,abi.canonical_matmul_route),"source checker route input fully linked");
 need(eq(JSON.parse(current[RP+"source-contract.json"]).fixture,nextC.autograd_fixture),"reference and current whole fixture identity");
 need(current[XP+"autograd-fixtures.json"]===current[RP+"fixtures.json"],"two complete fixture copies byte equal");
 return {schema:"heptatorch.autograd533.legacy-integration-result.v1",status:"PASS_COMPLETE_SOURCE_LINEAGE_AND_ALL_RUNTIME_CONSUMER_PINS_ONLY",
  complete_files:Object.fromEntries([dp,cp,wp].map(p=>[p,current[p]])),complete_JSON_field_edits:ledgers,
  complete_workflow_edits:workflowEdits,complete_workflow_pin_edges:edges,
  complete_production_identities:Object.fromEntries(Object.entries(current).map(([p,s])=>[p,id(s)])),
  complete_checks:rows,checks:rows.length,original_HIA_Owner_Session_and_journal_unchanged:true,
  original_thirty_two_numerical_cases_preserved:true,only_native_refusal_expected_changed_from7_to10:true,
  original_fifty_seven_workflow_steps_preserved:true,actual_Python_executed:false,actual_native_or_Torch_executed:false,
  original_failure_retained:true,full_frontend_qualified:false};
}
return integrateAutograd533Legacy;
