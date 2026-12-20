function createReceiptGitBlobIdentity(UTF8) {
 "use strict";
 function sha1(input) {
  if(!(input instanceof Uint8Array)||input.length>33554496)throw Error("bounded complete SHA1 input");
  const n=input.length,total=Math.ceil((n+9)/64)*64,data=new Uint8Array(total),w=new Uint32Array(80);
  data.set(input);data[n]=128;
  const bitLength=n*8,high=Math.floor(bitLength/4294967296),low=bitLength>>>0;
  for(let i=0;i<4;i++){data[total-8+i]=(high>>>(24-i*8))&255;data[total-4+i]=(low>>>(24-i*8))&255;}
  const h=new Uint32Array([0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0]),rot=(v,k)=>(v<<k)|(v>>>(32-k));
  for(let offset=0;offset<total;offset+=64){
   for(let i=0;i<16;i++){const p=offset+i*4;w[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}
   for(let i=16;i<80;i++)w[i]=rot(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
   let[a,b,c,d,e]=h;
   for(let i=0;i<80;i++){
    let f,k;
    if(i<20){f=(b&c)|((~b)&d);k=0x5a827999;}
    else if(i<40){f=b^c^d;k=0x6ed9eba1;}
    else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}
    else{f=b^c^d;k=0xca62c1d6;}
    const t=(rot(a,5)+f+e+w[i]+k)>>>0;e=d;d=c;c=rot(b,30)>>>0;b=a;a=t;
   }
   h[0]=(h[0]+a)>>>0;h[1]=(h[1]+b)>>>0;h[2]=(h[2]+c)>>>0;h[3]=(h[3]+d)>>>0;h[4]=(h[4]+e)>>>0;
  }
  return Array.from(h,v=>v.toString(16).padStart(8,"0")).join("");
 }
 function gitBlob(raw) {
  if(!(raw instanceof Uint8Array)||raw.length>33554432)throw Error("bounded whole Git blob bytes");
  const header=UTF8.encode("blob "+raw.length+"\0"),value=new Uint8Array(header.length+raw.length);
  value.set(header);value.set(raw,header.length);return sha1(value);
 }
 return Object.freeze({sha1,gitBlob});
}
