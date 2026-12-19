function createBool25WireAndCAS(S, UTF8) {
 "use strict";
 const {need,bigint,integer,same,keys,id,bind,hex,unhex,q,pack,join,bytesEqual}=S;
 function packet(commands){
  need(Array.isArray(commands)&&commands.length<=16383,"original complete bounded command count");
  const end=32+64*commands.length,records=[],chunks=[];let dataLength=0;
  for(const command of commands){
   need(Array.isArray(command)&&command.length>=1&&command.length<=8,"original eight-word public command");
   const values=[];
   for(const word of command){
    if(word&&word.payload instanceof Uint8Array){
     const alignment=word.alignment===undefined?8:word.alignment;need(Number.isInteger(alignment)&&alignment>0&&alignment<=8,"fixed original payload alignment");
     while((end+dataLength)%alignment){chunks.push(Uint8Array.of(0));dataLength++;}
     values.push(BigInt(end+dataLength));chunks.push(word.payload);dataLength+=word.payload.length;
    }else values.push(BigInt.asUintN(64,bigint(word)));
   }
   while(values.length<8)values.push(0n);records.push(pack(values));
  }
  const result=join([UTF8.encode("HTORCH03"),pack([commands.length,end+dataLength,0]),...records,...chunks]);
  need(result.length<=1048576,"original complete request 1MiB bound");return result;
 }
 function response(raw){
  need(raw instanceof Uint8Array&&raw.length>=32&&raw.length<=1048576,"whole bounded original response");
  need(bytesEqual(raw.subarray(0,8),UTF8.encode("HTORSP03"))&&q(raw,8)===3n,"original response magic and version");
  const count=integer(q(raw,16),0,16383,"original reply count"),status=integer(q(raw,24),0,Number.MAX_SAFE_INTEGER,"original status");
  if(status){need(count===0&&raw.length===32,"whole refused response no partial records");return{status,replies:[]};}
  const replies=[];let at=32;
  for(let i=0;i<count;i++){
   need(at+32<=raw.length,"complete original response record");
   const opcode=q(raw,at),error=q(raw,at+8),value=q(raw,at+16),size=integer(q(raw,at+24),0,1048576,"original payload extent");at+=32;
   need(error===0n&&at+size<=raw.length,"entire successful reply payload");replies.push({opcode:integer(opcode),value,payload:raw.slice(at,at+size)});at+=size;
  }
  need(at===raw.length,"complete original response EOF");return{status,replies};
 }
 function rawTransport(raw,magic){
  const out=[];let at=0;
  while(at<raw.length){
   need(at+16<=raw.length&&bytesEqual(raw.subarray(at,at+8),UTF8.encode(magic)),"complete original outer transport header");
   const n=integer(q(raw,at+8),32,1048576,"original bounded complete outer frame");
   need(at+16+n<=raw.length,"whole original outer transport body");out.push(raw.slice(at+16,at+16+n));at+=16+n;
  }
  need(at===raw.length,"whole original transport EOF");return out;
 }
 class CAS {
  constructor(prefix,files,requiredNames){
   this.prefix=prefix;this.files=files;this.manifests=new Map();this.blocks=new Map();this.usedOwners=new Set();this.usedBlocks=new Set();this.cache=new Map();this.observations=0;this.logicalBytes=0;this.compressedBytes=0;
   for(const name of requiredNames.filter(x=>x.startsWith(prefix+"/"))){
    const relative=name.slice(prefix.length+1),raw=files(name);
    if(/^blocks\/[a-f0-9]{64}\.gz$/.test(relative)){
     const key=relative.slice(7,-3),block=S.gzipBlock(raw);need(id(block).sha256===key,"entire original gzip CAS block name hash");
     need(!this.blocks.has(key),"unique entire CAS block");this.blocks.set(key,{raw:block,compressed:id(raw)});this.compressedBytes+=raw.length;
    }else{
     need(/^owners\/[a-f0-9]{64}\.json$/.test(relative),"exact original CAS member path");const key=relative.slice(7,-5),row=S.json(raw);
     keys(row,["schema","bytes","sha256","block_bytes","blocks"],"entire original Owner manifest keys");
     need(row.sha256===key&&!this.manifests.has(key),"whole original Owner manifest filename");this.manifests.set(key,row);
    }
   }
   need(this.manifests.size>0&&this.blocks.size>0,"complete nonempty original CAS inventory");
  }
  get(digest,length){
   need(/^[a-f0-9]{64}$/.test(digest),"exact original Owner digest");length=integer(length,1,67108864,"original whole Owner cap");
   this.observations++;this.logicalBytes+=length;
   if(this.cache.has(digest)){const raw=this.cache.get(digest);need(raw.length===length,"cached complete Owner extent");return raw;}
   const row=this.manifests.get(digest);
   need(row&&row.schema==="heptatorch.whole-owner-cas.v1"&&row.sha256===digest&&row.bytes===length&&row.block_bytes===65536&&Array.isArray(row.blocks)&&row.blocks.length===Math.ceil(length/65536),"entire original Owner block manifest");
   const chunks=[];
   for(let i=0;i<row.blocks.length;i++){
    const key=row.blocks[i],block=this.blocks.get(key),expected=Math.min(65536,length-i*65536);
    need(block&&block.raw.length===expected&&id(block.raw).sha256===key,"entire original Owner raw block extent and SHA");chunks.push(block.raw);this.usedBlocks.add(key);
   }
   const raw=join(chunks);need(raw.length===length&&id(raw).sha256===digest,"whole reconstructed original Owner SHA");this.usedOwners.add(digest);
   if(this.cache.size>=8)this.cache.delete(this.cache.keys().next().value);this.cache.set(digest,raw);return raw;
  }
  finish(expected){
   need(same([...this.usedOwners].sort(),[...this.manifests.keys()].sort())&&same([...this.usedBlocks].sort(),[...this.blocks.keys()].sort()),"every original CAS Owner and block used without extras");
   const got={schema:"heptatorch.whole-owner-cas.v1",block_bytes:65536,unique_blocks:this.blocks.size,unique_owners:this.manifests.size,actual_observations:this.observations,cumulative_raw_bytes:this.logicalBytes,stored_compressed_block_bytes:this.compressedBytes,full_raw_owner_bytes_retained:true};
   need(same(got,expected),"complete original CAS report all fields");return got;
  }
 }
 function planned(event,recipe,handles){
  let command;
  if(event.kind==="create"){
   const row=recipe[event.role],geometry=pack([row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides]),raw=unhex(row.physical_hex);
   command=[147,1,1,{payload:geometry},geometry.length,{payload:raw},raw.length,0];
  }else{
   command=event.words.map(x=>typeof x==="string"?handles[x]:x);
   while(command.length<8)command.push(0);
  }
  need(command.length===8,"all original eight public command words");return{command,request:packet([command])};
 }
 return Object.freeze({packet,response,rawTransport,CAS,planned});
}
