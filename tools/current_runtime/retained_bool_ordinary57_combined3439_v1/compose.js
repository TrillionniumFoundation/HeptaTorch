function composeRetainedBoolOrdinary57(source3435, retainedHelpers, retainedOwner, input, identity, parserCode) {
 "use strict";
 const checks=[];function need(ok,label){if(!ok)throw Error("retained+Bool+ordinary57: "+label);checks.push(label);}
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 function pin(raw,expected,label){need(typeof raw==="string"&&eq(identity(raw),expected),"whole "+label);return raw;}
 const expected={original3434:{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},combined3435:{bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"},retained3438:{bytes:11298351,sha256:"c8e33d5cdd7e8029aeaf481ece43ff41af1aeed19c17dc16c3af2c95f030e2fc"},helpers:{bytes:23559,sha256:"29f2e0a5e051de0b8d2c052940b56f3836d4a8df13bd26ee72b06ecbf9a90aff"},Owner:{bytes:23247,sha256:"4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"},parser:{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}};
 pin(source3435,expected.combined3435,"published Bool+ordinary57 aggregate");
 pin(retainedHelpers,expected.helpers,"four retained helpers");
 pin(retainedOwner,expected.Owner,"unchanged literal candidate Owner");
 pin(parserCode,expected.parser,"original parser");
 const P=new Function(parserCode+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
 const target="rankn_i64_unary_tensor",ordinary="backward_command",aliasName="rankn_bool_bitwise_not_previous_unary_tensor";
 const newNames=["retainedfreed57_v1_request","retainedfreed57_v1_select","retainedfreed57_v1_audit","retainedfreed57_v1_prepare"];
 const bridge=input.complete_original_Bool_ordinary57_inverse_bridge;
 need(bridge&&bridge.complete_whole_edit_stages.length===3&&eq(bridge.source,expected.combined3435)&&eq(bridge.original3434,expected.original3434),"complete original three-stage bridge identities");
 let global=source3435,coordinate=source3435;const originalInverse=[];
 for(const row of bridge.complete_whole_edit_stages.slice().reverse()){
  need(eq(identity(global),row.derived)&&eq(identity(coordinate),row.derived),"original bridge current identity "+row.stage);
  need(row.after&&global.split(row.after).length===2&&coordinate.slice(row.at,row.at+row.after.length)===row.after,"original bridge unique full inverse "+row.stage);
  if(row.kind==="append_at_whole_EOF")need(global.endsWith(row.after)&&row.at+row.after.length===coordinate.length,"original bridge exact alias EOF");
  global=global.replace(row.after,row.before);
  coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
  need(global===coordinate&&eq(identity(global),row.original),"original bridge global and coordinate inverse "+row.stage);
  originalInverse.push({stage:row.stage,restored:identity(global)});
 }
 const original=pin(global,expected.original3434,"reconstructed original3434");
 const retainedParent=pin(original+retainedHelpers,expected.retained3438,"reconstructed exact retained3438 parent");
 let originalForward=original;
 for(const row of bridge.complete_whole_edit_stages){
  need(eq(identity(originalForward),row.original),"original bridge forward parent "+row.stage);
  need(originalForward.slice(row.at,row.at+row.before.length)===row.before,"original bridge forward full interval "+row.stage);
  if(row.before)need(originalForward.split(row.before).length===2,"original bridge unique full replacement "+row.stage);
  else need(row.kind==="append_at_whole_EOF"&&row.at===originalForward.length,"original bridge whole EOF forward");
  originalForward=originalForward.slice(0,row.at)+row.after+originalForward.slice(row.at+row.before.length);
  need(eq(identity(originalForward),row.derived),"original bridge forward result "+row.stage);
 }
 need(originalForward===source3435,"complete original author bridge forward equals received3435");
 const old=P.strictSource(original),retained=P.strictSource(retainedParent),bool=P.strictSource(source3435);
 need(old.functions===3434&&retained.functions===3438&&bool.functions===3435,"entire three-parent censuses");
 need(eq(retained.order,[...old.order,...newNames]),"retained exact original3434 then four-helper order");
 need(eq(bool.order,[...old.order,aliasName]),"Bool exact original3434 then declaration alias order");
 need(newNames.every(n=>!Object.hasOwn(bool.definitions,n))&&!Object.hasOwn(retained.definitions,aliasName),"all five new names disjoint");
 const helperBodies=Object.fromEntries(newNames.map(n=>[n,retained.definitions[n]]));
 need(newNames.map(n=>helperBodies[n]).join("")===retainedHelpers,"entire exact four-helper suffix consumed");
 const originalI64=old.definitions[target],wrapper=bool.definitions[target],before57=old.definitions[ordinary],after57=bool.definitions[ordinary],alias=bool.definitions[aliasName];
 need(alias.replace("fn "+aliasName+"(","fn "+target+"(")===originalI64,"whole declaration-only original I64 alias inverse");
 need(before57.split('{"function":"ranknf32dag_extended"}').length===2&&before57.replace('{"function":"ranknf32dag_extended"}','{"function":"ranknf32dag_graph"}')===after57,"ordinary57 only published call-target edit");
 need(wrapper===bridge.complete_replacements[target].derived&&after57===bridge.complete_replacements[ordinary].derived,"both approved complete replacement bodies");
 const source=source3435+retainedHelpers;
 const current=P.strictSource(source);
 need(current.functions===3439&&eq(current.order,[...old.order,aliasName,...newNames]),"whole3439 exact function order");
 need(source.slice(0,source3435.length)===source3435&&source.slice(source3435.length)===retainedHelpers,"published3435 full prefix and retained full suffix");
 const unchanged=[],changed=[];
 for(const name of retained.order){
  need(eq(retained.signatures[name],current.signatures[name]),"complete retained parent ABI preserved "+name);
  if(retained.definitions[name]===current.definitions[name])unchanged.push(name);else changed.push(name);
 }
 need(eq(changed.sort(),[target,ordinary].sort())&&unchanged.length===3436,"exact two retained parent bodies changed and3436 unchanged");
 for(const name of bool.order){
  need(bool.definitions[name]===current.definitions[name],"whole Bool parent function preserved "+name);
  need(eq(bool.signatures[name],current.signatures[name]),"whole Bool parent ABI preserved "+name);
 }
 const closure={},externalClosure={};
 function visit(name,caller=null){
  if(!Object.hasOwn(current.definitions,name)){
   need(caller!==null&&!Object.hasOwn(retained.definitions,name)&&Object.hasOwn(retained.definitions,caller),"existing original external dependency "+name);
   const currentBody=current.definitions[caller],oldBody=retained.definitions[caller];
   need(currentBody===oldBody,"whole original caller of external dependency "+caller+" -> "+name);
   const calls=[...currentBody.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g)].filter(m=>m[2]===name).map(m=>({complete_call:m[0],arity:m[1]?m[1].split(",").length:0}));
   need(calls.length>0,"complete original external call occurrences "+caller+" -> "+name);
   const row=externalClosure[name]||(externalClosure[name]={external:true,definition_not_in_aggregate:true,complete_callers:{}});
   row.complete_callers[caller]={complete_caller_identity:identity(currentBody),complete_calls:calls};
   return;
  }
  if(Object.hasOwn(closure,name))return;
  need(Object.hasOwn(current.definitions,name),"defined retained dependency "+name);
  need(Object.hasOwn(retained.definitions,name)&&current.definitions[name]===retained.definitions[name],"retained dependency body unchanged "+name);
  need(eq(current.signatures[name],retained.signatures[name]),"retained dependency ABI unchanged "+name);
  closure[name]={...identity(current.definitions[name]),signature:current.signatures[name],callees:current.calls[name]};
  for(const called of current.calls[name])visit(called,name);
 }
 for(const name of newNames)visit(name);
 const structural={};for(const name of [target,ordinary,aliasName,...newNames])structural[name]=P.originalFunctionChecks(name,current.definitions[name]);
 const callGraph=P.callGraph(retained.definitions,current.definitions);
 const externalCounts=defs=>{
  const result={};for(const [name,body]of Object.entries(defs))for(const m of body.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g))if(!Object.hasOwn(defs,m[2])){const row=result[m[2]]||(result[m[2]]={sites:0,arities:{}});row.sites++;const arity=m[1]?m[1].split(",").length:0;row.arities[arity]=(row.arities[arity]||0)+1;}
  return result;
 };
 const externalOriginal=externalCounts(retained.definitions),externalCurrent=externalCounts(current.definitions);
 need(eq(externalOriginal,externalCurrent),"all original external call occurrence counts and arities unchanged");
 const ownerImports=[];
 for(const m of retainedOwner.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) external\(\)$/gm)){
  const signature=[m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  need(eq(signature,current.signatures[m[1]]),"complete unchanged Owner import ABI "+m[1]);
  ownerImports.push({name:m[1],complete_declaration:m[0],signature,target:identity(current.definitions[m[1]])});
 }
 need(ownerImports.length===20,"all20 unchanged Owner imports resolved");
 let byRetained=retainedParent;const edits=[];
 function edit(stage,before,after,at,kind){
  const previous=byRetained;
  need(Number.isSafeInteger(at)&&at>=0&&at<=previous.length&&previous.slice(at,at+before.length)===before,"complete retained-parent edit interval "+stage);
  if(before)need(previous.split(before).length===2,"unique retained-parent edit "+stage);
  else need(previous.slice(at)===retainedHelpers,"alias inserted precisely before unchanged helper suffix");
  byRetained=previous.slice(0,at)+after+previous.slice(at+before.length);
  edits.push({stage,kind,at,before,after,original:identity(previous),derived:identity(byRetained)});
 }
 edit("published-Bool-complete-wrapper",originalI64,wrapper,byRetained.indexOf(originalI64),"replace_complete_function");
 edit("published-ordinary57-complete-dispatch",before57,after57,byRetained.indexOf(before57),"replace_complete_function");
 edit("published-Bool-declaration-alias-before-retained-suffix","",alias,byRetained.length-retainedHelpers.length,"insert_complete_function_before_exact_suffix");
 need(byRetained===source,"both parent composition paths equal entire3439 bytes");
 let inverseGlobal=source,inverseCoordinate=source;const inverses=[];
 for(const row of edits.slice().reverse()){
  need(eq(identity(inverseGlobal),row.derived)&&eq(identity(inverseCoordinate),row.derived),"3438 inverse exact current "+row.stage);
  need(inverseGlobal.split(row.after).length===2&&inverseCoordinate.slice(row.at,row.at+row.after.length)===row.after,"3438 inverse full unique interval "+row.stage);
  inverseGlobal=inverseGlobal.replace(row.after,row.before);
  inverseCoordinate=inverseCoordinate.slice(0,row.at)+row.before+inverseCoordinate.slice(row.at+row.after.length);
  need(inverseGlobal===inverseCoordinate&&eq(identity(inverseGlobal),row.original),"3438 complete global/coordinate inverse "+row.stage);
  inverses.push({stage:row.stage,restored:identity(inverseGlobal)});
 }
 need(inverseGlobal===retainedParent&&inverseCoordinate===retainedParent,"both whole inverses recover exact original retained3438");
 need(source.endsWith(retainedHelpers)&&source.split(retainedHelpers).length===2,"unique complete appended retained suffix");
 need(source.slice(0,source.length-retainedHelpers.length)===source3435&&source.replace(retainedHelpers,"")===source3435,"both whole suffix inverses recover received3435");
 const bodyPins=Object.fromEntries(current.order.map(n=>[n,{...identity(current.definitions[n]),signature:current.signatures[n]}]));
 const report={schema:"heptatorch.retained-Bool-ordinary57.complete-composition.v1",status:"PASS_COMPLETE_3439_SOURCE_COMPOSITION_ONLY",source:identity(source),function_count:current.functions,received_Bool_ordinary57_parent:expected.combined3435,reconstructed_retained_parent:expected.retained3438,original3434:expected.original3434,retained_helpers:expected.helpers,unchanged_candidate_Owner:identity(retainedOwner),complete_original_bridge_forward:true,complete_original_bridge_inverse:originalInverse,complete_retained_parent_whole_edits:edits,complete_retained_parent_whole_inverses:inverses,complete_Bool_parent_append_edit:{stage:"append-four-complete-retained-helpers",kind:"append_at_whole_EOF",at:source3435.length,before:"",after:retainedHelpers,original:expected.combined3435,derived:identity(source)},both_composition_paths_byte_equal:true,complete_parent_global_inverses:true,complete_parent_coordinate_inverses:true,all_Bool_parent3435_bodies_and_ABIs_unchanged:true,retained_parent_unchanged_complete_body_count:unchanged.length,retained_parent_changed_complete_bodies:changed,added_to_retained_parent:[aliasName],combined_function_order:current.order,all_complete_body_pins:bodyPins,complete_retained_helper_dependency_closure:closure,retained_internal_helper_dependency_count:Object.keys(closure).length,complete_retained_external_helper_interfaces:externalClosure,retained_external_helper_dependency_count:Object.keys(externalClosure).length,all_retained_internal_helper_dependencies_byte_equal:true,all_retained_external_caller_bodies_and_calls_unchanged:true,external_support_definitions_not_reparsed_in_this_stage:true,complete_unchanged_Owner_import_bindings:ownerImports,full_structure_checks:structural,whole_call_graph:callGraph,unchanged_external_call_occurrences:externalCurrent,complete_checks:checks,check_count:checks.length,qualification:{HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,repartitioned:false,all22_qualified:false,Bool_actual_failure_preserved:true,retained3438_source_pass_not_transferred:true,Owner_literal_execution_on_combined_source:false,public_qualification:"HOLD"},scope:"Entire immutable source composition and exact inverses only. No application, compilation or native execution. The known Bool native failure is preserved and not classified as fixed by composition."};
 return{source,Owner:retainedOwner,report};
}
