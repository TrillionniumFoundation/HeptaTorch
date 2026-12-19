function composeBoolOrdinary57(parent,input,identity,parserCode){
"use strict";
const checks=[];const need=(v,m)=>{if(!v)throw Error("Bool+ordinary57 composition: "+m);checks.push(m);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const pin=(raw,wanted,label)=>{need(typeof raw==="string"&&eq(identity(raw),wanted),"complete fixed bytes: "+label);return raw;};
pin(parent,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},"original3434");
pin(input.complete_bool_composer,{bytes:6815,sha256:"6ce0cf70ac3099e42935f450426f2234677e2a0b6883146bd3bd379cf9ab4d94"},"published original Bool composer");
const lock=JSON.parse(pin(input.complete_bool_lock,{bytes:39208,sha256:"e6ca5492a70a0bd68916d5b9902db18359af871f780478e97d97022b7333c973"},"published complete Bool source lock"));
const wrapper=pin(input.complete_bool_wrapper,lock.wrapper,"published complete Bool wrapper");
const draft=JSON.parse(pin(input.complete_ordinary57_draft,{bytes:82084,sha256:"1b5d93ff1eb221f46c86949853bcb43bd32aa611aae15b3830a1d4da65315ae0"},"published complete ordinary57 draft"));
pin(parserCode,{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"},"complete original strict parser");
const P=new Function(parserCode+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
const old=P.strictSource(parent),target="rankn_i64_unary_tensor",aliasName="rankn_bool_bitwise_not_previous_unary_tensor",ordinary="backward_command";
need(old.functions===3434&&!Object.hasOwn(old.definitions,aliasName),"all3434 and vacant Bool alias");
const original=pin(old.definitions[target],lock.original_target,"whole original I64 target");
const alias=original.replace("fn "+target+"(","fn "+aliasName+"(");
pin(alias,lock.alias,"complete declaration-only Bool fallback alias");
need(alias.replace("fn "+aliasName+"(","fn "+target+"(")===original,"whole original I64 inverse");
const before=pin(old.definitions[ordinary],{bytes:2659,sha256:"d8f48ab68e56ceb45b1c466c2fe0450d64c8ac56aa90bfd9b68f02bc7e049edf"},"whole original ordinary57");
const after=pin(draft.complete_candidate_backward_command,{bytes:2656,sha256:"4fd9897cb18c04148f516e31ec9976ff9da73b00c70cfc91ddde06e1d2f292a9"},"whole approved ordinary57");
need(before===draft.complete_original_backward_command&&before.split('{"function":"ranknf32dag_extended"}').length===2&&before.replace('{"function":"ranknf32dag_extended"}','{"function":"ranknf32dag_graph"}')===after,"sole approved call-target change");
let source=parent;const edits=[];
function edit(stage,oldText,newText,append=false){
 const prior=source,at=append?source.length:source.indexOf(oldText);
 need(append?oldText==="":oldText&&source.split(oldText).length===2,"unique complete edit "+stage);
 source=source.slice(0,at)+newText+source.slice(at+oldText.length);
 edits.push({stage,kind:append?"append_at_whole_EOF":"replace_complete_function",at,before:oldText,after:newText,original:identity(prior),derived:identity(source)});
}
edit("bool-target-wrapper",original,wrapper);
edit("bool-original-declaration-alias","",alias,true);
const boolSource=source;pin(boolSource,lock.source,"complete exact published Bool3435");
const boolParsed=P.strictSource(boolSource);
need(boolParsed.functions===3435&&eq(boolParsed.order,[...old.order,aliasName]),"whole original aggregate order and one alias");
need(eq(old.order.filter(n=>old.definitions[n]!==boolParsed.definitions[n]),[target]),"only Bool target differs before ordinary57 stage");
edit("ordinary57-merged-leaf-dispatch",before,after);
const current=P.strictSource(source);
need(current.functions===3435&&eq(current.order,boolParsed.order),"whole combined3435 order unchanged");
need(eq(old.order.filter(n=>old.definitions[n]!==current.definitions[n]).sort(),[target,ordinary].sort()),"exact two original changed functions");
need(eq(boolParsed.order.filter(n=>boolParsed.definitions[n]!==current.definitions[n]),[ordinary]),"only ordinary57 differs from Bool3435");
for(const name of old.order)need(eq(current.signatures[name],old.signatures[name]),"entire original function ABI "+name);
need(eq(current.signatures[aliasName],old.signatures[target]),"complete original Bool fallback alias ABI");
const closure={};function visit(name){if(Object.hasOwn(closure,name))return;need(Object.hasOwn(current.definitions,name),"complete Bool dependency "+name);closure[name]=identity(current.definitions[name]);for(const called of current.calls[name])visit(called);}
visit(target);visit(aliasName);need(eq(closure,lock.complete_dependency_closure),"all241 complete Bool dependency bodies unchanged");
for(const [name,row]of Object.entries(draft.complete_current_support_functions))need(current.definitions[name]===row.body&&eq(identity(row.body),{bytes:row.bytes,sha256:row.sha256}),"complete ordinary57 support "+name);
const structural={};for(const name of[target,aliasName,ordinary])structural[name]=P.originalFunctionChecks(name,current.definitions[name]);
const callGraph=P.callGraph(old.definitions,current.definitions);
let global=source,coordinate=source;const inverse=[];
for(const row of edits.slice().reverse()){
 need(eq(identity(global),row.derived)&&eq(identity(coordinate),row.derived),"inverse whole current "+row.stage);
 need(global.split(row.after).length===2&&coordinate.slice(row.at,row.at+row.after.length)===row.after,"complete inverse intervals "+row.stage);
 if(row.kind==="append_at_whole_EOF")need(global.endsWith(row.after)&&row.at+row.after.length===coordinate.length,"original whole EOF alias inverse");
 global=global.replace(row.after,row.before);coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
 need(global===coordinate&&eq(identity(global),row.original),"both exact source inverses "+row.stage);
 inverse.push({stage:row.stage,restored:identity(global)});
}
need(global===parent&&coordinate===parent,"complete3434 restored by both whole inverses");
const ordinaryFirst=parent.replace(before,after),combinedOtherOrder=ordinaryFirst.replace(original,wrapper)+alias;
need(combinedOtherOrder===source,"two disjoint feature edits commute byte for byte");
const unchanged=Object.fromEntries(old.order.filter(n=>n!==target&&n!==ordinary).map(n=>[n,identity(current.definitions[n])]));
need(Object.keys(unchanged).length===3432,"all3432 other original complete bodies unchanged");
const report={schema:"heptatorch.bool-ordinary57.composition.v1",status:"PASS_COMPLETE_BOOL_ORDINARY57_SOURCE_ONLY",parent:identity(parent),bool_parent:identity(boolSource),ordinary57_parent:identity(ordinaryFirst),source:identity(source),functions:3435,changed_original_functions:[target,ordinary],unchanged_original_functions:3432,added_functions:[aliasName],original_aggregate_function_order:old.order,combined_aggregate_function_order:current.order,complete_unchanged_original_function_pins:unchanged,complete_replacements:{[target]:{original,derived:wrapper},[ordinary]:{original:before,derived:after}},complete_added_alias:{name:aliasName,body:alias,original_name:target},complete_whole_edit_stages:edits,complete_inverse_stages:inverse,complete_parent_global_inverse:true,complete_parent_coordinate_inverse:true,complete_Bool_parent_inverse:true,complete_old_I64_declaration_inverse:true,disjoint_feature_order_commutes:true,all_original_ABIs_preserved:true,complete_Bool_dependency_closure:closure,complete_ordinary57_support:Object.fromEntries(Object.entries(draft.complete_current_support_functions).map(([n,r])=>[n,{bytes:r.bytes,sha256:r.sha256}])),structural_checks:structural,whole_call_graph:callGraph,checks,check_count:checks.length,source_parser_executed:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,retained3438_helpers_or_Owner_combined:false,all22_qualified:false,qualification:"HOLD"};
return {source,boolSource,report};
}