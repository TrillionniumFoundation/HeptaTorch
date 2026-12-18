
function need(v,m){if(!v)throw Error(m);}
function u32(a,p){return(a[p]|a[p+1]<<8|a[p+2]<<16|a[p+3]<<24)>>>0;}
const ct=new Uint32Array(256);
for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=(c&1)?0xedb88320^(c>>>1):c>>>1;ct[i]=c>>>0;}
function crc32(a){let c=0xffffffff;for(const b of a)c=ct[(c^b)&255]^(c>>>8);return(c^0xffffffff)>>>0;}
function gunzip(a,expectedSize){
 need(a instanceof Uint8Array&&a.length>=20,"gzip complete header");
 need(a[0]===31&&a[1]===139&&a[2]===8&&a[3]===0,"fixed ordinary gzip header");
 const end=a.length-8,size=u32(a,a.length-4);
 need(Number.isSafeInteger(expectedSize)&&expectedSize>=0&&expectedSize<=100000000&&size===expectedSize,"whole expected output extent");
 const out=new Uint8Array(size);let pos=80,n=0,blocks=0;
 function bits(k){need(k>=0&&k<=16&&pos+k<=end*8,"complete deflate bits");let x=0;for(let i=0;i<k;i++,pos++)x|=((a[pos>>>3]>>>(pos&7))&1)<<i;return x;}
 function tree(lengths){
  const counts=new Uint32Array(16),next=new Uint32Array(16),tables=Array.from({length:16},()=>new Map());let max=0;
  for(const len of lengths){need(Number.isInteger(len)&&len>=0&&len<=15,"canonical code length");if(len){counts[len]++;max=Math.max(max,len);}}
  let left=1,code=0;for(let len=1;len<=15;len++){left=left*2-counts[len];need(left>=0,"nonoversubscribed Huffman tree");code=(code+counts[len-1])*2;next[len]=code;}
  for(let symbol=0;symbol<lengths.length;symbol++){const len=lengths[symbol];if(!len)continue;const c=next[len]++;let rev=0;for(let j=0;j<len;j++)rev=(rev<<1)|((c>>>j)&1);need(!tables[len].has(rev),"unique Huffman symbol");tables[len].set(rev,symbol);}
  return {max,tables};
 }
 function symbol(t){let c=0;for(let len=1;len<=t.max;len++){c|=bits(1)<<(len-1);const s=t.tables[len].get(c);if(s!==undefined)return s;}throw Error("valid Huffman code");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 do{
  need(++blocks<=1000000,"bounded block count");final=bits(1);const type=bits(2);
  if(type===0){pos=(pos+7)&~7;const len=bits(16),inv=bits(16);need((len^inv)===65535&&n+len<=out.length,"whole stored block");for(let i=0;i<len;i++)out[n++]=bits(8);continue;}
  need(type===1||type===2,"defined compression block");let lit,dist;
  if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=tree(Array(32).fill(5));}
  else{
   const hlit=bits(5)+257,hdist=bits(5)+1,hclen=bits(4)+4;need(hlit<=286&&hdist<=32,"dynamic tree counts");
   const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);
   for(let i=0;i<hclen;i++)cl[order[i]]=bits(3);
   const ct=tree(cl),lengths=[];while(lengths.length<hlit+hdist){const s=symbol(ct);if(s<=15)lengths.push(s);else{
    let count,value;if(s===16){need(lengths.length>0,"previous repeat length");count=bits(2)+3;value=lengths[lengths.length-1];}else if(s===17){count=bits(3)+3;value=0;}else if(s===18){count=bits(7)+11;value=0;}else throw Error("code length symbol");
    need(lengths.length+count<=hlit+hdist,"exact dynamic length population");for(let i=0;i<count;i++)lengths.push(value);
   }}
   need(lengths[256]>0,"end-of-block code exists");lit=tree(lengths.slice(0,hlit));dist=tree(lengths.slice(hlit));
  }
  while(true){const s=symbol(lit);if(s<256){need(n<out.length,"literal output bound");out[n++]=s;}else if(s===256)break;else{
   need(s>=257&&s<=285,"valid length symbol");const l=lb[s-257]+bits(le[s-257]),d=symbol(dist);need(d<30,"valid distance symbol");const distance=db[d]+bits(de[d]);need(distance>0&&distance<=n&&n+l<=out.length,"complete earlier distance/output span");for(let j=0;j<l;j++){out[n]=out[n-distance];n++;}
  }}
 }while(!final);
 need(n===size&&Math.ceil(pos/8)===end,"complete gzip deflate EOF and output");
 for(;pos<end*8;pos++)need(((a[pos>>>3]>>>(pos&7))&1)===0,"fixed gzip final padding");
 need(crc32(out)===u32(a,end),"whole gzip CRC32");
 return out;
}
return {gunzip,crc32,u32};
