function(){
"use strict";
function need(x,m){if(!x)throw Error(m);}
const TRUNCATED=Object.freeze({kind:"incomplete-input"});
const CRC_TABLE=Uint32Array.from({length:256},(_,n)=>{let v=n;for(let i=0;i<8;i++)v=(v&1)?(0xedb88320^(v>>>1)):(v>>>1);return v>>>0;});
function crc32(a,start=0,end=a.length){let c=0xffffffff;for(let i=start;i<end;i++)c=CRC_TABLE[(c^a[i])&255]^(c>>>8);return (c^0xffffffff)>>>0;}
function gzipPrefix(z,cap){
 need(z instanceof Uint8Array,"gzip input must be Uint8Array");
 need(z.length<=134217728,"compressed input cap before every bit index");
 need(Number.isSafeInteger(cap)&&cap>=0&&cap<=134217728,"explicit decoded cap");
 const out=new Uint8Array(cap);let pos=0,o=0,blocks=0,final=0,deflateEOF=false,headerEnd=null,stop=null,phase="gzip-header";
 function requireBytes(p,n){if(p+n>z.length)throw TRUNCATED;}
 function byte(){requireBytes(pos,1);return z[pos++];}
 function read(n){need(Number.isInteger(n)&&n>=0&&n<=16,"bit read range");if(pos+n>z.length*8)throw TRUNCATED;let v=0;for(let j=0;j<n;j++,pos++)v|=((z[pos>>>3]>>>(pos&7))&1)<<j;return v;}
 function tree(lens,kind){
  const count=new Array(16).fill(0),next=new Array(16).fill(0),map=new Map();let max=0;
  for(const n of lens){need(Number.isInteger(n)&&n>=0&&n<=15,"Huffman code length");if(n){count[n]++;max=Math.max(max,n);}}
  let left=1,code=0;for(let i=1;i<=15;i++){left=left*2-count[i];need(left>=0,"oversubscribed Huffman tree");code=(code+count[i-1])*2;next[i]=code;}
  need(left===0||(kind!=="code-length"&&max===1)||(kind==="distance"&&max===0),"invalid incomplete Huffman tree");
  for(let s=0;s<lens.length;s++){const n=lens[s];if(n){const k=(n<<16)|next[n]++;need(!map.has(k),"duplicate Huffman code");map.set(k,s);}}
  return {map,max};
 }
 function sym(t){let v=0;for(let n=1;n<=t.max;n++){v=(v<<1)|read(1);const x=t.map.get((n<<16)|v);if(x!==undefined)return x;}throw Error("invalid Huffman symbol");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 try{
  need(byte()===31&&byte()===139,"gzip magic");need(byte()===8,"gzip compression method");const flags=byte();need((flags&224)===0,"reserved gzip flags");
  for(let i=0;i<6;i++)byte();
  if(flags&4){const n=byte()|(byte()<<8);for(let i=0;i<n;i++)byte();}
  if(flags&8){while(byte()!==0){}}
  if(flags&16){while(byte()!==0){}}
  if(flags&2){const end=pos,lo=byte(),hi=byte();need((crc32(z,0,end)&65535)===(lo|(hi<<8)),"gzip header CRC16");}
  headerEnd=pos;pos*=8;phase="deflate";
  do{
   need(++blocks<=z.length*8+1,"deflate block count bound");final=read(1);const type=read(2);
   if(type===0){pos=(pos+7)&~7;const n=read(16),nn=read(16);need((n^65535)===nn,"stored LEN/NLEN");need(o+n<=cap,"stored decoded output cap");for(let i=0;i<n;i++){const v=read(8);out[o++]=v;}continue;}
   need(type!==3,"reserved deflate block type");let lit,dist;
   if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8),"literal");dist=tree(new Array(32).fill(5),"distance");}
   else{
    const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;need(nl<=286,"reserved literal count");
    const ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);
    for(let i=0;i<nc;i++)cl[ord[i]]=read(3);const ct=tree(cl,"code-length"),ls=[];
    while(ls.length<nl+nd){const s=sym(ct);if(s<=15)ls.push(s);else{let n,v;if(s===16){need(ls.length>0,"length repeat before first");n=read(2)+3;v=ls[ls.length-1];}else if(s===17){n=read(3)+3;v=0;}else{need(s===18,"reserved code-length symbol");n=read(7)+11;v=0;}need(ls.length+n<=nl+nd,"code-length repeat overflow");for(let i=0;i<n;i++)ls.push(v);}}
    need(ls[256]!==0,"missing end of block");lit=tree(ls.slice(0,nl),"literal");dist=tree(ls.slice(nl),"distance");
   }
   while(true){
    const s=sym(lit);if(s<256){need(o<cap,"literal decoded output cap");out[o++]=s;}else if(s===256)break;else{
     need(s>=257&&s<=285,"reserved length symbol");const k=s-257,n=lb[k]+read(le[k]),d=sym(dist);need(d>=0&&d<30,"reserved distance symbol");const back=db[d]+read(de[d]);
     need(back<=o&&back<=32768,"invalid backward distance");need(o+n<=cap,"match decoded output cap");for(let i=0;i<n;i++){out[o]=out[o-back];o++;}
    }
   }
  }while(!final);
  deflateEOF=true;phase="gzip-trailer";pos=Math.ceil(pos/8);const trailer=pos;requireBytes(trailer,8);
  function u32(p){return (z[p]|z[p+1]<<8|z[p+2]<<16|z[p+3]<<24)>>>0;}
  need(crc32(out,0,o)===u32(trailer),"gzip CRC32 mismatch");need((o>>>0)===u32(trailer+4),"gzip ISIZE mismatch");need(trailer+8===z.length,"trailing bytes or additional gzip stream");need(o===cap,"complete gzip decoded length differs from exact cap");
  pos=trailer+8;phase="complete";
 }catch(e){if(e!==TRUNCATED)throw e;stop={kind:"incomplete-input",phase,input_bytes:z.length,position:pos,position_unit:phase==="deflate"?"bit":"byte"};}
 return {output:out.subarray(0,o),decoded_bytes:o,decoded_cap:cap,input_bytes:z.length,header_bytes:headerEnd,deflate_blocks_started:blocks,deflate_eof:deflateEOF,gzip_stream_complete:phase==="complete",gzip_CRC32_ISIZE_single_stream_EOF_verified:phase==="complete",complete_decoded_length_verified:phase==="complete",stop};
}
function tarPrefix(a){
 need(a instanceof Uint8Array,"tar input must be Uint8Array");const members=[],seen=new Set();let p=0,stop=null,end=false;
 function zero(start,len){for(let i=start;i<start+len;i++)if(a[i]!==0)return false;return true;}
 function field(start,len){let j=start;while(j<start+len&&a[j]!==0){need(a[j]>=32&&a[j]<=126,"non-ASCII tar text field");j++;}need(j===start+len||zero(j,start+len-j),"nonzero bytes after tar NUL");return String.fromCharCode(...a.subarray(start,j));}
 function octal(start,len){let s="";for(let i=start;i<start+len;i++){need(a[i]<128,"base256 tar numeric not supported");s+=String.fromCharCode(a[i]);}s=s.replace(/^[ \0]+|[ \0]+$/g,"");need(/^[0-7]+$/.test(s),"non-octal tar numeric");const n=parseInt(s,8);need(Number.isSafeInteger(n)&&n>=0,"tar numeric overflow");return n;}
 while(p<a.length){
  if(p+512>a.length){stop={kind:"partial-tar-header",offset:p,available:a.length-p};break;}
  if(zero(p,512)){if(p+1024>a.length){stop={kind:"partial-tar-end",offset:p,available:a.length-p};break;}need(zero(p+512,512),"single tar zero block");need(zero(p+1024,a.length-(p+1024)),"nonzero trailing tar bytes");p+=1024;end=true;break;}
  let sum=0;for(let i=0;i<512;i++)sum+=i>=148&&i<156?32:a[p+i];need(sum===octal(p+148,8),"tar header checksum");
  need(field(p+257,6)==="ustar","tar magic");need(field(p+263,2)==="00","tar version");const type=a[p+156];need(type===0||type===48,"only complete regular tar members accepted");need(field(p+157,100)==="","tar links forbidden");
  const name=field(p,100),prefix=field(p+345,155),path=prefix?prefix+"/"+name:name;
  need(path.length>0&&!path.startsWith("/")&&!path.includes("\\")&&!path.split("/").some(x=>x===""||x==="."||x===".."),"unsafe tar path");need(!seen.has(path),"duplicate tar member");
  const n=octal(p+124,12),data=p+512,padded=Math.ceil(n/512)*512,next=data+padded;need(next<=134217728,"tar member bound");
  if(next>a.length){stop={kind:"partial-tar-member",name:path,header_offset:p,body_offset:data,expected_bytes:n,available_body_bytes:Math.min(n,Math.max(0,a.length-data)),expected_padded_end:next};break;}
  need(zero(data+n,padded-n),"nonzero tar member padding");seen.add(path);members.push({name:path,header_offset:p,body_offset:data,bytes:n,padded_end:next});p=next;
 }
 return {members,complete_members:members.length,complete_record_prefix_bytes:p,tar_end_observed:end,stop:stop||(!end?{kind:"tar-prefix-ends-at-record-boundary",offset:p}:null)};
}
return {gzipPrefix,tarPrefix,crc32};
}
