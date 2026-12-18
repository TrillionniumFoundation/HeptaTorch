function referenceIdentitySupport() {
function utf8BinaryString(value) {
 const pieces=[];let chunk=[];
 for(const c of value){
  let n=c.codePointAt(0);if(n>=0xd800&&n<=0xdfff)n=0xfffd;
  if(n<0x80)chunk.push(n);
  else if(n<0x800)chunk.push(0xc0|(n>>>6),0x80|(n&63));
  else if(n<0x10000)chunk.push(0xe0|(n>>>12),0x80|((n>>>6)&63),0x80|(n&63));
  else chunk.push(0xf0|(n>>>18),0x80|((n>>>12)&63),0x80|((n>>>6)&63),0x80|(n&63));
  if(chunk.length>=8192){pieces.push(String.fromCharCode(...chunk));chunk=[];}
 }
 if(chunk.length)pieces.push(String.fromCharCode(...chunk));
 return pieces.join("");
}
function shaByteString(s) {
 if(s.length>0x1fffffff)throw Error("bounded ASCII transport input");
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const m=new Uint8Array((s.length+72)&~63),H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(x,n)=>(x>>>n)|(x<<(32-n));
 for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);if(c>255)throw Error("non-byte transport");m[i]=c;}m[s.length]=128;
 const bits=s.length*8;for(let i=0;i<4;i++)m[m.length-1-i]=(bits>>>(i*8))&255;
 for(let o=0;o<m.length;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=((m[p]<<24)|(m[p+1]<<16)|(m[p+2]<<8)|m[p+3])>>>0;}for(let i=16;i<64;i++){const a=W[i-15],b=W[i-2];W[i]=(W[i-16]+(R(a,7)^R(a,18)^(a>>>3))+W[i-7]+(R(b,17)^R(b,19)^(b>>>10)))>>>0;}
 let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^((~e)&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}const v=[a,b,c,d,e,f,g,h];for(let i=0;i<8;i++)H[i]=(H[i]+v[i])>>>0;}
 return H.map(x=>x.toString(16).padStart(8,"0")).join("");
}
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

function need(ok,label) { if(!ok) throw new Error(label); }
function pin(text) { const b=utf8BinaryString(text);return {bytes:b.length,sha256:shaByteString(b)}; }
function byteString(bytes) {
 const pieces=[];for(let i=0;i<bytes.length;i+=32768)pieces.push(String.fromCharCode(...bytes.subarray(i,i+32768)));
 return pieces.join("");
}
function base64(text) {
 need(typeof text==="string","base64 text");
 const s=text.endsWith("\n")?text.slice(0,-1):text;
 need(s.length>0&&s.length%4===0&&/^[A-Za-z0-9+/]+={0,2}$/.test(s),"canonical base64 alphabet and length");
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 const pad=s.endsWith("==")?2:s.endsWith("=")?1:0;
 const out=new Uint8Array(s.length/4*3-pad);let p=0;
 for(let i=0;i<s.length;i+=4) {
  const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);
  need(a>=0&&b>=0&&c>=0&&d>=0,"base64 quartet");
  if(i===s.length-4)need((pad!==2||(b&15)===0)&&(pad!==1||(c&3)===0),"base64 unused bits");
  const n=(a<<18)|(b<<12)|(c<<6)|d;
  if(p<out.length)out[p++]=(n>>>16)&255;if(p<out.length)out[p++]=(n>>>8)&255;if(p<out.length)out[p++]=n&255;
 }
 need(p===out.length,"base64 complete output");return out;
}
class ExactNumber { constructor(token) { this.number_token=token; } }
function exactJSON(raw) {
 need(typeof raw==="string","JSON text");let p=0;const numeric=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
 function ws(){while(p<raw.length&&" \t\r\n".includes(raw[p]))p++;}
 function string(){
  const start=p++;let escaped=false;
  while(p<raw.length){const c=raw[p++];if(c.charCodeAt(0)<32)throw Error("JSON string control");
   if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c==='"')return JSON.parse(raw.slice(start,p));
  }throw Error("unterminated JSON string");
 }
 function value(depth){
  need(depth<=256,"JSON bounded depth");ws();const c=raw[p];
  if(c==='"')return string();
  if(c==="{"){p++;const out=Object.create(null);ws();if(raw[p]==="}"){p++;return out;}
   for(;;){ws();need(raw[p]==='"',"JSON object key");const k=string();need(!Object.prototype.hasOwnProperty.call(out,k),"duplicate JSON key");ws();need(raw[p++]===":","JSON colon");out[k]=value(depth+1);ws();const end=raw[p++];if(end==="}")return out;need(end===",","JSON object separator");}
  }
  if(c==="["){p++;const out=[];ws();if(raw[p]==="]"){p++;return out;}for(;;){out.push(value(depth+1));ws();const end=raw[p++];if(end==="]")return out;need(end===",","JSON array separator");}}
  for(const [literal,v] of [["true",true],["false",false],["null",null]])if(raw.startsWith(literal,p)){p+=literal.length;return v;}
  numeric.lastIndex=p;const m=numeric.exec(raw);need(m&&m.index===p,"finite standard JSON token");p=numeric.lastIndex;const token=m[0];
  if(!/[.eE]/.test(token)&&token!=="-0"){const magnitude=token[0]==="-"?token.slice(1):token;if(magnitude.length<16||(magnitude.length===16&&magnitude<="9007199254740991"))return Number(token);}
  return new ExactNumber(token);
 }
 const result=value(0);ws();need(p===raw.length,"complete JSON input");return result;
}
function canonical(v) {
 if(v instanceof ExactNumber)return '{"exact_number_token":'+JSON.stringify(v.number_token)+'}';
 if(v===null||typeof v!=="object")return JSON.stringify(v);
 if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";
 return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
}
function same(a,b){return canonical(a)===canonical(b);}
return {need,pin,shaByteString,byteString,base64,inflateBoundGzip,exactJSON,ExactNumber,canonical,same};
}