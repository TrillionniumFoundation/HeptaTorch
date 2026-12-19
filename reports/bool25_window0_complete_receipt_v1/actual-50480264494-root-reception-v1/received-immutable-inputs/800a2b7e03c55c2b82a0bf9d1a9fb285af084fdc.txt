function createReceiptZipCodec(){
"use strict";
const original=(function(){
function decodeBase64(text){
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 if(typeof text!=="string"||text.length%4||!/^[A-Za-z0-9+/]*={0,2}$/.test(text))throw Error("base64 syntax");
 const out=[];
 for(let i=0;i<text.length;i+=4){
  const a=alphabet.indexOf(text[i]),b=alphabet.indexOf(text[i+1]),c=text[i+2]==="="?0:alphabet.indexOf(text[i+2]),d=text[i+3]==="="?0:alphabet.indexOf(text[i+3]);
  if(a<0||b<0||c<0||d<0)throw Error("base64 digit");
  out.push((a<<2)|(b>>4));
  if(text[i+2]!=="=")out.push(((b&15)<<4)|(c>>2));
  if(text[i+3]!=="=")out.push(((c&3)<<6)|d);
  if((text[i+2]==="="||text[i+3]==="=")&&i+4!==text.length)throw Error("base64 padding location");
  if(text[i+2]==="="&&(text[i+3]!=="="||(b&15)))throw Error("base64 padding bits2");
  if(text[i+3]==="="&&text[i+2]!=="="&&(c&3))throw Error("base64 padding bits1");
 }
 return Uint8Array.from(out);
}
function inflateZlib(input,expected){
 if(!(input instanceof Uint8Array)||input.length<6||!Number.isInteger(expected)||expected<0||expected>268435456)throw Error("bounded input");
 if((input[0]&15)!==8||(input[0]>>4)>7||((input[0]<<8)|input[1])%31||(input[1]&32))throw Error("zlib header");
 let bit=16,pos=0;const end=(input.length-4)*8,out=new Uint8Array(expected);
 function read(n){if(bit+n>end)throw Error("deflate EOF");let value=0;for(let i=0;i<n;i++,bit++)value|=((input[bit>>3]>>(bit&7))&1)<<i;return value;}
 function huffman(lengths){
  const counts=new Array(16).fill(0),next=new Array(16).fill(0),tables=Array.from({length:16},()=>new Map());
  for(const x of lengths){if(!Number.isInteger(x)||x<0||x>15)throw Error("code length");counts[x]++;}
  let code=0;
  for(let width=1;width<=15;width++){code=(code+(width===1?0:counts[width-1]))<<1;next[width]=code;if(code+counts[width]>(1<<width))throw Error("oversubscribed Huffman");}
  for(let symbol=0;symbol<lengths.length;symbol++){const width=lengths[symbol];if(!width)continue;let v=next[width]++,r=0;for(let i=0;i<width;i++){r=(r<<1)|(v&1);v>>=1;}if(tables[width].has(r))throw Error("duplicate code");tables[width].set(r,symbol);}
  return tables;
 }
 function symbol(table){let code=0;for(let width=1;width<=15;width++){code|=read(1)<<(width-1);if(table[width].has(code))return table[width].get(code);}throw Error("invalid Huffman symbol");}
 function put(v){if(pos>=out.length)throw Error("uncompressed extent");out[pos++]=v;}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final;
 do{
  final=read(1);const type=read(2);
  if(type===0){
   bit=(bit+7)&~7;const n=read(16),inverse=read(16);if((n^inverse)!==65535)throw Error("stored length");
   for(let i=0;i<n;i++)put(read(8));continue;
  }
  if(type===3)throw Error("reserved block");
  let lit,dist;
  if(type===1){
   lit=huffman(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=huffman(new Array(32).fill(5));
  }else{
   const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;if(nl>286||nd>32)throw Error("dynamic census");
   const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
   const cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[order[i]]=read(3);
   const ht=huffman(cl),lengths=[];
   while(lengths.length<nl+nd){
    const x=symbol(ht);
    if(x<16)lengths.push(x);
    else{
     let count,value;
     if(x===16){if(!lengths.length)throw Error("repeat without previous");count=read(2)+3;value=lengths.at(-1);}
     else if(x===17){count=read(3)+3;value=0;}
     else if(x===18){count=read(7)+11;value=0;}
     else throw Error("code-length symbol");
     if(lengths.length+count>nl+nd)throw Error("repeat extent");
     for(let i=0;i<count;i++)lengths.push(value);
    }
   }
   if(!lengths[256])throw Error("missing end marker");
   lit=huffman(lengths.slice(0,nl));dist=huffman(lengths.slice(nl));
  }
  while(true){
   const x=symbol(lit);
   if(x<256){put(x);continue;}
   if(x===256)break;
   if(x>285)throw Error("reserved length");
   const at=x-257,n=lb[at]+read(le[at]),d=symbol(dist);if(d>=30)throw Error("reserved distance");
   const distance=db[d]+read(de[d]);if(distance>pos)throw Error("distance before data");
   for(let i=0;i<n;i++)put(out[pos-distance]);
  }
 }while(!final);
 if(pos!==expected||Math.ceil(bit/8)!==input.length-4)throw Error("whole deflate extent");
 let a=1,b=0;for(const value of out){a=(a+value)%65521;b=(b+a)%65521;}
 const checksum=((b<<16)|a)>>>0,at=input.length-4,wanted=((input[at]<<24)|(input[at+1]<<16)|(input[at+2]<<8)|input[at+3])>>>0;
 if(checksum!==wanted)throw Error("Adler32");
 return out;
}
function ascii(bytes){let text="";for(let i=0;i<bytes.length;i+=16384){const block=bytes.subarray(i,i+16384);for(const x of block)if(x>127)throw Error("non-ASCII diagnostic JSON");text+=String.fromCharCode(...block);}return text;}
return {decodeBase64,inflateZlib,ascii};
})();
function inflateRawDeflate(input,expected){
 if(!(input instanceof Uint8Array)||input.length<1||input.length>268435455||!Number.isInteger(expected)||expected<0||expected>268435456)throw Error("bounded raw input");
 let bit=0,pos=0;const end=input.length*8,out=new Uint8Array(expected);
 function read(n){if(bit+n>end)throw Error("deflate EOF");let value=0;for(let i=0;i<n;i++,bit++)value|=((input[bit>>3]>>(bit&7))&1)<<i;return value;}
 function huffman(lengths){
  const counts=new Array(16).fill(0),next=new Array(16).fill(0),tables=Array.from({length:16},()=>new Map());
  for(const x of lengths){if(!Number.isInteger(x)||x<0||x>15)throw Error("code length");counts[x]++;}
  let code=0;
  for(let width=1;width<=15;width++){code=(code+(width===1?0:counts[width-1]))<<1;next[width]=code;if(code+counts[width]>(1<<width))throw Error("oversubscribed Huffman");}
  for(let symbol=0;symbol<lengths.length;symbol++){const width=lengths[symbol];if(!width)continue;let v=next[width]++,r=0;for(let i=0;i<width;i++){r=(r<<1)|(v&1);v>>=1;}if(tables[width].has(r))throw Error("duplicate code");tables[width].set(r,symbol);}
  return tables;
 }
 function symbol(table){let code=0;for(let width=1;width<=15;width++){code|=read(1)<<(width-1);if(table[width].has(code))return table[width].get(code);}throw Error("invalid Huffman symbol");}
 function put(v){if(pos>=out.length)throw Error("uncompressed extent");out[pos++]=v;}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final;
 do{
  final=read(1);const type=read(2);
  if(type===0){
   bit=(bit+7)&~7;const n=read(16),inverse=read(16);if((n^inverse)!==65535)throw Error("stored length");
   for(let i=0;i<n;i++)put(read(8));continue;
  }
  if(type===3)throw Error("reserved block");
  let lit,dist;
  if(type===1){
   lit=huffman(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=huffman(new Array(32).fill(5));
  }else{
   const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;if(nl>286||nd>32)throw Error("dynamic census");
   const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
   const cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[order[i]]=read(3);
   const ht=huffman(cl),lengths=[];
   while(lengths.length<nl+nd){
    const x=symbol(ht);
    if(x<16)lengths.push(x);
    else{
     let count,value;
     if(x===16){if(!lengths.length)throw Error("repeat without previous");count=read(2)+3;value=lengths.at(-1);}
     else if(x===17){count=read(3)+3;value=0;}
     else if(x===18){count=read(7)+11;value=0;}
     else throw Error("code-length symbol");
     if(lengths.length+count>nl+nd)throw Error("repeat extent");
     for(let i=0;i<count;i++)lengths.push(value);
    }
   }
   if(!lengths[256])throw Error("missing end marker");
   lit=huffman(lengths.slice(0,nl));dist=huffman(lengths.slice(nl));
  }
  while(true){
   const x=symbol(lit);
   if(x<256){put(x);continue;}
   if(x===256)break;
   if(x>285)throw Error("reserved length");
   const at=x-257,n=lb[at]+read(le[at]),d=symbol(dist);if(d>=30)throw Error("reserved distance");
   const distance=db[d]+read(de[d]);if(distance>pos)throw Error("distance before data");
   for(let i=0;i<n;i++)put(out[pos-distance]);
  }
 }while(!final);
 if(pos!==expected||Math.ceil(bit/8)!==input.length)throw Error("whole raw deflate extent");
 return {bytes:out,consumed_bits:bit,consumed_bytes:Math.ceil(bit/8)};
}
function crc32(bytes) {
 if(!(bytes instanceof Uint8Array))throw Error("CRC32 exact byte array");
 let table=crc32.table;
 if(!table){table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let k=0;k<8;k++)c=(c&1)?(0xedb88320^(c>>>1)):(c>>>1);table[i]=c>>>0;}crc32.table=table;}
 let c=0xffffffff;for(let i=0;i<bytes.length;i++)c=table[(c^bytes[i])&255]^(c>>>8);return(c^0xffffffff)>>>0;
}

return Object.freeze({decodeBase64:original.decodeBase64,inflateZlib:original.inflateZlib,ascii:original.ascii,inflateRawDeflate,crc32});
}
