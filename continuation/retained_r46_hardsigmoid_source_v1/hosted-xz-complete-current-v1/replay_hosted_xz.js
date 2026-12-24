async function replayHostedXZ(H, assets, progress = () => {}) {
 const need=(ok,message)=>{if(!ok)throw new Error("hosted retained XZ: "+message);};
 const fixed={
  decoder:{blob_sha:"07f7333982d06d59e438550c6a0a7d42b23ae820",bytes:41480,sha256:"6b583a00cbb27209980b6000b3ea783a6563347e1122bcf191c46bf6e2968d39"},
  recovery:{blob_sha:"fb88c198b157e29f4fb35192c63645e95b31cae3",bytes:38984,sha256:"389dd353a2f8abf675005356958030a6fcfb942d46f7aa4205cb2c8be3d5782d"},
  index:{blob_sha:"60dab6662f5b4ff18c45bee8b78aa432fa8f1b71",bytes:23483,sha256:"99e4e50b1fad6e7e46094932539e691f5c356aea833b058a44ced7c449f5f458"},
  base64:{blob_sha:"8e38c4ad012ee86e15e222fd28b190922ec90c6d",bytes:1129,sha256:"7c4f56e9b5823cb8f0c3dee9b5f66a00f29f6e9a559ee1c27f194052a7e757a2"},
  tar:{blob_sha:"ed7bb044371400ec4940dc1a01f7885e2d9b6934",bytes:6948,sha256:"2e76957c3663ea03c5ce26817dab57cdeff7989f0d74626543f36d1bc91c2959"}
 };
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 function checked(raw,pin,label){need(typeof raw==="string",label+" complete text");const id=H.identity(raw);need(same(id,pin)&&id.blob_sha===pin.blob_sha,label+" complete three identities");return id;}
 for(const k of Object.keys(fixed))checked(assets[k],fixed[k],k);
 const R=JSON.parse(assets.recovery),index=JSON.parse(assets.index);
 need(R.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b","fixed original retained commit");
 need(index.parts.length===65&&Array.isArray(assets.parts)&&assets.parts.length===65,"complete ordered65 carrier");
 const originals=new Map(R.retained_files.map(p=>[p.path,p]));
 const decodeBase64Strict=Function("return "+assets.base64)(),createVerifiedTarReader=Function("return "+assets.tar)();
 const archive=new Uint8Array(R.archive.bytes),partFacts=[];let offset=0;
 for(let ordinal=0;ordinal<65;ordinal++){
  const row=index.parts[ordinal],path=R.retained_prefix+row.file,pin=originals.get(path),part=assets.parts[ordinal];
  need(pin&&part.path===path,"ordered exact original part path");
  checked(part.raw,pin,"part "+ordinal);
  need(same(pin,row.encoded),"index complete encoded identity");
  const bytes=decodeBase64Strict(part.raw,row.raw.bytes);
  need(bytes.length===row.raw.bytes&&H.digest(bytes)===row.raw.sha256,"decoded original part identity");
  archive.set(bytes,offset);partFacts.push({ordinal,offset,pin,raw:row.raw});offset+=bytes.length;
 }
 need(offset===R.archive.bytes&&H.digest(archive)===R.archive.sha256,"complete original compressed archive");
 const changes=[{before:"import.meta.url",after:'""',count:2},{before:"export default XZ;",after:"return XZ;",count:1}];
 let adapted=assets.decoder;
 for(const edit of changes){need(adapted.split(edit.before).length-1===edit.count,"exact loader occurrence count");adapted=adapted.split(edit.before).join(edit.after);}
 let reverse=adapted;
 for(const edit of changes.slice().reverse()){if(edit.before==="import.meta.url"){continue;}need(reverse.split(edit.after).length-1===edit.count,"exact export inverse");reverse=reverse.replace(edit.after,edit.before);}
 const marked=assets.decoder.split("import.meta.url").join('""');
 need(reverse===marked,"complete compiled body preserved after loader-only edit");
 const sources=[],manifestHolder={value:null,raw:null,roots:null};
 const tar=createVerifiedTarReader(H,index,R,x=>{if(x.kind==="manifest"){manifestHolder.raw=x.raw;manifestHolder.value=JSON.parse(x.raw);manifestHolder.roots=x.roots;}else sources.push(x);});
 need(Array.isArray(assets.extra_members)&&assets.extra_members.length===79,"exact seventy-nine additional original member ranges");
 const extra=assets.extra_members.map(x=>{
  const expected=R.source70[x.path]||R.hardsigmoid_client14[x.path],m=x.member;
  need(expected&&m&&same(expected,m),"additional current source70 or exact current client14 membership");
  need(Number.isSafeInteger(m.header_offset)&&m.header_offset>=0&&m.header_offset%512===0&&m.body_offset===m.header_offset+512,"exact header/body offsets");
  need(Number.isSafeInteger(m.bytes)&&m.bytes>0&&m.bytes<=(x.path==="tools/current_runtime/source/runtime.hepta"?R.source70[x.path].bytes:1048576)&&m.body_offset+m.bytes<=160*1024*1024,"bounded original member range");
  need(m.name==="contents/"+expected.sha256,"complete content-addressed member");
  return {path:x.path,expected,member:m,buffer:new Uint8Array(512+m.bytes),copied:0};
 });
 need(new Set(extra.map(x=>x.path)).size===79,"unique additional paths");
 const errors=[],mod=await Function(adapted)()({printErr:(...values)=>errors.push(values.map(String)),locateFile:()=>""});
 need(mod.HEAPU8 instanceof Uint8Array&&mod.HEAPU8.length===83886080,"original fixed asm.js memory");
 const chunk=65536,handle=mod._init_decompression(chunk);let fed=0,produced=0,calls=0,status=-1,lastNotify=0;
 need(handle!==0,"original decoder handle");
 try{
  while(true){
   if(mod._input_empty(handle)){
    need(fed<archive.length,"no truncated original XZ");
    const n=Math.min(chunk,archive.length-fed);mod.HEAPU8.set(archive.subarray(fed,fed+n),mod._get_in_buffer(handle));mod._set_new_input(handle,n);fed+=n;
   }
   status=mod._decompress(handle);calls++;
   need(calls<=1000000&&(status===0||status===1),"bounded successful original XZ decoder");
   const n=mod._get_out_pos(handle);need(Number.isInteger(n)&&n>=0&&n<=chunk,"bounded complete output chunk");
   if(n){
    const base=mod._get_out_buffer(handle),out=mod.HEAPU8.subarray(base,base+n);
    need(out.length===n&&produced+n<=160*1024*1024,"bounded complete tar bytes");
    for(const x of extra){const a=Math.max(produced,x.member.header_offset),b=Math.min(produced+n,x.member.body_offset+x.member.bytes);if(b>a){x.buffer.set(out.subarray(a-produced,b-produced),a-x.member.header_offset);x.copied+=b-a;}}
    tar.push(out);produced+=n;mod._out_buffer_cleared(handle);
   }
   if(produced-lastNotify>=32*1024*1024){progress({uncompressed_bytes:produced,compressed_bytes_fed:fed});lastNotify=produced;}
   if(status===1){need(fed===archive.length&&mod._input_empty(handle),"original XZ end and all input consumed");break;}
  }
 }finally{mod._release(handle);}
 need(errors.length===0,"no original decoder error output");
 const full=tar.finish();need(full.uncompressed_tar_bytes===produced,"complete parser and decoder byte agreement");
 const M=manifestHolder.value;need(M!==null,"complete original manifest retained");
 for(const x of extra){
  need(x.copied===x.buffer.length,"complete selected member bytes");
  const found=full.whole_members.filter(m=>m.name===x.member.name);
  need(found.length===1&&JSON.stringify(found[0])===JSON.stringify(x.member),"range binds complete newly parsed original header");
  let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:x.buffer[i];
  need(sum===x.member.header_checksum,"complete selected original header checksum");
  const body=x.buffer.subarray(512);need(H.digest(body)===x.expected.sha256,"complete selected original content hash");
  let raw="";for(let i=0;i<body.length;i+=8192){const span=body.subarray(i,i+8192);need(span.every(v=>v>0&&v<128),"lossless original source ASCII");raw+=String.fromCharCode(...span);}
  const identity=H.identity(raw);need(same(identity,x.expected),"complete selected source text identity");
  const original_aliases=Object.keys(M.files).filter(p=>M.files[p].sha256===x.expected.sha256).sort();
  sources.push({kind:"source",path:x.path,raw,identity,original_aliases,member:found[0]});
 }
 need(sources.length===84&&new Set(sources.map(x=>x.path)).size===84,"all eighty-four complete original source70 and client14 files");
 const receipt={
  schema:"heptatorch.retained-r46.hosted-xz-replay.v1",
  status:"PASS_COMPLETE_ORIGINAL_XZ_ALL_CONTENTS_AND_FULL_SOURCE70_CLIENT14_ONLY",
  original_commit:R.retained_commit,original_archive:R.archive,original_manifest:index.manifest,
  complete_carrier_parts:partFacts,decoder_source:fixed.decoder,loader_changes:changes,
  complete_roster_identity:H.identity(JSON.stringify(full.whole_members,null,2)+"\n"),
  execution:{xz_final_status:status,compressed_bytes:fed,uncompressed_tar_bytes:produced,decoder_calls:calls,decoder_errors:errors,all_compressed_input_consumed:true,original_regular_members:full.original_regular_members,unique_contents:full.complete_original_unique_contents,file_aliases:index.files,unique_content_bytes:index.unique_bytes,alias_file_bytes:index.raw_bytes,tar_end_zero_blocks:full.zero_end_blocks,all_complete_content_hashes_equal:full.all_original_content_hashes_equal},
  exact_original_roots:manifestHolder.roots,
  sources:sources.map(({path,identity,original_aliases,member})=>({path,identity,original_aliases,member})),
  absent_requested_hashes:["33dbbd8255d8d7a5fc71a9f536238ae819282cc44fd6ec313b93af19aa86d092","300d6d2333e4c20b8f2dbff7262cd83a6a4ac2708e544554672dcc9510ac165d"].map(sha256=>({sha256,content_present:Object.hasOwn(M.contents,sha256),aliases:Object.keys(M.files).filter(p=>M.files[p].sha256===sha256).sort()})),
  authority:{hosted_original_byte_recovery:true,HIA_compilation:false,HIA_execution:false,numerical_qualification:false,physical_files_materialized:false,historical_qualification_transferred:false}
 };
 return {receipt,sources,whole_members:full.whole_members,manifest_raw:manifestHolder.raw};
}
