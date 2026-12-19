async function replayMain3870Original840HostSource(packet,readBlobRaw,U){
 "use strict";
 const rows=[],raws={};let checks=0;
 function need(ok,label){checks++;if(!ok)throw Error("fixed840 source packet replay: "+label);}
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 need(packet.schema==="heptatorch.main3870.original840.host-source-ready.v1"&&packet.actual_original_logs_decoded===false,"fixed source-only ready");
 need(typeof readBlobRaw==="function","whole immutable Git raw reader");
 for(const row of packet.complete_source_roster){
  need(/^[a-f0-9]{40}$/.test(row.blob_sha)&&typeof row.path==="string","complete immutable source locator");
  const raw=await readBlobRaw(row.blob_sha);need(typeof raw==="string"&&same(U.identity(raw),row),"whole original source bytes "+row.path);
  need(raws[row.path]===undefined,"one source publication path");raws[row.path]=raw;rows.push({path:row.path,blob_sha:row.blob_sha,...U.identity(raw)});
 }
 const tools=packet.source_namespace,reports=packet.report_namespace;
 const input=JSON.parse(raws[tools+"/execution-inputs.json"]),reviewInput=JSON.parse(raws[reports+"/source-review-inputs.json"]);
 need(JSON.stringify(reviewInput.execution_input,null,2)+"\n"===raws[tools+"/execution-inputs.json"],"all complete execution input bytes used by finite reviewer");
 need(input.complete_source_bundle.raw===raws[tools+"/source-inputs.json"],"whole complete input bundle byte equality");
 for(const [key,file]of [["support","source-support.js"],["receiver","receive.js"],["stored_reader","read-original-file.js"]])need(input.complete_sources[key].raw===raws[tools+"/"+file],"whole production source bound in execution input "+key);
 need(reviewInput.complete_executor_source===raws[tools+"/execute.js"],"whole reviewed executor equals production");
 need(JSON.stringify(reviewInput.complete_executor_revisions,null,2)+"\n"===raws[reports+"/executor-source-revisions.json"],"all complete executor edits/old source preserved");
 const sourceBundle=JSON.parse(raws[tools+"/source-inputs.json"]);
 need(JSON.stringify(sourceBundle.complete_profile,null,2)+"\n"===raws[tools+"/profile.json"],"whole final fixed profile");
 const UTF8=new Function(sourceBundle.complete_dependency_sources.utf8+"\nreturn createStrictUtf8;")()();
 const G=new Function("return ("+input.complete_sources.git_identity.raw+");")()(UTF8);
 for(const row of rows)need(G.gitBlob(U.utf8(raws[row.path]))===row.blob_sha,"independent complete Git blob identity "+row.path);
 for(const [name,origin]of Object.entries(sourceBundle.complete_source_origins))need(G.gitBlob(U.utf8(sourceBundle.complete_sources[name]))===origin.blob_sha,"all26 complete original source Git identities "+name);
 const lock=JSON.parse(raws[tools+"/source-lock.json"]);
 need(lock.schema==="heptatorch.main3870.original840.host-source-lock.v1"&&lock.source_namespace===tools&&lock.actual_receiver_executed===false,"source-only exact code lock");
 for(const [name,pin]of Object.entries(lock.complete_files))need(same(U.identity(raws[tools+"/"+name]),pin),"all complete production source-lock identities "+name);
 const sourceAdmission=JSON.parse(raws[reports+"/source-admission.json"]);
 need(sourceAdmission.status==="PASS_FIXED840_HOST_SOURCES_AND_OFFICIAL_METADATA_ONLY"&&sourceAdmission.original_byte_payloads_decoded===false,"original source-admission scope only");
 const fn=new Function(raws[reports+"/source-review.js"]+"\nreturn reviewMain3870Original840Source;")();
 const result=await fn(reviewInput,U),resultRaw=JSON.stringify(result,null,2)+"\n";
 need(resultRaw===raws[reports+"/source-review-result.json"],"complete finite source-review output byte equal");
 need(JSON.stringify(result.complete_source_admission,null,2)+"\n"===raws[reports+"/source-admission.json"],"entire source admission equal to fresh review");
 need(result.checks===159&&result.refusal_count===20&&result.complete_source_admission.checks===1207,"complete actual finite source review and bounded controls");
 return {schema:"heptatorch.main3870.original840.complete-source-packet-replay.v1",status:"PASS_COMPLETE_FIXED840_HOST_SOURCE_PACKET_ONLY",complete_source_readbacks:rows,complete_source_bytes:rows.reduce((n,x)=>n+x.bytes,0),source_replay_checks:checks,fixed_source_and_official_checks:1207,finite_interface_checks:159,new_refusals:20,whole_finite_review_result:U.identity(resultRaw),all_complete_sources_and_result_byte_equal:true,old_generic_codec_controls_reexecuted:false,actual_original_logs_read:false,actual_original840_receive_invoked:false,native_reexecuted:false,Torch_reexecuted:false,actual_receipt_status:null};
}