async function replaySaved6OriginalCodeMetadataDiagnostic(readBlobRaw,U){
"use strict";
const INPUT={blob:"7b402d45adf772c71350b813d5ce046cdcb0a33e",bytes:4555,sha256:"7b801a1364d44f6cb6f97c9ecff04ab21670ee0343133d44e5cc0390662d379c"},readbacks=[],cache=new Map();
const need=(v,l)=>{if(!v)throw Error("Saved6 diagnostic replay: "+l);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function get(p){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"exact immutable whole input pin");
 let raw=cache.get(p.blob);
 if(raw===undefined){raw=await readBlobRaw(p.blob);need(typeof raw==="string","complete raw Git input");need(same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"whole input identity "+p.blob);cache.set(p.blob,raw);readbacks.push({...p,complete_readback:true});}
 else need(same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),"consistent repeated whole input identity");
 return raw;
}
const fixed=JSON.parse(await get(INPUT));need(fixed.schema==="heptatorch.saved622.original-code-diagnosis.fixed-inputs.v1","exact diagnosis input schema");
async function whole(row){
 if(row.raw){const raw=await get(row.raw);need(same(U.identity(raw),row.whole),"entire exact unparted original");return raw;}
 const manifest=JSON.parse(await get(row.manifest));
 need(manifest.schema==="heptatorch.complete-UTF8-result-parts.v1"&&manifest.logical_file===row.logical_file&&same(manifest.whole,row.whole)&&manifest.part_count===row.part_count&&manifest.parts.length===row.part_count&&manifest.part_bytes_maximum===900000&&manifest.concatenation==="ordered exact UTF-8 bytes, no inserted separators"&&manifest.original_report_content_changed===false,"exact complete original UTF8 manifest");
 let raw="",offset=0;
 for(let i=0;i<manifest.parts.length;i++){const p=manifest.parts[i];need(p.index===i&&p.byte_offset===offset&&p.bytes<=900000&&p.encoding==="UTF-8","whole original contiguous part");raw+=await get(p);offset+=p.bytes;}
 need(offset===row.whole.bytes&&same(U.identity(raw),row.whole),"whole original report concatenation SHA256");return raw;
}
const input={complete_original_reports:{},complete_lossless_parser_source:await get(fixed.complete_lossless_parser),complete_frozen_sources:{}};
for(const [name,row]of Object.entries(fixed.complete_original_reports))input.complete_original_reports[name]=await whole(row);
for(const [name,row]of Object.entries(fixed.complete_frozen_sources))input.complete_frozen_sources[name]=await get(row);
const program=await get(fixed.review_program),result=new Function(program)()(input,U);
return{schema:"heptatorch.saved622.original-code-diagnostic-replay.v1",status:"COMPLETE_PURE_DATA_CODE_METADATA_DIAGNOSIS",complete_result:result,complete_input_readbacks:readbacks,semantic_checker_rerun:false,ZIP_redecoded:false,archived_code_executed:false,Python_executed:false,native_executed:false,refs_written:false};
}
return replaySaved6OriginalCodeMetadataDiagnostic;
