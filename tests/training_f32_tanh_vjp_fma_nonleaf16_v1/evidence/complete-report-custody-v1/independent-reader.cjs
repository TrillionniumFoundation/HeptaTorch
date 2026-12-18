"use strict";
module.exports = function archiveReader(codec) {
  function need(v,m){if(!v)throw new Error(m);}
  const table=new Uint32Array(256);
  for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=(c&1)?0xedb88320^(c>>>1):c>>>1;table[n]=c>>>0;}
  function crc32(a){let c=0xffffffff;for(const x of a)c=table[(c^x)&255]^(c>>>8);return(c^0xffffffff)>>>0;}
  function gunzip(input){
    const a=input, len=a.length;need(len>=18&&a[0]===31&&a[1]===139&&a[2]===8&&a[3]===0,"one ordinary gzip member");
    const u32=p=>(a[p]|a[p+1]<<8|a[p+2]<<16|a[p+3]<<24)>>>0;
    const size=u32(len-4),wantCRC=u32(len-8);need(size<=67108864,"bounded complete gzip");
    const out=new Uint8Array(size);let op=0,pos=10,buf=0,bits=0;
    function read(n){if(n===0)return 0;need(n<=16,"bounded DEFLATE word");while(bits<n){need(pos<len-8,"complete DEFLATE bytes");buf|=a[pos++]<<bits;bits+=8;}const v=buf&((1<<n)-1);buf>>>=n;bits-=n;return v;}
    function huffman(lengths){
      const counts=new Uint32Array(16),next=new Uint32Array(16),maps=Array.from({length:16},()=>new Map());
      let max=0;for(const l of lengths){need(l>=0&&l<=15,"code length");if(l){counts[l]++;max=Math.max(max,l);}}
      let code=0;for(let l=1;l<=15;l++){code=(code+counts[l-1])<<1;next[l]=code;need(code+counts[l]<=(1<<l),"non-oversubscribed code");}
      for(let s=0;s<lengths.length;s++){const l=lengths[s];if(!l)continue;let v=next[l]++,r=0;for(let i=0;i<l;i++){r=(r<<1)|(v&1);v>>>=1;}maps[l].set(r,s);}
      return {max,maps};
    }
    function symbol(t){let v=0;for(let l=1;l<=t.max;l++){v|=read(1)<<(l-1);const s=t.maps[l].get(v);if(s!==undefined)return s;}throw new Error("valid complete Huffman symbol");}
    const lengthBase=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
    const lengthExtra=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
    const distBase=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
    const distExtra=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
    let final=0,blocks=0;
    while(!final){
      need(++blocks<=1000000,"finite DEFLATE block census");final=read(1);const type=read(2);
      if(type===0){read(bits%8);const n=read(16),inverse=read(16);need((n^inverse)===65535&&op+n<=size,"stored block length");for(let i=0;i<n;i++)out[op++]=read(8);continue;}
      need(type===1||type===2,"ordinary DEFLATE block");
      let lt,dt;
      if(type===1){const lens=Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8);lt=huffman(lens);dt=huffman(Array(32).fill(5));}
      else{
        const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;need(nl<=286&&nd<=32,"dynamic tree census");
        const exactOrder=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
        const cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[exactOrder[i]]=read(3);
        const ct=huffman(cl),lens=[];
        while(lens.length<nl+nd){const s=symbol(ct);if(s<16)lens.push(s);else{let count,value=0;if(s===16){need(lens.length>0,"previous repeated code");count=read(2)+3;value=lens.at(-1);}else if(s===17)count=read(3)+3;else{need(s===18,"code length alphabet");count=read(7)+11;}need(lens.length+count<=nl+nd,"complete repeated code lengths");for(let i=0;i<count;i++)lens.push(value);}}
        need(lens[256]!==0,"end-of-block symbol present");lt=huffman(lens.slice(0,nl));dt=huffman(lens.slice(nl));
      }
      for(;;){const s=symbol(lt);if(s<256){need(op<size,"literal output bound");out[op++]=s;}else if(s===256)break;else{need(s>=257&&s<=285,"length alphabet");const k=s-257,n=lengthBase[k]+read(lengthExtra[k]),d=symbol(dt);need(d<30,"distance alphabet");const distance=distBase[d]+read(distExtra[d]);need(distance>0&&distance<=op&&op+n<=size,"complete backward copy range");for(let i=0;i<n;i++){out[op]=out[op-distance];op++;}}}
    }
    need(pos===len-8&&op===size,"single member exact gzip EOF/ISIZE");
    need(crc32(out)===wantCRC,"complete gzip CRC32");return {bytes:out,crc32:wantCRC,blocks};
  }
  function tar(bytes,expected){
    const names=new Set(),members=[],raw={};let at=0;
    const string=(a,start,n)=>{let end=start;while(end<start+n&&a[end]!==0)end++;return codec.unutf8(a.slice(start,end));};
    const octal=(a,start,n)=>{const s=string(a,start,n).trim();need(/^[0-7]*$/.test(s),"octal tar field");return s?parseInt(s,8):0;};
    while(at+512<=bytes.length){
      const h=bytes.slice(at,at+512);
      if(h.every(x=>x===0)){need(at+1024<=bytes.length&&bytes.slice(at).every(x=>x===0),"complete two-block zero tar EOF");at=bytes.length;break;}
      const check=octal(h,148,8);let sum=0;for(let i=0;i<512;i++)sum+=(i>=148&&i<156)?32:h[i];need(sum===check,"full tar header checksum");
      const prefix=string(h,345,155),name=(prefix?prefix+"/":"")+string(h,0,100),size=octal(h,124,12),mode=octal(h,100,8);
      need(h[156]===0||h[156]===48,"ordinary regular tar member");
      need(!name.startsWith("/")&&!name.split("/").includes("..")&&!names.has(name),"unique contained member");
      need(Object.hasOwn(expected,name),"exact declared member");const want=expected[name];
      at+=512;need(at+size<=bytes.length,"complete tar member range");const body=bytes.slice(at,at+size);
      need(size===want.bytes&&mode===want.mode&&codec.sha256(body)===want.sha256,"complete member bytes/mode/SHA "+name);
      names.add(name);members.push({name,bytes:size,mode,sha256:codec.sha256(body)});raw[name]=body;at+=Math.ceil(size/512)*512;
    }
    need(at===bytes.length&&names.size===Object.keys(expected).length,"whole declared tar population");
    return {members,raw};
  }
  return {crc32,gunzip,tar};
};
