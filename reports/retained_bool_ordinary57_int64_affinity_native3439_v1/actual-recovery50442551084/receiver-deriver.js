function deriveInt643439ActualReceiver(before,I){
"use strict";
const edits=[],original=before;
function edit(a,b,count){const input=I.identity(before),pieces=before.split(a);if(pieces.length-1!==count)throw Error("receiver literal multiplicity "+JSON.stringify(a));const positions=[];let at=0,shift=0;for(let i=0;i<count;i++){const n=before.indexOf(a,at);positions.push({before_byte_offset:n,after_byte_offset:n+shift});at=n+a.length;shift+=b.length-a.length;}
const after=pieces.join(b);if(after.split(b).length-1!==count||after.split(b).join(a)!==before)throw Error("receiver global inverse");let inv=after;for(const q of positions.slice().reverse()){if(inv.slice(q.after_byte_offset,q.after_byte_offset+b.length)!==b)throw Error("receiver coordinate interval");inv=inv.slice(0,q.after_byte_offset)+a+inv.slice(q.after_byte_offset+b.length);}if(inv!==before)throw Error("receiver coordinate inverse");edits.push({before:a,after:b,count,positions,input,output:I.identity(after)});before=after;}
edit("receiveNative3439RecoveredReportBytes","receiveNativeInt643439RecoveredReportBytes",1);
edit("native3439 root receipt: ","nativeInt643439 actual receipt: ",1);
edit("50441851755","50442551084",2);
edit("88cc895fcf260e4442b5120eff8f85d14e390125","34a5179da413d18920b40a2e7e01be57bafba20e",1);
edit("460022319","460026007",1);
edit(".github/workflows/hia-retained3439-native-archive-recovery.yml",".github/workflows/hia-retained-int64-3439-native-archive-recovery.yml",1);
edit("155639776402","155642036188",1);
edit("PASS_COMPLETE_NATIVE3439_ORIGINAL_ARCHIVE_REPORT_BYTES_ONLY","PASS_COMPLETE_NATIVEINT643439_ORIGINAL_ARCHIVE_REPORT_BYTES_ONLY",1);
edit("COMPLETE_RETAINED3439_ARCHIVE_RECOVERY_UPLOAD_FINALIZED","COMPLETE_RETAINED_INT64_3439_ARCHIVE_RECOVERY_UPLOAD_FINALIZED",1);
edit("records.length===204","records.length===214",1);
edit('.length===200,"complete actual record census"','.length===210,"complete actual record census"',1);
edit("50426987819","50430604148",1);
edit("155590871709","155602844386",1);
edit("7be375092cf40d955485feec123b11cd28fb4f3f","7b105ca0e37a90bafe07d4a4aff632b30b747455",1);
edit("17289162889","17290490473",1);
edit("17293432070","17292929478",1);
edit("retained3439-native-recovery-","retained-int64-3439-native-recovery-",1);
edit("1788978","1941731",1);
edit("ac3adafc4c697e2ad5ff2a5663da2822251eb446099cb77a020286c5a33f8ee4","75a25737b4f8acdce4a17b94912d2e2983b835eca20c4e9cdc216fa37247cb55",1);
edit("sum===2378352","sum===2580088",1);
edit("retained3439-native-archive-recovery/export-inventory.json","retained-int64-3439-native-archive-recovery/export-inventory.json",1);
edit("retained3439-native-complete-export-inventory","retained-int64-3439-native-complete-export-inventory",1);
edit("inv.complete_bytes===16191694","inv.complete_bytes===17840860",1);
edit("retained3439-native-complete-report-part","retained-int64-3439-native-complete-report-part",1);
edit("totalParts===73","totalParts===74",1);
edit("complete58-file73-part byte census","complete58-file74-part byte census",1);
edit("used.size===74","used.size===75",1);
edit("original_member)).size===74","original_member)).size===75",1);
edit("all200 chunk records used exactly once","all210 chunk records used exactly once",1);
edit("heptatorch.retained3439.actual-root-complete-report-receipt.v1","heptatorch.retained-int64-3439.actual-complete-report-receipt.v1",1);
edit("chunk_count:200","chunk_count:210",1);
let inverse=before;for(const e of edits.slice().reverse()){for(const q of e.positions.slice().reverse()){if(inverse.slice(q.after_byte_offset,q.after_byte_offset+e.after.length)!==e.after)throw Error("terminal inverse interval");inverse=inverse.slice(0,q.after_byte_offset)+e.before+inverse.slice(q.after_byte_offset+e.after.length);}if(JSON.stringify(I.identity(inverse))!==JSON.stringify(e.input))throw Error("terminal inverse step identity");}
if(inverse!==original)throw Error("terminal full original source");
return{schema:"heptatorch.original-int64-3439.exact-receiver-derivation.v1",complete_original_source:original,complete_source:before,input:I.identity(original),output:I.identity(before),edits,complete_forward_and_each_global_and_coordinate_inverse:true,complete_terminal_inverse:true,only_fixed_run_artifact_prefix_status_and_exact_actual_census_changed:true,original_58_file_rules_and_all_caps_unchanged:true,original_native_and_Torch_reexecuted:false};
}