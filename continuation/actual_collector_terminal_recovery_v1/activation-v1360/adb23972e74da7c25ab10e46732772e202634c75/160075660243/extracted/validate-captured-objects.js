"use strict";
function validateCapturedObjects(H,decodeBase64,rows,report){
 let checks=0,totalBytes=0,sections=0;const result=[],seen=new Set(),units=new Map(report.units.map(x=>[x.name,x]));
 function need(x,m){if(!x)throw Error(m);checks++;}
 const hex=x=>Array.from(x,b=>b.toString(16).padStart(2,"0")).join("");
 function u64(a,o){need(o>=0&&o+8<=a.length,"u64 bound");let x=0n;for(let k=7;k>=0;k--)x=x*256n+BigInt(a[o+k]);return x;}
 function u32(a,o){need(o>=0&&o+4<=a.length,"u32 bound");return (a[o]+a[o+1]*256+a[o+2]*65536+a[o+3]*16777216);}
 function span(a,o,n){o=BigInt(o);n=BigInt(n);need(o>=0n&&n>=0n&&o+n<=BigInt(a.length),"complete byte extent");return a.slice(Number(o),Number(o+n));}
 for(const row of rows){
  need(/^cold-a-unit-.+-o$/.test(row.role),"complete cold-a object role");
  const name=row.role.slice(12,-2),unit=units.get(name);need(unit&&!seen.has(name),"exact unique unit");seen.add(name);
  const bytes=decodeBase64(row.base64),id=H.identity(bytes),L=unit.object_layout_observation;
  for(const k of ["blob_sha","bytes","sha256"])need(id[k]===row.identity[k]&&id[k]===row.declared_identity[k],"whole object identity");
  need(id.bytes===unit.object_bytes&&id.sha256===unit.object_sha256,"actual build object binding");
  need(L.status==="OBSERVED_COMPLETE_OBJECT_ELF_LAYOUT"&&L.all_declared_section_headers_observed===true,"complete layout status");
  need(hex(bytes.slice(0,L.header_prefix_hex.length/2))===L.header_prefix_hex,"whole observed ELF header");
  const shoff=u64(bytes,40),shsize=bytes[58]+bytes[59]*256,shnum=bytes[60]+bytes[61]*256,shnames=bytes[62]+bytes[63]*256;
  need(shsize===64&&shnum===L.section_headers.length&&shoff.toString()===L.header.e_shoff,"complete actual section table");
  const N=L.section_headers[shnames],names=span(bytes,N.sh_offset,N.sh_size),strings=[];let allocated=0n;
  for(let i=0;i<shnum;i++){
   const s=L.section_headers[i],o=shoff+64n*BigInt(i),header=span(bytes,o,64);
   need(s.index===i&&s.header_file_offset===o.toString()&&hex(header)===s.header_hex,"all64 exact section header bytes");
   for(const [key,at] of [["sh_name",0],["sh_type",4],["sh_link",40],["sh_info",44]])need(u32(header,at)===s[key],"section32 "+key);
   for(const [key,at] of [["sh_flags",8],["sh_addr",16],["sh_offset",24],["sh_size",32],["sh_addralign",48],["sh_entsize",56]])need(u64(header,at).toString()===s[key],"section64 "+key);
   need(s.sh_name<names.length,"section-name index");let end=s.sh_name;while(end<names.length&&names[end]!==0)end++;
   need(end<names.length&&hex(names.slice(s.sh_name,end))===s.name_hex,"complete terminated section name");
   const flags=BigInt(s.sh_flags);need(s.allocated===((flags&2n)!==0n)&&s.writable===((flags&1n)!==0n)&&s.executable===((flags&4n)!==0n)&&s.NOBITS===(s.sh_type===8),"all section flag meanings");
   const body=s.NOBITS?new Uint8Array():span(bytes,s.sh_offset,s.sh_size);
   need(body.length===s.file_bytes&&H.identity(body).sha256===s.file_payload_sha256,"whole observed section payload hash");
   if(s.allocated)allocated+=BigInt(s.sh_size);
   if(s.sh_type===2){const t=L.section_headers[s.sh_link];need(t&&t.sh_type===3,"exact symtab linked strtab");const b=span(bytes,t.sh_offset,t.sh_size);need(b.length>0&&b[0]===0,"actual f1.b91 leading string-table zero");strings.push({symtab_index:i,strtab_index:s.sh_link,bytes:b.length,first_byte:b[0],sha256:H.identity(b).sha256});}
   sections++;
  }
  for(const key of ["canonical_metadata","canonical_stack"]){const c=L[key],b=span(bytes,c.offset,c.bytes);need(H.identity(b).sha256===c.payload_sha256,"complete canonical payload "+key);need(hex(b.slice(0,c.header_hex.length/2))===c.header_hex,"complete canonical header "+key);}
  result.push({name,role:row.role,identity:id,section_count:shnum,allocated_bytes:allocated.toString(),symbol_string_tables:strings});totalBytes+=bytes.length;
 }
 return {schema:"heptatorch.actual-observer.complete-object-body-crosscheck.v1",status:"COMPLETE_CAPTURED_BODIES_MATCH_OBSERVED_LAYOUTS",checks,whole_object_count:result.length,whole_object_bytes:totalBytes,section_headers:sections,objects:result,not_whole_read:report.units.filter(u=>!seen.has(u.name)).map(u=>({name:u.name,bytes:u.object_bytes,sha256:u.object_sha256})),all64_raw_objects_read:result.length===report.units.length,limitations:["Only complete captured binary bodies are decoded and checked.","INDEX-only object bytes are not treated as read.","No linker or runtime is executed by this readback."]};
}