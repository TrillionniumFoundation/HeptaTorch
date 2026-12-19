function deriveMain3884OriginalInlineReceiver(input,U){
"use strict";
const edits=[];let source=input.complete_parent;
function replace(before,after,label,all=false){
 const count=source.split(before).length-1;if(!count||(!all&&count!==1))throw Error("source interval "+label+" count="+count);
 const prior=source;
 if(all){let at=0;while((at=source.indexOf(before,at))>=0){edits.push({label,offset:at,complete_before:before,complete_after:after});source=source.slice(0,at)+after+source.slice(at+before.length);at+=after.length;}}
 else{const at=source.indexOf(before);edits.push({label,offset:at,complete_before:before,complete_after:after});source=source.slice(0,at)+after+source.slice(at+before.length);}
 if(source===prior)throw Error("nonchange "+label);
}
const begin=source.indexOf("  const fixed={"),end=source.indexOf("\n};",begin)+3;
if(begin<0||end<begin)throw Error("complete fixed source table");
replace(source.slice(begin,end),"  const fixed="+JSON.stringify(input.complete_fixed_inputs,null,2)+";","entire actual fixed source inputs");
for(const [a,b]of [["Main3870","Main3884"],["main3870","main3884"],["current3870","current3884"],["actual3870","actual3884"]])replace(a,b,"new receiver/source namespace "+a,true);
for(const [a,b,label]of [
 ['c6da90ef5a264c324a63b80be136e3e5e0e9a58c','9ea6ece4e8ac9aa06e9c48578039ada68a08b23b',"actual source head"],
 ['50485801261','50505218848',"actual run"],
 ['155777459816','155837145031',"actual job"],
 ['460294093','460500869',"actual workflow"],
 ['.github/workflows/hia-main3884-wide-adam-native.yml','.github/workflows/hia-main3884-step64-native.yml',"actual workflow path"],
 ['PASS_COMPLETE_MAIN3870_STREAMED_LINKER_REPORT_EXPORT','PASS_COMPLETE_MAIN3884_STREAMED_LINKER_REPORT_EXPORT',"actual complete report export status"],
 ['COMPLETE_MAIN3870_WIDE_ADAM_EVIDENCE_UPLOAD_FINALIZED','COMPLETE_MAIN3884_STEP64_EVIDENCE_UPLOAD_FINALIZED',"actual finalized upload status"],
 ['17311350463','17317720663',"actual archive ID"],
 ['hia-main3884-wide-adam-50505218848-1','hia-main3884-step64-50505218848-1',"actual archive name"],
 ['127450064','140541541',"actual whole archive ZIP bytes"],
 ['d471b7e14845fd77a30c247f917c88c62f5d75c032c23d584ebc897e120114f0','5024ef17fa3e0991fe99a07d14819edfd5b3415dc85076181edb3f965cdb1e2f',"actual whole archive ZIP SHA"],
 ['native.functions===3870','native.functions===3884',"current core population"],
 ['{bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"}','{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"}',"new exact source"],
 ['"admission/wide-source/result.json","admission/wide-source/input-custody-before.json","admission/wide-source/input-custody-after.json",','"admission/wide-source/result.json","admission/wide-source/input-custody-before.json","admission/wide-source/historical-source-qualification.json","admission/wide-source/input-custody-after.json",',"one new intended complete historical-source report"],
 ['files.length===79','files.length===80',"actual complete file count"],
 ['all79 complete','all80 complete',"actual report label"],
 ['partCount===89','partCount===91',"actual whole report part count"],
 ['exportRecord.value.streams===90','exportRecord.value.streams===92',"actual complete stream count"],
 ['binaries.length===223','binaries.length===226',"actual complete chunk count"],
 ['actual223 chunks/90 streams','actual226 chunks/92 streams',"actual transport census label"],
 ['13101164','13264051',"actual original report bytes"],
 ['2468348','2512876',"actual full encoded characters"],
 ['exportRecord.value.complete_files===79','exportRecord.value.complete_files===80',"actual export count"],
 ['total:79','total:80',"actual progress population"],
 ['PASS_COMPLETE_PUBLIC48_NATIVE_OBSERVATIONS','PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS',"actual F32 step profile status"],
 ['PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS','PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS',"actual F64 step profile status"],
 ['PASS_CURRENT3870_COMPLETE_SOURCE_TOOL_AND_DOUBLE_COLD_BINDING_ONLY','PASS_CURRENT3884_COMPLETE_SOURCE_TOOL_AND_DOUBLE_COLD_BINDING_ONLY',"actual current source binding summary"],
 ['PASS_CURRENT3870_ORIGINAL48_AND8_ON_BOTH_COLD_IMAGES','PASS_CURRENT3884_ORIGINAL_F32STEP16_AND_F64STEP16_ON_BOTH_COLD_IMAGES',"actual two step16 summary"],
 ['actualCaseLines.length===112','actualCaseLines.length===64',"actual original case stdout population"],
 ['actual112 application stdout','actual64 application stdout',"actual case stdout label"],
 ['PASS_COMPLETE_79_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY','PASS_COMPLETE_80_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY',"strict full exported reports scope"],
 ['complete112_actual_case_stdout_records','complete64_actual_case_stdout_records',"actual case metadata field"],
 ['received_original_file_count:79','received_original_file_count:80',"received whole count"],
 ['received_stream_count:90','received_stream_count:92',"received stream count"],
 ['received_chunk_count:223','received_chunk_count:226',"received chunk count"],
 ['complete_archive_member_count_from_stdout:4385','complete_archive_member_count_from_stdout:3990',"actual archive membership declaration"]
])replace(a,b,label,true);
let reversed=source;
for(const e of edits.slice().reverse()){
 if(reversed.slice(e.offset,e.offset+e.complete_after.length)!==e.complete_after)throw Error("complete inverse interval "+e.label);
 reversed=reversed.slice(0,e.offset)+e.complete_before+reversed.slice(e.offset+e.complete_after.length);
}
if(reversed!==input.complete_parent)throw Error("complete parent inverse");
return {schema:"heptatorch.main3884.actual50505218848.fixed-receiver-derivation.v1",complete_parent:input.complete_parent,complete_current:source,parent:U.identity(input.complete_parent),current:U.identity(source),complete_edits:edits,full_forward_and_reverse:true,original_limits_unchanged:true,actual_receipt_executed:false};
}