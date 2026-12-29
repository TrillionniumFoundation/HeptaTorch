function inflateGzipExact(src,expectedLength){
 if(!(src instanceof Uint8Array)||!Number.isSafeInteger(expectedLength)||expectedLength<0||expectedLength>8388608||src.length<18)throw Error("invalid bounded gzip input");
 if(src[0]!==31||src[1]!==139||src[2]!==8||src[3]!==0)throw Error("unsupported gzip header");
 const end=src.length-8,window=32768,out=new Uint8Array(expectedLength);let at=10,bits=0,count=0,op=0;
 function get(n){while(count<n){if(at>=end)throw Error("truncated deflate");bits|=src[at++]<<count;count+=8;}const v=bits&((1<<n)-1);bits>>>=n;count-=n;return v;}
 function tree(lens){let max=0;const counts=new Array(16).fill(0),next=new Array(16).fill(0),maps=Array.from({length:16},()=>new Map());for(const n of lens){if(!Number.isInteger(n)||n<0||n>15)throw Error("invalid Huffman length");if(n){counts[n]++;max=Math.max(max,n);}}let available=1,code=0;for(let n=1;n<=15;n++){available=available*2-counts[n];if(available<0)throw Error("oversubscribed Huffman tree");code=(code+counts[n-1])*2;next[n]=code;}for(let symbol=0;symbol<lens.length;symbol++){const n=lens[symbol];if(n)maps[n].set(next[n]++,symbol);}return{maps,max};}
 function sym(t){let code=0;for(let n=1;n<=t.max;n++){code=code*2+get(1);const v=t.maps[n].get(code);if(v!==undefined)return v;}throw Error("invalid Huffman code");}
 function emit(v){if(op>=out.length)throw Error("output exceeds exact bound");out[op++]=v;}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let last=0;
 do{last=get(1);const kind=get(2);
  if(kind===0){bits=0;count=0;const n=get(16),nn=get(16);if((n^nn)!==65535)throw Error("stored block length");for(let i=0;i<n;i++)emit(get(8));continue;}
  let literal,distance;
  if(kind===1){literal=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));distance=tree(new Array(32).fill(5));}
  else if(kind===2){const nl=get(5)+257,nd=get(5)+1,nc=get(4)+4;if(nl>286)throw Error("invalid literal count");const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[order[i]]=get(3);const ct=tree(cl),lengths=[];while(lengths.length<nl+nd){const s=sym(ct);if(s<=15)lengths.push(s);else{let value=0,n;if(s===16){if(!lengths.length)throw Error("repeat without predecessor");value=lengths[lengths.length-1];n=get(2)+3;}else if(s===17)n=get(3)+3;else if(s===18)n=get(7)+11;else throw Error("length symbol");if(lengths.length+n>nl+nd)throw Error("length repeat overrun");for(let i=0;i<n;i++)lengths.push(value);}}if(!lengths[256])throw Error("missing end symbol");literal=tree(lengths.slice(0,nl));distance=tree(lengths.slice(nl));}
  else throw Error("reserved deflate block");
  for(;;){const s=sym(literal);if(s<256){emit(s);continue;}if(s===256)break;if(s<257||s>285)throw Error("invalid length symbol");const n=lb[s-257]+get(le[s-257]),ds=sym(distance);if(ds>=30)throw Error("reserved distance");const d=db[ds]+get(de[ds]);if(d>op||d>window)throw Error("invalid backreference");if(op+n>out.length)throw Error("output exceeds exact bound");for(let i=0;i<n;i++){out[op]=out[op-d];op++;}}
 }while(!last);
 if(op!==expectedLength||at!==end)throw Error("gzip extent mismatch");
 const u32=(i)=>(src[i]|(src[i+1]<<8)|(src[i+2]<<16)|(src[i+3]<<24))>>>0;
 if(u32(end+4)!==expectedLength)throw Error("gzip ISIZE mismatch");
 const table=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=(c&1)?(3988292384^(c>>>1)):(c>>>1);table[n]=c>>>0;}
 let crc=4294967295;for(const x of out)crc=table[(crc^x)&255]^(crc>>>8);crc=(crc^4294967295)>>>0;if(crc!==u32(end))throw Error("gzip CRC32 mismatch");return out;
}
