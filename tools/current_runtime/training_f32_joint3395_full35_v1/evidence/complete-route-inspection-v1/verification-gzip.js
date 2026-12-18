
function gunzipExact(input, expectedSize){
 if(!(input instanceof Uint8Array)||!Number.isSafeInteger(expectedSize)||expectedSize<0||expectedSize>33554432)throw Error("bounded gzip input");
 if(input.length<18||input[0]!==31||input[1]!==139||input[2]!==8||input[3]!==0)throw Error("canonical gzip header");
 const end=input.length-8,out=new Uint8Array(expectedSize);let p=10,bits=0,acc=0,nout=0;
 function take(n){while(bits<n){if(p>=end)throw Error("deflate truncated");acc|=input[p++]<<bits;bits+=8;}const mask=(1<<n)-1,v=acc&mask;acc>>>=n;bits-=n;return v;}
 function table(lengths){
  const counts=Array(16).fill(0),next=Array(16).fill(0),map=Array.from({length:16},()=>new Map());
  for(const n of lengths){if(n<0||n>15)throw Error("bad code length");if(n)counts[n]++;}
  let code=0;
  for(let n=1;n<=15;n++){code=(code+counts[n-1])<<1;next[n]=code;if(code+counts[n]>(1<<n))throw Error("oversubscribed Huffman tree");}
  for(let symbol=0;symbol<lengths.length;symbol++){const n=lengths[symbol];if(!n)continue;let c=next[n]++,r=0;for(let j=0;j<n;j++){r=(r<<1)|(c&1);c>>>=1;}if(map[n].has(r))throw Error("duplicate Huffman code");map[n].set(r,symbol);}
  return map;
 }
 function symbol(t){let code=0;for(let n=1;n<=15;n++){code|=take(1)<<(n-1);if(t[n].has(code))return t[n].get(code);}throw Error("invalid Huffman symbol");}
 function emit(v){if(nout>=out.length)throw Error("output bound");out[nout++]=v;}
 const lengthsBase=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const lengthsBits=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const distancesBase=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const distancesBits=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 while(!final){
  final=take(1);const kind=take(2);
  if(kind===0){acc=0;bits=0;if(p+4>end)throw Error("stored header");const len=input[p]|(input[p+1]<<8),nlen=input[p+2]|(input[p+3]<<8);p+=4;if((len^nlen)!==65535||p+len>end)throw Error("stored block");for(let i=0;i<len;i++)emit(input[p++]);continue;}
  if(kind===3)throw Error("reserved block");
  let lit,dist;
  if(kind===1){const ls=Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8);lit=table(ls);dist=table(Array(32).fill(5));}
  else{
   const hlit=take(5)+257,hdist=take(5)+1,hclen=take(4)+4,order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);
   for(let i=0;i<hclen;i++)cl[order[i]]=take(3);
   const ct=table(cl),ls=[];
   while(ls.length<hlit+hdist){const s=symbol(ct);if(s<16)ls.push(s);else{let value,count;if(s===16){if(!ls.length)throw Error("repeat without predecessor");value=ls[ls.length-1];count=take(2)+3;}else if(s===17){value=0;count=take(3)+3;}else if(s===18){value=0;count=take(7)+11;}else throw Error("code-length symbol");if(ls.length+count>hlit+hdist)throw Error("repeat overflow");while(count--)ls.push(value);}}
   if(ls[256]===0)throw Error("missing block terminator");lit=table(ls.slice(0,hlit));dist=table(ls.slice(hlit));
  }
  for(;;){const s=symbol(lit);if(s<256){emit(s);continue;}if(s===256)break;if(s<257||s>285)throw Error("invalid length");const li=s-257,len=lengthsBase[li]+take(lengthsBits[li]),ds=symbol(dist);if(ds>29)throw Error("invalid distance");const d=distancesBase[ds]+take(distancesBits[ds]);if(d>nout)throw Error("distance beyond output");for(let i=0;i<len;i++)emit(out[nout-d]);}
 }
 if(p!==end||bits>=8||nout!==expectedSize)throw Error("complete single gzip member");
 const u32=(offset)=>(input[offset]|(input[offset+1]<<8)|(input[offset+2]<<16)|(input[offset+3]<<24))>>>0;
 if(u32(end+4)!==(expectedSize>>>0))throw Error("gzip original size");
 let crc=0xffffffff;for(const v of out){crc^=v;for(let n=0;n<8;n++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}crc=(crc^0xffffffff)>>>0;
 if(crc!==u32(end))throw Error("gzip complete CRC32");return out;
}
