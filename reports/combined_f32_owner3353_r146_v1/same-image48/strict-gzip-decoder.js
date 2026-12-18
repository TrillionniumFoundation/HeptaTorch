function inflateBoundGzip(g,expectedSize){
 if(!(g instanceof Uint8Array)||g.length<18||g[0]!==31||g[1]!==139||g[2]!==8||g[3]!==0)throw Error("fixed gzip header");
 const u32=p=>(g[p]|g[p+1]<<8|g[p+2]<<16|g[p+3]<<24)>>>0;
 const end=g.length-8;if(u32(end+4)!==expectedSize||expectedSize>16777216)throw Error("bounded gzip size");
 let p=10,hold=0,n=0,o=0;const out=new Uint8Array(expectedSize);
 function bits(k){while(n<k){if(p>=end)throw Error("deflate truncated");hold|=g[p++]<<n;n+=8;}const v=hold&((1<<k)-1);hold>>>=k;n-=k;return v;}
 function tree(lengths){const count=new Array(16).fill(0),next=new Array(16).fill(0),maps=Array.from({length:16},()=>new Map());let code=0,total=0;
  for(const l of lengths){if(l<0||l>15)throw Error("Huffman length");if(l)count[l]++;}
  for(let i=1;i<=15;i++){code=(code+count[i-1])<<1;next[i]=code;total=(total<<1)+count[i];if(code+count[i]>(1<<i))throw Error("oversubscribed Huffman");}
  lengths.forEach((l,s)=>{if(!l)return;let c=next[l]++,r=0;for(let j=0;j<l;j++){r=(r<<1)|(c&1);c>>>=1;}if(maps[l].has(r))throw Error("duplicate Huffman");maps[l].set(r,s);});return maps;
 }
 function symbol(t){let c=0;for(let l=1;l<=15;l++){c|=bits(1)<<(l-1);const s=t[l].get(c);if(s!==undefined)return s;}throw Error("invalid Huffman symbol");}
 function put(v){if(o>=out.length)throw Error("deflate exceeds binding");out[o++]=v;}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
 let final=0;
 while(!final){final=bits(1);const type=bits(2);if(type===0){hold=0;n=0;if(p+4>end)throw Error("stored header");const len=g[p]|g[p+1]<<8,inv=g[p+2]|g[p+3]<<8;p+=4;if((len^65535)!==inv||p+len>end)throw Error("stored length");for(let i=0;i<len;i++)put(g[p++]);continue;}if(type===3)throw Error("reserved deflate block");
  let lt,dt;if(type===1){lt=tree(Array.from({length:288},(_,s)=>s<144?8:s<256?9:s<280?7:8));dt=tree(new Array(32).fill(5));}
  else{const hlit=bits(5)+257,hdist=bits(5)+1,hclen=bits(4)+4,cl=new Array(19).fill(0);for(let i=0;i<hclen;i++)cl[order[i]]=bits(3);const ct=tree(cl),lengths=[];while(lengths.length<hlit+hdist){const s=symbol(ct);if(s<16){lengths.push(s);continue;}let length,value=0;if(s===16){if(!lengths.length)throw Error("initial repeat");length=bits(2)+3;value=lengths[lengths.length-1];}else if(s===17)length=bits(3)+3;else if(s===18)length=bits(7)+11;else throw Error("repeat symbol");if(lengths.length+length>hlit+hdist)throw Error("repeat overflow");for(let i=0;i<length;i++)lengths.push(value);}if(!lengths[256])throw Error("missing end symbol");lt=tree(lengths.slice(0,hlit));dt=tree(lengths.slice(hlit));}
  for(;;){const s=symbol(lt);if(s<256){put(s);continue;}if(s===256)break;if(s<257||s>285)throw Error("length symbol");const ix=s-257,len=lb[ix]+bits(le[ix]),di=symbol(dt);if(di>=30)throw Error("distance symbol");const distance=db[di]+bits(de[di]);if(distance>o)throw Error("invalid distance");for(let i=0;i<len;i++)put(out[o-distance]);}
 }
 if(p!==end||o!==expectedSize)throw Error("complete compressed stream");
 let crc=4294967295;const table=new Uint32Array(256);for(let i=0;i<256;i++){let x=i;for(let j=0;j<8;j++)x=(x>>>1)^((x&1)?3988292384:0);table[i]=x>>>0;}for(const x of out)crc=(crc>>>8)^table[(crc^x)&255];crc=(crc^4294967295)>>>0;if(crc!==u32(end))throw Error("gzip CRC32");return out;
}
