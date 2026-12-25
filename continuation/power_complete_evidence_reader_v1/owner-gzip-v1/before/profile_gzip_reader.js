(function createWholeProfileGzipReader(H) {
"use strict";
function need(ok,message){if(!ok)throw Error(message);}
function id3(pin){return{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
function equalIdentity(actual,expected){
 return Object.keys(id3(expected)).every(key=>typeof actual[key]===typeof expected[key]&&actual[key]===expected[key]);
}
function decodeBase64(value){
 need(typeof value==="string"&&value.length<=(64<<20)*2&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value),"complete canonical base64");
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 const length=value.length/4*3-(value.endsWith("==")?2:value.endsWith("=")?1:0),out=new Uint8Array(length);let at=0;
 for(let i=0;i<value.length;i+=4){
  const a=alphabet.indexOf(value[i]),b=alphabet.indexOf(value[i+1]),c=value[i+2]==="="?0:alphabet.indexOf(value[i+2]),d=value[i+3]==="="?0:alphabet.indexOf(value[i+3]);
  if(value[i+2]==="=")need((b&15)===0,"zero base64 trailing quartet bits");
  else if(value[i+3]==="=")need((c&3)===0,"zero base64 trailing pair bits");
  const word=(a<<18)|(b<<12)|(c<<6)|d;
  for(const shift of [16,8,0])if(at<length)out[at++]=(word>>>shift)&255;
 }
 return out;
}
function bytes(value){
 if(typeof value==="string")return decodeBase64(value);
 need(value instanceof Uint8Array,"complete binary gzip Uint8Array or canonical base64 required");
 return value;
}
function little32(input,at){
 need(at>=0&&at+4<=input.length,"complete gzip32 field");
 return (input[at]|(input[at+1]<<8)|(input[at+2]<<16)|(input[at+3]<<24))>>>0;
}
const CRC_TABLE=Uint32Array.from({length:256},(_,n)=>{
 let value=n;for(let bit=0;bit<8;bit++)value=((value>>>1)^((value&1)?0xedb88320:0))>>>0;
 return value;
});
function crc32(input){
 let value=0xffffffff;
 for(const byte of input)value=(CRC_TABLE[(value^byte)&255]^(value>>>8))>>>0;
 return (value^0xffffffff)>>>0;
}
function utf8(input){
 const chunks=[],points=[];let at=0;
 function flush(){if(points.length){chunks.push(String.fromCodePoint(...points));points.length=0;}}
 while(at<input.length){
  const first=input[at++];let value,continuations,minimum;
  if(first<0x80){value=first;continuations=0;minimum=0;}
  else if(first>=0xc2&&first<=0xdf){value=first&31;continuations=1;minimum=0x80;}
  else if(first>=0xe0&&first<=0xef){value=first&15;continuations=2;minimum=0x800;}
  else if(first>=0xf0&&first<=0xf4){value=first&7;continuations=3;minimum=0x10000;}
  else throw Error("invalid UTF8 lead in whole profile");
  for(let i=0;i<continuations;i++){need(at<input.length&&(input[at]&0xc0)===0x80,"complete canonical UTF8 continuation");value=(value<<6)|(input[at++]&63);}
  need(value>=minimum&&value<=0x10ffff&&!(value>=0xd800&&value<=0xdfff),"canonical UTF8 codepoint");
  points.push(value);if(points.length===4096)flush();
 }
 flush();return chunks.join("");
}
function decodeGzip(binary,expected){
 const input=bytes(binary);
 need(expected&&Number.isSafeInteger(expected.bytes)&&expected.bytes>=0&&expected.bytes<=(64<<20),"exact original64MiB expanded bound");
 need(input.length>=18&&input[0]===31&&input[1]===139&&input[2]===8&&input[3]===0,"one complete no-option gzip deflate member");
 need(little32(input,4)===0&&input[8]===2,"actual declared gzip mtime0 and level9 header");
 const end=input.length-8,output=new Uint8Array(expected.bytes);
 let bit=80,used=0;
 function take(n){
  need(Number.isInteger(n)&&n>=0&&n<=16&&bit+n<=end*8,"complete bounded deflate bits");
  let value=0;for(let i=0;i<n;i++,bit++)value|=((input[bit>>>3]>>>(bit&7))&1)<<i;
  return value;
 }
 function reverse(value,n){let result=0;for(let i=0;i<n;i++){result=(result<<1)|(value&1);value>>>=1;}return result;}
 function tree(lengths,maximum){
  const counts=Array(maximum+1).fill(0),next=Array(maximum+1).fill(0),maps=Array.from({length:maximum+1},()=>new Map());
  let symbols=0;
  for(const n of lengths){need(Number.isInteger(n)&&n>=0&&n<=maximum,"bounded complete Huffman code length");if(n){counts[n]++;symbols++;}}
  need(symbols>0,"nonempty Huffman alphabet");
  let left=1,code=0;
  for(let n=1;n<=maximum;n++){left=(left<<1)-counts[n];need(left>=0,"non-oversubscribed canonical Huffman tree");code=(code+counts[n-1])<<1;next[n]=code;}
  for(let symbol=0;symbol<lengths.length;symbol++){
   const n=lengths[symbol];if(!n)continue;
   const value=reverse(next[n]++,n);need(!maps[n].has(value),"unique canonical Huffman code");maps[n].set(value,symbol);
  }
  return{maps,maximum};
 }
 function symbol(t){
  let code=0;
  for(let n=1;n<=t.maximum;n++){code|=take(1)<<(n-1);if(t.maps[n].has(code))return t.maps[n].get(code);}
  throw Error("invalid complete Huffman symbol");
 }
 function append(value){need(used<output.length,"expanded profile never exceeds exact declared bytes");output[used++]=value;}
 const lengthBase=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const lengthExtra=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const distanceBase=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 let final=0;
 do{
  final=take(1);const type=take(2);
  if(type===0){
   bit=(bit+7)&~7;
   const length=take(16),inverse=take(16);need((length^inverse)===0xffff,"complete stored-block length complement");
   for(let n=0;n<length;n++)append(take(8));
   continue;
  }
  need(type===1||type===2,"reserved deflate block type rejected");
  let literalTree,distanceTree;
  if(type===1){
   const lengths=Array.from({length:288},(_,n)=>n<=143?8:n<=255?9:n<=279?7:8);
   literalTree=tree(lengths,15);distanceTree=tree(Array(32).fill(5),15);
  }else{
   const literalCount=take(5)+257,distanceCount=take(5)+1,codeCount=take(4)+4;
   need(literalCount<=286&&distanceCount<=32,"bounded dynamic deflate alphabets");
   const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],lengths=Array(19).fill(0);
   for(let i=0;i<codeCount;i++)lengths[order[i]]=take(3);
   const codeTree=tree(lengths,7),all=[],total=literalCount+distanceCount;
   while(all.length<total){
    const code=symbol(codeTree);
    if(code<=15){all.push(code);continue;}
    let repeated,value;
    if(code===16){need(all.length>0,"repeat16 has previous complete length");repeated=take(2)+3;value=all[all.length-1];}
    else if(code===17){repeated=take(3)+3;value=0;}
    else if(code===18){repeated=take(7)+11;value=0;}
    else throw Error("invalid dynamic code-length symbol");
    need(all.length+repeated<=total,"complete dynamic code lengths without overrun");
    for(let i=0;i<repeated;i++)all.push(value);
   }
   const literalLengths=all.slice(0,literalCount),distanceLengths=all.slice(literalCount);
   need(literalLengths[256]>0,"complete end-of-block code");
   literalTree=tree(literalLengths,15);
   // A literal-only dynamic block may declare no distance code.
   distanceTree=distanceLengths.some(n=>n!==0)?tree(distanceLengths,15):null;
  }
  while(true){
   const code=symbol(literalTree);
   if(code<256){append(code);continue;}
   if(code===256)break;
   need(code>=257&&code<=285,"reserved literal-length code rejected");
   const ordinal=code-257,length=lengthBase[ordinal]+take(lengthExtra[ordinal]);
   need(distanceTree!==null,"length copy has a complete distance alphabet");
   const distanceCode=symbol(distanceTree);need(distanceCode<=29,"reserved distance code rejected");
   const extra=distanceCode<4?0:(distanceCode>>>1)-1;
   const distance=distanceBase[distanceCode]+take(extra);
   need(distance>0&&distance<=32768&&distance<=used&&used+length<=output.length,"bounded complete sliding-window copy");
   for(let i=0;i<length;i++)append(output[used-distance]);
  }
 }while(!final);
 need(Math.ceil(bit/8)===end,"one full gzip member and no hidden trailing compressed bytes");
 while(bit<end*8)need(take(1)===0,"original zlib zero deflate padding");
 need(used===expected.bytes&&little32(input,end+4)===(used>>>0),"complete gzip ISIZE and exact expanded length");
 need(little32(input,end)===crc32(output),"entire expanded gzip CRC32");
 need(equalIdentity(H.identity(output),expected),"whole uncompressed profile Git/length/SHA256 identity");
 return output;
}
function verifyCommonReadback(aliasRaw,compressed){
 need(typeof aliasRaw==="string","complete alias JSON text");
 const alias=JSON.parse(aliasRaw);
 need(alias.schema==="heptatorch.installed-profile.five-readback-complete-alias.v1"
      &&alias.status==="PASS_FIVE_COMPLETE_READBACKS_BYTE_IDENTICAL"
      &&alias.encoding==="gzip"&&alias.compression_level===9&&alias.gzip_mtime===0
      &&alias.complete_gzip_decompression_equals_original===true
      &&alias.complete_originals_and_copies_preserved===true
      &&alias.original_json_rewritten===false
      &&alias.console_index_alone_is_not_full_body_evidence===true
      &&alias.qualification_transferred===false,"exact five-original complete alias contract");
 need(Array.isArray(alias.members)&&alias.members.length===5,"all five complete original readbacks");
 const originalPaths=new Set(),copyPaths=new Set(),ordinals=new Set();
 for(const member of alias.members){
  need((member.phase==="install"||member.phase==="functional")&&Number.isSafeInteger(member.ordinal)
       &&member.ordinal>=0&&member.ordinal<(member.phase==="install"?3:2),"exact original3 plus2 phase population");
  const pair=member.phase+":"+member.ordinal;need(!ordinals.has(pair),"unique actual reader ordinal");ordinals.add(pair);
  for(const key of ["original","retained_copy"]){
   const pin=member[key];need(pin&&typeof pin.path==="string"&&pin.path.startsWith("/")
       &&equalIdentity(pin,alias.common_uncompressed_identity),"every whole original and retained copy identity");
  }
  need(!originalPaths.has(member.original.path)&&!copyPaths.has(member.retained_copy.path),"distinct original and retained physical reader paths");
  originalPaths.add(member.original.path);copyPaths.add(member.retained_copy.path);
 }
 need(equalIdentity(alias.complete_install_readback,alias.common_uncompressed_identity),"complete installation baseline has the identical whole body");
 const input=bytes(compressed);need(equalIdentity(H.identity(input),alias.compressed),"whole emitted binary gzip identity");
 const output=decodeGzip(input,alias.common_uncompressed_identity),raw=utf8(output);
 need(equalIdentity(H.identity(raw),alias.common_uncompressed_identity),"complete canonical UTF8 roundtrip");
 return{raw,identity:id3(alias.common_uncompressed_identity),complete_alias:alias,
        compressed_identity:H.identity(input),five_complete_identities_bound:true,
        actual_numeric_qualification_transferred:false};
}
return{decodeBase64,decodeGzip,verifyCommonReadback};
})
