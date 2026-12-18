function reviewCurrent3394OrderFix(input,identity) {
const need=(v,m)=>{if(!v)throw Error("3394 order correction: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const cfg=input.config,parser=new Function(input.parser+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
need(input.parts.length===4,"all four whole literal parts");
for(let i=0;i<4;i++)need(eq(identity(input.parts[i].raw),{bytes:cfg.candidate_parts[i].bytes,sha256:cfg.candidate_parts[i].sha256}),"whole original literal part "+i);
const currentRaw=input.parts.map(x=>x.raw).join("");need(eq(identity(currentRaw),cfg.candidate),"whole3394 literal");
let parentRaw=currentRaw;const inverse=[];
for(const e of [...input.stages].reverse()){need(eq(identity(parentRaw),e.derived)&&parentRaw.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse stage");
parentRaw=parentRaw.slice(0,e.offset)+e.before+parentRaw.slice(e.offset+e.after.length);need(eq(identity(parentRaw),e.original),"inverse complete output");
inverse.push({name:e.name,offset:e.offset,original:e.original,derived:e.derived});}
need(eq(identity(parentRaw),cfg.parent),"whole fixed3393 parent restored");
const old=parser.strictSource(parentRaw),now=parser.strictSource(currentRaw),changed=old.order.filter(n=>old.definitions[n]!==now.definitions[n]),added=now.order.filter(n=>!Object.hasOwn(old.definitions,n));
need(old.functions===3393&&now.functions===3394&&eq(added,cfg.added_functions),"entire exact populations");
need(eq(now.order,[...old.order,...cfg.added_functions]),"all original function order retained");
need(eq([...changed].sort(),[...cfg.changed_functions].sort()),"only exact two changed names");
need(!eq(changed,cfg.changed_functions),"actual failed source-order versus edit-order distinction reproduced");
const composition=JSON.parse(input.decoded["literal-composition.json"]),failure=JSON.parse(input.decoded["failure.json"]),proc=JSON.parse(input.decoded["process-compose/process.json"]);
need(composition.status==="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"&&eq(composition.parent,cfg.parent)&&eq(composition.candidate,cfg.candidate),"original actual successful composition");
need(composition.all_original_function_order_and_ABIs_unchanged===true&&composition.all_inputs_unchanged===true&&composition.whole_global_and_coordinate_inverses===true,"original successful full gates");
need(composition.unchanged_original_bodies===3391&&Object.keys(composition.complete_unchanged_function_identities).length===3391,"entire unchanged original census");
let unchanged=0;for(const n of old.order){need(eq(old.signatures[n],now.signatures[n]),"all original complete ABIs "+n);
if(!changed.includes(n)){need(old.definitions[n]===now.definitions[n]&&eq(identity(old.definitions[n]),composition.complete_unchanged_function_identities[n]),"whole unchanged original body "+n);unchanged++;}}
need(unchanged===3391&&proc.exit_code===0&&!proc.timed_out&&input.decoded["process-compose/stderr.bin"]==="","actual composer EOF successful");
need(failure.status==="FAIL"&&failure.traceback.endsWith("ValueError: all3391 unchanged original bodies and exact order\n"),"unmodified original CI failure");
for(const r of input.export.streams)need(eq(identity(input.decoded[r.path]),r.identity),"entire original failure stream "+r.path);
const edit=input.edit;need(input.originalCheck.split(edit.before).length===2&&input.correctedCheck===input.originalCheck.replace(edit.before,edit.after)&&input.correctedCheck.split(edit.after).length===2&&input.correctedCheck.replace(edit.after,edit.before)===input.originalCheck,"one complete reversible predicate correction");
need(input.correctedCheck.includes('and list(current) == list(old) + [ADDED]')&&input.correctedCheck.includes('need(all(old_parse["signatures"][n] == current_parse["signatures"][n] for n in old)'),"independent exact order and all original ABI gates unchanged");
function gate(definitions,order) {const cc=old.order.filter(n=>old.definitions[n]!==definitions[n]);return Object.keys(definitions).length===3394&&eq([...cc].sort(),[...cfg.changed_functions].sort())&&eq(order,[...old.order,...cfg.added_functions])&&eq(Object.keys(definitions).filter(n=>!Object.hasOwn(old.definitions,n)),cfg.added_functions);}
const controls=[];need(gate(now.definitions,now.order),"correct actual body set accepted");
controls.push({name:"original whole sources exact changed set and original order",accepted:true});
const other=old.order.find(n=>!changed.includes(n));let mutant={...now.definitions,[other]:now.definitions[other]+" "};need(!gate(mutant,now.order),"third altered original rejected");controls.push({name:"extra altered old body",rejected:true});
mutant={...now.definitions,[changed[0]]:old.definitions[changed[0]]};need(!gate(mutant,now.order),"missing declared change rejected");controls.push({name:"missing expected old body change",rejected:true});
let order=[...now.order];[order[0],order[1]]=[order[1],order[0]];need(!gate(now.definitions,order),"reordered original rejected");controls.push({name:"original function reordering",rejected:true});
mutant={...now.definitions,unexpected_function:"fn unexpected\n"};need(!gate(mutant,[...now.order,"unexpected_function"]),"extra definition rejected");controls.push({name:"extra function definition",rejected:true});
return {schema:"heptatorch.current3394.source-order-predicate-correction.v1",status:"PASS_COMPLETE_LITERAL_AND_ORIGINAL_FAILURE_REVIEW",source:cfg.candidate,parent:cfg.parent,
original_failed_run:50275690221,original_failed_job:155068898344,original_failed_head:"c9673bc5c7275a29fea2925eea61702ebc3fcc8a",
source_order_of_changed_functions:changed,declared_edit_order:cfg.changed_functions,changed_positions:changed.map(name=>({name,parent_offset:parentRaw.indexOf(old.definitions[name])})),
original_predicate:false,corrected_predicate:true,all3391_original_other_bodies_unchanged:true,all3393_original_ABIs_unchanged:true,all3393_original_function_order_unchanged:true,appended_function:cfg.added_functions[0],
whole_original_actual_composition:identity(input.decoded["literal-composition.json"]),whole_original_failure:identity(input.decoded["failure.json"]),whole_inverse_stages:inverse,controls,
original_checker:identity(input.originalCheck),corrected_checker:identity(input.correctedCheck),complete_decoder_streams:input.export.streams,
corrected_Python_executed:false,native_executed:false,Torch_executed:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}