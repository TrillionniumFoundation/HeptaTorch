function gunzipFixed(bytes,expectedSize){
 if(!(bytes instanceof Uint8Array)||expectedSize<0||expectedSize>64*1024*1024)throw Error("bounded gzip input");
 if(bytes.length<18||bytes[0]!==31||bytes[1]!==139||bytes[2]!==8||bytes[3]!==0)throw Error("single ordinary gzip header");
 const end=bytes.length-8,out=new Uint8Array(expectedSize);let bit=80,used=0,blocks=0;
 const u32=i=>(bytes[i]|bytes[i+1]<<8|bytes[i+2]<<16|bytes[i+3]<<24)>>>0;
 function read(n){if(bit+n>end*8)throw Error("deflate bit range");let v=0;for(let i=0;i<n;i++,bit++)v|=((bytes[bit>>>3]>>>(bit&7))&1)<<i;return v;}
 function huffman(lengths){
  const count=Array(16).fill(0),next=Array(16).fill(0),tables=Array.from({length:16},()=>new Map());
  for(const n of lengths){if(n<0||n>15)throw Error("Huffman length");count[n]++;}
  let code=0;count[0]=0;
  for(let n=1;n<=15;n++){code=(code+count[n-1])<<1;next[n]=code;if(code+count[n]>(1<<n))throw Error("oversubscribed Huffman tree");}
  for(let sym=0;sym<lengths.length;sym++){const n=lengths[sym];if(!n)continue;let c=next[n]++,r=0;for(let k=0;k<n;k++){r=(r<<1)|(c&1);c>>>=1;}if(tables[n].has(r))throw Error("duplicate code");tables[n].set(r,sym);}
  return function(){let c=0;for(let n=1;n<=15;n++){c|=read(1)<<(n-1);if(tables[n].has(c))return tables[n].get(c);}throw Error("invalid Huffman code");};
 }
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 do{
  final=read(1);const kind=read(2);blocks++;
  if(kind===0){bit=(bit+7)&~7;const n=read(16),inverse=read(16);if((n^inverse)!==65535)throw Error("stored length");for(let i=0;i<n;i++){if(used>=out.length)throw Error("output bound");out[used++]=read(8);}continue;}
  let literals,distances;
  if(kind===1){literals=Array.from({length:288},(_,i)=>i<=143?8:i<=255?9:i<=279?7:8);distances=Array(32).fill(5);}
  else if(kind===2){
   const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;
   const proper=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
   const cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[proper[i]]=read(3);
   const symbol=huffman(cl),lengths=[];
   while(lengths.length<nl+nd){const s=symbol();if(s<16)lengths.push(s);else{
    let n,v;if(s===16){if(!lengths.length)throw Error("repeat without prior");n=read(2)+3;v=lengths[lengths.length-1];}
    else if(s===17){n=read(3)+3;v=0;}else if(s===18){n=read(7)+11;v=0;}else throw Error("invalid length symbol");
    if(lengths.length+n>nl+nd)throw Error("code-length population");for(let i=0;i<n;i++)lengths.push(v);
   }}
   literals=lengths.slice(0,nl);distances=lengths.slice(nl);
  }else throw Error("reserved block type");
  if(!literals[256])throw Error("missing end code");
  const lit=huffman(literals),dist=huffman(distances);
  while(true){const s=lit();if(s===256)break;if(s<256){if(used>=out.length)throw Error("output bound");out[used++]=s;continue;}
   if(s<257||s>285)throw Error("length symbol");const n=lb[s-257]+read(le[s-257]),d=dist();
   if(d>29)throw Error("distance symbol");const back=db[d]+read(de[d]);
   if(back>used||used+n>out.length)throw Error("LZ77 range");for(let i=0;i<n;i++){out[used]=out[used-back];used++;}
  }
 }while(!final);
 if(used!==expectedSize||Math.ceil(bit/8)!==end||u32(end+4)!==used)throw Error("whole gzip EOF/ISIZE");
 const table=Array.from({length:256},(_,i)=>{let c=i;for(let k=0;k<8;k++)c=(c&1)?(0xedb88320^(c>>>1)):(c>>>1);return c>>>0;});
 let crc=0xffffffff;for(const value of out)crc=(table[(crc^value)&255]^(crc>>>8))>>>0;crc=(crc^0xffffffff)>>>0;
 if(crc!==u32(end))throw Error("whole gzip CRC32");
 return {bytes:out,blocks,crc32:crc.toString(16).padStart(8,"0"),compressed_bytes:bytes.length,uncompressed_bytes:used,complete_EOF:true};
}
