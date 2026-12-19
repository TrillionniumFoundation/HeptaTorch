function reviewReceiptZipBoundedFixtures(I,U) {
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const UTF8=new Function(I.utf8+"\nreturn createStrictUtf8;")()(),codec=new Function("return ("+I.codec+");")()(),reader=new Function("return ("+I.reader+");")()(codec,UTF8,U),F=new Function("return ("+I.fixtures+");")()(UTF8);
 const same=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]),identity=b=>({bytes:b.length,sha256:U.digest(b)}),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const limits={maximum_entries:8,maximum_member_bytes:1024,maximum_total_expanded_bytes:2048,allow_directory_entries:false,allowed_opaque_extra_ids:[]};
 const profile=(bytes,count)=>({whole:identity(bytes),expected_entry_count:count,limits});
 const positive=[],negative=[],originalZlib=[];
 need(codec.crc32(UTF8.encode("123456789"))===0xcbf43926&&F.crc(UTF8.encode("123456789"))===0xcbf43926,"independent CRC32 standard bounded check vector");
 for(const [name,text,kind]of[["raw-stored","abc","stored"],["raw-fixed","abcXYZ","fixed"],["raw-overlap","AAAAAAAAA","overlap"],["raw-empty","","stored"],["raw-final-padding","A","padding"]]){
  const bytes=UTF8.encode(text),raw=kind==="stored"?F.rawStored(bytes):F.rawFixed(bytes,kind==="overlap");if(kind==="padding")raw[raw.length-1]|=0xfc;
  const decoded=codec.inflateRawDeflate(raw,bytes.length),wrapped=F.zlib(raw,bytes),old=codec.inflateZlib(wrapped,bytes.length);
  need(same(decoded.bytes,bytes)&&same(old,bytes),"whole original-zlib and new raw bytes "+name);
  need(decoded.consumed_bytes===raw.length&&Math.ceil(decoded.consumed_bits/8)===raw.length,"raw final block through exact EOF "+name);
  need(codec.crc32(decoded.bytes)===F.crc(bytes),"independent CRC over all raw output "+name);
  originalZlib.push({name,raw_hex:hex(raw),wrapped_hex:hex(wrapped),expected_hex:hex(bytes),raw:identity(raw),expanded:identity(bytes),consumed_bits:decoded.consumed_bits,old_zlib_equal:true});
 }
 const specs=[
  {name:"empty-complete-ZIP",entries:[]},
  {name:"stored-two-files-reversed-central",entries:[{name:"a.json",text:'{"value":1}\n'},{name:"b.json",text:""}],options:{reverseCentral:true}},
  {name:"UTF8-fixed-literals",entries:[{name:"报告.json",text:'{"name":"raw"}\n',method:8,utf8:true}]},
  {name:"empty-stored-deflate-block",entries:[{name:"empty.json",text:"",method:8,stored:true}]},
  {name:"signed-stream-descriptor-fixed-overlap",entries:[{name:"fixed.txt",text:"AAAAAAAAA",method:8,descriptor:true,signed:true,repeatA:true}]},
  {name:"unsigned-stream-descriptor-stored",entries:[{name:"stored.txt",text:"abc",method:0,descriptor:true,signed:false}]},
  {name:"ZIP64-signed-data-descriptor",entries:[{name:"wide.json",text:"{}",method:8,zip64:true,descriptor:true,signed:true}]},
  {name:"ZIP64-unsigned-data-descriptor",entries:[{name:"wide-stored.txt",text:"x",method:0,zip64:true,descriptor:true,signed:false}]}
 ];
 for(const s of specs){
  const made=F.make(s.entries,s.options),structure=reader.inspect(made.bytes,profile(made.bytes,made.records.length));
  need(structure.entry_count===made.records.length&&structure.central.offset===made.central_offset&&structure.central.bytes===made.central_bytes,"whole expected directory census/extent "+s.name);
  need(JSON.stringify(structure.entries.map(r=>r.name))===JSON.stringify(made.central_order),"original central record order "+s.name);
  need((structure.zip64!==null)===made.zip64&&structure.all_ranges_contiguous===true,"complete ZIP64/contiguous coverage "+s.name);
  const members=[];
  for(const row of structure.entries){
   const expected=made.records.find(v=>v.name===row.name),got=reader.member(made.bytes,structure,row.ordinal);
   need(expected.local_offset===row.local.offset&&expected.local_bytes===row.local.bytes&&expected.data_offset===row.data.offset,"whole local/header/data coordinates "+s.name+"/"+row.name);
   need(row.compressed_bytes===expected.compressed_bytes&&row.uncompressed_bytes===expected.expanded_bytes&&row.method===expected.method&&row.flags===expected.flags&&row.crc32===expected.CRC32,"all expected method/flag/length/CRC fields "+s.name+"/"+row.name);
   need(same(got.bytes,Uint8Array.from(expected.body))&&got.receipt.expanded.sha256===U.digest(Uint8Array.from(expected.body)),"entire member byte equality and SHA "+s.name+"/"+row.name);
   need((row.descriptor?.bytes||0)===expected.descriptor_bytes,"whole optional descriptor extent "+s.name+"/"+row.name);
   members.push(got.receipt);
  }
  positive.push({name:s.name,complete_zip_hex:hex(made.bytes),whole:identity(made.bytes),complete_structure:structure,complete_members:members});
 }
 function reject(name,fn,part){let caught=null;try{fn();}catch(e){caught=String(e);}need(caught!==null&&caught.includes(part),"exact bounded refusal "+name);negative.push({name,status:"REJECTED",error:caught,expected_error_fragment:part,actual_archive_mutated:false});}
 const one=F.make([{name:"x.txt",text:"abc"}]);
 reject("whole ZIP digest",()=>reader.inspect(one.bytes,{...profile(one.bytes,1),whole:{bytes:one.bytes.length,sha256:"0".repeat(64)}}),"entire fixed original ZIP");
 const badCRC=one.bytes.slice();badCRC[one.records[0].data_offset]^=1;
 reject("complete expanded CRC32",()=>{const s=reader.inspect(badCRC,profile(badCRC,1));reader.member(badCRC,s,0);},"entire expanded member length and CRC32");
 const trailing=F.concat([one.bytes,Uint8Array.of(0)]);
 reject("whole archive trailing byte",()=>reader.inspect(trailing,profile(trailing,1)),"unique complete EOCD");
 const rawExtra=F.concat([F.rawFixed(UTF8.encode("abc")),Uint8Array.of(0)]);
 reject("whole raw DEFLATE trailing byte",()=>codec.inflateRawDeflate(rawExtra,3),"whole raw deflate extent");
 const duplicate=F.make([{name:"x.txt",text:"a"},{name:"x.txt",text:"b"}]);
 reject("duplicate original member path",()=>reader.inspect(duplicate.bytes,profile(duplicate.bytes,2)),"unique filename and local-header identity");
 const path=F.make([{name:"folder/../x.txt",text:"a"}]);
 reject("noncanonical relative path",()=>reader.inspect(path.bytes,profile(path.bytes,1)),"canonical relative original path");
 const descriptor=F.make([{name:"dd.txt",text:"abc",method:8,descriptor:true,signed:true}]);descriptor.bytes[descriptor.records[0].descriptor_offset+8]^=1;
 reject("descriptor exact compressed length",()=>reader.inspect(descriptor.bytes,profile(descriptor.bytes,1)),"whole descriptor CRC and lengths");
 reject("declared member resource bound",()=>reader.inspect(one.bytes,{...profile(one.bytes,1),limits:{...limits,maximum_member_bytes:2}}),"whole declared member bounds");
 const two=F.make([{name:"first",text:"x"},{name:"second",text:"y"}]);two.bytes.set(F.le(0,4),two.records[1].central_offset+42);
 reject("duplicate overlapping local header reference",()=>reader.inspect(two.bytes,profile(two.bytes,2)),"unique filename and local-header identity");
 return{schema:"heptatorch.saved6-receipt-zip.bounded-format-controls.v1",status:"PASS_BOUNDED_FORMAT_FIXTURES_ONLY",checks:checks.length,complete_checks:checks,complete_positive_fixtures:positive,complete_original_zlib_raw_comparisons:originalZlib,complete_negative_controls:negative,source_pins:{codec:U.identity(I.codec),reader:U.identity(I.reader),fixtures:U.identity(I.fixtures),utf8:U.identity(I.utf8)},maximum_fixture_zip_bytes:Math.max(...positive.map(x=>x.whole.bytes)),actual_receipt_ZIP_received:false,actual_receipt_member_bodies_decoded:false,dynamic_Huffman_new_control_executed:false,original_dynamic_Huffman_algorithm_preserved:true,Python_executed:false,archived_code_executed:false,native_executed:false,qualification:"HOLD"};
}