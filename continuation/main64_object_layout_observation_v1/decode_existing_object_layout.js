
function decodeActualObjectLayout(raw, H) {
 const require = (yes, message) => {if (!yes) throw Error(message);};
 const hex = bytes => Array.from(bytes, v=>v.toString(16).padStart(2,"0")).join("");
 const decimal = n => n.toString(10);
 require(raw instanceof Uint8Array && raw.length >= 64,"complete raw ELF bytes");
 const v=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
 const u16=o=>v.getUint16(o,true),u32=o=>v.getUint32(o,true),u64=o=>v.getBigUint64(o,true);
 const bounded=n=>{require(n>=0n&&n<=BigInt(raw.length),"bounded file offset");return Number(n);};
 const bytesAt=(at,size)=>{require(at>=0n&&size>=0n&&at<=BigInt(raw.length)&&size<=BigInt(raw.length)-at,"complete file section extent");return raw.slice(bounded(at),bounded(at+size));};
 require(hex(raw.slice(0,6))==="7f454c460201"&&u16(16)===1&&u16(18)===62,"ELF64 little-endian x86-64 relocatable");
 const table=u64(40),count=u16(60),namesIndex=u16(62);
 require(u16(52)===64&&u16(58)===64&&count>0&&namesIndex<count,"ordinary complete ELF section header table");
 bytesAt(table,BigInt(count)*64n);
 const sections=[];
 for(let i=0;i<count;i++){
  const at=bounded(table+BigInt(i)*64n);
  sections.push({at,nameAt:u32(at),type:u32(at+4),flags:u64(at+8),addr:u64(at+16),offset:u64(at+24),size:u64(at+32),link:u32(at+40),info:u32(at+44),align:u64(at+48),entsize:u64(at+56)});
 }
 require(sections[namesIndex].type===3,"complete STRTAB section names");
 const names=bytesAt(sections[namesIndex].offset,sections[namesIndex].size);
 const records=[];
 for(let i=0;i<count;i++){
  const s=sections[i];require(s.nameAt<names.length,"section name offset");
  let end=s.nameAt;while(end<names.length&&names[end]!==0)end++;require(end<names.length,"section name terminator");
  const nb=names.slice(s.nameAt,end),label=Array.from(nb,b=>b<128?String.fromCharCode(b):"\\x"+b.toString(16).padStart(2,"0")).join("");
  const payload=s.type===8?new Uint8Array(0):bytesAt(s.offset,s.size);
  records.push({
   index:i,header_file_offset:String(s.at),header_hex:hex(raw.slice(s.at,s.at+64)),
   name_ascii_escaped:label,name_hex:hex(nb),sh_name:s.nameAt,sh_type:s.type,
   sh_flags:decimal(s.flags),sh_addr:decimal(s.addr),sh_offset:decimal(s.offset),sh_size:decimal(s.size),
   sh_link:s.link,sh_info:s.info,sh_addralign:decimal(s.align),sh_entsize:decimal(s.entsize),
   allocated:(s.flags&2n)!==0n,writable:(s.flags&1n)!==0n,executable:(s.flags&4n)!==0n,
   NOBITS:s.type===8,file_bytes:payload.length,file_payload_sha256:s.type===8?null:H.identity(payload).sha256
  });
 }
 function canonical(name){
  const found=records.filter(r=>r.name_ascii_escaped===name);
  require(found.length===1&&!found[0].NOBITS,"unique file-backed canonical section "+name);
  const r=found[0],payload=bytesAt(BigInt(r.sh_offset),BigInt(r.sh_size));
  require(payload.length>=64,"complete canonical header");
  const w=new DataView(payload.buffer,payload.byteOffset,payload.byteLength),words=Array.from({length:8},(_,i)=>w.getBigUint64(i*8,true));
  return {value:{section_index:r.index,name,offset:r.sh_offset,bytes:r.sh_size,payload_sha256:H.identity(payload).sha256,header_hex:hex(payload.slice(0,64)),header_words_u64:words.map(decimal)},words};
 }
 const metadata=canonical(".hia.interface"),stack=canonical(".hia.stack"),mw=metadata.words,sw=stack.words;
 const matrix=sw[2]*((sw[2]+7n)/8n),expected=64n+64n*sw[2]+((matrix+7n)/8n)*8n;
 Object.assign(metadata.value,{interfaces:decimal(mw[2]),functions:decimal(mw[3]),exports:decimal(mw[4]),imports:decimal(mw[5]),canonical_bytes_from_observed_header:decimal(64n+256n*mw[2]),canonical_length_matches:BigInt(metadata.value.bytes)===64n+256n*mw[2]});
 Object.assign(stack.value,{functions:decimal(sw[2]),row_bytes:decimal(sw[5]),canonical_row_bytes:decimal((sw[2]+7n)/8n),canonical_bytes_from_observed_header:decimal(expected),canonical_length_matches:BigInt(stack.value.bytes)===expected,canonical_row_width_matches:sw[5]===(sw[2]+7n)/8n});
 return {
  schema:"heptatorch.existing-whole-object-elf-layout.v1",
  observed_by:"hosted JavaScript complete-byte decoder; Python candidate not executed",
  object:H.identity(raw),ELF_u64_fields_are_decimal_strings:true,
  header_prefix_hex:hex(raw.slice(0,64)),
  header:{ident_hex:hex(raw.slice(0,16)),e_type:u16(16),e_machine:u16(18),e_version:u32(20),e_entry:decimal(u64(24)),e_phoff:decimal(u64(32)),e_shoff:decimal(table),e_flags:u32(48),e_ehsize:u16(52),e_phentsize:u16(54),e_phnum:u16(56),e_shentsize:u16(58),e_shnum:count,e_shstrndx:namesIndex},
  section_headers:records,allocated_sections:records.filter(r=>r.allocated),
  all_declared_section_headers_observed:records.length===count,
  allocated_section_count:records.filter(r=>r.allocated).length,
  section_headers_end_offset:decimal(table+BigInt(count)*64n),
  section_table_ends_at_object_end:table+BigInt(count)*64n===BigInt(raw.length),
  canonical_metadata:metadata.value,canonical_stack:stack.value,
  linker_rejection_classified:false,native_image_size_inferred:false
 };
}
function decodeCanonicalBase64(s) {
 if(typeof s!=="string"||s.length%4!==0||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("canonical whole-object base64");
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let q=0;
 for(let i=0;i<s.length;i+=4){
  const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]),n=(a<<18)|(b<<12)|(c<<6)|d;
  if(q<out.length)out[q++]=(n>>>16)&255;if(q<out.length)out[q++]=(n>>>8)&255;if(q<out.length)out[q++]=n&255;
  if(i===s.length-4&&!(pad===0||(pad===1?(d===0&&(c&3)===0):(c===0&&d===0&&(b&15)===0))))throw Error("canonical base64 final padding");
 }
 return out;
}
