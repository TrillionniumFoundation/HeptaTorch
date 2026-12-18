function deriveSingleOwnerRegressionInputs(input){
 "use strict";
 const U=new Function(input.complete_identity_utility)(),id=U.identity,ev=s=>new Function("return ("+s+"\n);")();
 const need=(v,m)=>{if(!v)throw Error("single-Owner regression input derivation: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const oldPin={bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"},newPin={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
 const oldLiteral='{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}',newLiteral='{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}';
 const primaryPin={bytes:1440315,sha256:"7936e56a1688fb7b816e271d3d7dc8a155c1b485d136451db034bc89ed4bf609"},retainPin={bytes:2335977,sha256:"fa275893552a226c61515b5583553ce00d05bb0653b65ef7c5bfff0a4d86bd3e"},indexPin={bytes:33013,sha256:"9a0c66affe483f9e3021899bd73327ec1c2d417a8d975a2a06508cdfc10c30b9"};
 need(same(id(input.complete_primary_raw),primaryPin)&&same(id(input.complete_retain_raw),retainPin)&&same(id(input.complete_index_raw),indexPin),"three whole original immutable packets");
 const po=JSON.parse(input.complete_primary_raw),ro=JSON.parse(input.complete_retain_raw),index=JSON.parse(input.complete_index_raw),proof=input.complete_source_binding_report;
 need(same(proof.candidate,newPin)&&same(proof.direct_parent,oldPin)&&proof.status==="PASS_EXACT_HIA_WHOLE_SOURCE_ONLY"&&proof.whole_global_inverse&&proof.whole_coordinate_inverse,"complete new source binding report");
 need(same(po.complete_source_composition_report,ro.complete_source_composition_report)&&same(proof.parent,po.complete_source_composition_report.parent)&&same(proof.complete_original_composition_report_identity,id(JSON.stringify(po.complete_source_composition_report))),"exact original chained source proof");
 need(same(index.source,newPin)&&same(index.original,oldPin)&&same(index.changed_functions,["ranknf32dag_run","ranknf32dag_execute"]),"exact two-helper repair input");
 const checks=[];
 function edit(raw,before,after,label){
  need(before!==after&&raw.split(before).length===2,"one complete exact edit "+label);
  const at=raw.indexOf(before),next=raw.replace(before,after);
  need(next.split(after).length===2&&next.replace(after,before)===raw&&next.slice(0,at)+before+next.slice(at+after.length)===raw,"both whole inverses "+label);
  return{source:next,ledger:{before,after,occurrences:1,positions:[at],original:id(raw),derived:id(next),whole_coordinate_inverse:true,whole_global_inverse:true},label};
 }
 function verifyFixed(p){for(const[k,pin]of Object.entries(p.fixed_code_identities)){need(same(id(p[k]),pin),"all complete executable pins "+k);if(k==="complete_identity_utility")new Function(p[k]);else new Function("return ("+p[k]+"\n);");}}
 verifyFixed(po);verifyFixed(ro);
 const p=JSON.parse(input.complete_primary_raw),r=JSON.parse(input.complete_retain_raw);
 const pr=edit(p.complete_runner,oldLiteral,newLiteral,"primary entire source binding");
 p.complete_runner=pr.source;p.complete_runner_derivation={...p.complete_runner_derivation,derived:id(pr.source),edits:[...p.complete_runner_derivation.edits,pr.ledger],complete_derived:pr.source,functional_scope:"Exactly one additional entire-source identity replacement; all original fixture, protocol, mathematics, refusal and VM budget logic remains byte-for-byte outside that replacement."};
 const originalFinal='{bytes:'+po.fixed_code_identities.complete_runner.bytes+',sha256:"'+po.fixed_code_identities.complete_runner.sha256+'"}',nextFinal='{bytes:'+id(pr.source).bytes+',sha256:"'+id(pr.source).sha256+'"}';
 const pg=edit(p.complete_runner_generator,originalFinal,nextFinal,"primary generator fixed final runner identity");p.complete_runner_generator=pg.source;
 const pe=edit(p.complete_executor,oldLiteral,newLiteral,"primary executor entire source binding");p.complete_executor=pe.source;
 p.complete_single_owner_code_edits={complete_runner:pr,complete_runner_generator:pg,complete_executor:pe};
 const rg=ev(r.complete_derivation_helper),clean=rows=>rows.map(({label,before,after,count})=>({label,before,after,count}));
 const rr=rg(r.complete_original_runner,[...clean(r.complete_runner_derivation.edits),{label:"single-owner entire HIA source identity",before:oldLiteral,after:newLiteral,count:1}],id);
 const rd=rg(r.complete_parent_state_decoder,[...clean(r.complete_decoder_derivation.edits),{label:"single-owner exact report source identity",before:oldLiteral,after:newLiteral,count:1}],id);
 const re=edit(r.complete_executor,oldLiteral,newLiteral,"retained executor entire source binding");
 r.complete_runner=rr.source;r.complete_runner_derivation=rr.ledger;r.complete_state_decoder=rd.source;r.complete_decoder_derivation=rd.ledger;r.complete_executor=re.source;
 r.complete_single_owner_code_edits={complete_runner:edit(ro.complete_runner,oldLiteral,newLiteral,"retained runner direct previous-to-new source guard"),complete_state_decoder:edit(ro.complete_state_decoder,oldLiteral,newLiteral,"retained data decoder direct previous-to-new source guard"),complete_executor:re};
 need(r.complete_single_owner_code_edits.complete_runner.source===rr.source&&r.complete_single_owner_code_edits.complete_state_decoder.source===rd.source,"cumulative versus direct whole source derivations");
 const indexReceipt={blob:"a6cbc18ae355a5c282459a6a3164e8c1d3441b3a",...indexPin};
 const common=(out,old,kind,pin,changed)=>{
  for(const k of changed)out.fixed_code_identities[k]=id(out[k]);
  out.schema="heptatorch3424.single-owner-"+kind+"-regression-input.v1";
  out.status="SOURCE_BOUND_ACTUAL_NEW_EXECUTION_PENDING";
  out.complete_parent_source_index=old.complete_source_index;out.complete_source_index=index;
  out.complete_parent_source_composition_report=old.complete_source_composition_report;out.complete_source_composition_report=proof;
  out.source=newPin;out.source_index=indexReceipt;out.source_component=index.repair;
  out.single_owner_parent_packet={blob:kind==="primary"?"ddd7f1bb91349acb6ad1f531406ec356d315149b":"f6f7154228e90569cc4c04b20089c0d1d50a720f",...pin};
  out.single_owner_source_changes=["ranknf32dag_run","ranknf32dag_execute"];
  out.HIA_changed=true;out.HIA_VM_executed=false;out.Python_executed=false;out.native_executed=false;out.Torch_executed=false;out.source_model_execution_transferred=false;
  out.single_owner_parent_execution_instructions=old.execution_instructions??null;
  out.execution_instructions={execute:kind==="primary"?"eval('('+packet.complete_executor+')')({packet,complete_source,onProgress})":"eval('('+packet.complete_executor+')')({packet,complete_source,fixture_index:0,onProgress})",source:"Only the exact11231517B/a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94 whole source. Old fe13 is rejected before any HIA VM.",freeze_first:"Freeze the complete original returned report including FAIL before semantic validation.",single_VM:"Run primary then retained fixture0 sequentially, with no concurrent HIA VM.",historical_review_scope:"All original complete_source_review/revision/public_count generators and reports remain immutable parent-source evidence; apply them to the original parent packet only. The separately frozen single-owner input generator is the current source-binding review.",reader:kind==="retained"?"Use this packet's complete_semantic_reader and exact single-owner complete_state_decoder on the separately frozen new report, original complete numeric and lifecycle assertions unchanged.":"Use a separately frozen new-source binding of the complete data decoder; do not pass the old fe13 source pin.",qualification:"Actual new source execution pending."};
  out.qualification="HOLD_NEW_WHOLE_SOURCE_EXECUTION_PENDING";
  const unchanged=[];
  for(const k of Object.keys(old.fixed_code_identities))if(!changed.includes(k)){need(out[k]===old[k],"unchanged complete executable "+kind+" "+k);unchanged.push({field:k,identity:id(out[k])});}
  verifyFixed(out);
  checks.push({kind,parent:pin,source:newPin,changed_code:changed.map(k=>({field:k,original:id(old[k]),derived:id(out[k]),complete_whole_guard_inverse:true})),complete_unchanged_executable_sources:unchanged,all_math_error_protocol_and_budget_source_bytes_outside_explicit_source_guard_edits_unchanged:true});
 };
 common(p,po,"primary",primaryPin,["complete_runner","complete_runner_generator","complete_executor"]);
 common(r,ro,"retained",retainPin,["complete_runner","complete_state_decoder","complete_executor"]);
 need(ev(p.complete_runner_generator)({identityCode:p.complete_identity_utility,complete_original:p.complete_runner_derivation.complete_original,edits:p.complete_runner_derivation.edits})===p.complete_runner,"all original primary runner stages plus final source rebind");
 for(const[base,derived,ledger]of [["complete_original_runner","complete_runner","complete_runner_derivation"],["complete_parent_tensor_capture","complete_tensor_capture","complete_capture_derivation"],["complete_parent_state_decoder","complete_state_decoder","complete_decoder_derivation"],["complete_parent_semantic_reader","complete_semantic_reader","complete_semantic_reader_derivation"]]){
  const regenerated=rg(r[base],clean(r[ledger].edits),id);need(regenerated.source===r[derived]&&same(regenerated.ledger,r[ledger]),"entire retained complete derivation "+derived);
 }
 need(same(p.complete_case,po.complete_case)&&same(p.complete_reference,po.complete_reference)&&same(id(JSON.stringify(p.complete_case)),po.fixture_identity)&&same(id(JSON.stringify(p.complete_reference)),po.reference_identity),"whole unchanged primary literal fixture and reference");
 need(same(ev(p.complete_reverse_reference)(p.complete_case),p.complete_reference),"primary original independent finite reference");
 need(same(r.complete_fixtures,ro.complete_fixtures)&&same(r.complete_parent_cases,ro.complete_parent_cases)&&same(r.runnable_fixture_indices,[0]),"entire original retained fixtures and admitted boundary");
 need(same(ev(r.complete_fixture_generator)(r.complete_parent_cases,r.complete_reverse_reference,id),r.complete_fixtures),"all original retained fixture/reference expectations");
 need(r.complete_semantic_reader===ro.complete_semantic_reader&&r.complete_tensor_capture===ro.complete_tensor_capture&&r.complete_query_plan===ro.complete_query_plan,"entire retained semantic/capture/query predicates unchanged");
 return{primary:p,retained:r,report:{schema:"heptatorch3424.single-owner-two-regression-input-derivation.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_ONLY_NEW_EXECUTION_PENDING",source:newPin,direct_parent:oldPin,complete_code_checks:checks,complete_primary_guard_edits:p.complete_single_owner_code_edits,complete_retained_guard_edits:r.complete_single_owner_code_edits,primary_fixture:p.fixture_identity,primary_reference:p.reference_identity,retained_fixtures:r.complete_fixtures.cases.map(x=>({index:x.index,fixture:x.fixture_identity,reference:x.reference_identity})),runnable_retained_indices:[0],whole_parent_packets_unchanged:true,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"NEW_SOURCE_EXECUTION_PENDING"}};
}