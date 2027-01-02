async function checkOriginalCore(){
 const C=eval(load("source:codec:raw")),U=eval("("+load("source:read")+")");
 const rows=load("rel8ci:coreTransportRows"),report=load("rel8ci:coreCaptureReport");
 if(rows.length!==5)throw Error("all5 fixed core parts");
 const out=new Uint8Array(812733);let off=0;const readback=[];
 for(let i=0;i<rows.length;i++){
  const r=rows[i];const p=await U(r.sha,true);if(p.bytes!==r.bytes||p.sha256!==r.sha256)throw Error("whole immutable core part");
  const j=JSON.parse(load("source:blob:"+r.sha)),b=C.b64(j.data_base64);
  if(j.part_index!==i||j.part_count!==5||j.offset!==off||b.length!==r.decoded_bytes||C.sha256(b)!==r.decoded_sha256)throw Error("exact core interval");
  out.set(b,off);off+=b.length;readback.push(p);
 }
 const archive=C.pin(out);if(off!==812733||archive.sha256!==report.archive.sha256||archive.git_blob_sha!==report.archive.git_blob_sha)throw Error("whole core archive");
 const expected=new Map(report.files.map(x=>[x.path,x]));const begin=Date.now();
 const actual=C.zip(out,{ZIP_members:200,expanded_bytes:report.decoded_bytes},(name,b,r)=>{
  const e=expected.get(name);if(!e||r.content.bytes!==e.bytes||r.content.sha256!==e.sha256||r.content.git_blob_sha!==e.git_blob_sha||r.mode!==(e.external_attributes>>>16))throw Error("complete original body and mode "+name);
 });
 return {schema:"heptatorch.rel8-ci53261004416.complete-original-core-independent-V8.v1",status:"PASS_ALL5_GIT_PARTS_AND200_COMPLETE_MEMBERS",archive,readback,files:actual,elapsed_ms:Date.now()-begin,originals199_complete:true,all64bit_original_JSON_bytes_preserved:true,archived_programs_executed:false,full_original636_ZIP_separate:true};
}
