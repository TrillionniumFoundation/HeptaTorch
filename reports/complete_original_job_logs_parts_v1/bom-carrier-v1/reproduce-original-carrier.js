function reproduceOriginalLogCarrier(packet, oldTransportSource, newTransportSource, identity, parseJSON) {
  "use strict";
  const need=(ok,message)=>{if(!ok)throw Error(message);};
  const want={bytes:2603567,sha256:"924cb30eb3966d996eab7b87e5e4ee4027dd9e41251f9440bb465b1c606aa56b"};
  const log=packet.actual_official.logRaw,before=identity(log);
  need(before.bytes===want.bytes&&before.sha256===want.sha256,"complete fixed original short carrier sample");
  const oldAPI=new Function(oldTransportSource+";return createBoundedBundleReceiver;")()(identity,{},parseJSON,{});
  const current=new Function(newTransportSource+";return createBoundedBundleReceiver;")()(identity,{},parseJSON,{});
  const lines=log.split("\n"),oldRows=oldAPI.records(log),newRows=current.records(log);
  const known=[1,1386],manual=[];
  const actualBOMs=[];
  for(let index=0;index<lines.length;index++){
    let line=lines[index];
    if(line.startsWith("\uFEFF")){
      actualBOMs.push(index+1);
      need(known.includes(index+1)&&/^\uFEFF[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /.test(line),
        "only the two complete known original carrier boundaries");
      line=line.slice(1);
    }
    const one=oldAPI.records(line);
    need(one.length<=1,"one physical original line");
    for(const row of one)manual.push({line:index+1,value:row.value});
  }
  need(JSON.stringify(actualBOMs)===JSON.stringify(known),"whole original BOM location census");
  need(JSON.stringify(newRows)===JSON.stringify(manual),"exact full original record values and physical line numbers");
  const prior=new Set(oldRows.map(row=>row.line));
  need(JSON.stringify(newRows.filter(row=>prior.has(row.line)))===JSON.stringify(oldRows),
    "every previously recognized original record remains identical");
  const added=newRows.filter(row=>!prior.has(row.line));
  need(oldRows.length===209&&newRows.length===210&&added.length===1&&added[0].line===1386,
    "exact single recovered original chunk");
  const value=added[0].value;
  need(value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"
    &&value.original_member==="b/compile-entropy/input.bin"
    &&value.chunk_index===4&&value.chunk_count===6,"whole recovered original chunk metadata");
  const badLines=lines.slice();badLines[1385]="\uFEFF"+badLines[1385];
  const malformed=current.records(badLines.join("\n"));
  need(malformed.length===209&&!malformed.some(row=>row.line===1386),
    "repeated carrier BOM does not become an accepted timestamp record");
  need(identity(log).bytes===before.bytes&&identity(log).sha256===before.sha256,
    "entire original raw carrier unchanged");
  return {schema:"heptatorch.complete-original-job-logs.carrier-BOM-real-sample.v1",
    status:"PASS_COMPLETE_REAL_CARRIER_PARSING_SAMPLE_ONLY",
    original_sample:before,original_packet:"f3e98914a6a037bdc59f09cb58cdd22affa005cc",
    actual_carrier_BOM_lines:known,old_records:209,new_records:210,
    exact_manual_line_boundary_oracle_equal:true,all_previous_records_identical:true,
    complete_record_stream_identity:identity(JSON.stringify(newRows)),
    every_record:newRows.map(row=>({line:row.line,value_identity:identity(JSON.stringify(row.value)),
      status:row.value.status??null,original_member:row.value.original_member??null})),
    recovered_record:{line:1386,value_identity:identity(JSON.stringify(value)),complete_value:value},
    repeated_carrier_BOM_control:{rejected_as_complete_record:true,original_sample_mutated:false},
    complete_original_log_identity_unchanged:true,
    actual_originalLogsV1_failed_run_claimed:false,original_capture_parts_received:false,
    Python_executed:false,native_or_Torch_executed:false,application_qualified:false};
}
