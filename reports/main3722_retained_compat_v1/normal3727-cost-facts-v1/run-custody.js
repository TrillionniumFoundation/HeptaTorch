async function runNormal3727FactsCustody(io,identity,checkpoint) {
 "use strict";
 const need=(ok,label)=>{if(!ok)throw Error("normal3727 facts custody: "+label);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const manifestPin={blob_sha:"b2ff1bfa905cd355f22aa0777b84d40bdd323d6b",bytes:4655,sha256:"5cad1df42d7a5171f64ad6ba6c655377ac5ec5021ae916717a00a24195c5d588"};
 need(io&&typeof io.fetchBlob==="function"&&typeof io.persist==="function","complete immutable read and persist callbacks");
 const manifestRaw=await io.fetchBlob(manifestPin.blob_sha);
 need(typeof manifestRaw==="string"&&eq(identity(manifestRaw),{bytes:manifestPin.bytes,sha256:manifestPin.sha256}),"whole fixed input manifest");
 const manifest=JSON.parse(manifestRaw),requests=[{name:"build-normalized-facts.js",...manifest.program},...manifest.files],files={};
 const fetched=await Promise.allSettled(requests.map(async row=>{
  const raw=await io.fetchBlob(row.blob_sha);
  need(typeof raw==="string"&&eq(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"complete fixed source "+row.name);
  return{name:row.name,raw};
 }));
 for(let i=0;i<fetched.length;i++){const row=fetched[i];need(row.status==="fulfilled","fixed source read "+requests[i].name+(row.status==="rejected"?": "+String(row.reason):""));files[row.value.name]=row.value.raw;}
 const program=files["build-normalized-facts.js"];delete files["build-normalized-facts.js"];
 const builder=new Function(program+"\nreturn buildNormal3727NormalizedFacts;")();
 const result=await builder(files,io.fetchBlob,identity,checkpoint),outputs=[];
 for(const [name,key]of [["normalized-facts.json","factsRaw"],["packing-config.json","configRaw"],["source-review.json","reportRaw"]]){
  const raw=result[key],expected=identity(raw),saved=await io.persist(name,raw);
  need(saved&&/^[0-9a-f]{40}$/.test(saved.blob_sha)&&saved.complete_remote_readback===true&&eq({bytes:saved.bytes,sha256:saved.sha256},expected),"whole persisted original output "+name);
  outputs.push({name,...saved});result[key]=null;
  if(typeof checkpoint==="function")await checkpoint({phase:"output-persisted",name,pin:saved});
 }
 const receipt={schema:"heptatorch.normal3727.normalized-facts-complete-custody.v1",status:"PASS_COMPLETE_SOURCE_FACTS_PERSISTED_ONLY",input_manifest:manifestPin,complete_fixed_inputs:manifest.files,program:manifest.program,source_publication:manifest.source_publication,source:manifest.source,complete_source_parts:manifest.source_parts,complete_outputs:outputs,all_outputs_complete_remote_readback:true,grouping_executed:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 const raw=JSON.stringify(receipt,null,2)+"\n",saved=await io.persist("custody.json",raw);
 need(saved&&saved.complete_remote_readback===true&&eq({bytes:saved.bytes,sha256:saved.sha256},identity(raw)),"complete final custody readback");
 return{receipt,receipt_pin:saved};
}
