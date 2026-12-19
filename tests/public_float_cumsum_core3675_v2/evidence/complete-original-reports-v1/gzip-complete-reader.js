// Independent gzip reader: complete DEFLATE, CRC32, ISIZE and EOF validation.
export default function gunzipExact(a){
 if(a[0]!==31||a[1]!==139||a[2]!==8)throw Error("gzip header");
 let p=10,flags=a[3];if(flags&224)throw Error("gzip flags");
 if(flags&4){const n=a[p]|(a[p+1]<<8);p+=2+n;}
 for(const bit of [8,16])if(flags&bit){while(p<a.length&&a[p]!==0)p++;p++;}
 if(flags&2)p+=2;
 const end=a.length-8,view=new DataView(a.buffer,a.byteOffset,a.byteLength),n=view.getUint32(a.length-4,true);
 if(n>4000000)throw Error("bounded output");
 let bit=0,at=0;const out=new Uint8Array(n);
 function bits(k){let v=0;for(let i=0;i<k;i++){if(p>=end)throw Error("deflate eof");v|=((a[p]>>bit)&1)<<i;if(++bit===8){bit=0;p++;}}return v;}
 function tree(lens){const cnt=new Uint32Array(16),next=new Uint32Array(16),m=[];for(const l of lens){if(l>15)throw Error("code length");if(l)cnt[l]++;}let code=0;for(let k=1;k<=15;k++){code=(code+cnt[k-1])<<1;next[k]=code;m[k]=new Map();}for(let s=0;s<lens.length;s++){const l=lens[s];if(!l)continue;let c=next[l]++,r=0;for(let j=0;j<l;j++){r=(r<<1)|(c&1);c>>>=1;}m[l].set(r,s);}return m;}
 function sym(t){let c=0;for(let k=1;k<=15;k++){c|=bits(1)<<(k-1);if(t[k].has(c))return t[k].get(c);}throw Error("deflate code");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 while(!final){
  final=bits(1);const typ=bits(2);
  if(typ===0){if(bit){p++;bit=0;}if(p+4>end)throw Error("stored");const l=a[p]|a[p+1]<<8,inv=a[p+2]|a[p+3]<<8;p+=4;if((l^inv)!==65535||p+l>end||at+l>n)throw Error("stored length");out.set(a.subarray(p,p+l),at);p+=l;at+=l;continue;}
  if(typ===3)throw Error("reserved block");
  let lt,dt;
  if(typ===1){lt=tree(Array.from({length:288},(_,i)=>i<=143?8:i<=255?9:i<=279?7:8));dt=tree(Array(32).fill(5));}
  else{
   const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[ord[i]]=bits(3);const ct=tree(cl),ls=[];
   while(ls.length<nl+nd){const c=sym(ct);if(c<16)ls.push(c);else{let count,val=0;if(c===16){if(!ls.length)throw Error("repeat");val=ls[ls.length-1];count=bits(2)+3;}else if(c===17)count=bits(3)+3;else if(c===18)count=bits(7)+11;else throw Error("repeat code");while(count--)ls.push(val);if(ls.length>nl+nd)throw Error("length overflow");}}
   lt=tree(ls.slice(0,nl));dt=tree(ls.slice(nl));
  }
  while(true){const c=sym(lt);if(c<256){if(at>=n)throw Error("output overflow");out[at++]=c;}else if(c===256)break;else{const li=c-257;if(li<0||li>=lb.length)throw Error("length code");const length=lb[li]+bits(le[li]),di=sym(dt);if(di>=30)throw Error("distance code");const distance=db[di]+bits(de[di]);if(distance>at||at+length>n)throw Error("distance/extent");for(let i=0;i<length;i++){out[at]=out[at-distance];at++;}}}
 }
 if(bit){p++;bit=0;}if(p!==end||at!==n)throw Error("gzip EOF/size");
 let crc=0xffffffff;for(const b of out){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}crc=(crc^0xffffffff)>>>0;
 if(crc!==view.getUint32(a.length-8,true))throw Error("gzip CRC");return out;
};
