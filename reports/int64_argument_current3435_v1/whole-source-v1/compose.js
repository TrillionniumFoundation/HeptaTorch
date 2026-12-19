function composeInt64ArgumentHosted(input, identity, progress) {
"use strict";
let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error("complete Int64 composition: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=(x,p)=>same(identity(x),{bytes:p.bytes,sha256:p.sha256});
const before=input.before,after=input.after,target="ranknmm_restore_v1_previous_argument";
need(pin(before,{bytes:1976,sha256:"a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2"}),"entire old function");
need(pin(after,{bytes:2474,sha256:"6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"}),"entire donor repaired function");
need(pin(input.primitives,input.primitives_identity),"full fixed original parser/checker utility");
const P=new Function("return ("+input.primitives+");")()(identity);
need(input.parts.length===4&&input.part_pins.length===4,"four complete source parts");
for(let i=0;i<4;i++)need(pin(input.parts[i],input.part_pins[i]),"whole published parent part "+i);
const parent=input.parts.join("");
need(pin(parent,{bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"}),"exact published Bool plus ordinary57 parent");
const old=P.strictSource(parent);need(old.functions===3435&&old.definitions[target]===before,"whole original function census and exact subject");
need(parent.split(before).length===2,"one full target occurrence");
const at=parent.indexOf(before),source=parent.slice(0,at)+after+parent.slice(at+before.length),current=P.strictSource(source);
need(source.length===11276410&&current.functions===3435,"actual new length and function census");
need(same(old.order,current.order)&&same(old.signatures,current.signatures),"every original function order and complete ABI preserved");
need(source.split(after).length===2&&source.replace(after,before)===parent&&source.slice(0,at)+before+source.slice(at+after.length)===parent,"whole global and coordinate inverse");
for(const[name,p]of Object.entries(input.preserved_current_bodies))need(pin(current.definitions[name],p),"entire bound current dependency "+name);
if(progress)progress({stage:"whole-source-and-inverses",functions:3435,source:identity(source)});
const provenance=[],changed=[];let highest=0,blocks=0;
for(const name of old.order){
 const a=old.definitions[name],b=current.definitions[name],check=P.originalFunctionChecks(name,b);
 if(a!==b)changed.push(name);
 highest=Math.max(highest,check.highest_slot);blocks+=check.blocks;
 provenance.push({name,before:identity(a),after:identity(b),unchanged:a===b,original_SSA_and_block_checks:check});
}
need(same(changed,[target])&&highest<=2047,"one changed function and all original SSA bounds");
const calls=P.callGraph(old.definitions,current.definitions);
need(calls.functions===3435&&calls.acyclic,"entire unchanged external ABI and acyclic call graph");
const fixture=input.fixture_plan;
need(fixture.selected_cases===14&&fixture.supported_cases===9&&fixture.refusal_cases===5&&fixture.planned_public_commands===245,"all frozen original14 normal boundary plans");
need(input.small_review.whole_author_output_equal===true&&input.small_review.source_checks===3015,"complete prior changed-function type/admission/math review actually replayed");
const report={schema:"heptatorch.current3435.int64-argument.hosted-whole-source-composition.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_COMPOSITION_ONLY",source_publication:"eeddfc9ab57e190247628332983673262e93f944",parent:identity(parent),candidate:identity(source),functions:3435,changed,added:[],unchanged_functions:3434,complete_original_ABIs_preserved:true,whole_order_preserved:true,whole_global_inverse:true,whole_coordinate_inverse:true,complete_whole_edit:{at,before,after},source_part_inputs:input.part_pins,original_primitives:input.primitives_identity,all_original_SSA_and_block_checks:3435,highest_ssa_slot:highest,blocks,complete_call_graph_check:calls,complete_function_provenance:provenance,changed_body_type_and_admission_review:input.small_review,normal_boundary_plan:identity(JSON.stringify(fixture,null,2)+"\n"),source_composition_checks:checks,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,partition_regenerated:false,qualification:"HOLD",limits:{ssa_slot:2047,block_arguments:16,results:3,blocks_per_function:256},scope:"Complete hosted source composition and original structural/call checks. The standalone Python composer and actual public/native/Torch boundary execution remain unexecuted; all full original bodies and ABI spelling except the one exact donor replacement are preserved."};
return{source,report};
}