function gitBlobSha(raw,U){
 const bytes=U.utf8(raw),prefix=U.utf8("blob "+bytes.length+"\0");
 const length=prefix.length+bytes.length,total=Math.ceil((length+9)/64)*64,data=new Uint8Array(total);
 data.set(prefix);data.set(bytes,prefix.length);data[length]=128;
 const bits=length*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;
 for(let n=0;n<4;n++){data[total-8+n]=(hi>>>(24-8*n))&255;data[total-4+n]=(lo>>>(24-8*n))&255;}
 let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;
 const w=new Uint32Array(80),rot=(v,n)=>(v<<n)|(v>>>(32-n));
 for(let at=0;at<total;at+=64){
  for(let n=0;n<16;n++)w[n]=((data[at+4*n]<<24)|(data[at+4*n+1]<<16)|(data[at+4*n+2]<<8)|data[at+4*n+3])>>>0;
  for(let n=16;n<80;n++)w[n]=rot(w[n-3]^w[n-8]^w[n-14]^w[n-16],1);
  let a=h0,b=h1,c=h2,d=h3,e=h4;
  for(let n=0;n<80;n++){
   const f=n<20?(b&c)|(~b&d):n<40?b^c^d:n<60?(b&c)|(b&d)|(c&d):b^c^d;
   const z=n<20?0x5a827999:n<40?0x6ed9eba1:n<60?0x8f1bbcdc:0xca62c1d6;
   const t=(rot(a,5)+f+e+z+w[n])>>>0;e=d;d=c;c=rot(b,30);b=a;a=t;
  }
  h0=(h0+a)>>>0;h1=(h1+b)>>>0;h2=(h2+c)>>>0;h3=(h3+d)>>>0;h4=(h4+e)>>>0;
 }
 return [h0,h1,h2,h3,h4].map(n=>n.toString(16).padStart(8,"0")).join("");
}