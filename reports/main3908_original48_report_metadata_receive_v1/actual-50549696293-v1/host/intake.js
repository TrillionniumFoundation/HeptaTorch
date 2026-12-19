function createMain3908Original48MetadataLogIntake(U,strictUTF8,parseJSON,codec,transportFactory,streamSHA){
 const transport=transportFactory(U.identity,codec,parseJSON,streamSHA),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const need=(x,m)=>{if(!x)throw Error("Native3908 complete metadata log intake: "+m);};
 const pin=x=>{need(x&&Object.keys(x).sort().join(",")==="bytes,sha256"&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&/^[0-9a-f]{64}$/.test(x.sha256),"exact whole byte identity");return x;};
 function path(x){need(typeof x==="string"&&x&&x.split("/").every(y=>y&&y!=="."&&y!=="..")&&!x.includes("\\")&&!x.includes("\0"),"canonical complete relative path");return x;}
 function comparePath(a,b){const x=a.split("/"),y=b.split("/");for(let i=0;i<Math.min(x.length,y.length);i++){if(x[i]!==y[i])return x[i]<y[i]?-1:1;}return x.length-y.length;}
 function validate(inventoryRaw,inventoryProof,records,terminal){
   const parsed=parseJSON(inventoryRaw),I=parsed.value,checks=[];const check=(x,m)=>{need(x,m);checks.push(m);};
   check(I.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1","unchanged original exporter schema");
   check(I.original_run.run_id===50545500536&&I.original_run.job_id===155962646572&&I.original_run.head==="d55c09edd8c77e1924d14a832266094072d8769e"&&I.original_run.attempt===1&&I.original_run.conclusion==="success"&&I.original_run.workflow_id===460761220&&I.original_run.path===".github/workflows/hia-main3884-call-forwarders-native.yml"&&I.original_run.event==="push"&&eq(I.original_run.complete_original_artifact_ids,[17332949059])&&eq(I.original_run.complete_step_numbers,[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,35,36,37,38,39])&&eq(I.original_run.skipped_steps,[18])&&Object.keys(I.original_run).sort().join(",")==="attempt,complete_original_artifact_ids,complete_step_numbers,conclusion,event,head,job_id,path,run_id,skipped_steps,workflow_id","exact complete original successful native/application tuple");
   check(I.original_artifact.id===17332949059&&I.original_artifact.name==="hia-main3908-call-forwarders-50545500536-1"&&I.original_artifact.bytes===174544980&&I.original_artifact.sha256==="9045d5809996bc65e36640aa7a2f3fa4bb9f3ebb75b4bbf0fe578cf8b323cdd3","entire fixed original successful archive identity");
   check(I.file_count===I.files.length&&I.file_count===22&&I.file_count<=256&&I.raw_part_bytes===675000,"complete bounded whole-file population");
   const selected=[],names=new Set(),members=new Set();let bytes=0,encoded=0,parts=0,chunks=0;
   for(let n=0;n<I.files.length;n++){
     const f=I.files[n];path(f.path);pin(f.complete_identity);
     check(f.ordinal===n&&!names.has(f.path)&&(n===0||comparePath(I.files[n-1].path,f.path)<0),"exact original pathlib sorted unique file "+n);names.add(f.path);
     if(f.path.startsWith("selected/")){check(/^selected\/[0-9]{4}\.bin$/.test(f.path)&&f.complete_identity.bytes<=16777216,"bounded complete selected original "+n);selected.push(f);}
     else check(f.complete_identity.bytes<=(f.path==="original-manifest.json"?16777216:67108864),"bounded complete receiver metadata "+n);
     check(Array.isArray(f.complete_parts)&&f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/675000)),"full binary part count "+n);
     let offset=0;
     for(let k=0;k<f.complete_parts.length;k++){
       const p=f.complete_parts[k];pin(p.raw_identity);
       check(p.index===k&&p.start===offset&&p.end===Math.min(offset+675000,f.complete_identity.bytes)&&p.raw_identity.bytes===p.end-p.start,"whole contiguous original interval "+n+"/"+k);
       check(p.member==="tensor-baseline/"+f.path+".part-"+k&&p.role==="complete-public-tensor-baseline-original-and-receiver-bytes"&&!members.has(p.member),"exact original member and role "+n+"/"+k);members.add(p.member);
       check(Number.isSafeInteger(p.encoded_characters)&&p.encoded_characters>0&&Number.isSafeInteger(p.chunk_count)&&p.chunk_count===Math.ceil(p.encoded_characters/16384),"whole declared encoded census "+n+"/"+k);
       offset=p.end;encoded+=p.encoded_characters;chunks+=p.chunk_count;parts++;
     }
     check(offset===f.complete_identity.bytes,"all whole original file bytes covered "+n);bytes+=f.complete_identity.bytes;
   }
   check(selected.length===0&&selected.reduce((n,r)=>n+r.complete_identity.bytes,0)<=67108864,"all selected originals obey original selected bounds");
   check(bytes===I.complete_raw_file_bytes&&I.original_failure_reclassified===false&&I.public_qualification==="HOLD"&&I.actual_archive_code_executed===false&&I.actual_native_reexecuted===false&&I.actual_Torch_reexecuted===false,"whole export census and unchanged qualification");
   const rawChunks=records.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
   check(rawChunks.every(r=>members.has(r.value.original_member)||r.value.original_member==="tensor-baseline/complete-inventory.json"),"no unaccounted original chunk stream");
   check(new Set(rawChunks.map(r=>r.value.original_member)).size===parts+1,"all and only complete declared streams");
   const inventoryEncoded=rawChunks.filter(r=>r.value.original_member==="tensor-baseline/complete-inventory.json").reduce((n,r)=>n+r.value.encoded.length,0);
   check(chunks+inventoryProof.chunks===rawChunks.length&&terminal.complete_chunk_count===rawChunks.length&&terminal.complete_part_count===parts&&terminal.complete_file_count===I.file_count,"entire observed terminal file/part/chunk census");
   check(bytes+U.identity(inventoryRaw).bytes===terminal.complete_raw_bytes_including_inventory&&bytes+U.identity(inventoryRaw).bytes<=402653184,"entire actual raw export including complete inventory");
   check(encoded+inventoryEncoded===terminal.complete_encoded_characters_including_inventory&&encoded+inventoryEncoded<=4194304,"entire actual encoded export including complete inventory");
   check(parts===25&&rawChunks.length===50&&terminal.complete_raw_bytes_including_inventory===3005328&&terminal.complete_encoded_characters_including_inventory===495000,"exact complete observed export totals");
   check(terminal.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1"&&terminal.status==="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED"&&terminal.original_failure_reclassified===false&&terminal.native_reexecuted===false&&terminal.public_tensor_qualified===false,"complete original export success does not qualify native");
   return {inventory:I,proof:{schema:"heptatorch.main3908.original48.full-metadata-inventory-admission.v1",checks:checks.length,complete_checks:checks,complete_inventory:U.identity(inventoryRaw),files:I.file_count,selected_files:selected.length,parts,chunks:rawChunks.length,raw_bytes_including_inventory:bytes+U.identity(inventoryRaw).bytes,encoded_characters_including_inventory:encoded+inventoryEncoded,exact_JSON_stats:parsed.stats}};
 }
 function base64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",blocks=[];let s="";for(let i=0;i<bytes.length;i+=3){const x=bytes[i],second=i+1<bytes.length,third=i+2<bytes.length,y=second?bytes[i+1]:0,z=third?bytes[i+2]:0;s+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(second?a[((y&15)<<2)|(z>>>6)]:"=")+(third?a[z&63]:"=");if(s.length>=16384){blocks.push(s);s="";}}if(s)blocks.push(s);return blocks.join("");}
 async function receiveFile(records,f,io){
   const hash=streamSHA.create(),parts=[];let offset=0;
   for(const p of f.complete_parts){
     need(p.start===offset&&p.raw_identity.bytes===p.end-p.start,"continuous admitted part");
     const d=transport.decodeChunks(records,p.member,p.role,p.raw_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
     need(d.chunks.length===p.chunk_count&&d.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===p.encoded_characters,"actual full encoded part equals original inventory");
     hash.update(d.bytes);const encoded=base64(d.bytes),encPin=U.identity(encoded);
     need(encoded.length===4*Math.ceil(d.bytes.length/3)&&encoded.length<=900000&&eq(U.identity(codec.decodeBase64(encoded)),p.raw_identity),"canonical base64 storage preserves whole original binary");
     io.capture({file:f.path,index:p.index,complete_original_part:p,canonical_base64:encoded,base64_identity:encPin,complete_strict_chunk_proof:d.proof});
     const loc=await io.publish_part(encoded,f.path,p.index,encPin);
     need(loc.bytes===encPin.bytes&&loc.sha256===encPin.sha256&&/^[0-9a-f]{40}$/.test(loc.blob_sha),"whole-published canonical base64 part");
     parts.push({index:p.index,start:p.start,end:p.end,raw_identity:p.raw_identity,base64:loc,complete_strict_chunk_proof:d.proof});offset=p.end;
     io.checkpoint({file:f.path,complete_parts:parts,complete_raw_bytes:offset,file_complete:false});
   }
   const whole=hash.finish();need(whole.bytes===f.complete_identity.bytes&&whole.sha256===f.complete_identity.sha256&&offset===whole.bytes,"entire reassembled original binary identity");
   const result={path:f.path,ordinal:f.ordinal,complete_original_identity:f.complete_identity,complete_current_physical:f.current_physical,complete_parts:parts,whole_original_byte_identity_verified:true,all_original12fields_and_chunk_hashes_checked:true,qualification:"BYTES_ONLY"};
   io.checkpoint({file:f.path,complete_result:result,file_complete:true});return result;
 }
 return Object.freeze({validate,receiveFile,base64,transport});
}