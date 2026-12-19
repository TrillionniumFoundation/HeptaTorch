async function replayRetainedBoolOrdinary57Composition(packet, readBlobRawString) {
 const input=packet.complete_inputs,identity=new Function(input.complete_identity_utility)().identity;
 const need=(v,m)=>{if(!v)throw Error("3439 immutable replay: "+m);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const verify=(raw,pin,label)=>{need(typeof raw==="string"&&eq(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"full bytes "+label);return raw;};
 verify(input.complete_identity_utility,input.identity_utility_identity,"original identity utility");
 verify(input.complete_original_parser,input.original_parser_identity,"original complete parser");
 verify(packet.complete_composer,packet.composer_identity,"complete exact composer");
 verify(input.complete_original_parent_source_index_raw,input.parent_source_index,"complete original parent index");
 verify(input.complete_original_Bool_ordinary57_inverse_bridge_raw,input.original_Bool_ordinary57_inverse_bridge,"complete original inverse bridge");
 verify(input.complete_retained_helpers,input.retained_helper_identity,"complete four retained helpers");
 verify(input.complete_candidate_Owner,input.retained_Owner_identity,"complete unchanged Owner");
 const parentIndex=JSON.parse(input.complete_original_parent_source_index_raw),parts=[],received=[];
 for(let i=0;i<4;i++){
  const expected=parentIndex.parts[i];need(expected.part===i,"parent part ordinal");
  const raw=verify(await readBlobRawString(expected.blob),expected,"received original parent part"+i);
  parts.push(raw);received.push({part:i,blob:expected.blob,bytes:expected.bytes,sha256:expected.sha256,whole_remote_bytes_received:true});
 }
 let parent=parts.join("");parts.length=0;verify(parent,parentIndex.source,"whole received parent3435");
 const result=new Function("return ("+packet.complete_composer+");")()(parent,input.complete_retained_helpers,input.complete_candidate_Owner,{complete_original_Bool_ordinary57_inverse_bridge:JSON.parse(input.complete_original_Bool_ordinary57_inverse_bridge_raw)},identity,input.complete_original_parser);
 parent=null;
 need(eq(identity(result.source),input.candidate_source_index.source)&&result.report.function_count===3439,"complete candidate3439 source and census");
 const currentReceived=[];
 for(let i=0;i<4;i++){
  const expected=input.candidate_source_index.parts[i];need(expected.part===i&&expected.offset===i*3000000,"current source exact ordinal/offset");
  const raw=verify(await readBlobRawString(expected.blob),expected,"received candidate part"+i);
  need(raw===result.source.slice(expected.offset,expected.offset+expected.bytes),"every derived candidate byte equals remote current part"+i);
  currentReceived.push({part:i,blob:expected.blob,bytes:expected.bytes,sha256:expected.sha256,whole_remote_bytes_received:true});
 }
 const rawReport=JSON.stringify(result.report,null,2)+"\n";
 verify(rawReport,packet.complete_composition_report,"complete recomputed source report identity");
 const actualReport=verify(await readBlobRawString(packet.complete_composition_report.blob),packet.complete_composition_report,"complete original author source report");
 need(rawReport===actualReport,"complete recomputed source report byte equality");
 const sourceIdentity=identity(result.source);result.source=null;
 return{schema:"heptatorch.retained-Bool-ordinary57.full-replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_COMPOSITION_REPLAY_ONLY",source:sourceIdentity,function_count:3439,checks:result.report.check_count,received_original_parts:received,received_current_parts:currentReceived,complete_report:packet.complete_composition_report,whole_report_bytes_equal:true,Owner:identity(input.complete_candidate_Owner),qualification:result.report.qualification,no_HIA_VM_or_native_execution:true};
}
