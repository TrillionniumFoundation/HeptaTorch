function reviewObjects(get,B,b64){
 const need=(x,m)=>{if(!x)throw Error(m)},J=s=>JSON.parse(get(s));
 const specs=[{name:"scan3920v1_24",transport:"43b760bab24c06feef458e2b10a59c8b436a096d",object:{bytes:171368,sha256:"70676ebf15d993baea5548b11639152ac29b88cb1e10bed4d5441dbf544195e4"},text:123947}, {name:"scan3920v1_00",transport:"045efd3ede53a44a8c849ef8d6588b9831359313",object:{bytes:365888,sha256:"6e0752c9d63302cfa1e083d09a559ae7de0b82e92fb5960ea4fd2825489990d3"},text:331864}];
 const objects=[];
 for(const s of specs){const t=J(s.transport),b=b64(t.base64||t.data_base64),p=B.pin(b);need(p.bytes===s.object.bytes&&p.sha256===s.object.sha256,"whole original native object "+s.name);const d=new DataView(b.buffer,b.byteOffset,b.byteLength),u16=i=>d.getUint16(i,true),u32=i=>d.getUint32(i,true),u64=i=>{const n=d.getBigUint64(i,true);need(n<=BigInt(Number.MAX_SAFE_INTEGER),"exact native u64 field");return Number(n);};
 need(b[0]===127&&b[1]===69&&b[2]===76&&b[3]===70&&b[4]===2&&b[5]===1&&u16(16)===1&&u16(18)===62,"original x86_64 relocatable ELF");
 const off=u64(40),stride=u16(58),count=u16(60),strings=u16(62);need(stride===64&&off+count*stride<=b.length&&strings<count,"whole section table");const rows=[];
 for(let i=0;i<count;i++){const q=off+i*stride;rows.push({index:i,name_offset:u32(q),type:u32(q+4),flags:u64(q+8),offset:u64(q+24),bytes:u64(q+32),alignment:u64(q+48)});}
 const ns=rows[strings];need(ns.type===3&&ns.offset+ns.bytes<=b.length,"whole section names");const names=b.subarray(ns.offset,ns.offset+ns.bytes);
 for(const r of rows){need(r.name_offset<names.length,"section name bound");let end=r.name_offset;while(end<names.length&&names[end])end++;need(end<names.length,"complete section name");r.name=String.fromCharCode(...names.subarray(r.name_offset,end));if(r.type!==8)need(r.offset+r.bytes<=b.length,"all complete original section bytes");}
 const textBytes=rows.filter(r=>(r.flags&6)===6).reduce((n,r)=>n+r.bytes,0);need(textBytes===s.text,"exact actual executable text size");
 objects.push({name:s.name,transport_git_blob:s.transport,whole_object:p,computed_git_blob_sha:B.gitsha(b),complete_sections:rows,actual_executable_text_bytes:textBytes});
 }
 return {schema:"heptatorch.cp140.root-complete-native-object-readback.v1",status:"PASS",objects,full_native_compiler_reexecuted:false,full64_objects_reviewed:false,new_complete_link_executed:false,fresh65_qualified:false,machine64_qualified:false,source_model_instruction_counts_used_as_speedup:false};
}
