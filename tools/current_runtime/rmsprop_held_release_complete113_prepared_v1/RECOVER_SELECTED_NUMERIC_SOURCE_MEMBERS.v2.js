async function selectFrozenNumericMembers(L,wantedSuffixes){
 const C=eval("("+load("blob:raw:94f32791a74adb00cb97d7813afa43220571087c")+")")(),H=eval("("+load("source:sha256fn")+")"),S=eval("("+load("source:sha1fn")+")");
 const need=C.need,archive=L.capsule.ZIP,parts=L.capsule.parts,cache=new Map(),observed=[];
 const pin=b=>{let h=C.bytes("blob "+b.length+"\0"),q=new Uint8Array(h.length+b.length);q.set(h);q.set(b,h.length);let g=S(q);return{bytes:b.length,sha256:H(b).sha256,git_blob_sha:typeof g==="string"?g:g.sha1};};
 const eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.git_blob_sha||a.git_blob_sha===b.git_blob_sha);
 need(archive.bytes===8669936&&archive.sha256==="5721b0abcf05ae6d8f95510ed8e426d08a245d6772c64a38b4f7e61af7ee5298"&&parts.length===45,"fixed complete archive identity");
 let end=0;for(const x of parts){need(x.offset===end&&x.binary.bytes>0&&x.binary.bytes<=196608,"ordered fixed parts");end+=x.binary.bytes;}need(end===archive.bytes,"exact full part span");
 async function part(i){if(cache.has(i))return cache.get(i);const p=parts[i];let raw=load("blob:raw:"+p.content.git_blob_sha);if(typeof raw!=="string"){let r=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:p.content.git_blob_sha});need(!r.isError&&typeof r.structuredContent?.content==="string","whole immutable Git body");raw=r.structuredContent.content;}
  need(eq(pin(C.bytes(raw)),p.content),"whole fixed part UTF8/Git/SHA");let x=JSON.parse(raw);need(x.schema==="heptatorch.complete-capsule.binary-part.v1"&&x.encoding==="base64"&&x.offset===p.offset,"exact part envelope");
  let b=C.b64(x.data_base64);need(C.to64(b)===x.data_base64&&eq(pin(b),p.binary)&&eq(pin(b),x.binary),"whole canonical decoded part");cache.set(i,b);observed.push({file:p.file,offset:p.offset,content:p.content,binary:p.binary});return b;
 }
 async function range(a,n){need(Number.isSafeInteger(a)&&Number.isSafeInteger(n)&&a>=0&&n>=0&&a+n<=archive.bytes,"bounded original ZIP interval");let b=new Uint8Array(n),covered=0;for(let i=0;i<parts.length;i++){let p=parts[i],lo=Math.max(a,p.offset),hi=Math.min(a+n,p.offset+p.binary.bytes);if(lo<hi){let q=await part(i);b.set(q.subarray(lo-p.offset,hi-p.offset),lo-a);covered+=hi-lo;}}need(covered===n,"complete selected ZIP interval");return b;}
 const u16=(b,p)=>b[p]|(b[p+1]<<8),u32=(b,p)=>(b[p]|(b[p+1]<<8)|(b[p+2]<<16)|(b[p+3]<<24))>>>0;
 const tail=await range(archive.bytes-22,22);need(u32(tail,0)===0x06054b50&&u16(tail,4)===0&&u16(tail,6)===0&&u16(tail,8)===223&&u16(tail,10)===223&&u16(tail,20)===0,"fixed single-disk223/end EOF");
 const cdbytes=u32(tail,12),cdoff=u32(tail,16);need(cdoff+cdbytes===archive.bytes-22,"exact central directory end");
 const cd=await range(cdoff,cdbytes),entries=[];let pos=0;
 while(pos<cd.length){need(pos+46<=cd.length&&u32(cd,pos)===0x02014b50,"central signature");let flags=u16(cd,pos+8),method=u16(cd,pos+10),crc=u32(cd,pos+16),compressed=u32(cd,pos+20),decoded=u32(cd,pos+24),nl=u16(cd,pos+28),xl=u16(cd,pos+30),cl=u16(cd,pos+32),disk=u16(cd,pos+34),attrs=u32(cd,pos+38),local=u32(cd,pos+42);need(pos+46+nl+xl+cl<=cd.length&&disk===0&&(flags===0||flags===2048)&&(method===0||method===8),"complete ordinary ZIP record");let name=C.utf8(cd.subarray(pos+46,pos+46+nl));need(/^[A-Za-z0-9_./+\-]+$/.test(name)&&!name.startsWith("/")&&!name.endsWith("/")&&!name.split("/").some(x=>!x||x==="."||x==="..")&&((attrs>>>16)&0xf000)!==0xa000,"canonical nonsymlink member");
  entries.push({name,flags,method,crc,compressed,decoded,attrs,local});pos+=46+nl+xl+cl;
 }
 need(pos===cd.length&&entries.length===223&&new Set(entries.map(x=>x.name)).size===223,"whole central census");
 const selected=[];
 for(const suffix of wantedSuffixes){let a=entries.filter(x=>x.name.endsWith(suffix));need(a.length===1,"unique exact selected member "+suffix);let e=a[0],header=await range(e.local,30);need(u32(header,0)===0x04034b50&&u16(header,6)===e.flags&&u16(header,8)===e.method&&u32(header,14)===e.crc&&u32(header,18)===e.compressed&&u32(header,22)===e.decoded,"local/central exact identity");let nl=u16(header,26),xl=u16(header,28),name=await range(e.local+30,nl);need(C.utf8(name)===e.name,"complete local member name");let data=await range(e.local+30+nl+xl,e.compressed),b;
  if(e.method===0){need(e.compressed===e.decoded,"stored extent");b=data;}else{let z=new Uint8Array(10+data.length+8);z.set([31,139,8,0,0,0,0,0,0,255]);z.set(data,10);for(let i=0;i<4;i++){z[z.length-8+i]=(e.crc>>>(8*i))&255;z[z.length-4+i]=(e.decoded>>>(8*i))&255;}b=C.gunzip(z,e.decoded);}
  need(b.length===e.decoded&&C.crc32(b)===e.crc,"whole selected original CRC/DEFLATE EOF");let raw=C.utf8(b);need(C.to64(C.bytes(raw))===C.to64(b),"complete UTF8 inverse");selected.push({entry:e,pin:pin(b),raw});
 }
 return{selected,central_census:entries,observed_fixed_parts:observed.sort((a,b)=>a.offset-b.offset),archive_pointer:archive,scope:"Whole selected members and complete central directory from whole fixed immutable part bodies; not a new whole-ZIP hash or all-member admission"};
}
