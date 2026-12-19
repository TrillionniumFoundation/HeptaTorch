// Complete byte encoding, SHA256 and Git blob helpers used by the independent readback.
export default function binaryUtils(){
 const ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function utf8(s){const t=unescape(encodeURIComponent(s)),a=new Uint8Array(t.length);for(let i=0;i<t.length;i++)a[i]=t.charCodeAt(i);return a;}
 function unutf8(a){let s="";for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode(...a.slice(i,i+8192));return decodeURIComponent(escape(s));}
 function b64encode(a){let r="";for(let i=0;i<a.length;i+=3){let x=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);r+=ABC[x>>>18]+ABC[(x>>>12)&63]+(i+1<a.length?ABC[(x>>>6)&63]:"=")+(i+2<a.length?ABC[x&63]:"=");}return r;}
 function b64decode(s){s=s.replace(/\s/g,"");if(s.length%4||!/^[A-Za-z0-9+/]*={0,2}$/.test(s))throw Error("invalid base64");const n=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),r=new Uint8Array(n);let p=0;for(let i=0;i<s.length;i+=4){const x=(ABC.indexOf(s[i])<<18)|(ABC.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:ABC.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:ABC.indexOf(s[i+3]));if(p<n)r[p++]=x>>>16;if(p<n)r[p++]=x>>>8;if(p<n)r[p++]=x;}return r;}
 function bytes(x){return typeof x==="string"?utf8(x):x;}
 function pad(x){const a=bytes(x),l=Math.ceil((a.length+9)/64)*64,r=new Uint8Array(l);r.set(a);r[a.length]=128;const d=new DataView(r.buffer);d.setUint32(l-8,Math.floor(a.length/0x20000000));d.setUint32(l-4,(a.length*8)>>>0);return r;}
 function hx(a){return Array.from(a,x=>(x>>>0).toString(16).padStart(8,"0")).join("");}
 function sha256(x){
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],p=pad(x),d=new DataView(p.buffer),w=new Int32Array(64),r=(a,n)=>(a>>>n)|(a<<(32-n));
 for(let off=0;off<p.length;off+=64){for(let i=0;i<16;i++)w[i]=d.getInt32(off+i*4);for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(r(a,7)^r(a,18)^(a>>>3))+w[i-7]+(r(b,17)^r(b,19)^(b>>>10)))|0;}
 let[a,b,c,e,f,g,h,j]=H;for(let i=0;i<64;i++){const t1=(j+(r(f,6)^r(f,11)^r(f,25))+((f&g)^(~f&h))+K[i]+w[i])|0,t2=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))|0;j=h;h=g;g=f;f=(e+t1)|0;e=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,e,f,g,h,j].forEach((v,i)=>H[i]=(H[i]+v)|0);}
 return hx(H);
 }
 function sha1(x){const p=pad(x),d=new DataView(p.buffer),w=new Int32Array(80),H=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],rol=(v,n)=>(v<<n)|(v>>>(32-n));for(let off=0;off<p.length;off+=64){for(let i=0;i<16;i++)w[i]=d.getInt32(off+4*i);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let[a,b,c,e,f]=H;for(let i=0;i<80;i++){const g=i<20?((b&c)|(~b&e)):i<40?(b^c^e):i<60?((b&c)|(b&e)|(c&e)):(b^c^e),k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6,t=(rol(a,5)+g+f+k+w[i])|0;f=e;e=c;c=rol(b,30);b=a;a=t;}[a,b,c,e,f].forEach((v,i)=>H[i]=(H[i]+v)|0);}return hx(H);}
 function concat(a){let n=0;for(const x of a)n+=x.length;const r=new Uint8Array(n);let p=0;for(const x of a){r.set(x,p);p+=x.length;}return r;}
 function gitblob(x){const a=bytes(x);return sha1(concat([utf8("blob "+a.length+"\0"),a]));}
 return {utf8,unutf8,b64encode,b64decode,sha256,sha1,gitblob,concat};
};
