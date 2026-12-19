async function replay3908IndependentNativeSourcePeer(io,configuration){
 if(!io||typeof io.read_text!=="function")throw Error("whole immutable UTF8 reader required");
 const identityRaw=await io.read_text(configuration.identity_source);
 const U=new Function(identityRaw)();
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(!same(U.identity(identityRaw),configuration.identity_source))throw Error("whole fixed identity source");
 const reads=[{role:"identity_source",...configuration.identity_source}];
 async function batch(rows){
   const settled=await Promise.allSettled(rows.map(r=>io.read_text(r.loc)));
   return settled.map((r,i)=>{
     const spec=rows[i];if(r.status!=="fulfilled")throw r.reason;
     if(typeof r.value!=="string"||!same(U.identity(r.value),spec.loc))throw Error("whole immutable input identity: "+spec.role);
     reads.push({role:spec.role,...spec.loc});
     return r.value;
   });
 }
 const [inputRaw,programRaw,expectedRaw]=await batch([
   {role:"peer-inputs",loc:configuration.input},
   {role:"peer-program",loc:configuration.program},
   {role:"expected-whole-result",loc:configuration.expected_result}
 ]);
 const input=JSON.parse(inputRaw);
 if(input.schema!=="heptatorch.main3908.independent-native-source-peer-inputs.v1"||input.complete_production.length!==20)throw Error("fixed input population");
 const [authorRaw,rosterRaw,readyRaw]=await batch([
   {role:"complete-original-author-input",loc:input.complete_author_input},
   {role:"complete-production-roster",loc:input.complete_production_roster},
   {role:"complete-original-author-ready",loc:input.complete_author_ready}
 ]);
 const production={};
 for(let start=0;start<input.complete_production.length;start+=4){
   const rows=input.complete_production.slice(start,start+4),raws=await batch(rows.map(r=>({role:r.path,loc:{blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256}})));
   for(let i=0;i<rows.length;i++){if(Object.prototype.hasOwnProperty.call(production,rows[i].path))throw Error("duplicate production");production[rows[i].path]=raws[i];}
 }
 const subject={author:JSON.parse(authorRaw),roster:JSON.parse(rosterRaw),author_ready:JSON.parse(readyRaw),production};
 const program=new Function("return ("+programRaw+");")();
 const result=program(subject,U);
 const raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expectedRaw)throw Error("independent whole peer result not reproduced byte for byte");
 return {schema:"heptatorch.main3908.independent-native-source-peer-fresh-replay.v1",status:"PASS_COMPLETE_FINITE_SOURCE_PEER_REPLAY_ONLY",checks:result.checks,whole_result:U.identity(raw),whole_result_bytes_equal:true,complete_reads:reads,complete_result:result,scope:{Python_executed:false,native_executed:false,HIA_executed:false,Torch_executed:false,actual_ELF_read:false,whole_HIA_reparsed:false,original_author_691_reexecuted:false,refs_written:false}};
}