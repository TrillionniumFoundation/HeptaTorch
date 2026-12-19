async function replayOriginal94CompleteTransport(packet,readBlob){
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const identityRaw=await readBlob(packet.identity.blob),U=new Function(identityRaw)();if(!same(U.identity(identityRaw),packet.identity))throw Error("identity source");
 const keys=["inventory","receipt","population","inventory_transport","producer","review_program","expected_review","whole_file_reader"],values=await Promise.allSettled(keys.map(async k=>{const p=packet[k],raw=await readBlob(p.blob);if(!same(U.identity(raw),p))throw Error("whole replay input "+k);return raw;}));
 const d={};for(let i=0;i<keys.length;i++){if(values[i].status!=="fulfilled")throw values[i].reason;d[keys[i]]=values[i].value;}
 const r=new Function("return ("+d.review_program+");")()(d.inventory,JSON.parse(d.receipt).files,JSON.parse(d.population),JSON.parse(d.inventory_transport),JSON.parse(d.producer),U),raw=JSON.stringify(r,null,2)+"\n";
 if(raw!==d.expected_review)throw Error("whole original transport audit result differs");
 return {status:"PASS_COMPLETE_ORIGINAL94_TRANSPORT_PROOF_REPLAY",checks:r.checks,entire_result:U.identity(raw),complete_original_files:r.complete_original_files,complete_original_bytes:r.complete_original_bytes,all_file_custody_rows_admitted:true,whole_original_files_reloaded_during_this_metadata_replay:false,original_numerical_qualification_recomputed_here:false,qualification:"HOLD"};
}