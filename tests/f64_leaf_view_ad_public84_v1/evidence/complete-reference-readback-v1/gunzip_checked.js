function gunzip_checked(data,maxOutput=67108864){
 if(!(data instanceof Uint8Array))throw Error("byte input required");
 const need=(v,m)=>{if(!v)throw Error(m)};
 need(data.length>=18&&data[0]===31&&data[1]===139&&data[2]===8,"gzip header");
 const flags=data[3];need(!(flags&224),"gzip flags");let pos=10;
 const u16=p=>data[p]|data[p+1]<<8,u32=p=>(data[p]|data[p+1]<<8|data[p+2]<<16|data[p+3]<<24)>>>0;
 if(flags&4){need(pos+2<=data.length-8,"extra length");let n=u16(pos);pos+=2+n;}
 for(const flag of [8,16])if(flags&flag){while(pos<data.length-8&&data[pos]!==0)pos++;pos++;}
 if(flags&2)pos+=2;
 const end=data.length-8,size=u32(end+4);need(pos<=end&&size<=maxOutput,"gzip output bound");
 const out=new Uint8Array(size);let used=0,buf=0,bits=0;
 function read(n){need(n>=0&&n<=16,"bit bound");while(bits<n){need(pos<end,"deflate truncated");buf|=data[pos++]<<bits;bits+=8;}let v=buf&((1<<n)-1);buf>>>=n;bits-=n;return v;}
 function tree(lengths){let counts=new Int32Array(16),next=new Int32Array(16),maps=Array.from({length:16},()=>new Map),max=0;
  for(const l of lengths){need(l>=0&&l<=15,"huffman length");if(l){counts[l]++;max=Math.max(max,l);}}
  need(max>0,"empty huffman");let c=0,left=1;for(let l=1;l<=15;l++){left=left*2-counts[l];need(left>=0,"oversubscribed huffman");c=(c+counts[l-1])<<1;next[l]=c;}
  for(let s=0;s<lengths.length;s++){let l=lengths[s];if(!l)continue;let v=next[l]++,rev=0;for(let j=0;j<l;j++){rev=rev<<1|(v&1);v>>>=1;}maps[l].set(rev,s);}
  return {maps,max};
 }
 function sym(t){let c=0;for(let l=1;l<=t.max;l++){c|=read(1)<<(l-1);if(t.maps[l].has(c))return t.maps[l].get(c);}throw Error("invalid huffman code");}
 const lengthBase=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const lengthExtra=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const distanceBase=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const distanceExtra=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0,blocks=0;
 while(!final){need(++blocks<1000000,"block limit");final=read(1);const type=read(2);need(type!==3,"reserved block");
  if(type===0){buf=0;bits=0;need(pos+4<=end,"stored header");const n=u16(pos),nn=u16(pos+2);pos+=4;need((n^65535)===nn&&pos+n<=end&&used+n<=size,"stored length");out.set(data.subarray(pos,pos+n),used);used+=n;pos+=n;continue;}
  let lit,dist;
  if(type===1){lit=tree(Array.from({length:288},(_,s)=>s<144?8:s<256?9:s<280?7:8));dist=tree(new Array(32).fill(5));}
  else{const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;
   const seq=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[seq[i]]=read(3);
   const ct=tree(cl),ll=[];while(ll.length<nl+nd){const s=sym(ct);if(s<16)ll.push(s);else{need(s<=18,"repeat code");let value=0,n=0;if(s===16){need(ll.length>0,"repeat previous");value=ll[ll.length-1];n=read(2)+3;}else n=s===17?read(3)+3:read(7)+11;need(ll.length+n<=nl+nd,"repeat overflow");for(let i=0;i<n;i++)ll.push(value);}}
   need(ll[256]>0,"missing end code");lit=tree(ll.slice(0,nl));const dl=ll.slice(nl);dist=dl.some(x=>x)?tree(dl):null;
  }
  while(true){const s=sym(lit);if(s<256){need(used<size,"literal output bound");out[used++]=s;continue;}if(s===256)break;
   need(s>=257&&s<=285&&dist,"length symbol");const k=s-257,n=lengthBase[k]+read(lengthExtra[k]),ds=sym(dist);need(ds<30,"distance symbol");const d=distanceBase[ds]+read(distanceExtra[ds]);need(d<=used&&used+n<=size,"copy output bound");for(let i=0;i<n;i++){out[used]=out[used-d];used++;}
  }
 }
 need(pos===end&&used===size,"gzip exact EOF/ISIZE");
 const table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=c&1?0xedb88320^(c>>>1):c>>>1;table[i]=c>>>0;}
 let crc=0xffffffff;for(let i=0;i<out.length;i++)crc=table[(crc^out[i])&255]^(crc>>>8);crc=(crc^0xffffffff)>>>0;
 need(crc===u32(end),"gzip CRC32");return {bytes:out,crc32:crc,blocks,compressed_bytes:data.length,uncompressed_bytes:used};
}
