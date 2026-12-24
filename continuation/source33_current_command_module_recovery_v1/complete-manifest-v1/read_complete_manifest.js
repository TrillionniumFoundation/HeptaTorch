async function recoverCompleteManifest(H, IO, input, progress=()=>{}) {
 const need=(ok,s)=>{if(!ok)throw Error("complete retained manifest: "+s);};
 const eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const idcheck=(raw,pin)=>{const id=H.identity(raw);need(eq(id,pin)&&id.blob_sha===pin.blob_sha,"whole fixed input "+pin.path);return id;};
 const indexRaw=await IO.read(input.index), index=JSON.parse(indexRaw);idcheck(indexRaw,input.index);
 need(index.parts.length===327&&index.files===102899&&index.unique_contents===44850,"exact complete inventory counts");
 need(index.manifest.bytes===49641857&&index.manifest.sha256==="da81446f0e2ad80552e45262f236fea500dd2959b6fb801b5de6d5d7cf981324","exact complete manifest identity");
 need(index.archive.bytes===64195100&&index.archive.sha256==="1f414789971e86db950a649f8bdc04b6592a3170d7c31170480adf90a12cd24b","exact complete archive declaration");
 need(input.tree.sha==="0febb93365fa7b801b3566e06252d1fb5164a702"&&input.tree.tree.length===328,"fixed complete carrier tree");
 const entries=new Map(input.tree.tree.map(x=>[x.path,x]));
 need(entries.get("INDEX.json").sha===input.index.blob_sha,"index in exact carrier tree");
 const parts=index.parts.map((row,i)=>{
  const basename=String(i).padStart(5,"0")+".b64";need(row.file==="archives/complete/"+basename,"ordered part name");
  const e=entries.get(basename);need(e&&e.mode==="100644"&&e.type==="blob","fixed regular carrier part");
  need(Number.isSafeInteger(row.raw.bytes)&&row.raw.bytes>0&&row.raw.bytes<=196608,"bounded exact decoded part");
  need(Number.isSafeInteger(row.encoded.bytes)&&row.encoded.bytes>0&&row.encoded.bytes<=262144,"bounded exact encoded part");
  return {ordinal:i,pin:{path:input.prefix+row.file,blob_sha:e.sha,...row.encoded},raw:row.raw};
 });
 need(parts.reduce((n,p)=>n+p.raw.bytes,0)===index.archive.bytes,"whole declared raw part byte sum");
 const decoderRaw=await IO.read(input.decoder),base64Raw=await IO.read(input.base64);
 idcheck(decoderRaw,input.decoder);idcheck(base64Raw,input.base64);
 const decode=Function("return "+base64Raw)();
 const loader_edits=[{before:"import.meta.url",after:'""',count:2},{before:"export default XZ;",after:"return XZ;",count:1}];
 let adapted=decoderRaw;
 for(const e of loader_edits){need(adapted.split(e.before).length-1===e.count,"exact unmodified decoder loader edit");adapted=adapted.split(e.before).join(e.after);}
 need(adapted.replace("return XZ;","export default XZ;")===decoderRaw.split("import.meta.url").join('""'),"whole original decoder body retained");
 const errors=[],mod=await Function(adapted)()({printErr:(...args)=>errors.push(args.map(String)),locateFile:()=>""});
 need(mod.HEAPU8 instanceof Uint8Array&&mod.HEAPU8.length===83886080,"fixed original decoder memory");
 const chunk=65536,handle=mod._init_decompression(chunk);need(handle!==0,"decoder initialized");
 const header=new Uint8Array(512),body=new Uint8Array(index.manifest.bytes);
 let headerPos=0,bodyPos=0,bodyHeader=null,loaded=0,partAt=0,currentPart=null,fed=0,produced=0,calls=0,status=-1;
 const loadedParts=[];
 const ascii=b=>{let s="";for(let i=0;i<b.length;i+=8192){const x=b.subarray(i,i+8192);for(const n of x)need(n<128,"lossless original ASCII");s+=String.fromCharCode(...x);}return s;};
 const field=(start,size)=>{let end=start;while(end<start+size&&header[end])end++;for(let i=end;i<start+size;i++)need(header[i]===0,"fixed field NUL suffix");return ascii(header.subarray(start,end));};
 const oct=(start,size)=>{const s=ascii(header.subarray(start,start+size));need(/^[\x00 ]*[0-7]+[\x00 ]*$/.test(s),"canonical octal");const n=parseInt(s.replace(/[\x00 ]/g,""),8);need(Number.isSafeInteger(n)&&n>=0,"bounded original octal");return n;};
 function checkHeader(){
  let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:header[i];
  need(oct(148,8)===sum,"whole first tar header checksum");
  need(field(0,100)==="MANIFEST.json"&&field(345,155)==="","exact first manifest member");
  need((header[156]===0||header[156]===48)&&oct(100,8)===384,"regular original mode0600");
  need(field(157,100)===""&&oct(124,12)===index.manifest.bytes,"no link and exact manifest size");
  bodyHeader={name:"MANIFEST.json",header_offset:0,body_offset:512,bytes:index.manifest.bytes,mode:384,header_checksum:sum,header_sha256:H.digest(header)};
 }
 try{
  while(bodyPos<body.length){
   if(mod._input_empty(handle)){
    if(currentPart===null||partAt===currentPart.length){
     need(loaded<parts.length,"no incomplete fixed manifest");
     const p=parts[loaded],raw=await IO.read(p.pin);idcheck(raw,p.pin);
     currentPart=decode(raw,p.raw.bytes);need(currentPart.length===p.raw.bytes&&H.digest(currentPart)===p.raw.sha256,"complete decoded part identity");
     loadedParts.push(p);loaded++;partAt=0;
    }
    const n=Math.min(chunk,currentPart.length-partAt);mod.HEAPU8.set(currentPart.subarray(partAt,partAt+n),mod._get_in_buffer(handle));mod._set_new_input(handle,n);partAt+=n;fed+=n;
   }
   status=mod._decompress(handle);calls++;need(calls<=1000000&&(status===0||status===1),"bounded successful original XZ decoding");
   const n=mod._get_out_pos(handle);need(Number.isInteger(n)&&n>=0&&n<=chunk,"bounded output");
   if(n){
    const out=mod.HEAPU8.subarray(mod._get_out_buffer(handle),mod._get_out_buffer(handle)+n);let at=0;
    if(headerPos<512){const k=Math.min(512-headerPos,n);header.set(out.subarray(0,k),headerPos);headerPos+=k;at+=k;if(headerPos===512)checkHeader();}
    if(headerPos===512&&bodyPos<body.length){const k=Math.min(body.length-bodyPos,n-at);body.set(out.subarray(at,at+k),bodyPos);bodyPos+=k;}
    produced+=n;need(produced<=512+body.length+chunk,"stop at complete first manifest");
    mod._out_buffer_cleared(handle);
   }
   if(calls%128===0)progress({parts_read:loaded,compressed_bytes_fed:fed,manifest_bytes_copied:bodyPos,manifest_bytes_expected:body.length});
   need(status!==1||bodyPos===body.length,"XZ did not end before full manifest");
  }
 }finally{mod._release(handle);}
 need(errors.length===0&&bodyPos===body.length&&headerPos===512,"complete exact first manifest without decoder errors");
 need(H.digest(body)===index.manifest.sha256,"complete manifest SHA256");
 const raw=ascii(body),M=JSON.parse(raw);need(H.identity(raw).bytes===index.manifest.bytes,"lossless complete manifest raw");
 need(M.files_count===index.files&&Object.keys(M.files).length===index.files&&M.total_file_bytes===index.raw_bytes,"whole alias count and bytes declaration");
 need(M.unique_contents===index.unique_contents&&Object.keys(M.contents).length===index.unique_contents,"whole content population");
 let total=0;
 for(const [name,row]of Object.entries(M.files)){
  need(name!==""&&!name.startsWith("/")&&!name.includes("\\")&&name.split("/").every(p=>p!==""&&p!=="."&&p!==".."),"normalized original alias");
  need(Number.isSafeInteger(row.bytes)&&row.bytes>=0&&/^[0-9a-f]{64}$/.test(row.sha256),"exact safe alias identity fields");
  need(Object.hasOwn(M.contents,row.sha256)&&eq(row,M.contents[row.sha256]),"every alias binds complete manifest content");
  total+=row.bytes;
 }
 need(total===index.raw_bytes&&Object.values(M.contents).reduce((n,x)=>n+x.bytes,0)===index.unique_bytes,"whole alias and unique byte sums");
 const receipt={
  schema:"heptatorch.source33.complete-retained-manifest-read.v1",
  status:"PASS_COMPLETE_FIXED_MANIFEST_ONLY",
  retained_commit:input.retained_commit,index:input.index,carrier_tree:input.tree.sha,
  archive_declaration:index.archive,manifest:{...index.manifest,blob_sha:H.identity(raw).blob_sha,header:bodyHeader},
  decoder:input.decoder,base64:input.base64,loader_edits,parts_read:loadedParts,
  complete_manifest_counts:{file_aliases:index.files,unique_contents:index.unique_contents,unique_bytes:index.unique_bytes,alias_bytes:index.raw_bytes},
  decoder_execution:{calls,last_status:status,compressed_bytes_fed:fed,uncompressed_bytes_emitted:produced,manifest_bytes_retained:bodyPos,errors,decoder_released:true},
  scope:{full_manifest_read:true,all_manifest_alias_bindings_verified:true,full_XZ_stream_validated:false,full_archive_SHA256_validated:false,all_content_bodies_read:false,all_content_CRC_verified:false,any_Actions_session_opened:false,native_execution:false,source33_execution:false}
 };
 return {raw,manifest:M,receipt};
}
