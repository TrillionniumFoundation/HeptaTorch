function reviewOriginal94WithArraySink(input,U,onProgress){
 const need=(v,label)=>{if(!v)throw Error("Original94 array-sink validation: "+label);},same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 need(same(U.identity(input.raw),input.original_native),"whole original21MB report pin");
 need(same(U.identity(input.pure_raw),input.original_pure),"whole independent pure94 report pin");
 const parseOld=new Function(input.original_parser_source)(),pure=parseOld(input.pure_raw).value;
 const parse=new Function(input.stream_parser_source)(),write=new Function(input.canonical_writer_source+"\nreturn exactPrettyJSON;")();
 need(pure.cases===94&&pure.rows.length===94,"complete independent94 case pins");
 const cap=Math.min(input.raw.length,5*Math.max(...pure.rows.map(x=>x.original_case_report.bytes))),rows=[];
 let count=0;
 const result=parse(input.raw,{arrayPaths:[["rows"]],maximumInputCharacters:input.raw.length,maximumElementCharacters:cap},(row,context)=>{
  const expected=pure.rows[count];need(!!expected&&context.index===count&&JSON.stringify(context.array_path)==='["rows"]',"exact contiguous original case index");
  const canonical=write(row),actual=U.identity(canonical);
  need(same(actual,expected.original_case_report),"entire original case JSON identity "+count);
  need(row.name===expected.name&&row.actual_pid===expected.original_actual_native_pid&&row.frames===expected.frames,"original case metadata "+count);
  rows.push({index:count,name:row.name,original_case_report:expected.original_case_report,observed_complete_case:actual,raw_original_span:{start:context.start_character,end:context.end_character,characters:context.element_characters},exact_complete_case_hash_equal:true});
  count++;if(onProgress&&count%20===0)onProgress({complete_cases:count});
 });
 need(count===94&&result.value.rows===null&&result.value.cases===94,"all94 elements delivered and explicit partial materialization");
 need(result.value.status==="PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER"&&result.value.native_executed===true&&result.value.Torch_executed===false,"original recorded report status");
 need(JSON.stringify(result.stats)===JSON.stringify(input.old_complete_parse_statistics),"all original complete parser statistics identical");
 need(result.array_sink.arrays.length===1&&result.array_sink.selected_elements===94&&result.array_sink.selected_elements_retained_by_parser===0,"all stream population and retention markers");
 return{schema:"heptatorch.lossless-json-array-sink.actual-original94-validation.v1",status:"PASS_WHOLE_ORIGINAL94_REPORT_AND_EVERY_COMPLETE_CASE_HASH",original_report:input.original_native,original_pure_report:input.original_pure,original_received_member:"selected/original94/a/native94/report.json",parser:U.identity(input.stream_parser_source),original_parser:U.identity(input.original_parser_source),canonical_writer:U.identity(input.canonical_writer_source),complete_cases:count,complete_case_hash_matches:count,complete_case_rows:rows,original_full_parse_statistics:input.old_complete_parse_statistics,current_full_parse_statistics:result.stats,all_parse_statistics_exact:true,configured_element_character_bound:cap,array_sink:result.array_sink,complete_unselected_metadata:result.value,unselected_metadata_serialization:"Lossless parser representation with the selected rows array replaced by null.",new_native_or_Torch_execution:false,numerical_oracle_reexecuted:false,raw_input_text_retained:true,selected_case_objects_retained_after_callback:false,peak_memory_measured:false};
}
