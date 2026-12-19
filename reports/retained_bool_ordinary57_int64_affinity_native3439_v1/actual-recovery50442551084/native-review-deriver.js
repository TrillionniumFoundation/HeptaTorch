function deriveInt64NativeReportReview(original,I){
"use strict";let raw=original;const edits=[];
const changes=[
["reviewRecoveredNative3439Reports","reviewRecoveredNativeInt643439Reports",1],
["native3439 actual reports: ","nativeInt643439 actual reports: ",1],
["50426987819","50430604148",2],
["7be375092cf40d955485feec123b11cd28fb4f3f","7b105ca0e37a90bafe07d4a4aff632b30b747455",1],
["155590871709","155602844386",1],
["RETAINED_BOOL_ORDINARY57_3439_AFFINITY","RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY",3],
["11299471","11299969",1],
["e4c81b5cb6a2483aa82779ec85f02ef919bd1a6905d672f1f936ec4cd8851894","9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51",1],
["2ebedfdded4b096acd5309dd754a39f56cc0e87b20bc8b383102f4752f5bcca0","7dfac146bd342581f0de233fb302a7919078a2a5c3a52c6f757acda983b71dca",1],
["old3439","fixed Int64 source3439",2],
["===304","===327",3],
["all304","all327",2],
["exact304","exact327",1],
["original304_input_bindings_checked","original327_input_bindings_checked",1],
["original_repository_input_count===76","original_repository_input_count===99",1],
["retained-bool-ordinary57-3439-v1","retained-bool-ordinary57-int64-3439-v1",1],
["heptatorch.retained3439.complete-recovered-native-report-review.v1","heptatorch.retained-int64-3439.complete-recovered-native-report-review.v1",1]
];
for(const[a,b,count]of changes){const before=raw,inp=I.identity(before);if(before.split(a).length-1!==count)throw Error("native review edit multiplicity "+a);const pos=[];let off=0,shift=0;for(let i=0;i<count;i++){const at=before.indexOf(a,off);pos.push({before_byte_offset:at,after_byte_offset:at+shift});off=at+a.length;shift+=b.length-a.length;}raw=before.split(a).join(b);if(raw.split(b).length-1!==count||raw.split(b).join(a)!==before)throw Error("native review global inverse "+a);let inv=raw;for(const q of pos.slice().reverse()){if(inv.slice(q.after_byte_offset,q.after_byte_offset+b.length)!==b)throw Error("native review inverse interval");inv=inv.slice(0,q.after_byte_offset)+a+inv.slice(q.after_byte_offset+b.length);}if(inv!==before)throw Error("native review coordinate inverse");edits.push({before:a,after:b,count,positions:pos,input:inp,output:I.identity(raw)});}
let inv=raw;for(const e of edits.slice().reverse())inv=inv.split(e.after).join(e.before);if(inv!==original)throw Error("native review terminal inverse");
return{schema:"heptatorch.retained-int64-3439.actual-report-review-derivation.v1",complete_original_source:original,complete_source:raw,input:I.identity(original),output:I.identity(raw),edits,all_forward_and_global_and_coordinate_inverses:true,complete_terminal_inverse:true,original_all_process_EOF_argv_env_source_physical_limits_and_failure_predicates_unchanged:true,only_fixed_current_Int64_source_run_image_profile_status_and_input_population_changed:true};
}