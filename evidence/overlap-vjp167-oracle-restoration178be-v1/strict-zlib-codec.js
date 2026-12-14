(function transportCodec(){
 function need(v,m){if(!v)throw Error(m);}
 function base64(text){
  need(typeof text==="string"&&text.length%4===0&&/^[A-Za-z0-9+/]*={0,2}$/.test(text),"canonical base64");
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=text.endsWith("==")?2:text.endsWith("=")?1:0;
  const out=new Uint8Array(text.length/4*3-pad);let at=0;
  for(let i=0;i<text.length;i+=4){
   const a=alphabet.indexOf(text[i]),b=alphabet.indexOf(text[i+1]),c=text[i+2]==="="?0:alphabet.indexOf(text[i+2]),d=text[i+3]==="="?0:alphabet.indexOf(text[i+3]);
   need(a>=0&&b>=0&&c>=0&&d>=0,"base64 alphabet");const word=(a<<18)|(b<<12)|(c<<6)|d;
   if(at<out.length)out[at++]=(word>>>16)&255;if(at<out.length)out[at++]=(word>>>8)&255;if(at<out.length)out[at++]=word&255;
  }
  if(pad===2)need((alphabet.indexOf(text.at(-3))&15)===0,"base64 unused bits");
  if(pad===1)need((alphabet.indexOf(text.at(-2))&3)===0,"base64 unused bits");
  return out;
 }
 function ascii(bytes){
  const parts=[];
  for(let at=0;at<bytes.length;at+=8192){
   const p=bytes.subarray(at,Math.min(bytes.length,at+8192));
   for(const b of p)need(b<128,"original JSON serialization must be ASCII");
   parts.push(String.fromCharCode(...p));
  }
  return parts.join("");
 }
 function inflateZlib(input,expectedSize){
  need(input instanceof Uint8Array&&input.length>=6&&Number.isSafeInteger(expectedSize)&&expectedSize>=0,"zlib inputs");
  need((input[0]&15)===8&&(input[0]>>>4)<=7&&((input[0]<<8)|input[1])%31===0&&(input[1]&32)===0,"zlib deflate header without dictionary");
  const end=input.length-4,out=new Uint8Array(expectedSize);let pos=2,hold=0,have=0,used=0,blocks=0;
  function read(n){
   need(n>=0&&n<=16,"bounded bit read");
   while(have<n){need(pos<end,"complete deflate bitstream");hold|=input[pos++]<<have;have+=8;}
   const v=hold&((1<<n)-1);hold>>>=n;have-=n;return v;
  }
  function tree(lengths){
   const counts=new Uint16Array(16),next=new Uint16Array(16),maps=Array.from({length:16},()=>new Map());let max=0;
   for(const n of lengths){need(Number.isInteger(n)&&n>=0&&n<=15,"Huffman code length");if(n){counts[n]++;max=Math.max(max,n);}}
   let left=1,code=0;for(let n=1;n<=15;n++){left=left*2-counts[n];need(left>=0,"not oversubscribed Huffman tree");code=(code+counts[n-1])*2;next[n]=code;}
   lengths.forEach((len,sym)=>{if(len)maps[len].set(next[len]++,sym);});
   return{max,maps};
  }
  function symbol(t){
   need(t.max>0,"nonempty used Huffman tree");let code=0;
   for(let n=1;n<=t.max;n++){code=(code<<1)|read(1);const value=t.maps[n].get(code);if(value!==undefined)return value;}
   throw Error("invalid Huffman prefix");
  }
  const lengthBase=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
  const lengthExtra=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
  const distanceBase=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
  const distanceExtra=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
  let final=0;
  do{
   final=read(1);const type=read(2);blocks++;
   need(blocks<=input.length,"finite blocks");
   if(type===0){
    hold=0;have=0;const len=read(16),inverse=read(16);
    need((len^inverse)===65535&&pos+len<=end&&used+len<=expectedSize,"stored block bounds");
    out.set(input.subarray(pos,pos+len),used);pos+=len;used+=len;continue;
   }
   need(type===1||type===2,"valid deflate block type");let literal,distance;
   if(type===1){
    literal=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));
    distance=tree(Array(32).fill(5));
   }else{
    const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;
    need(nl<=286&&nd<=32,"dynamic alphabet bounds");
    const order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);
    for(let i=0;i<nc;i++)cl[order[i]]=read(3);
    const ct=tree(cl),lengths=[];
    while(lengths.length<nl+nd){
     const sym=symbol(ct);
     if(sym<=15){lengths.push(sym);continue;}
     let count,value;
     if(sym===16){need(lengths.length>0,"repeat has predecessor");count=read(2)+3;value=lengths.at(-1);}
     else if(sym===17){count=read(3)+3;value=0;}
     else{need(sym===18,"valid repeat");count=read(7)+11;value=0;}
     need(lengths.length+count<=nl+nd,"complete dynamic length range");
     for(let i=0;i<count;i++)lengths.push(value);
    }
    need(lengths[256]>0,"end-of-block code present");
    literal=tree(lengths.slice(0,nl));distance=tree(lengths.slice(nl));
   }
   while(true){
    const sym=symbol(literal);
    if(sym<256){need(used<expectedSize,"bounded decoded literal");out[used++]=sym;continue;}
    if(sym===256)break;
    need(sym>=257&&sym<=285,"valid length symbol");const j=sym-257,len=lengthBase[j]+read(lengthExtra[j]),ds=symbol(distance);
    need(ds<30,"valid distance symbol");const dist=distanceBase[ds]+read(distanceExtra[ds]);
    need(dist>0&&dist<=used&&dist<=32768&&used+len<=expectedSize,"bounded previous decoded bytes");
    for(let k=0;k<len;k++){out[used]=out[used-dist];used++;}
   }
  }while(!final);
  need(pos===end&&used===expectedSize,"whole compressed stream and exact original extent");
  let a=1,b=0;
  for(let at=0;at<out.length;at+=5552){const stop=Math.min(out.length,at+5552);for(let k=at;k<stop;k++){a+=out[k];b+=a;}a%=65521;b%=65521;}
  const actual=((b<<16)|a)>>>0,expected=((input[end]<<24)|(input[end+1]<<16)|(input[end+2]<<8)|input[end+3])>>>0;
  need(actual===expected,"zlib full Adler32");
  return{bytes:out,blocks,adler32:actual};
 }
 return{base64,ascii,inflateZlib};
})
