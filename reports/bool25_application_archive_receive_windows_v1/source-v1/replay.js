async function replayBool25CompleteWindows(packet,readBlob){
 "use strict";
 if(packet.schema!=="heptatorch.bool25.complete-two-window-replay-package.v1"||typeof readBlob!=="function")throw Error("complete fixed source package and whole blob reader required");
 const U=new Function(packet.complete_identity_source)(),id=U.identity;
 const equal=(a,b,message)=>{if(a!==b)throw Error(message);};
 const json=x=>JSON.stringify(x,null,2)+"\n";
 equal(JSON.stringify(id(packet.complete_identity_source)),JSON.stringify(packet.identity_source_pin),"complete original identity utility");
 for(const [key,p]of Object.entries(packet.programs))equal(JSON.stringify(id(p.content)),JSON.stringify({bytes:p.bytes,sha256:p.sha256}),"complete source program "+key);
 const generated=new Function("return ("+packet.programs.generator.content+");")()(packet.complete_input,U.identity);
 equal(json(generated),json(packet.complete_candidate),"entire17-file production and all derivation ledgers reproduced");
 const reviewed=new Function("return ("+packet.programs.reviewer.content+");")()(packet.complete_input,generated,U.identity);
 equal(json(reviewed),json(packet.complete_source_review),"whole3564-check original population/source report reproduced");
 const structured=new Function("return ("+packet.programs.structured.content+");")()(packet.complete_input,generated,U.identity);
 equal(json(structured),json(packet.complete_structured_proof),"whole80-check contract/workflow field inverses reproduced");
 const gc=packet.complete_generator_preexecution_corrections;let generator=gc.original;
 for(const e of gc.edits){if(generator.split(e.before).length!==2)throw Error("unique generator edit");generator=generator.replace(e.before,()=>e.after);}
 equal(generator,gc.current,"whole generator source correction forward");equal(generator,packet.programs.generator.content,"final generator source fixed");
 for(const e of gc.edits.slice().reverse())generator=generator.replace(e.after,()=>e.before);equal(generator,gc.original,"whole generator source correction reverse");
 const rc=packet.complete_reviewer_correction;
 equal(rc.original.replace(rc.before,()=>rc.after),rc.current,"whole canonical-object reader correction forward");
 equal(rc.current.replace(rc.after,()=>rc.before),rc.original,"whole canonical-object reader correction reverse");
 equal(rc.current,packet.programs.reviewer.content,"final source reviewer fixed");
 if(packet.complete_first_reader_failure.status!=="FAILED_SOURCE_REVIEW")throw Error("old reader failure not retained");
 const paths=Object.keys(generated.files).sort(),roster=packet.production_roster.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 equal(JSON.stringify(paths),JSON.stringify(roster.map(r=>r.path)),"complete exact production file population");
 const reads=[];
 for(let i=0;i<roster.length;i+=4){
  const batch=roster.slice(i,i+4),results=await Promise.allSettled(batch.map(async row=>{const raw=await readBlob(row.blob_sha,"TrillionniumFoundation/HeptaTorch");if(typeof raw!=="string")throw Error("complete raw source required");equal(raw,generated.files[row.path],"whole published production bytes "+row.path);equal(JSON.stringify(id(raw)),JSON.stringify({bytes:row.bytes,sha256:row.sha256}),"whole production identity "+row.path);return row;}));
  for(const r of results){if(r.status!=="fulfilled")throw r.reason;reads.push(r.value);}
 }
 return{schema:"heptatorch.bool25.complete-two-window-entire-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY_WINDOW_REPLAY",source_checks:reviewed.checks,structured_inverse_checks:structured.checks,complete_file_reads:reads.length,complete_production_readbacks:reads,complete_source_review:reviewed,complete_structured_proof:structured,entire_generator_and_review_results_equal:true,original_failed_global_export_reclassified:false,all12_original_limits_unchanged:true,Python_executed:false,native_executed:false,Torch_executed:false,archive_bytes_received_here:false,actual_window_execution:false,qualification:"HOLD"};
}