async function replayCurrent3424LinkFailureHost(packet,readBlob){
 const I=new Function(packet.complete_identity_utility)(),identity=I.identity;
 function canon(x){if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";if(x!==null&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";return JSON.stringify(x);}
 function need(ok,why){if(!ok)throw Error("current3424 host complete replay: "+why);}
 const files={},sources={},cache=new Map();
 async function read(row){let raw=cache.get(row.blob);if(raw===undefined){raw=await readBlob(row.blob);need(typeof raw==="string","entire blob text "+row.path);cache.set(row.blob,raw);}need(canon(identity(raw))===canon({bytes:row.bytes,sha256:row.sha256}),"entire input identity "+row.path);return raw;}
 need(packet.production_roster.length===5&&packet.fixed_input_roster.length===27,"complete five outputs and27 source inputs");
 for(const row of packet.production_roster){files[row.path]=await read(row);need(files[row.path]===packet.complete_files[row.path],"whole frozen output "+row.path);}
 for(const row of packet.fixed_input_roster){need(!Object.hasOwn(sources,row.path),"unique source path");sources[row.path]=await read(row);}
 need(canon(identity(packet.complete_review_program))===canon(packet.complete_review_program_identity),"whole reviewer source identity");
 const review=new Function("return ("+packet.complete_review_program+")")();
 const result=review(files,sources,identity);
 need(canon(result)===canon(packet.complete_review_result),"entire independent source review and original2/13 controls match");
 return{status:"PASS_COMPLETE_CURRENT3424_LINK_FAILURE_HOST_REPLAY_ONLY",complete_host_outputs:5,complete_fixed_source_inputs:27,complete_source_checks:result.checks,complete_source_review:identity(JSON.stringify(result,null,2)+"\n"),actual_generic_positive_count:result.complete_actual_controls.positive_count,actual_generic_rejection_count:result.complete_actual_controls.rejection_count,planned_original_stream_count:152,original_artifact_downloaded:false,actual_ELF_received:false,first_native_linker_refusal_proven:false,Python_executed:false,native_executed:false,qualification:"HOLD"};
}
