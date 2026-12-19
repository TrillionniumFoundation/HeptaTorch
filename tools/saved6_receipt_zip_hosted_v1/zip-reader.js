function createFixedReceiptZipReader(codec,UTF8,U) {
 "use strict";
 const need=(ok,label)=>{if(!ok)throw new Error(label);};
 const hex=a=>{let s="";for(const x of a)s+=x.toString(16).padStart(2,"0");return s;};
 const equalBytes=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
 const sha=a=>({bytes:a.length,sha256:U.digest(a)}),admitted=new WeakMap();
 function freeze(x){if(x&&typeof x==="object"&&!Object.isFrozen(x)){for(const v of Object.values(x))freeze(v);Object.freeze(x);}return x;}
 function inspect(zip,profile) {
  need(zip instanceof Uint8Array&&profile&&profile.whole&&profile.limits,"complete fixed ZIP and explicit limits");
  const limits={...profile.limits,allowed_opaque_extra_ids:[...(profile.limits.allowed_opaque_extra_ids||[])]};
  for(const k of ["maximum_entries","maximum_member_bytes","maximum_total_expanded_bytes"])need(Number.isSafeInteger(limits[k])&&limits[k]>=0,"finite explicit ZIP limit "+k);
  need(limits.maximum_member_bytes<=268435456&&limits.maximum_entries<=65535,"bounded supported receipt domain");
  need(zip.length===profile.whole.bytes&&U.digest(zip)===profile.whole.sha256,"entire fixed original ZIP bytes/SHA256");
  need(zip.length>=22&&zip.length<=268435455,"bounded complete ordinary ZIP byte extent");
  function range(a,n,label){need(Number.isSafeInteger(a)&&Number.isSafeInteger(n)&&a>=0&&n>=0&&a<=zip.length&&n<=zip.length-a,label+" in entire ZIP");return zip.subarray(a,a+n);}
  function u16(a){range(a,2,"u16");return zip[a]+zip[a+1]*256;}
  function u32(a){range(a,4,"u32");return(zip[a]+zip[a+1]*256+zip[a+2]*65536+zip[a+3]*16777216)>>>0;}
  function u64(a){const lo=u32(a),hi=u32(a+4);need(hi<=2097151,"ZIP64 exact safe integer");const n=hi*4294967296+lo;need(Number.isSafeInteger(n),"ZIP64 safe integer");return n;}
  function add(a,b,label){need(Number.isSafeInteger(a)&&Number.isSafeInteger(b)&&a>=0&&b>=0&&Number.isSafeInteger(a+b),label+" exact nonnegative range");return a+b;}
  function extras(start,length,label) {
   const end=add(start,length,label),rows=[],seen=new Set();range(start,length,label);let at=start;
   while(at<end){need(at+4<=end,label+" complete extra header");const id=u16(at),n=u16(at+2);need(!seen.has(id),label+" no duplicate extra ID");seen.add(id);need(at+4+n<=end,label+" whole extra value");const value=range(at+4,n,label);rows.push({id,length:n,offset:at,data:hex(value)});at+=4+n;}
   need(at===end,label+" extra-field EOF");
   for(const row of rows)need(row.id===1||limits.allowed_opaque_extra_ids.includes(row.id)&&[0x5455,0x7875,0x000a].includes(row.id),label+" supported inert metadata or ZIP64 extra "+row.id);
   return rows;
  }
  function zip64Values(fields,ex,label,local) {
   const z=ex.find(r=>r.id===1),sentinels=fields.map(f=>f.value===f.sentinel),must=sentinels.some(Boolean),out={};
   if(!z){need(!must,label+" ZIP64 extra required");for(const f of fields)out[f.name]=f.value;return{values:out,present:false};}
   need(must,label+" no unexplained ZIP64 value fields");let p=z.offset+4,end=p+z.length;
   if(local)need(fields.length===2&&sentinels.every(Boolean),label+" local ZIP64 carries both sizes");
   for(let i=0;i<fields.length;i++){const f=fields[i];if(sentinels[i]){need(p+f.width<=end,label+" ZIP64 value extent");out[f.name]=f.width===8?u64(p):u32(p);p+=f.width;}else out[f.name]=f.value;}
   need(p===end,label+" exact ZIP64 extra EOF");return{values:out,present:true};
  }
  function safeName(bytes,flags) {
   need(bytes.length>0,"nonempty original filename bytes");
   if(!(flags&0x0800))for(const v of bytes)need(v>=0x20&&v<0x7f,"unflagged original filename is ASCII");
   const name=UTF8.decode(bytes);need(equalBytes(UTF8.encode(name),bytes),"exact original filename bytes");
   need(!/[\u0000-\u001f\u007f\\:]/.test(name)&&!name.startsWith("/"),"safe relative original filename");
   const directory=name.endsWith("/"),segments=(directory?name.slice(0,-1):name).split("/");
   need(segments.length>0&&segments.every(v=>v!==""&&v!=="."&&v!==".."),"canonical relative original path components");
   need(!directory||limits.allow_directory_entries===true,"only receipt-supported directories");
   return{name,directory};
  }
  const candidates=[];
  for(let at=zip.length-22;at>=Math.max(0,zip.length-22-65535);at--)if(u32(at)===0x06054b50&&at+22+u16(at+20)===zip.length)candidates.push(at);
  need(candidates.length===1,"unique complete EOCD ending at whole EOF");const eocd=candidates[0];
  const ed={disk:u16(eocd+4),central_disk:u16(eocd+6),disk_entries:u16(eocd+8),entries:u16(eocd+10),central_bytes:u32(eocd+12),central_offset:u32(eocd+16),comment_hex:hex(range(eocd+22,u16(eocd+20),"EOCD comment"))};
  need(ed.disk===0&&ed.central_disk===0,"single original ZIP disk");
  let entries=ed.entries,centralBytes=ed.central_bytes,centralOffset=ed.central_offset,trail=eocd,zip64=null;
  const locator=eocd>=20&&u32(eocd-20)===0x07064b50?eocd-20:null;
  if(locator!==null){
   need(u32(locator+4)===0&&u32(locator+16)===1,"ZIP64 locator single disk");
   const at=u64(locator+8);range(at,56,"ZIP64 EOCD");need(u32(at)===0x06064b50&&u64(at+4)===44&&at+56===locator,"complete ZIP64 v1 EOCD without extensible sectors");
   need(u16(at+14)===45&&u32(at+16)===0&&u32(at+20)===0,"supported ZIP64 version and disks");
   const diskCount=u64(at+24);entries=u64(at+32);centralBytes=u64(at+40);centralOffset=u64(at+48);need(diskCount===entries,"whole ZIP64 directory population");
   for(const [actual,wide,sentinel,label]of[[ed.disk_entries,entries,65535,"disk entries"],[ed.entries,entries,65535,"entries"],[ed.central_bytes,centralBytes,4294967295,"central bytes"],[ed.central_offset,centralOffset,4294967295,"central offset"]])need(actual===sentinel||actual===wide,"classic/ZIP64 agreement "+label);
   zip64={offset:at,bytes:56,locator_offset:locator,locator_bytes:20,version_made_by:u16(at+12),version_needed:u16(at+14),entries,central_bytes:centralBytes,central_offset:centralOffset,complete_hex:hex(range(at,76,"whole ZIP64 trailer"))};trail=at;
  }else need(ed.disk_entries===ed.entries&&ed.entries!==65535&&ed.central_bytes!==4294967295&&ed.central_offset!==4294967295,"ordinary complete non-ZIP64 EOCD");
  need(entries<=limits.maximum_entries,"original ZIP directory census bound");
  if(profile.expected_entry_count!==undefined)need(entries===profile.expected_entry_count,"exact source-bound receipt entry census");
  range(centralOffset,centralBytes,"whole central directory");need(centralOffset+centralBytes===trail,"central directory ends exactly at trailer");
  const rows=[],names=new Set(),localOffsets=new Set();let cursor=centralOffset,total=0;
  for(let ordinal=0;ordinal<entries;ordinal++){
   range(cursor,46,"complete central fixed header");need(u32(cursor)===0x02014b50,"central signature at exact ordered offset");
   const versionMade=u16(cursor+4),version=u16(cursor+6),flags=u16(cursor+8),method=u16(cursor+10),time=u16(cursor+12),date=u16(cursor+14),crc=u32(cursor+16),c32=u32(cursor+20),u32size=u32(cursor+24),nl=u16(cursor+28),el=u16(cursor+30),cl=u16(cursor+32),disk=u16(cursor+34),internal=u16(cursor+36),external=u32(cursor+38),o32=u32(cursor+42),len=46+nl+el+cl;
   need(cursor+len<=centralOffset+centralBytes,"whole variable central header before directory EOF");
   need([10,20,45].includes(version)&&[0,3].includes(versionMade>>>8),"supported original producer versions");
   need((flags&~0x080e)===0,"no encryption, patch, masked or reserved flags");
   need(method===0||method===8,"only stored or raw-DEFLATE members");
   need(method===8||!(flags&6),"method-specific compression-option bits");
   need(method!==8||version>=20,"DEFLATE extraction version");
   const nameBytes=range(cursor+46,nl,"central name"),safe=safeName(nameBytes,flags),ex=extras(cursor+46+nl,el,"central extra "+ordinal);
   const wide=zip64Values([{name:"uncompressed",value:u32size,sentinel:4294967295,width:8},{name:"compressed",value:c32,sentinel:4294967295,width:8},{name:"local_offset",value:o32,sentinel:4294967295,width:8},{name:"disk",value:disk,sentinel:65535,width:4}],ex,"central "+ordinal,false),v=wide.values;
   need(v.disk===0,"central entry belongs to one disk");need(!wide.present||version>=45,"central ZIP64 version");
   need(v.uncompressed<=limits.maximum_member_bytes&&v.compressed<=zip.length,"whole declared member bounds");
   total=add(total,v.uncompressed,"expanded total");need(total<=limits.maximum_total_expanded_bytes,"whole ZIP expanded population bound");
   need(!names.has(safe.name)&&!localOffsets.has(v.local_offset),"unique filename and local-header identity");names.add(safe.name);localOffsets.add(v.local_offset);
   const type=(external>>>16)&0xf000;
   need(type===0||type===0x8000||type===0x4000,"no symlink, device, fifo or socket member");
   need(type!==0x4000||safe.directory,"directory attribute and name agree");need(type!==0x8000||!safe.directory,"regular attribute and name agree");
   need(!(external&0x10)||safe.directory,"DOS directory attribute agrees");
   if(safe.directory)need(v.uncompressed===0&&v.compressed===0&&crc===0&&method===0,"empty directory has no hidden payload");
   if(method===0)need(v.compressed===v.uncompressed,"stored member exact length");
   rows.push({ordinal,name:safe.name,directory:safe.directory,name_hex:hex(nameBytes),version_made_by:versionMade,version_needed:version,flags,method,dos_time:time,dos_date:date,crc32:crc,compressed_bytes:v.compressed,uncompressed_bytes:v.uncompressed,internal_attributes:internal,external_attributes:external,central:{offset:cursor,bytes:len,identity:sha(range(cursor,len,"central identity")),extra_fields:ex,comment_hex:hex(range(cursor+46+nl+el,cl,"central comment"))},local_offset:v.local_offset,central_zip64:wide.present,central_zip64_sizes:u32size===4294967295||c32===4294967295});
   cursor+=len;
  }
  need(cursor===centralOffset+centralBytes,"all central records consume exact directory EOF");
  const localOrder=rows.slice().sort((a,b)=>a.local_offset-b.local_offset);let previousEnd=0;
  for(let index=0;index<localOrder.length;index++){
   const row=localOrder[index],at=row.local_offset,next=index+1<localOrder.length?localOrder[index+1].local_offset:centralOffset;
   need(at===previousEnd&&at<centralOffset,"no prefix, gap or overlapping local range");
   range(at,30,"local fixed header");need(u32(at)===0x04034b50,"local signature");
   const version=u16(at+4),flags=u16(at+6),method=u16(at+8),time=u16(at+10),date=u16(at+12),crc=u32(at+14),c32=u32(at+18),u32size=u32(at+22),nl=u16(at+26),el=u16(at+28),headerBytes=30+nl+el,dataAt=at+headerBytes;
   need(dataAt<=next&&version===row.version_needed&&flags===row.flags&&method===row.method&&time===row.dos_time&&date===row.dos_date,"all local/central common fields and header extent");
   need(hex(range(at+30,nl,"local name"))===row.name_hex,"whole original local/central name bytes");
   const ex=extras(at+30+nl,el,"local extra "+row.ordinal),wide=zip64Values([{name:"uncompressed",value:u32size,sentinel:4294967295,width:8},{name:"compressed",value:c32,sentinel:4294967295,width:8}],ex,"local "+row.ordinal,true),v=wide.values;
   need(!wide.present||version>=45,"local ZIP64 version");
   const dataEnd=add(dataAt,row.compressed_bytes,"compressed member interval");need(dataEnd<=next,"compressed interval cannot overlap next local/central header");range(dataAt,row.compressed_bytes,"whole compressed member");
   let descriptor=null;
   if(flags&8){
    need((crc===0||crc===row.crc32)&&(v.uncompressed===0||v.uncompressed===row.uncompressed_bytes)&&(v.compressed===0||v.compressed===row.compressed_bytes),"streaming local placeholder or exact central values");
    const use64=wide.present||row.central_zip64_sizes,plain=use64?20:12,size=next-dataEnd;
    need(size===plain||size===plain+4,"exact descriptor width and continuous endpoint");
    const signed=size===plain+4,p=dataEnd+(signed?4:0);if(signed)need(u32(dataEnd)===0x08074b50,"descriptor signature");
    const dc=u32(p),compressed=use64?u64(p+4):u32(p+4),uncompressed=use64?u64(p+12):u32(p+8);
    need(dc===row.crc32&&compressed===row.compressed_bytes&&uncompressed===row.uncompressed_bytes,"whole descriptor CRC and lengths agree with central");
    descriptor={offset:dataEnd,bytes:size,signature:signed,zip64:use64,crc32:dc,compressed_bytes:compressed,uncompressed_bytes:uncompressed,complete_hex:hex(range(dataEnd,size,"descriptor"))};
   }else need(dataEnd===next&&crc===row.crc32&&v.compressed===row.compressed_bytes&&v.uncompressed===row.uncompressed_bytes,"nonstreamed local values and exact next-record EOF");
   row.local={offset:at,bytes:headerBytes,identity:sha(range(at,headerBytes,"local header identity")),extra_fields:ex,crc32:crc,compressed_size_field:c32,uncompressed_size_field:u32size,zip64:wide.present};
   row.data={offset:dataAt,bytes:row.compressed_bytes,identity:sha(range(dataAt,row.compressed_bytes,"compressed identity"))};
   row.descriptor=descriptor;row.complete_local_range={offset:at,bytes:next-at};
   previousEnd=next;
  }
  need(previousEnd===centralOffset,"all local records exactly cover entire pre-directory region");
  const result={schema:"heptatorch.saved6-receipt-zip.complete-structure.v1",status:"PASS_FIXED_WHOLE_ZIP_STRUCTURE_ONLY",whole:{...profile.whole},limits,entry_count:rows.length,total_uncompressed_bytes:total,regular_files:rows.filter(r=>!r.directory).length,directories:rows.filter(r=>r.directory).length,central:{offset:centralOffset,bytes:centralBytes,identity:sha(range(centralOffset,centralBytes,"complete directory"))},zip64,EOCD:{offset:eocd,bytes:zip.length-eocd,...ed,identity:sha(range(eocd,zip.length-eocd,"whole EOCD"))},entries:rows,complete_local_order:localOrder.map(r=>r.ordinal),all_ranges_contiguous:true,all_original_name_bytes_preserved:true,all_member_bodies_decoded:false,archived_code_executed:false};
  freeze(result);admitted.set(result,zip);return result;
 }
 function member(zip,structure,ordinal){
  need(admitted.get(structure)===zip,"member decode requires this complete admitted immutable structure and same ZIP object");
  need(Number.isSafeInteger(ordinal)&&ordinal>=0&&ordinal<structure.entries.length,"exact existing central ordinal");
  const row=structure.entries[ordinal];need(zip instanceof Uint8Array&&zip.length===structure.whole.bytes,"same whole ZIP byte extent");
  const compressed=zip.subarray(row.data.offset,row.data.offset+row.data.bytes);need(compressed.length===row.data.bytes&&U.digest(compressed)===row.data.identity.sha256,"whole original compressed member unchanged");
  let bytes,bits=null;if(row.method===0)bytes=new Uint8Array(compressed);else{const result=codec.inflateRawDeflate(compressed,row.uncompressed_bytes);bytes=result.bytes;bits=result.consumed_bits;need(result.consumed_bytes===compressed.length,"complete raw-DEFLATE extent");}
  need(bytes.length===row.uncompressed_bytes&&codec.crc32(bytes)===row.crc32,"entire expanded member length and CRC32");
  return{bytes,receipt:{ordinal:row.ordinal,name:row.name,name_hex:row.name_hex,directory:row.directory,method:row.method,flags:row.flags,compressed:row.data.identity,expanded:sha(bytes),crc32:row.crc32,whole_raw_DEFLATE_consumed_bits:bits,whole_raw_DEFLATE_consumed_bytes:row.data.bytes,complete_original_bytes_preserved:true,archived_code_executed:false}};
 }
 return Object.freeze({inspect,member});
}
