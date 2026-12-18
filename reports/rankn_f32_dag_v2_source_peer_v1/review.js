function createF32DagV2IndependentReview(){
function reviewF32DagV2Source(p,old,r,identity) {
 "use strict";
 const need=(ok,m)=>{if(!ok)throw Error("F32 DAG independent source review: "+m);};
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),evaluate=raw=>new Function("return ("+raw+");")();
 const count=(s,x)=>s.split(x).length-1, source=Object.fromEntries(p.complete_sources.map(x=>[x.name,x]));
 need(p.complete_sources.length===296&&Object.keys(source).length===296,"296 unique full source functions");
 const newer=p.complete_sources.filter(x=>x.origin==="new"),defs=Object.fromEntries(p.complete_sources.map(x=>[x.name,x.complete_body]));
 need(newer.length===14,"14 new functions");
 for(const x of p.complete_sources){need(eq(identity(x.complete_body),x.identity),"whole body pin "+x.name);need(x.complete_body.startsWith("fn "+x.name+"(")&&x.complete_body.endsWith("\nend\n")&&count(x.complete_body,"\nend\n")===1,"whole body boundary "+x.name);const callees=[...new Set([...x.complete_body.matchAll(/\{"function":"(\w+)"\}/g)].map(m=>m[1]))];need(eq(callees,x.callees),"complete callee list "+x.name);for(const n of callees)need(source[n],"complete target "+n);}
 const primitives=evaluate(p.complete_parser)(identity),scoped="hia-asm.v1 hepta.hia.program.v8 f32_dag_scoped_controls\n"+p.complete_sources.map(x=>x.complete_body).join(""),parsed=primitives.strictSource(scoped);
 need(parsed.functions===296&&eq(parsed.definitions,defs),"strict whole scoped parser");
 const originalChecks=p.complete_sources.map(x=>({name:x.name,...primitives.originalFunctionChecks(x.name,x.complete_body)}));
 const fullGraph=primitives.callGraph(defs,defs);
 const signatures=parsed.signatures,typed=evaluate(p.complete_typed_reviewer);
 const typedRows=newer.map(x=>typed(x.complete_body,signatures));
 need(eq(typedRows,p.typed_new_functions),"all 14 typed results");
 function derive(original,derived,edits,label,allowNonunique=false){
  let a=original,c=original;const history=[];
  for(const e of edits){need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0,"nonempty edit "+label);const positions=[];for(let at=0;(at=a.indexOf(e.before,at))>=0;at+=e.before.length)positions.push(at);const expected=e.expected??e.occurrences??e.count??1;need(positions.length===expected,"exact forward occurrence "+label);if(e.offsets||e.positions)need(eq(positions,e.offsets??e.positions),"whole positions "+label);const prior=e.before_identity??e.original??e.input;if(prior)need(eq(identity(a),prior),"stage before "+label);const next=a.split(e.before).join(e.after);for(let j=positions.length-1;j>=0;j--)c=c.slice(0,positions[j])+e.after+c.slice(positions[j]+e.before.length);need(c===next,"coordinate forward "+label);const pin=e.after_identity??e.derived??e.output;if(pin)need(eq(identity(next),pin),"stage after "+label);history.push({before:e.before,after:e.after,positions,expected,prior:identity(a),next:identity(next)});a=next;}
  need(a===derived&&c===derived,"whole forward "+label);let global=derived,coordinate=derived;const ambiguous=[];
  for(const e of history.slice().reverse()){const occurrences=count(global,e.after),unique=occurrences===e.expected;need(unique||allowNonunique,"global inverse count "+label);if(unique)global=global.split(e.after).join(e.before);else ambiguous.push({stage_after:e.next,expected:e.expected,whole_after_occurrences:occurrences});for(let j=e.positions.length-1;j>=0;j--){const at=e.positions[j]+j*(e.after.length-e.before.length);need(coordinate.slice(at,at+e.after.length)===e.after,"coordinate inverse bytes "+label);coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}if(!unique)global=coordinate;need(eq(identity(global),e.prior)&&global===coordinate,"whole inverse stage "+label);}
  need(global===original&&coordinate===original,"both complete inverses "+label);return{label,original:identity(original),derived:identity(derived),edits:edits.length,forward_global:true,forward_coordinates:true,inverse_global:ambiguous.length===0,inverse_global_ambiguous_stages:ambiguous,inverse_coordinates:true};
 }
 const ledgers=[];
 const originalPrivate=Object.fromEntries(p.complete_private_derivation.ledgers.map(x=>[x.original_name,x.complete_original]));
 const privateResult=evaluate(p.complete_private_generator)(originalPrivate,identity);
 need(eq(privateResult,p.complete_private_derivation),"complete private generator result");
 for(const x of p.complete_private_derivation.ledgers){need(defs[x.derived_name]===x.complete_derived,"private body binding");ledgers.push(derive(x.complete_original,x.complete_derived,x.edits,x.derived_name));}
 const admissionInput=Object.fromEntries(p.complete_admission_derivation.ledgers.map(x=>[x.original_name,x.complete_original]));
 for(const [n,b]of Object.entries(admissionInput))need(defs[n]===b,"complete admission donor "+n);
 const admissionResult=evaluate(p.complete_admission_emitter)(admissionInput,identity);need(eq(admissionResult,p.complete_admission_derivation),"complete admission generator result");
 for(const [n,b]of Object.entries(admissionResult.functions))need(defs[n]===b,"admission body "+n);
 for(const x of p.complete_admission_derivation.ledgers)ledgers.push(derive(x.complete_original,x.complete_derived,x.edits,x.derived_name));
 need(defs.ranknf32dag_words===p.complete_words_packet.complete_source&&defs.ranknf32dag_input===p.complete_new_input_body,"words and new input full body");
 ledgers.push(derive(p.complete_words_packet.original.complete_body,p.complete_words_packet.complete_source,p.complete_words_packet.ledger.edits,"F32 words"));
 const td=p.complete_typed_reviewer_derivation;need(td.derived===p.complete_typed_reviewer,"typed module complete");ledgers.push(derive(td.original,td.derived,td.edits,"strict u64 subtraction reviewer"));
 const gd=p.complete_private_generator_derivation;need(gd.original===old.complete_private_generator&&gd.derived===p.complete_private_generator,"old/new generator full binding");
 ledgers.push(derive(gd.original,gd.derived,[{before:gd.anchor,after:gd.exact_added_source+gd.anchor},gd.scope_edit],"V2 private generator"));
 const rd=p.complete_runner_derivation;need(rd.original===old.complete_finite_runner&&rd.derived===p.complete_finite_runner,"whole runner before/after");
 ledgers.push(derive(rd.original,rd.derived,rd.edits,"V2 numeric-only runner",true));
 const fixture='fn sub_control(a:u64,b:u64) -> (u64) effects() entry(start)\nblock start(a:u64,b:u64)\n  c:u64 = int.sub.wrap(a,b)\n  ret(c)\nend\n';
 const controls=[];let oldRejected=false;try{evaluate(td.original)(fixture,{});}catch(e){oldRejected=String(e).includes("unreviewed typed opcode int.sub.wrap");}need(oldRejected,"old subtraction rejection");
 controls.push({name:"u64 subtraction accepted",result:typed(fixture,{})});
 for(const [name,b]of [
 ["u32 result",fixture.replace("c:u64 =","c:u32 =")],
 ["u32 input",fixture.replaceAll("b:u64","b:u32")],
 ["attribute",fixture.replace("int.sub.wrap(a,b)","int.sub.wrap(a,b) {}").replace(") {}\n",') {"extra":1}\n')],
 ["missing operand",fixture.replace("int.sub.wrap(a,b)","int.sub.wrap(a)")]
 ]){let message=null;try{typed(b,{})}catch(e){message=e.message;}need(message==="typed HIA block scope: typed u64 wrapping subtraction","exact subtraction refusal "+name);controls.push({name,rejected:true,error:message});}
 need(eq(controls,p.typed_reviewer_controls.controls),"all original subtraction controls reproduced");
 function closure(n){const names=[],seen=new Set(),visit=x=>{if(seen.has(x))return;need(source[x],"closure "+x);seen.add(x);names.push(x);};visit(n);for(let i=0;i<names.length;i++)for(const c of source[names[i]].callees)visit(c);return names;}
 const graphClosure=closure("ranknf32dag_graph"),inputClosure=closure("ranknf32dag_input");
 need(graphClosure.length===46&&inputClosure.length===48&&eq(graphClosure,p.unchanged_graph_control_closure.complete_names),"complete graph closure");
 const oldDefs=Object.fromEntries(old.complete_sources.map(x=>[x.name,x.complete_body]));
 for(const n of graphClosure)need(oldDefs[n]===defs[n],"whole unchanged actual control function "+n);
 need(old.complete_parser===p.complete_parser&&old.complete_engine===p.complete_engine&&old.complete_delta===p.complete_delta,"original scoped controls tools unchanged");
 const oldScoped="hia-asm.v1 hepta.hia.program.v8 f32_dag_scoped_controls\n"+old.complete_sources.map(x=>x.complete_body).join("");
 need(eq(identity(oldScoped),r.scoped_source)&&old.complete_sources.length===r.functions,"actual report exact old scope identity");
 const operations={},writes=[];
 for(const n of graphClosure){const ops=[...defs[n].matchAll(/^  (?:\w+:\w+|\([^)]*\)|_) = ([\w.]+)\(/gm)].map(m=>m[1]);for(const op of ops)operations[op]=(operations[op]??0)+1;const direct=ops.filter(op=>/store|fill|copy|memset|memcpy|atomic|free|alloc/.test(op));const writerCalls=source[n].callees.filter(x=>["putw","so_uput","memory_fill","rankn_copy_same_buffer_bytes","terror"].includes(x));if(direct.length||writerCalls.length)writes.push({name:n,direct_operations:direct,writer_callees:writerCalls});}
 need(writes.filter(x=>x.direct_operations.length).length===1&&writes.find(x=>x.direct_operations.length).name==="putw","only raw memory writer is putw");
 need(graphClosure.every(n=>!["ranknmmad3128_input","ranknmmad3128_node","backward","backward_command","graph_saved_check","so_saved_check"].includes(n)),"no global recursion/freshness consumer in graph");
 const unhex=h=>{need(typeof h==="string"&&h.length%2===0&&/^[0-9a-f]*$/.test(h),"complete canonical hex");const a=new Uint8Array(h.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(h.slice(i*2,i*2+2),16);return a;};
 const hex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
 const base=unhex(r.complete_actual_before_state_hex);need(r.complete_actual_before_state_hex===p.complete_actual_before_hex&&eq(identity(base),r.before)&&base.length===699024,"exact actual whole Owner initial");
 const u64=(a,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=a.length,"whole Owner u64 bounds");let v=0n;for(let k=7;k>=0;k--)v=(v<<8n)|BigInt(a[at+k]);return v;};
 const put64=(a,at,v)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=a.length&&v>=0n&&v<1n<<64n,"write u64 data review");for(let k=0;k<8;k++)a[at+k]=Number(v>>BigInt(k*8)&255n);};
 const tag=1n<<63n,owner=139264,slots=u64(base,owner+16),dataBase=BigInt(owner+144)+slots*552n;
 const physical=x=>Number(x>=tag?dataBase+(x&(tag-1n)):x);
 const descriptor=n=>u64(base,4096+Number(n>>8n)*8)+(n&255n)*672n;
 const slot=(kind,handle)=>{need((handle>>24n&255n)===kind,"handle kind");const ix=handle&16777215n,gen=handle>>32n;need(ix>0n&&ix<=slots&&gen>0n,"handle bounds");const at=owner+128+Number(((kind-1n)*slots+ix-1n)*64n);need(u64(base,at)===gen&&u64(base,at+8)===1n,"generation and live row");return at;};
 function decode(pin){
  const entry=r.complete_states[pin.sha256];need(entry&&eq(entry.identity,pin),"state identity record");const d=entry.complete_delta_from_actual_before;
  need(eq(d.base,r.before)&&eq(d.result,pin)&&d.result_length===pin.bytes&&d.result_length===base.length&&d.full_bytes_compared===pin.bytes&&d.truncated_base_tail_hex==="","complete delta metadata");
  need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference","delta normalization");
  const a=base.slice();let end=-1;
  for(const e of d.complete_byte_differences){const prior=unhex(e.before_hex),next=unhex(e.after_hex);need(Number.isSafeInteger(e.offset)&&e.offset>end&&next.length>0&&prior.length===next.length&&e.offset+next.length<=a.length,"ordered disjoint delta ranges");need(prior.every((v,i)=>v===base[e.offset+i]&&v!==next[i]),"all exact changed byte preimages");a.set(next,e.offset);end=e.offset+next.length;}
  need(eq(identity(a),pin),"every complete Owner byte rehashed");
  need(eq(evaluate(p.complete_delta)(base,a,identity),d),"complete canonical delta reproduced");return a;
 }
 const stateRows=[];
 for(const [sha,e]of Object.entries(r.complete_states)){need(sha===e.identity.sha256,"state keyed SHA");const a=decode(e.identity);stateRows.push({identity:e.identity,delta_spans:e.complete_delta_from_actual_before.complete_byte_differences.length,complete_bytes_reconstructed:a.length,error_word:String(u64(a,0))});}
 const originalBlocks={};
 for(const x of old.complete_sources){const blocks={},rows=x.complete_body.split("\n");let name=null;for(const line of rows){const m=/^block (\w+)\(/.exec(line);if(m){name=m[1];blocks[name]=[];}else if(line.startsWith("  ")){need(name,"block before line");blocks[name].push(line);}}originalBlocks[x.name]=blocks;}
 const probes=[];
 for(const q of r.probes){
  need(q.PASS===true&&q.function==="ranknf32dag_graph"&&q.returned===q.expected&&q.error_before===q.error_after&&eq(q.before,q.after),"reported graph control");
  const before=decode(q.before),after=decode(q.after);need(before.every((v,i)=>v===after[i]),"all Owner bytes equal "+q.name);need(String(u64(before,0))===q.error_before&&String(u64(after,0))===q.error_after,"actual error word");
  const setup=base.slice();const setupRows=[];
  for(const st of q.setup){need(eq(identity(setup),st.before),"setup complete preimage");let returned;
   if(st.function==="dptr")returned=descriptor(BigInt(st.args[0]));
   else if(st.function==="putw"){const address=physical(BigInt(st.args[0])),value=BigInt(st.args[1]);put64(setup,address,value);returned=value;setupRows.push({function:st.function,physical_offset:address,value:String(value)});}
   else if(st.function==="terror"){const value=BigInt(st.args[0]);if(u64(setup,0)===0n)put64(setup,0,value);returned=0n;setupRows.push({function:st.function,physical_offset:0,value:String(value)});}
   else if(st.function==="bump_version"){const node=BigInt(st.args[0]),handle=u64(setup,physical(descriptor(node)+224n)),at=slot(3n,handle);need(u64(setup,at+24)>0n,"Version reference live");const oldVersion=u64(setup,at+16);need(oldVersion<18446744073709551615n,"Version not overflow");put64(setup,at+16,oldVersion+1n);returned=1n;setupRows.push({function:st.function,physical_offset:at+16,version_before:String(oldVersion),version_after:String(oldVersion+1n),handle:String(handle)});}
   else throw Error("unexpected original setup function "+st.function);
   need(String(returned)===st.returned&&eq(identity(setup),st.after),"complete setup data replay "+st.function);
  }
  need(setup.every((v,i)=>v===before[i]),"full probe setup bytes match");
  for(const c of q.complete_coverage.blocks){const m=/^(\w+)\.(\w+)$/.exec(c);need(m&&originalBlocks[m[1]]?.[m[2]],"real source coverage block");}
  for(const c of q.complete_coverage.calls){const m=/^(\w+)\.(\w+):(\d+):(\w+)$/.exec(c);const line=m&&originalBlocks[m[1]]?.[m[2]]?.[Number(m[3])];need(line&&line.includes('{"function":"'+m[4]+'"}')&&line.includes(" = call("),"real source coverage call");}
  for(const c of q.complete_coverage.edges){const m=/^(\w+)\.(\w+)>(\w+)$/.exec(c),ls=m&&originalBlocks[m[1]]?.[m[2]];need(ls&&originalBlocks[m[1]][m[3]]&&ls.some(s=>(s.startsWith("  branch ")||s.startsWith("  jump "))&&s.includes(" "+m[3]+"(")),"real source coverage edge");}
  probes.push({name:q.name,returned:q.returned,expected:q.expected,error_before:q.error_before,error_after:q.error_after,whole_before:q.before,whole_after:q.after,all_bytes_equal:true,source_coverage_members_bound:true,setup_independent_byte_reconstruction:setupRows,reported_source_instruction_difference_used:false});
 }
 need(probes.length===15,"all fifteen controls");
 const stale=r.probes.find(x=>x.name==="Saved stale Version remains graph-admissible"),staleBytes=decode(stale.after),parentVersion=u64(staleBytes,physical(descriptor(1n)+224n)),versionAt=slot(3n,parentVersion),savedHandle=u64(staleBytes,physical(descriptor(5n)+280n)),savedAt=slot(5n,savedHandle),savedVersion=u64(staleBytes,savedAt+24),snapshot=u64(staleBytes,savedAt+32),current=u64(staleBytes,versionAt+16);
 need(savedVersion===parentVersion&&snapshot!==current&&stale.returned==="1","actual stale Saved is structurally admitted");
 need(r.status==="FAIL_SCOPED_F32_PRIVATE_AND_ANCESTOR_CONTROLS"&&r.numeric.length===1&&r.numeric[0].returned==="0"&&r.numeric[0].error_word==="7","original numeric failure preserved");
 return{schema:"heptatorch.f32-dag-v2-independent-source-review-v1",status:"SOURCE_REVIEW_PASS_NORMAL_RETURN_GRAPH_INVARIANTS_NO_NEW_EXECUTION",source_functions:296,new_functions:14,complete_scoped_source:identity(scoped),original_controls_scoped_source:identity(oldScoped),complete_source_bytes:p.complete_sources.reduce((a,x)=>a+x.identity.bytes,0),original_function_checks:originalChecks,strict_call_graph:fullGraph,typed14:typedRows,whole_edit_reviews:ledgers,reproduced_generators:{private7:true,admission5:true,new_input_exact:true,words_exact:true},typed_reviewer_controls:{old_u64_subtraction_rejected:true,controls},graph_closure:graphClosure,input_closure:inputClosure,graph_all46_full_bodies_unchanged_from_actual_controls:true,graph_instruction_operations:operations,graph_complete_write_census:writes,actual_complete_states:stateRows,actual15_graph_controls:probes,actual_saved_stale:{parent_node:"1",graph_node:"5",saved_handle:String(savedHandle),version_handle:String(parentVersion),saved_physical_row:savedAt,version_physical_row:versionAt,snapshot:String(snapshot),current:String(current),structural_graph_return:stale.returned,all_Owner_bytes_unchanged:true},old_numeric_failure:{status:r.status,function:r.numeric[0].function,returned:r.numeric[0].returned,error_word:r.numeric[0].error_word,complete_after:r.numeric[0].after,not_a_V2_numeric_execution:true},scope:{HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,original_actual_setup_reexecuted:false,complete_state_byte_reconstruction:true,whole_aggregate_built:false,ordinary_backward_integrated:false,all_normal_graph_returns_restore_original_Owner_and_error:true,arbitrary_memory_trap_restoration_claimed:false,prior_instruction_differences_valid:false,new_numeric_success_inherited:false}};
}
async function bindCompleteF32DagV2Sources(packet,index,readBlob,identity,utf8,streaming){
const need=(v,m)=>{if(!v)throw Error("DAG V2 whole source binding: "+m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hash=streaming.create(),old=packet.complete_sources.filter(r=>r.origin==="whole3394"),covered=Object.fromEntries(old.map(r=>[r.name,0])),parts=[],declarations=[];let tail="",count=0;
for(const part of index.parts){const raw=await readBlob(part.blob);need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw)&&eq(identity(raw),{bytes:part.bytes,sha256:part.sha256})&&part.start===count&&part.end===count+raw.length,"whole exact original source part "+part.index);hash.update(utf8(raw));const ranges=[];
for(const row of old){need(Number.isSafeInteger(row.offset)&&row.offset>=0,"exact original source byte offset");const left=Math.max(part.start,row.offset),right=Math.min(part.end,row.offset+row.identity.bytes);if(right>left){need(raw.slice(left-part.start,right-part.start)===row.complete_body.slice(left-row.offset,right-row.offset),"every original function byte "+row.name);covered[row.name]+=right-left;ranges.push({name:row.name,original_source_start:left,bytes:right-left});}}
const combined=tail+raw,last=combined.lastIndexOf("\n"),base=part.start-tail.length,complete=combined.slice(0,last+1);for(const m of complete.matchAll(/^fn (\w+)\(/gm))declarations.push({name:m[1],offset:base+m.index});tail=combined.slice(last+1);count=part.end;parts.push({index:part.index,blob:part.blob,identity:identity(raw),whole_readback:true,complete_function_byte_ranges:ranges});}
need(!tail&&count===index.source.bytes&&declarations.length===3394&&new Set(declarations.map(v=>v.name)).size===3394,"entire original declaration census");const whole=hash.finish();need(eq(whole,packet.parent)&&eq(whole,index.source),"whole streamed parent identity");
const decl=new Map(declarations.map(r=>[r.name,r.offset]));for(const r of old)need(covered[r.name]===r.identity.bytes&&decl.get(r.name)===r.offset,"all280 exact uniquely declared complete parent bodies");for(const r of packet.complete_sources.filter(v=>v.origin==="new"))need(!decl.has(r.name),"new symbol absent in whole original aggregate");
const rng=await readBlob(packet.original_rng03.blob_sha);need(rng===packet.original_rng03.complete_source&&eq(identity(rng),packet.original_rng03.identity),"entire unchanged original rng03 module");
const imports=[];for(const r of packet.complete_sources.filter(v=>v.origin==="original_rng03")){const needle="fn "+r.name+"(",at=rng.indexOf(needle);need(r.offset===null&&at>=0&&rng.split(needle).length===2&&rng.slice(at,at+r.identity.bytes)===r.complete_body,"exact whole module-local support body");imports.push({name:r.name,packet_aggregate_offset:r.offset,actual_module_byte_offset:at,identity:r.identity});}
return{schema:"heptatorch.f32-dag-v2.independent-full-source-byte-binding.v1",whole_parent:whole,original3394_unique_declarations:declarations.length,whole_part_readbacks:parts,all280_original_whole_function_ranges_exact:true,complete_original_functions:old.map(r=>({name:r.name,offset:r.offset,identity:r.identity,complete_bytes_compared:covered[r.name]})),original_rng03:{blob:packet.original_rng03.blob_sha,identity:packet.original_rng03.identity,complete_readback_equal:true,functions:imports},new14_symbols_absent_in_parent:true,complete_source_aggregate_materialized:false,maximum_raw_part_bytes:3000000,HIA_VM_executed:false};
}
function bindAdditionalF32DagDonors(p,raw,identity){
 "use strict";const need=(v,m)=>{if(!v)throw Error("complete original F64 donor binding: "+m);},pin={bytes:2128797,sha256:"742cab782ecefde7e8dac355f2c59426a3668b8f1062f4f615115380f84e926b"};need(JSON.stringify(identity(raw))===JSON.stringify(pin),"whole part3 original identity");const donors=[...p.complete_private_derivation.ledgers.map(x=>({name:x.original_name,body:x.complete_original})),{name:p.complete_words_packet.original.name,body:p.complete_words_packet.original.complete_body}];const rows=donors.map(x=>{const at=raw.indexOf(x.body);need(at>=0&&raw.indexOf(x.body,at+1)<0,"unique full donor "+x.name);return{name:x.name,whole_source_offset:9000000+at,identity:identity(x.body),complete_body:x.body,part:3,whole_literal_bytes_equal:true};});return{part_identity:identity(raw),blob:"7daf07ecd1df3a2257e10d8d98abf5bcbf07ccac",donors:rows};
}
return {review:reviewF32DagV2Source,bindSources:bindCompleteF32DagV2Sources,bindDonors:bindAdditionalF32DagDonors};
}
