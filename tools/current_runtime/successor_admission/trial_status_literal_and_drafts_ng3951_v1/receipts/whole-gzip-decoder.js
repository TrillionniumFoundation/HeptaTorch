function inflateGzipBounded(bytes, expectedSize, need) {
 need(bytes instanceof Uint8Array && Number.isSafeInteger(expectedSize) && expectedSize>=0 && expectedSize<2000000,"bounded gzip input");
 need(bytes.length>=18 && bytes[0]===31 && bytes[1]===139 && bytes[2]===8 && (bytes[3]&224)===0,"gzip header");
 let start=10; const flags=bytes[3], end=bytes.length-8;
 if(flags&4){need(start+2<=end,"gzip extra length");const n=bytes[start]|bytes[start+1]<<8;start+=2;need(start+n<=end,"gzip extra");start+=n;}
 for(const f of [8,16])if(flags&f){while(start<end&&bytes[start]!==0)start++;need(start<end,"gzip zero terminator");start++;}
 function crc32(a){let c=0xffffffff;for(const x of a){c^=x;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
 if(flags&2){need(start+2<=end,"gzip header crc length");need((crc32(bytes.subarray(0,start))&65535)===(bytes[start]|bytes[start+1]<<8),"gzip header crc");start+=2;}
 let bit=start*8;const limit=end*8, output=new Uint8Array(expectedSize);let at=0;
 function read(n){need(n>=0&&n<=16&&bit+n<=limit,"deflate bits bounded");let x=0;for(let i=0;i<n;i++,bit++)x|=((bytes[bit>>>3]>>>(bit&7))&1)<<i;return x;}
 function huffman(lengths){const count=new Array(16).fill(0);for(const n of lengths){need(Number.isInteger(n)&&n>=0&&n<=15,"code length");if(n)count[n]++;}let left=1;for(let i=1;i<=15;i++){left=left*2-count[i];need(left>=0,"not oversubscribed");}
 const next=new Array(16).fill(0);let code=0;for(let n=1;n<=15;n++){code=(code+count[n-1])*2;next[n]=code;}
 const maps=Array.from({length:16},()=>new Map());for(let s=0;s<lengths.length;s++){const n=lengths[s];if(!n)continue;let x=next[n]++,rev=0;for(let i=0;i<n;i++){rev=rev*2+(x&1);x>>>=1;}need(!maps[n].has(rev),"unique code");maps[n].set(rev,s);}
 return maps;}
 function decode(h){let x=0;for(let n=1;n<=15;n++){x|=read(1)<<(n-1);if(h[n].has(x))return h[n].get(x);}need(false,"invalid Huffman symbol");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=false;while(!final){final=!!read(1);const type=read(2);need(type!==3,"valid block type");
 if(type===0){bit=(bit+7)&~7;const n=read(16),inv=read(16);need((n^inv)===65535&&at+n<=output.length,"stored length");for(let i=0;i<n;i++)output[at++]=read(8);continue;}
 let lit,dist;if(type===1){lit=huffman(Array.from({length:288},(_,i)=>i<=143?8:i<=255?9:i<=279?7:8));dist=huffman(new Array(32).fill(5));}
 else{const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;need(nl<=286&&nd<=32,"dynamic sizes");const order=[16,17,18,0,8,7,9,6,10,5,11,4,10,5,11,4];const actualOrder=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[actualOrder[i]]=read(3);const ch=huffman(cl),all=[];while(all.length<nl+nd){const s=decode(ch);if(s<16)all.push(s);else{need(s<=18,"repeat symbol");const n=s===16?read(2)+3:s===17?read(3)+3:read(7)+11;need(s!==16||all.length>0,"repeat has prior");const value=s===16?all[all.length-1]:0;need(all.length+n<=nl+nd,"repeat bound");for(let i=0;i<n;i++)all.push(value);}}need(all[256]>0,"end of block code");lit=huffman(all.slice(0,nl));dist=huffman(all.slice(nl));}
 while(true){const symbol=decode(lit);if(symbol<256){need(at<output.length,"literal bound");output[at++]=symbol;}else if(symbol===256)break;else{need(symbol>=257&&symbol<=285,"length symbol");const i=symbol-257,n=lb[i]+read(le[i]),ds=decode(dist);need(ds>=0&&ds<30,"distance symbol");const d=db[ds]+read(de[ds]);need(d>0&&d<=at&&at+n<=output.length,"copy bounds");for(let j=0;j<n;j++){output[at]=output[at-d];at++;}}}
 }
 need(at===expectedSize&&Math.ceil(bit/8)===end,"complete gzip payload");const word=(p)=>(bytes[p]|bytes[p+1]<<8|bytes[p+2]<<16|bytes[p+3]<<24)>>>0;need(word(end+4)===expectedSize>>>0,"gzip ISIZE");need(word(end)===crc32(output),"gzip CRC");return output;
}
