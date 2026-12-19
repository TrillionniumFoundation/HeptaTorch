return async function replayJournalTerminal18(manifestRaw,readWholeBlob){
 const m=JSON.parse(manifestRaw),identityRaw=await readWholeBlob(m.identity.blob_sha),U=new Function(identityRaw)(),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(!same(U.identity(identityRaw),m.identity))throw Error("whole identity source mismatch");
 const reads=[{name:"identity",...m.identity}];async function read(p,name){const raw=await readWholeBlob(p.blob_sha);if(typeof raw!=="string"||!same(U.identity(raw),p))throw Error("whole input mismatch "+name);reads.push({name,...p});return raw}
 const s=JSON.parse(await read(m.subject,"subject")),code=await read(m.program,"program"),input={schema:s.schema,repository:s.repository,head:s.head,originals:{},reports:{},sources:[]};
 for(const k of ["originals","reports"])for(const [name,origin]of Object.entries(s[k]))input[k][name]={raw:await read(origin,k+"/"+name),origin};
 for(const origin of s.sources)input.sources.push({path:origin.path,raw:await read(origin,origin.path),origin});
 const result=new Function(code)()(input,U),raw=JSON.stringify(result,null,2)+"\n",expected=await read(m.expected,"entire expected result");if(raw!==expected)throw Error("entire actual journal18 result not reproduced byte for byte");
 return {schema:"heptatorch.public-journal.actual50521776072-entire-replay.v1",status:"PASS_WHOLE_INPUTS_AND_COMPLETE_TEN_PLUS_EIGHT_ACTUAL_REPORTS_REPRODUCED",complete_input_readbacks:reads,complete_result:result,result_identity:U.identity(raw),new_native_or_Python_executed:false,archive_received:false,full_numerical_qualification:false};
};
