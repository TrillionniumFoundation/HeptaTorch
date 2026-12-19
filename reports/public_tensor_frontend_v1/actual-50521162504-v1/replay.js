return async function replayTensorSupervisorFailure(manifestRaw,readWholeBlob) {
 const m=JSON.parse(manifestRaw),rawIdentity=await readWholeBlob(m.identity.blob_sha),U=new Function(rawIdentity)();
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(!same(U.identity(rawIdentity),m.identity))throw Error("identity source whole mismatch");
 const reads=[{name:"identity",...m.identity}];
 async function read(p,name){const raw=await readWholeBlob(p.blob_sha);if(typeof raw!=="string"||!same(U.identity(raw),p))throw Error("whole input mismatch "+name);reads.push({name,...p});return raw}
 const subject=JSON.parse(await read(m.subject,"complete subject")),program=await read(m.program,"complete reviewer");
 const originals={};for(const [name,origin] of Object.entries(subject.originals)) originals[name]={raw:await read(origin,name),origin};
 const sources=[];for(const origin of subject.sources)sources.push({path:origin.path,raw:await read(origin,origin.path),origin});
 const input={schema:subject.schema,head:subject.head,repository:subject.repository,originals,sources};
 const result=new Function(program)()(input,U),raw=JSON.stringify(result,null,2)+"\n",expected=await read(m.expected,"entire expected output");
 if(raw!==expected)throw Error("complete original failure review not reproduced byte for byte");
 return {schema:"heptatorch.public-tensor.actual50521162504-entire-replay.v1",status:"PASS_WHOLE_READBACK_AND_COMPLETE_REVIEW_REPRODUCED_ORIGINAL_FAILURE_UNCHANGED",complete_input_readbacks:reads,complete_result:result,result_identity:U.identity(raw),original_failure_reclassified:false,archive_decoded:false,new_native_executed:false};
};
