function ordinaryByteTools(){
 function utf8(t){return unescape(encodeURIComponent(t));}
 function sha256(input){
  const n=input.length,at=typeof input==="string"?i=>input.charCodeAt(i):i=>input[i];
  if(n>16777216)throw Error("data hashing bound");
  const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64);
  const size=Math.ceil((n+9)/64)*64,bitlen=n*8,rotr=(x,r)=>(x>>>r)|(x<<(32-r));
  function byte(i){if(i<n){const v=at(i);if(v>255)throw Error("byte input required");return v;}if(i===n)return 128;if(i>=size-4)return (bitlen>>>((size-1-i)*8))&255;return 0;}
  for(let p=0;p<size;p+=64){
   for(let j=0;j<16;j++){const i=p+j*4;W[j]=(byte(i)<<24)|(byte(i+1)<<16)|(byte(i+2)<<8)|byte(i+3);}
   for(let j=16;j<64;j++){const x=W[j-15],y=W[j-2],s0=rotr(x,7)^rotr(x,18)^(x>>>3),s1=rotr(y,17)^rotr(y,19)^(y>>>10);W[j]=(W[j-16]+s0+W[j-7]+s1)>>>0;}
   let [a,b,c,d,e,f,g,h]=H;
   for(let j=0;j<64;j++){const s1=rotr(e,6)^rotr(e,11)^rotr(e,25),ch=(e&f)^(~e&g),t1=(h+s1+ch+K[j]+W[j])>>>0,s0=rotr(a,2)^rotr(a,13)^rotr(a,22),maj=(a&b)^(a&c)^(b&c),t2=(s0+maj)>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}
   const v=[a,b,c,d,e,f,g,h];for(let j=0;j<8;j++)H[j]=(H[j]+v[j])>>>0;
  }return H.map(v=>v.toString(16).padStart(8,"0")).join("");
 }
 function unb64(raw){
  const s=raw.replace(/[\t\r\n ]/g,""),alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  if(s.length%4||/[^A-Za-z0-9+/=]/.test(s))throw Error("complete base64 syntax");
  const first=s.indexOf("=");if(first!==-1&&(first<s.length-2||!/^={1,2}$/.test(s.slice(first))))throw Error("terminal base64 padding");
  const pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let at=0;
  for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);const v=(a<<18)|(b<<12)|(c<<6)|d;if(at<out.length)out[at++]=(v>>>16)&255;if(at<out.length)out[at++]=(v>>>8)&255;if(at<out.length)out[at++]=v&255;if(i+4===s.length&&((pad===2&&(b&15))||(pad===1&&(c&3))))throw Error("canonical base64 pad bits");}return out;
 }
 function ascii(bytes){const chunks=[];for(let i=0;i<bytes.length;i+=32768){const p=bytes.subarray(i,i+32768);if(p.some(v=>v>127))throw Error("ASCII source expected");chunks.push(String.fromCharCode(...p));}return chunks.join("");}
 function pin(t){const b=utf8(t);return{bytes:b.length,sha256:sha256(b)};}
 return{utf8,sha256,unb64,ascii,pin};
}
