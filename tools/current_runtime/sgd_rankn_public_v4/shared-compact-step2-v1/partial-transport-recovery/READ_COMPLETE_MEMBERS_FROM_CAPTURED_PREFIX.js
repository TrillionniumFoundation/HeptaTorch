function inspectCompletePrefix(binary, index, hashesBytes) {
const C=(function(){
 function need(v,m){if(!v)throw Error(m);}
 function bytes(s){const a=[];for(const c of s){const x=c.codePointAt(0);need(!(x>=55296&&x<=57343),"invalid Unicode scalar");if(x<128)a.push(x);else if(x<2048)a.push(192|x>>>6,128|x&63);else if(x<65536)a.push(224|x>>>12,128|x>>>6&63,128|x&63);else a.push(240|x>>>18,128|x>>>12&63,128|x>>>6&63,128|x&63);}return Uint8Array.from(a);}
 function utf8(a){let out="",part=[];for(let i=0;i<a.length;){const b=a[i++];let x,n,min;if(b<128){x=b;n=0;min=0;}else if(b>=194&&b<=223){x=b&31;n=1;min=128;}else if(b>=224&&b<=239){x=b&15;n=2;min=2048;}else if(b>=240&&b<=244){x=b&7;n=3;min=65536;}else throw Error("invalid UTF8 leading byte");need(i+n<=a.length,"truncated UTF8");for(let k=0;k<n;k++){const q=a[i++];need((q&192)===128,"invalid UTF8 continuation");x=(x<<6)|(q&63);}need(x>=min&&x<=1114111&&!(x>=55296&&x<=57343),"noncanonical UTF8");part.push(x);if(part.length>=8192){out+=String.fromCodePoint(...part);part=[];}}return out+String.fromCodePoint(...part);}
 const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function b64(s){need(typeof s==="string"&&s.length%4===0,"noncanonical base64 size");const pad=s.endsWith("==")?2:s.endsWith("=")?1:0;for(let j=0;j<s.length-pad;j++)need(chars.indexOf(s[j])>=0,"noncanonical base64 alphabet");for(let j=s.length-pad;j<s.length;j++)need(s[j]==="=","noncanonical base64 padding");const n=s.length/4*3-pad,a=new Uint8Array(n);let o=0;for(let i=0;i<s.length;i+=4){const p=chars.indexOf(s[i]),q=chars.indexOf(s[i+1]),r=s[i+2]==="="?0:chars.indexOf(s[i+2]),t=s[i+3]==="="?0:chars.indexOf(s[i+3]);if(i+4===s.length){if(pad===2)need((q&15)===0,"base64 pad bits");if(pad===1)need((r&3)===0,"base64 pad bits");}const v=(p<<18)|(q<<12)|(r<<6)|t;if(o<n)a[o++]=v>>>16;if(o<n)a[o++]=v>>>8&255;if(o<n)a[o++]=v&255;}need(o===n,"base64 length");return a;}
 function to64(a){let s="",part=[];for(let i=0;i<a.length;i+=3){const n=a.length-i,v=(a[i]<<16)|((n>1?a[i+1]:0)<<8)|(n>2?a[i+2]:0);part.push(chars[v>>>18],chars[v>>>12&63],n>1?chars[v>>>6&63]:"=",n>2?chars[v&63]:"=");if(part.length>=65536){s+=part.join("");part=[];}}return s+part.join("");}
 function inflate(z,expected){need(z instanceof Uint8Array&&z.length>=2,"raw deflate size");need(Number.isSafeInteger(expected)&&expected>=0&&expected<=536870912,"decoded bound");const end=z.length,out=new Uint8Array(expected);let pos=0,o=0,blocks=0;
  function read(n){need(pos+n<=end*8,"truncated deflate");let v=0;for(let j=0;j<n;j++,pos++)v|=((z[pos>>>3]>>>(pos&7))&1)<<j;return v;}
  function tree(lens){const count=new Array(16).fill(0),next=new Array(16).fill(0),map=new Map();let max=0;for(const n of lens){need(Number.isInteger(n)&&n>=0&&n<=15,"code length");if(n){count[n]++;max=Math.max(max,n);}}let left=1,code=0;for(let i=1;i<=15;i++){left=left*2-count[i];need(left>=0,"oversubscribed Huffman tree");code=(code+count[i-1])*2;next[i]=code;}for(let s=0;s<lens.length;s++){const n=lens[s];if(n){const k=(n<<16)|next[n]++;need(!map.has(k),"duplicate Huffman code");map.set(k,s);}}return {map,max};}
  function sym(t){let v=0;for(let n=1;n<=t.max;n++){v=(v<<1)|read(1);const x=t.map.get((n<<16)|v);if(x!==undefined)return x;}throw Error("invalid Huffman symbol");}
  const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
  let final=0;do{need(++blocks<=z.length*8,"block bound");final=read(1);const type=read(2);if(type===0){pos=(pos+7)&~7;const n=read(16),nn=read(16);need((n^65535)===nn&&o+n<=expected,"stored block bound");for(let i=0;i<n;i++)out[o++]=read(8);continue;}need(type!==3,"reserved block type");let lit,dist;if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=tree(new Array(32).fill(5));}else{const nl=read(5)+257,nd=read(5)+1,nc=read(4)+4;need(nl<=286,"literal count");const ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[ord[i]]=read(3);const ct=tree(cl),ls=[];while(ls.length<nl+nd){const s=sym(ct);if(s<=15)ls.push(s);else{let n,v;if(s===16){need(ls.length>0,"repeat without prior length");n=read(2)+3;v=ls[ls.length-1];}else if(s===17){n=read(3)+3;v=0;}else{need(s===18,"length repeat code");n=read(7)+11;v=0;}need(ls.length+n<=nl+nd,"repeat exceeds code lengths");for(let i=0;i<n;i++)ls.push(v);}}need(ls[256]!==0,"missing end of block");lit=tree(ls.slice(0,nl));dist=tree(ls.slice(nl));}
   while(true){const s=sym(lit);if(s<256){need(o<expected,"decoded output bound");out[o++]=s;}else if(s===256)break;else{need(s>=257&&s<=285,"reserved length symbol");const k=s-257,n=lb[k]+read(le[k]),d=sym(dist);need(d<30,"reserved distance symbol");const back=db[d]+read(de[d]);need(back<=o&&o+n<=expected,"distance or output bound");for(let i=0;i<n;i++){out[o]=out[o-back];o++;}}}
  }while(!final);need(Math.ceil(pos/8)===end,"trailing raw deflate bytes");need(o===expected,"decoded byte length");return out;
 }
 return {need,bytes,utf8,b64,to64,inflate};
}
)();const need=C.need;
need(typeof binary==="string"&&binary.length===589824,"exact already captured prefix");
const z=Uint8Array.from(binary,c=>c.charCodeAt(0));
need(z.length<=134217728,"compressed bit indexing bound");
need(index.ZIP.bytes===788807&&index.ZIP.sha256==="7cd25f160bc7a8aa8d36d4a8586e3e0eba618a0d802cddd5ce53ddb002fb2d3a","frozen whole ZIP identity");
need(index.member_count===25&&index.members.length===25,"full frozen member census");
need(index.base64_parts.length===17,"full frozen transport census");
for(let i=0;i<12;i++){const q=index.base64_parts[i],a=z.slice(i*49152,(i+1)*49152),h=hashesBytes(Array.from(a));need(q.index===i&&q.offset===i*49152&&q.decoded.bytes===a.length&&q.decoded.sha256===h.sha256&&q.decoded.git_blob_sha===h.git_blob_sha,"whole captured prefix part");}
const u16=p=>z[p]|z[p+1]<<8,u32=p=>(z[p]|z[p+1]<<8|z[p+2]<<16|z[p+3]<<24)>>>0;
const table=Array.from({length:256},(_,n)=>{let c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;return c>>>0;});
const crc=a=>{let c=0xffffffff;for(const b of a)c=table[(c^b)&255]^(c>>>8);return(c^0xffffffff)>>>0;};
const allNames=new Set();for(const m of index.members){need(typeof m.path==="string"&&!allNames.has(m.path),"unique frozen path");allNames.add(m.path);}
const members=[], outputs={};let p=0,stop=null,expanded=0;
while(p<z.length){
 if(p+30>z.length){stop={kind:"incomplete_local_header",offset:p};break;}
 need(u32(p)===0x04034b50,"exact local header signature");
 const flags=u16(p+6),method=u16(p+8),csize=u32(p+18),usize=u32(p+22),nl=u16(p+26),el=u16(p+28);
 need(flags===0&&method===8,"no encryption or data descriptor; original deflate method");
 need(usize<=1048576&&csize<=1048576,"member bounded allocation");
 const data=p+30+nl+el;need(data<=z.length,"complete member filename and extra fields");
 const name=C.utf8(z.slice(p+30,p+30+nl)),m=index.members[members.length];
 need(m&&name===m.path&&!name.startsWith("/")&&!name.split("/").some(x=>x===".."||x==="."||x===""),"exact original member order and path");
 need(usize===m.bytes&&u32(p+14)===m.zip_crc32,"original full member header binding");
 const end=data+csize;
 if(end>z.length){stop={kind:"incomplete_member",path:name,offset:p,compressed_start:data,compressed_end:end,available_compressed_bytes:z.length-data,expected_complete_bytes:usize};break;}
 const a=C.inflate(z.slice(data,end),usize),h=hashesBytes(Array.from(a)),checksum=crc(a);
 need(h.bytes===m.bytes&&h.sha256===m.sha256&&h.git_blob_sha===m.git_blob_sha&&checksum===m.zip_crc32,"whole actual member CRC SHA Git identity");
 expanded+=a.length;need(expanded<=8388608,"aggregate decoded bound");
 members.push({path:name,local_header_offset:p,compressed_start:data,compressed_end:end,compressed_bytes:csize,...h,crc32:checksum,complete_member:true});
 outputs[name]=a;p=end;
}
need(members.length===19&&stop?.kind==="incomplete_member"&&stop.path==="shared-loop-native-v2/fixed-inputs/prior4512_unit.bin","exact captured boundary");
need(!outputs[stop.path],"no incomplete member output");
return {report:{schema:"heptatorch.complete_members_from_existing_partial_zip.v1",status:"PASS_COMPLETE_19_MEMBERS_ONLY",prefix:hashesBytes(Array.from(z)),complete_members:members,complete_member_count:members.length,decoded_bytes:expanded,stop,whole_zip_transport_complete:false,central_directory_received:false,original_native_rerun:false,qualification:false},outputs};
}