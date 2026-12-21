function createSourceIdentityTools3997() {
  function utf8(text) {
    if (typeof text !== "string") throw new TypeError("UTF8 text required");
    const out = [];
    for (let i=0;i<text.length;i++) {
      let c=text.charCodeAt(i);
      if (c>=0xd800&&c<=0xdbff) {
        if (++i>=text.length) throw new TypeError("unpaired UTF16 high surrogate");
        const d=text.charCodeAt(i);
        if (d<0xdc00||d>0xdfff) throw new TypeError("unpaired UTF16 high surrogate");
        c=0x10000+((c-0xd800)<<10)+(d-0xdc00);
      } else if(c>=0xdc00&&c<=0xdfff) throw new TypeError("unpaired UTF16 low surrogate");
      if(c<0x80)out.push(c);
      else if(c<0x800)out.push(0xc0|(c>>6),0x80|(c&63));
      else if(c<0x10000)out.push(0xe0|(c>>12),0x80|((c>>6)&63),0x80|(c&63));
      else out.push(0xf0|(c>>18),0x80|((c>>12)&63),0x80|((c>>6)&63),0x80|(c&63));
    }
    return new Uint8Array(out);
  }
  function padded(bytes) {
    const n=bytes.length, size=Math.ceil((n+9)/64)*64, out=new Uint8Array(size);
    out.set(bytes);out[n]=128;
    const bit=n*8;
    const hi=Math.floor(bit/4294967296),lo=bit>>>0;
    out[size-8]=hi>>>24;out[size-7]=hi>>>16;out[size-6]=hi>>>8;out[size-5]=hi;
    out[size-4]=lo>>>24;out[size-3]=lo>>>16;out[size-2]=lo>>>8;out[size-1]=lo;
    return out;
  }
  function words(bytes,offset,w) {
    for(let i=0;i<16;i++){const p=offset+i*4;w[i]=((bytes[p]<<24)|(bytes[p+1]<<16)|(bytes[p+2]<<8)|bytes[p+3])>>>0;}
  }
  const hex=a=>Array.from(a,x=>(x>>>0).toString(16).padStart(8,"0")).join("");
  const rol=(x,n)=>(x<<n)|(x>>>(32-n));
  const ror=(x,n)=>(x>>>n)|(x<<(32-n));
  function sha1(bytes) {
    const b=padded(bytes),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],w=new Uint32Array(80);
    for(let o=0;o<b.length;o+=64){
      words(b,o,w);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
      let[a,c,d,e,f]=h;
      for(let i=0;i<80;i++){
        const q=i<20?((c&d)|(~c&e)):i<40?(c^d^e):i<60?((c&d)|(c&e)|(d&e)):(c^d^e);
        const k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6;
        const t=(rol(a,5)+q+f+k+w[i])>>>0;
        f=e;e=d;d=rol(c,30);c=a;a=t;
      }
      const v=[a,c,d,e,f];for(let i=0;i<5;i++)h[i]=(h[i]+v[i])>>>0;
    }
    return hex(h);
  }
  const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  function sha256(bytes){
    const b=padded(bytes),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],w=new Uint32Array(64);
    for(let o=0;o<b.length;o+=64){
      words(b,o,w);for(let i=16;i<64;i++){
        const x=w[i-15],y=w[i-2],s0=ror(x,7)^ror(x,18)^(x>>>3),s1=ror(y,17)^ror(y,19)^(y>>>10);
        w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;
      }
      let[a,c,d,e,f,g,j,k]=h;
      for(let i=0;i<64;i++){
        const s1=ror(f,6)^ror(f,11)^ror(f,25),ch=(f&g)^(~f&j),t1=(k+s1+ch+K[i]+w[i])>>>0;
        const s0=ror(a,2)^ror(a,13)^ror(a,22),maj=(a&c)^(a&d)^(c&d),t2=(s0+maj)>>>0;
        k=j;j=g;g=f;f=(e+t1)>>>0;e=d;d=c;c=a;a=(t1+t2)>>>0;
      }
      const v=[a,c,d,e,f,g,j,k];for(let i=0;i<8;i++)h[i]=(h[i]+v[i])>>>0;
    }
    return hex(h);
  }
  function identity(raw){
    const b=utf8(raw),head=utf8("blob "+b.length+"\0"),whole=new Uint8Array(head.length+b.length);
    whole.set(head);whole.set(b,head.length);
    return {blob_sha:sha1(whole),bytes:b.length,sha256:sha256(b)};
  }
  return {utf8,sha1,sha256,identity};
}