function replayOriginal94ExactMemberException(packet,identity){
 "use strict";
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function require(ok,label){if(!ok)throw Error(label);}
 require(same(identity(packet.complete_assembly_source),packet.assembly_identity),"whole fixed assembly source");
 require(same(identity(packet.complete_source_review_program),packet.source_review_program_identity),"whole fixed reviewer");
 require(same(identity(JSON.stringify(packet.complete_assembly_input,null,2)+"\n"),packet.assembly_input_identity),"complete original input serialization");
 require(same(identity(packet.complete_archive_reader),packet.archive_reader_identity),"complete original archive source");
 const build=new Function("return ("+packet.complete_assembly_source+");")();
 const reviewer=new Function("return ("+packet.complete_source_review_program+");")();
 const built=build(packet.complete_assembly_input,identity);
 const raw=JSON.stringify(built,null,2)+"\n";
 require(raw===JSON.stringify(packet.complete_author_output,null,2)+"\n"&&same(identity(raw),packet.author_output_identity),"all complete assembly output byte-for-byte reproduced");
 const review=reviewer(packet.complete_assembly_input,built,packet.complete_archive_reader,identity);
 const reviewed=JSON.stringify(review,null,2)+"\n";
 require(reviewed===JSON.stringify(packet.complete_source_review_result,null,2)+"\n"&&same(identity(reviewed),packet.source_review_result_identity),"entire original source-review output byte-for-byte reproduced");
 require(packet.complete_production_roster.length===6,"complete six-file publication");
 for(const row of packet.complete_production_roster){
  const content=built.complete_files[row.path];require(typeof content==="string","whole production file present "+row.path);
  require(same(identity(content),{bytes:row.bytes,sha256:row.sha256}),"whole output source pin "+row.path);
 }
 return{schema:"heptatorch.original94.exact-two-report-exception.entire-source-replay.v1",
 status:"PASS_COMPLETE_ASSEMBLY_AND_SOURCE_REVIEW_REPRODUCED",assembly_checks:built.checks,source_review_checks:review.checks,
 complete_assembly:identity(raw),complete_source_review:identity(reviewed),complete_production_roster:packet.complete_production_roster,
 complete_exception:built.complete_exception,actual_manifest:built.actual_manifest,
 all_original_numeric_limits_unchanged:true,original_failure_preserved:true,
 original_report_payloads_received:false,receiver_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,refs_modified:false,qualification:"HOLD"};
}