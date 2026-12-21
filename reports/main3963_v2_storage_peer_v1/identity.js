function createTypedCumsumReviewIdentity(base) {
  "use strict";
  function strictUtf8(s) {
    if(typeof s!=="string") throw new TypeError("raw source must be a string");
    for(let i=0;i<s.length;i++){const x=s.charCodeAt(i);if(x>=0xd800&&x<=0xdbff){if(i+1>=s.length||s.charCodeAt(i+1)<0xdc00||s.charCodeAt(i+1)>0xdfff)throw new Error("unpaired high surrogate");i++;}else if(x>=0xdc00&&x<=0xdfff)throw new Error("unpaired low surrogate");}
    return base.utf8(s);
  }
  function sha1(bytes) {
    const n=bytes.length,full=Math.ceil((n+9)/64)*64,a=new Uint8Array(full);a.set(bytes);a[n]=128;
    const hi=Math.floor(n/0x20000000),lo=(n*8)>>>0;for(let i=0;i<4;i++){a[full-8+i]=(hi>>>(24-i*8))&255;a[full-4+i]=(lo>>>(24-i*8))&255;}
    const h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],w=new Uint32Array(80),r=(x,k)=>(x<<k)|(x>>>(32-k));
    for(let o=0;o<full;o+=64){for(let i=0;i<16;i++)w[i]=((a[o+i*4]<<24)|(a[o+i*4+1]<<16)|(a[o+i*4+2]<<8)|a[o+i*4+3])>>>0;for(let i=16;i<80;i++)w[i]=r(w[i-3]^w[i-8]^w[i-14]^w[i-16],1)>>>0;
      let [aa,b,c,d,e]=h;for(let i=0;i<80;i++){const f=i<20?((b&c)|(~b&d)):i<40?(b^c^d):i<60?((b&c)|(b&d)|(c&d)):(b^c^d);const k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6;const t=(r(aa,5)+f+e+k+w[i])>>>0;e=d;d=c;c=r(b,30)>>>0;b=aa;aa=t;}for(const [i,x]of[aa,b,c,d,e].entries())h[i]=(h[i]+x)>>>0;}
    return h.map(x=>x.toString(16).padStart(8,"0")).join("");
  }
  function identity(raw){const b=strictUtf8(raw),head=strictUtf8("blob "+b.length+"\0"),all=new Uint8Array(head.length+b.length);all.set(head);all.set(b,head.length);return{blob_sha:sha1(all),bytes:b.length,sha256:base.digest(b)};}
  return Object.freeze({identity});
}
