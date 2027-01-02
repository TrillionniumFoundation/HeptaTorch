(() => {
"use strict";
const need=(x,m)=>{if(!x)throw Error(m)},rol=(a,n)=>(a<<n)|(a>>>(32-n)),ror=(a,n)=>(a>>>n)|(a<<(32-n));
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
const INITIAL={sha1:[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],sha256:[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]};
function block(kind,h,v,o,w){
 for(let i=0;i<16;i++)w[i]=v.getInt32(o+4*i);
 if(kind==="sha1"){
  for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
  let[a,b,c,d,e]=h;
  for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999}else if(i<40){f=b^c^d;k=0x6ed9eba1}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc}else{f=b^c^d;k=0xca62c1d6}
   const t=(rol(a,5)+f+e+k+w[i])|0;e=d;d=c;c=rol(b,30);b=a;a=t}
  const q=[a,b,c,d,e];for(let i=0;i<5;i++)h[i]=(h[i]+q[i])|0;
 }else{
  for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))|0}
  let[a,b,c,d,e,f,g,t]=h;
  for(let i=0;i<64;i++){const u=(t+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])|0,z=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))|0;t=g;g=f;f=e;e=(d+u)|0;d=c;c=b;b=a;a=(u+z)|0}
  const q=[a,b,c,d,e,f,g,t];for(let i=0;i<8;i++)h[i]=(h[i]+q[i])|0;
 }
}
function create(kind,state=null){
 need(kind==="sha1"||kind==="sha256","supported checksum");
 let total=0,tail=new Uint8Array(0),h=INITIAL[kind].slice();const w=new Int32Array(80);
 if(state!==null){
  need(state.kind===kind&&Number.isSafeInteger(state.total)&&state.total>=0&&state.total<=134217728,"bounded state");
  need(Array.isArray(state.h)&&state.h.length===h.length&&state.h.every(x=>Number.isInteger(x)&&x>=-2147483648&&x<=4294967295),"state words");
  need(Array.isArray(state.tail)&&state.tail.length<64&&state.tail.length===state.total%64&&state.tail.every(x=>Number.isInteger(x)&&x>=0&&x<=255),"state tail");
  total=state.total;h=state.h.slice();tail=Uint8Array.from(state.tail);
 }
 function update(b){
  need(b instanceof Uint8Array,"byte array input");need(total+b.length<=134217728,"128 MiB checksum input bound");
  total+=b.length;let at=0;
  if(tail.length){const take=Math.min(64-tail.length,b.length),p=new Uint8Array(tail.length+take);p.set(tail);p.set(b.subarray(0,take),tail.length);at=take;
   if(p.length===64){block(kind,h,new DataView(p.buffer),0,w);tail=new Uint8Array(0)}else{tail=p;return api}}
  const v=new DataView(b.buffer,b.byteOffset,b.byteLength);
  while(at+64<=b.length){block(kind,h,v,at,w);at+=64}
  if(at<b.length)tail=b.slice(at);
  return api;
 }
 function snapshot(){return{kind,total,h:h.slice(),tail:Array.from(tail)}}
 function digest(){
  const hh=h.slice(),n=tail.length<56?64:128,p=new Uint8Array(n);p.set(tail);p[tail.length]=128;
  const v=new DataView(p.buffer);v.setUint32(n-8,Math.floor(total/0x20000000));v.setUint32(n-4,(total*8)>>>0);
  for(let at=0;at<n;at+=64)block(kind,hh,v,at,w);
  return hh.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
 }
 const api={update,snapshot,digest};return api;
}
return{create};
})()
