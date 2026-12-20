async function reviewDptrNestedBinaryPeer(input,U,G){
 "use strict";
 const checks=[],need=(v,m)=>{if(!v)throw Error("Dptr nested binary peer: "+m);checks.push(m);};
 const raw=Object.fromEntries(input.complete_sources.map(r=>[r.role,r.raw])),git=v=>G(v,U);
 const parse=new Function(raw.json)(),UTF8=new Function(raw.utf8+";return createStrictUtf8;")()(),S=new Function(raw.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G),C=new Function(raw.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const A=new Function(raw.adapter+";return createDptrMetadataDurableIO;")(),B=new Function(raw.base_io+";return createMain3908FiniteGithubIO;")();
 const pin=v=>({blob_sha:git(v),...U.identity(v)}),same=(a,b)=>S.canonical(a)===S.canonical(b),cases=[],engineStacks=[];
 function make(name){
  const blobs=new Map(),state=new Map(),ops=[];
  const source="NON_NATIVE_LOG_PLACEHOLDER_"+name;
  const config={schema:"heptatorch.main3908.dptr-inline.durable-io-configuration.v1",namespace:"NON_NATIVE_INDEPENDENT_NESTED:"+name,source_manifest:pin("NON_NATIVE manifest"),
   source_read_roster:[],publication_plan:[],maximum_raw_part_bytes:675000,maximum_encoded_blob_bytes:1048576,maximum_whole_file_bytes:2687657,maximum_total_captured_binary_bytes:12657534,
   frozen_log:pin(source),control_pins:{},expected_controls:{}};
  blobs.set(git(source),source);
  for(const role of ["host_start","root_authorization","runner_start"]){const value={NON_NATIVE:true,role,scenario:name},text=S.canonical(value)+"\n";config.expected_controls[role]=value;config.control_pins[role]=pin(text);blobs.set(git(text),text);}
  const tools={mcp__codex_apps__github_fetch_blob:async p=>{ops.push({operation:"GET",blob_sha:p.blob_sha});return blobs.has(p.blob_sha)?{isError:false,structuredContent:{content:blobs.get(p.blob_sha)}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}};},
    mcp__codex_apps__github_create_blob:async p=>{const id=pin(p.content);ops.push({operation:"CREATE",...id});blobs.set(id.blob_sha,p.content);return {isError:false,structuredContent:{sha:id.blob_sha}};}};
  const io=A(S,U,git,C,B,tools,{get:k=>state.get(k),set:(k,v)=>state.set(k,v)},config);
  return {io,blobs,state,ops,config};
 }
 async function persist(f,path,bytes,details){
  const identity=U.identity(bytes);
  f.io.capture({kind:"complete-original-bytes-before-publication",path,identity,complete_bytes:bytes.slice(),complete_details:details});
  const receipt=await f.io.publishOriginal(path,bytes,details);
  f.io.capture({kind:"complete-original-publication-return",path,identity,complete_response:receipt});
  const back=await f.io.readPublished(receipt);
  f.io.capture({kind:"complete-original-readback-return",path,identity,complete_response:back});
  need(back instanceof Uint8Array&&same(U.identity(back),identity),"entire arbitrary binary remote readback "+path);
  return {path,identity,complete_publication:receipt,full_remote_byte_readback_verified:true};
 }
 for(const corrupt of [false,true]){
  const f=make(corrupt?"wrong-nested-receipt":"correct-nested-receipt"),inventory=Uint8Array.from([9]),parts=[Uint8Array.from([0,255,128]),Uint8Array.from([2,0])],file="NON_NATIVE/file.bin";
  f.config.publication_plan.push({path:"complete-inventory.json",kind:"complete-original-inventory",bytes:1,identity:U.identity(inventory)});
  const pmap=[];let offset=0;
  for(const [i,p]of parts.entries()){
   const path="parts/00000/"+String(i).padStart(4,"0")+".bin",meta={index:i,start:offset,end:offset+p.length,member:"NON_NATIVE/member/"+i,role:"NON_NATIVE",raw_identity:U.identity(p),encoded_characters:4*Math.ceil(p.length/3),chunk_count:1};
   f.config.publication_plan.push({path,kind:"complete-original-raw-part",bytes:p.length,identity:meta.raw_identity,file_ordinal:0,file_path:file,part:meta});
   pmap.push({index:i,start:offset,end:offset+p.length,identity:meta.raw_identity,storage_path:path});offset+=p.length;
  }
  f.config.publication_plan.push({path:file,kind:"complete-original-file",bytes:offset,identity:null,file_ordinal:0,parts:pmap});
  await f.io.admit();await f.io.readBlobRaw(f.config.frozen_log);
  await persist(f,"complete-inventory.json",inventory,{kind:"complete-original-inventory"});
  const saved=[],whole=new Uint8Array(offset);
  for(const [i,p]of parts.entries()){
   const row=f.config.publication_plan[i+1],receipt=await persist(f,row.path,p,{kind:row.kind,file_ordinal:0,file_path:file,part:row.part});
   saved.push({file_ordinal:0,file_path:file,index:i,start:pmap[i].start,end:pmap[i].end,identity:U.identity(p),receipt});whole.set(p,pmap[i].start);
  }
  if(corrupt)saved[0].receipt.complete_publication={...saved[0].receipt.complete_publication,index:{...saved[0].receipt.complete_publication.index,blob_sha:"0".repeat(40)}};
  const before=f.ops.length;let error=null,wholeReceipt=null;
  try{wholeReceipt=await persist(f,file,whole,{kind:"complete-original-file",original_inventory_file:{ordinal:0,path:file,complete_identity:U.identity(whole)},complete_saved_parts:saved});}catch(e){error={name:e.name,message:e.message};engineStacks.push({scenario:"wrong-nested-receipt",complete_stack:e.stack});}
  if(corrupt){
   need(error!==null&&f.io.snapshot().stopped&&f.io.snapshot().next_original_publication===3,"wrong nested receipt stops before fourth publication");
   need(f.ops.length===before,"wrong nested receipt refuses before extra Git IO");
   cases.push({scenario:"wrong-nested-receipt",complete_error:error,complete_saved_parts:saved,complete_operations:f.ops,complete_snapshot:f.io.snapshot()});
  }else{
   need(wholeReceipt!==null&&f.io.snapshot().next_original_publication===4,"four exact original publications completed");
   const wholeIndex=S.parse(f.blobs.get(wholeReceipt.complete_publication.index.blob_sha),"whole fake index").value;
   need(wholeIndex.storage.kind==="complete-saved-original-parts"&&wholeIndex.storage.parts.length===2&&wholeIndex.storage.large_whole_blob_created===false,"whole original only indexes exact two stored parts");
   need(wholeIndex.storage.parts[0].publication.index.blob_sha===saved[0].receipt.complete_publication.index.blob_sha,"actual nested receipt selects exact prior saved-part index");
   const captured=await f.io.persistCaptured(),released=f.io.releaseCapturedCopies(captured);
   need(captured.record_count===12&&released.released_record_count===12&&f.io.snapshot().resident_complete_capture_records===0,"all12 complete capture values persisted before resident release");
   need(f.io.snapshot().total_captured_binary_bytes===22,"actual tiny binary population includes inventory and both part/whole copies");
   const reconstructed=[];
   for(const row of captured.complete_records){
    const body=row.parts.map(p=>f.blobs.get(p.blob_sha)).join("");
    need(same(U.identity(body),row.identity),"complete immutable capture "+row.ordinal);
    const value=C.parse(body),ref=f.io.captureValue(row.key);
    need(ref.complete_capture_raw===null&&same(ref.complete_remote_storage.identity,row.identity),"complete released capture "+row.ordinal+" identity");
    reconstructed.push({ordinal:row.ordinal,kind:value.kind,identity:U.identity(body),binary_fields:C.pack(value).binary_fields.map(p=>({path:p.path,identity:p.identity}))});
   }
   cases.push({scenario:"correct-nested-receipt",complete_whole_receipt:wholeReceipt,complete_whole_index:wholeIndex,complete_capture_storage:captured,complete_released_result:released,complete_reconstructed_capture_roster:reconstructed,complete_operations:f.ops,complete_snapshot:f.io.snapshot()});
  }
 }
 function split(v,path,stacks){if(Array.isArray(v))return v.map((x,i)=>split(x,path.concat(i),stacks));if(v&&typeof v==="object"){const out={};for(const[k,x]of Object.entries(v)){if((k==="complete_stack"||k==="stack")&&typeof x==="string"){const n=stacks.length;stacks.push({index:n,path:path.concat(k),complete_original_stack:x});out[k]={complete_engine_stack_index:n};}else out[k]=split(x,path.concat(k),stacks);}return out;}return v;}
 const complete={schema:"heptatorch.main3908.dptr-durable-independent-nested-binary-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_NESTED_BINARY_CONTROLS",complete_checks:checks,check_count:checks.length,complete_cases:cases,case_count:cases.length,original_host_invocations:0,actual_tool_calls:0,actual_original_log_reads:0,actual_START_publications:0,original_codec_calls:0,native_or_Torch_execution:false,refs_changed:false};
 const nestedStacks=[],stable=split(complete,[],nestedStacks);
 return {stable_result:stable,complete_engine_stacks:engineStacks,complete_nested_stack_fields:nestedStacks};
}