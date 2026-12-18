async function replayActual3434SourcePeer(packet,readBlobRawString){
 "use strict";
 const {identity}=new Function(packet.complete_identity_utility)();
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),need=(v,m)=>{if(!v)throw Error("actual3434 source replay: "+m);},pin=(raw,want,m)=>need(eq(identity(raw),{bytes:want.bytes,sha256:want.sha256}),m);
 pin(packet.complete_identity_utility,{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"whole original identity utility");
 const inputs=[...packet.dependencies.map(r=>({...r,key:"dependency:"+r.name})),...packet.actual_inputs.map(r=>({...r,key:"actual:"+r.name})),...packet.expected_results.map(r=>({...r,key:"expected:"+r.name}))];
 const results=await Promise.allSettled(inputs.map(async row=>{
  const raw=await readBlobRawString(row.blob);need(typeof raw==="string","complete immutable raw string "+row.key);pin(raw,row,"entire fixed input "+row.key);return[row.key,raw];
 }));
 const failures=results.flatMap((r,i)=>r.status==="fulfilled"?[]:[{key:inputs[i].key,error:String(r.reason?.message||r.reason)}]);
 need(failures.length===0,"full receiving inputs available "+JSON.stringify(failures));const map=Object.fromEntries(results.map(r=>r.value));
 const cfgRaw=map["dependency:source-checker"].match(/CONFIG = json\.loads\(r'''([\s\S]*?)'''\)/);need(cfgRaw,"entire production CONFIG literal");const config=JSON.parse(cfgRaw[1]),plan=JSON.parse(map["dependency:baseline-plan"]);
 need(eq(config,packet.source_config),"whole current production CONFIG unchanged");
 const derive=new Function("return ("+packet.complete_whole_edit_helper+");")(),d=packet.source_derivation;
 need(d.complete_original===map["dependency:old-source-review"],"entire original published semantic reviewer");
 const rederived=derive(d.complete_original,d.edits.map(e=>({label:e.label,before:e.before,after:e.after,count:e.count})),identity);
 need(eq(rederived,d)&&d.complete_current===packet.complete_semantic_reviewer,"whole21 source edits and both exact inverses");
 const extraction=packet.binary_extraction,parent=map["dependency:strict-host"];pin(parent,extraction.complete_parent,"whole original strict receiver");
 for(const piece of extraction.pieces){need(parent.slice(piece.start,piece.end)===piece.content,"whole unchanged binary helper "+piece.name);pin(piece.content,piece.identity,"binary helper identity "+piece.name);}
 const c=extraction.constants;need(parent.slice(c.start,c.end)===c.content,"unchanged12-field constants");
 const factory=c.content+"\n"+extraction.pieces.map(p=>p.content).join("\n")+"\nreturn binaryPopulation;\n";
 need(factory===packet.complete_binary_population_factory&&factory===extraction.complete_factory,"exact whole strict binary helper assembly");
 const parseJSON=new Function(map["dependency:strict-json"])(),utf8=new Function(map["dependency:utf8"]+"\nreturn createStrictUtf8;")()(),sha=new Function(map["dependency:stream-sha"]+"\nreturn createStreamingSHA256;")()(),codec=new Function(map["dependency:zlib"])(),transport=new Function("return ("+map["dependency:transport"]+");")()(identity,codec,parseJSON,sha),binaryPopulation=new Function(factory)();
 const input=Object.fromEntries(packet.actual_inputs.map(r=>[r.name,map["actual:"+r.name]]));
 const semantic=new Function("return ("+packet.complete_semantic_reviewer+");")(),receive=new Function("return ("+packet.complete_receiver+");")();
 const result=receive(input,{identity,parseJSON,transport,utf8,binaryPopulation,reviewSource:semantic,config,plan});
 const receiptRaw=JSON.stringify(result.receipt,null,2)+"\n",semanticRaw=JSON.stringify(result.receipt.complete_original_source_review,null,2)+"\n";
 need(receiptRaw===map["expected:receipt"]&&semanticRaw===map["expected:semantic"],"both complete actual review result strings equal fixed independent outputs");
 need(result.complete_files.length===21&&packet.original_files.length===21,"all21 complete original outputs");
 for(let i=0;i<21;i++){const file=result.complete_files[i],expected=packet.original_files[i];need("original/"+file.path===expected.path,"every original ordered receiving path");pin(file.content,expected,"every whole original report "+file.path);}
 return{schema:"heptatorch.legacy3434.independent-actual-source-peer-replay.v1",status:"PASS_COMPLETE_ORIGINAL_ACTUAL_SOURCE_RECEIPTS_REPLAY",actual_run:50354130353,actual_job:155338837852,complete_actual_receipt:result.receipt,complete_original_files:result.complete_files,source_semantic_checks:result.receipt.complete_original_source_review.checks.length,official_transport_checks:result.receipt.checks.length,whole_receipt_string:identity(receiptRaw),whole_semantic_string:identity(semanticRaw),all_originals_received_from_complete_job_log:true,whole_existing_codec_and_binary_helpers_unchanged:true,original_source_reviewer_all21_edit_forward_and_two_inverses:true,artifact_ZIP_received:false,Python_or_HIA_rerun:false,native_or_Torch_executed:false,qualification:"HOLD"};
}