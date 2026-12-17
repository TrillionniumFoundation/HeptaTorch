function extractWholeJSONRecords(log, identity) {
 const records=[],summaries=[];let offset=0,lineNumber=0;
 for(const line of log.split(/(?<=\n)/)){
  if(!line.length)continue;lineNumber++;
  const m=/^\uFEFF?\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z[ \t]+/.exec(line);
  const raw=m?line.slice(m[0].length):line;
  if(/^\s*[\[{]/.test(raw)){
   try{const parsed=JSON.parse(raw);
    records.push({original_line_number:lineNumber,original_log_text_offset:offset,
      raw_json:raw,whole_raw_json_identity:identity(raw)});
    if(parsed&&typeof parsed==="object"&&!Array.isArray(parsed))summaries.push({line:lineNumber,
      status:parsed.status??null,schema:parsed.schema??null,
      actual_python_source_gate_passed:parsed.actual_python_source_gate_passed??null,
      activation:parsed.activation??null,native_executed:parsed.native_executed??null,
      public_qualification:parsed.public_qualification??null,
      complete_source_inputs:parsed.complete_source_inputs??null,
      original_member:parsed.original_member??null,chunk_index:parsed.chunk_index??null});
   }catch{}
  }
  offset+=line.length;
 }
 return {records,summaries,whole_log_identity:identity(log),unfiltered_complete_JSON_records:records.length,
   original_JSON_payloads_not_parsed_and_reencoded:true,offset_units:"JavaScript UTF-16 code units; raw original line and whole UTF-8 identities remain authoritative"};
}
