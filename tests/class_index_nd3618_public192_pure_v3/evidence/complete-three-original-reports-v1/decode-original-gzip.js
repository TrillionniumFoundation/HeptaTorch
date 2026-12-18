function gunzipPinned(bytes,expectedSize){
 if(!(bytes instanceof Uint8Array)||bytes.length<18||bytes[0]!==31||bytes[1]!==139||bytes[2]!==8||bytes[3]!==0)throw Error("ordinary single-member gzip required");
 const end=bytes.length-8,u32=p=>(bytes[p]|(bytes[p+1]<<8)|(bytes[p+2]<<16)|(bytes[p+3]<<24))>>>0,declared=u32(end+4);
 if(declared!==expectedSize||expectedSize<0||expectedSize>33554432)throw Error("gzip declared size");
 const out=new Uint8Array(expectedSize);let bit=80,pos=0;
 function bits(n){if(bit+n>end*8)throw Error("truncated deflate");let v=0;for(let i=0;i<n;i++,bit++)v|=((bytes[bit>>3]>>(bit&7))&1)<<i;return v;}
 function tree(lengths){
  const count=new Uint16Array(16),next=new Uint32Array(16),table=Array.from({length:16},()=>new Map());let max=0,left=1;
  for(const l of lengths){if(l<0||l>15)throw Error("bad code length");if(l){count[l]++;max=Math.max(max,l);}}
  if(!max)throw Error("empty Huffman tree");
  let code=0;for(let l=1;l<=15;l++){left=left*2-count[l];if(left<0)throw Error("oversubscribed tree");code=(code+count[l-1])<<1;next[l]=code;}
  for(let s=0;s<lengths.length;s++){const l=lengths[s];if(l)table[l].set(next[l]++,s);}return{table,max};
 }
 function symbol(t){let c=0;for(let n=1;n<=t.max;n++){c=(c<<1)|bits(1);if(t.table[n].has(c))return t.table[n].get(c);}throw Error("invalid Huffman code");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 while(!final){
  final=bits(1);const type=bits(2);
  if(type===0){bit=(bit+7)&~7;const n=bits(16),nn=bits(16);if((n^nn)!==65535||pos+n>out.length)throw Error("stored block length");for(let i=0;i<n;i++)out[pos++]=bits(8);continue;}
  let lit,dist;
  if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=tree(Array(32).fill(5));}
  else if(type===2){
   const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cls=Array(19).fill(0);
   for(let i=0;i<nc;i++)cls[order[i]]=bits(3);
   const ct=tree(cls),all=[];
   while(all.length<nl+nd){const s=symbol(ct);if(s<=15)all.push(s);else{let n,v;if(s===16){if(!all.length)throw Error("repeat without prior");n=3+bits(2);v=all[all.length-1];}else if(s===17){n=3+bits(3);v=0;}else if(s===18){n=11+bits(7);v=0;}else throw Error("bad repeat");if(all.length+n>nl+nd)throw Error("repeat overflow");for(let j=0;j<n;j++)all.push(v);}}
   if(!all[256])throw Error("missing end code");lit=tree(all.slice(0,nl));dist=tree(all.slice(nl));
  }else throw Error("reserved block");
  for(;;){const s=symbol(lit);if(s<256){if(pos>=out.length)throw Error("literal output overflow");out[pos++]=s;}else if(s===256)break;else{if(s<257||s>285)throw Error("bad length");const length=lb[s-257]+bits(le[s-257]),ds=symbol(dist);if(ds>29)throw Error("bad distance");const distance=db[ds]+bits(de[ds]);if(distance>pos||pos+length>out.length)throw Error("copy range");for(let i=0;i<length;i++){out[pos]=out[pos-distance];pos++;}}}
 }
 if(pos!==out.length||Math.ceil(bit/8)!==end)throw Error("complete stream size or trailing bytes");
 let crc=0xffffffff;for(const b of out){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}crc=(crc^0xffffffff)>>>0;if(crc!==u32(end))throw Error("gzip CRC32");
 return out;
}
