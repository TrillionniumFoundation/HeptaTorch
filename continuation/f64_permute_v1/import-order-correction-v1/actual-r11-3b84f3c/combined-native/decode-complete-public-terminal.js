// Reassemble complete selected-field output. This never promotes a process or suite result.
function createCompletePublicTerminalDecoder(H) {
  "use strict";
  const PREFIX="PUBLIC4005_DIAGNOSTIC ";
  const canonical=x=>JSON.stringify(x);
  function decode(raw) {
    if(typeof raw!=="string")throw Error("whole terminal string required");
    const lines=raw.split("\n").map((original,i)=>({line:i+1,original,text:original.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z /,"")}));
    const records=[],projections=[],incomplete=[],states=new Map(),completions=[];
    let group=0;
    for(const row of lines){
      if(row.text.startsWith("##[group]")){group++;continue;}
      if(row.text.startsWith("##[endgroup]")){if(group<=0)throw Error("unmatched GitHub group");group--;continue;}
      if(group||!row.text.startsWith(PREFIX))continue;
      const record=JSON.parse(row.text.slice(PREFIX.length));
      if(!record||typeof record!=="object"||Array.isArray(record)||typeof record.event!=="string")throw Error("actual public record shape");
      records.push({line:row.line,exact_original_log_line:row.original,complete_record:record});
      if(record.event==="BEGIN_COMPLETE_SELECTED_FIELDS"){
        if(typeof record.role!=="string"||typeof record.path!=="string"||states.has(record.role))throw Error("unique active whole projection");
        states.set(record.role,{begin:record,line:row.line,chunks:[],records:[record],chunk_lines:[]});
      } else if(record.event==="SELECTED_FIELDS_CHUNK"){
        const state=states.get(record.role);
        if(!state||record.index!==state.chunks.length||typeof record.text!=="string"||[...record.text].some(c=>c.charCodeAt(0)>127))throw Error("whole ASCII projection chunk order");
        state.chunks.push(record.text);state.chunk_lines.push(row.line);state.records.push(record);
      } else if(record.event==="END_COMPLETE_SELECTED_FIELDS"){
        const state=states.get(record.role);if(!state)throw Error("matching whole projection begin");
        const body=state.chunks.join(""),identity=H.identity(body);
        const declared=state.begin.complete_projection;
        if(!declared||declared.bytes!==identity.bytes||declared.sha256!==identity.sha256||
           record.complete_projection?.bytes!==identity.bytes||record.complete_projection?.sha256!==identity.sha256||
           record.chunks!==state.chunks.length)throw Error("whole projection identity or terminal chunk count");
        const value=JSON.parse(body);
        if(!value||typeof value!=="object"||Array.isArray(value))throw Error("complete projection JSON object");
        state.records.push(record);
        projections.push({role:record.role,path:state.begin.path,start_line:state.line,end_line:row.line,
          chunk_lines:state.chunk_lines,complete_projection_identity:identity,complete_projection_UTF8:body,
          complete_projection_value:value,complete_original_report_identity_from_emitter:state.begin.complete_original_report,
          complete_original_report_body_reconstructed:false,qualification_granted_by_this_decoder:false});
        states.delete(record.role);
      } else if(record.event==="TRANSPORT_COMPLETE"){
        if(!Array.isArray(record.emitted)||record.qualification_granted!==false||
           record.original_reports_modified!==false||record.original_exit_codes_reclassified!==false)throw Error("actual diagnostics-only terminal shape");
        for(const emitted of record.emitted){
          const matches=projections.filter(p=>p.role===emitted.role&&p.complete_projection_identity.bytes===emitted.complete_projection?.bytes&&p.complete_projection_identity.sha256===emitted.complete_projection?.sha256);
          if(matches.length!==1||canonical(matches[0].complete_original_report_identity_from_emitter)!==canonical(emitted.complete_original_report))throw Error("whole emitted report table");
        }
        completions.push({line:row.line,complete_record:record});
      }
    }
    for(const [role,state] of states)incomplete.push({role,start_line:state.line,complete_begin_record:state.begin,received_chunk_count:state.chunks.length,complete_received_chunks:state.chunks,actual_END_record_present:false});
    return {schema:"heptatorch.complete-public-selected-terminal-decoder.v1",terminal_identity:H.identity(raw),
      complete_public_records:records,complete_projection_population:projections,complete_transport_terminals:completions,
      incomplete_projection_population:incomplete,unclosed_GitHub_groups:group,
      original_report_bodies_reconstructed:false,selected_fields_only:true,qualification_granted:false,
      actual_CPython_HIA_native_Torch_executed_by_this_decoder:false};
  }
  return {decode};
}
