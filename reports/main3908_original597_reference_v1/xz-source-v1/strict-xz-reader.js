function createStrictOriginal597XZDecoder(XZFactory, U, Codec, Utf8) {
"use strict";
function need(ok,label){if(!ok)throw new Error(label);}
function id(raw,p,label){const x=U.identity(raw);need(x.bytes===p.bytes&&x.sha256===p.sha256,label+" complete identity");return x;}
function u32(b,p){need(p>=0&&p+4<=b.length,"u32 bounds");return(b[p]+b[p+1]*256+b[p+2]*65536+b[p+3]*16777216)>>>0;}
function vli(b,p,end){
 let value=0,mul=1;const begin=p;
 for(let i=0;i<9;i++){need(p<end,"canonical XZ VLI EOF");const x=b[p++];value+=(x&127)*mul;need(Number.isSafeInteger(value),"bounded safe XZ VLI");if(!(x&128)){need(i===0||x!==0,"minimal XZ VLI");return{value,next:p,bytes:p-begin};}mul*=128;}
 throw new Error("XZ VLI exceeds 9 bytes");
}
function inspect(input,expectedBytes){
 need(input instanceof Uint8Array&&input.length>=32&&input.length<=637324,"bounded complete XZ input");
 need(Number.isSafeInteger(expectedBytes)&&expectedBytes>=0&&expectedBytes<=22502680,"bounded original reference output");
 need(input.length%4===0,"XZ whole stream alignment");
 need([253,55,122,88,90,0].every((n,i)=>input[i]===n),"XZ magic");
 need(input[6]===0&&input[7]===4,"exact XZ CRC64 stream flags");
 need(Codec.crc32(input.subarray(6,8))===u32(input,8),"XZ stream-header CRC32 (explicit host verification)");
 const footer=input.length-12;need(input[footer+10]===89&&input[footer+11]===90,"XZ footer magic at exact EOF");
 need(input[footer+8]===input[6]&&input[footer+9]===input[7],"XZ footer flags equal header");
 need(Codec.crc32(input.subarray(footer+4,footer+10))===u32(input,footer),"XZ footer CRC32");
 const indexBytes=(u32(input,footer+4)+1)*4,index=footer-indexBytes;need(indexBytes>=8&&index>=12,"bounded XZ backwards index");
 need(input[index]===0,"XZ index indicator");
 need(Codec.crc32(input.subarray(index,footer-4))===u32(input,footer-4),"XZ whole index CRC32");
 let x=vli(input,index+1,footer-4),p=x.next;const count=x.value;need(count>=1&&count<=1024,"bounded nonempty XZ block census");
 const records=[];let total=0,blockAt=12;
 for(let i=0;i<count;i++){
  x=vli(input,p,footer-4);p=x.next;const unpadded=x.value;
  x=vli(input,p,footer-4);p=x.next;const uncompressed=x.value;
  need(unpadded>=21&&uncompressed<=expectedBytes-total,"bounded XZ index member extent");
  const padded=Math.ceil(unpadded/4)*4;need(blockAt+padded<=index,"XZ block entirely before index");
  const hb=(input[blockAt]+1)*4,hend=blockAt+hb;need(input[blockAt]!==0&&hb>=8&&hb<=1024&&hb+8<unpadded,"XZ block header extent");
  need(Codec.crc32(input.subarray(blockAt,hend-4))===u32(input,hend-4),"XZ block-header CRC32");
  const flags=input[blockAt+1];need((flags&63)===0,"one LZMA2 filter and no reserved block flags");
  let h=blockAt+2,declaredCompressed=null,declaredUncompressed=null;
  if(flags&64){x=vli(input,h,hend-4);h=x.next;declaredCompressed=x.value;}
  if(flags&128){x=vli(input,h,hend-4);h=x.next;declaredUncompressed=x.value;}
  x=vli(input,h,hend-4);h=x.next;need(x.value===33,"exact LZMA2 filter");
  x=vli(input,h,hend-4);h=x.next;need(x.value===1&&h<hend-4,"one-byte LZMA2 properties");
  const prop=input[h++];need(prop<=39,"supported LZMA2 dictionary property");
  const dictionaryBytes=(2+(prop&1))*2**(Math.floor(prop/2)+11);need(dictionaryBytes<=67108864,"bounded LZMA2 dictionary fits fixed asm heap");
  need(input.subarray(h,hend-4).every(n=>n===0),"XZ zero block-header padding");
  const compressedBytes=unpadded-hb-8,padBytes=padded-unpadded,compressedEnd=hend+compressedBytes,checkAt=compressedEnd+padBytes;
  need(compressedBytes>=1&&input[compressedEnd-1]===0,"complete LZMA2 end marker");
  need(input.subarray(compressedEnd,checkAt).every(n=>n===0),"XZ zero block padding");
  if(declaredCompressed!==null)need(declaredCompressed===compressedBytes,"declared/index compressed size");
  if(declaredUncompressed!==null)need(declaredUncompressed===uncompressed,"declared/index uncompressed size");
  need(checkAt+8===blockAt+padded,"CRC64 check at complete block end");
  records.push({ordinal:i,block_offset:blockAt,header_bytes:hb,compressed_bytes:compressedBytes,padding_bytes:padBytes,unpadded_bytes:unpadded,uncompressed_bytes:uncompressed,dictionary_property:prop,dictionary_bytes:dictionaryBytes,crc64_bytes:Array.from(input.subarray(checkAt,checkAt+8))});
  total+=uncompressed;blockAt+=padded;
 }
 need(p<=footer-4&&footer-4-p<=3&&input.subarray(p,footer-4).every(n=>n===0),"XZ exact index padding");
 need(blockAt===index&&total===expectedBytes,"XZ complete block/index/expected output agreement");
 return {schema:"heptatorch.original597.strict-xz-structure.v1",stream_bytes:input.length,stream_header_crc32:u32(input,8),check_type:4,records,index_offset:index,index_bytes:indexBytes,index_crc32:u32(input,footer-4),footer_offset:footer,footer_crc32:u32(input,footer),expected_output_bytes:expectedBytes,exact_one_stream_no_trailing_bytes:true};
}
async function decode(input,pin,progress){
 id(input,pin.compressed,"original XZ");const structure=inspect(input,pin.raw.bytes),diagnostics=[],calls=[];
 need(typeof XZFactory==="function","fixed original asm factory");
 const X=await XZFactory({locateFile:()=> "immutable:unused-xz-asm-binary",printErr:s=>diagnostics.push(String(s))});
 need(X.HEAPU8 instanceof Uint8Array&&X.HEAPU8.length===83886080,"unchanged fixed 80 MiB asm heap");
 const chunk=1048576,session=X._init_decompression(chunk);
 need(Number.isInteger(session)&&session>0,"allocated XZ session");
 const inPtr=X._get_in_buffer(session),outPtr=X._get_out_buffer(session);
 need(inPtr>0&&outPtr>0&&inPtr+chunk<=X.HEAPU8.length&&outPtr+chunk<=X.HEAPU8.length,"bounded original input/output allocations");
 const out=new Uint8Array(pin.raw.bytes);let fed=0,written=0,ended=false,primary=null,released=false;
 try {
  for(let ordinal=0;ordinal<4096;ordinal++){
   let feed=0;
   if(X._input_empty(session)){
    if(fed<input.length){feed=Math.min(chunk,input.length-fed);X.HEAPU8.set(input.subarray(fed,fed+feed),inPtr);X._set_new_input(session,feed);fed+=feed;}
   }
   const ret=X._decompress(session),n=X._get_out_pos(session),empty=!!X._input_empty(session);
   need(Number.isInteger(n)&&n>=0&&n<=chunk&&written+n<=out.length,"bounded XZ output extent");
   if(n)out.set(X.HEAPU8.subarray(outPtr,outPtr+n),written);written+=n;
   calls.push({ordinal,input_supplied:feed,total_input_supplied:fed,status:ret,output_bytes:n,total_output_bytes:written,input_empty:empty});
   if(progress)progress({ordinal,status:ret,fed,written});
   X._out_buffer_cleared(session);
   need(ret===0||ret===1,"original XZ decoder status "+ret);
   if(ret===1){need(fed===input.length&&empty,"XZ decoder exact input EOF, no unused/trailing bytes");ended=true;break;}
   if(fed===input.length&&empty&&n===0)throw new Error("XZ truncated/no progress before stream end");
  }
  need(ended&&written===out.length,"XZ complete stream end and exact output");
  id(out,pin.raw,"original uncompressed report");
 }catch(e){primary=e;throw e;}
 finally{try{X._release(session);released=true;}catch(release){if(primary){primary.release_failure={name:release?.name,message:release?.message,stack:release?.stack};}else throw release;}}
 const raw=Utf8.decode(out);id(Utf8.encode(raw),pin.raw,"original UTF8 report roundtrip");
 return {raw,receipt:{schema:"heptatorch.original597.strict-xz-restoration.v1",status:"PASS_EXACT_ORIGINAL_REPORT_RESTORATION_ONLY",compressed:pin.compressed,raw:pin.raw,structure,complete_decoder_calls:calls,complete_diagnostics:diagnostics,session_released:released,original597_numerical_qualified:false,current_native_qualified:false,native_executed:false,Torch_executed:false,old_execution_restarted:false}};
}
return Object.freeze({inspect,decode});
}
