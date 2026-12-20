async function replayDptr3908ActualSourceSemanticReview(packet, readBlobRawString, options) {
"use strict";
options=options===undefined?{}:options;
const need=(ok,message)=>{if(!ok)throw Error("dptr actual semantic replay: "+message);};
need(packet.schema==="heptatorch.main3908.dptr-inline.actual-source-semantic-replay-input.v1","fixed input schema");
need(typeof readBlobRawString==="function","complete raw Git reader");
const embedded=packet.utilities;
const U=new Function(embedded.identity.raw)();
const UTF8=new Function(embedded.utf8.raw+"\nreturn createStrictUtf8;")()();
const Git=new Function("return ("+embedded.git_identity.raw+");")()(UTF8);
const parse=new Function(embedded.exact_json.raw)();
const pin=x=>({bytes:x.bytes,sha256:x.sha256});
const serial=x=>JSON.stringify(x,null,2)+"\n";
function canonical(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";}
const equal=(a,b)=>canonical(a)===canonical(b);
function verify(raw,p,label) {
 need(typeof raw==="string","whole UTF8 raw string "+label);
 need(Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=packet.limits.maximum_single_input_bytes,"fixed complete input bound "+label);
 need(equal(U.identity(raw),pin(p)),"whole bytes/SHA "+label);
 need(Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"whole Git blob "+label);
 return raw;
}
for(const [name,value]of Object.entries(embedded))verify(value.raw,value.pin,"embedded "+name);
const reads=[];
async function read(p,label) {
 const raw=verify(await readBlobRawString(p.blob_sha,p),p,label);
 reads.push({role:label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 return raw;
}
async function doc(role,keepRaw=false) {
 const p=packet.documents[role];need(p,"fixed document role "+role);
 const raw=await read(p,role),value=parse(raw).value;
 return keepRaw?{value,pin:p,raw}:{value,pin:p};
}
const reviewerRaw=await read(packet.reviewer,"complete semantic reviewer");
const R=new Function(reviewerRaw+"\nreturn createDptr3908ActualSourceSemanticReview;")()(U);
async function equalCompleteResult(raw,expected,label) {
 const whole=expected.whole||pin(expected);
 need(equal(U.identity(raw),whole),"entire computed output identity "+label);
 if(!expected.parts){need(raw===await read(expected,"expected "+label),"entire computed output byte equality "+label);return;}
 const ix=parse(await read(expected.index,"complete output index "+label)).value;
 need(ix.schema==="heptatorch.complete-actual-source-semantic-result-parts.v1"&&ix.encoding==="utf-8"&&ix.maximum_part_bytes===675000&&ix.all_parts_full_remote_readback===true,"whole original output index "+label);
 need(equal(ix.whole,whole)&&equal(ix.parts,expected.parts),"all original output part identities "+label);
 const bytes=UTF8.encode(raw);let at=0;
 for(let i=0;i<expected.parts.length;i++){
  const part=expected.parts[i];
  need(part.ordinal===i&&part.offset===at&&part.bytes>0&&part.bytes<=675000,"ordered bounded complete output part "+label);
  const original=await read(part,"expected "+label+" part "+i);
  need(UTF8.decode(bytes.subarray(at,at+part.bytes))===original,"full original output range equality "+label+" part "+i);
  at+=part.bytes;
 }need(at===bytes.length,"whole complete output covered "+label);
}
async function phase(name) {
 const stage=packet.stages.find(x=>x.name===name);need(stage,"fixed semantic phase "+name);
 let value;
 if(name!=="ranges"){
  const d={};let currentInputBytes=0;
  try{
   for(const role of stage.roles){d[role]=await doc(role,role==="manifest");currentInputBytes+=packet.documents[role].bytes;}
   need(currentInputBytes===stage.maximum_phase_input_bytes,"complete current phase input population "+name);
   value=R[stage.method](d);
  }finally{for(const k of Object.keys(d))delete d[k];}
 }else{
  const roster=await doc("roster"),transport=await doc("transport"),storage=parse(await read(packet.storage_roster,"whole original report storage roster")).value;
  need(equal(roster.value.files,stage.reports),"all original range input rows");
  need(storage.original_report_content_changed===false&&storage.complete_original_files.length===17,"all17 original plaintext storage records");
  const results=[];let totalStorageParts=0;
  for(let ordinal=0;ordinal<roster.value.files.length;ordinal++){
   const original=roster.value.files[ordinal],stored=storage.complete_original_files[ordinal];
   need(stored.path===original.original_path&&equal(stored.identity,pin(original))&&stored.original_whole_git_blob===original.blob_sha,"same original whole/storage report "+ordinal);
   const originalRaw=await read(original,"original range report "+original.original_path);
   let offset=0;
   for(let n=0;n<stored.complete_parts.length;n++){
    const p=stored.complete_parts[n],s=p.storage;
    need(p.index===n&&p.start===offset&&p.end>p.start&&p.end-p.start<=900000&&equal(p.identity,pin(s))&&s.bytes===p.end-p.start,"all contiguous plaintext storage pieces");
    const part=await read(s,"stored original "+original.original_path+" part "+n);
    need(originalRaw.slice(p.start,p.end)===part&&UTF8.encode(originalRaw).length===originalRaw.length,"original ASCII/UTF8 storage slice");
    offset=p.end;totalStorageParts++;
   }need(offset===original.bytes,"whole stored original report");
   let ix=null;
   if(stage.indexes.includes(original.original_path)){
    const row=roster.value.files.find(x=>x.original_path===original.original_path+".parts/index.json");
    need(row,"original producer index role");const raw=await read(row,"original producer sidecar "+row.original_path);ix={value:parse(raw).value,pin:row};
   }
   const tr=transport.value.complete_files.find(x=>x.path===original.original_path);need(tr,"complete original transport row");
   results.push(R.reportRanges({path:original.original_path,raw:originalRaw,original,transport:tr,index:ix}));
  }
  need(totalStorageParts===31&&storage.storage_parts===31,"all31 plaintext storage parts");
  value={schema:"heptatorch.main3908.dptr-inline.complete-original-report-range-semantic-review.v1",
   status:"PASS_COMPLETE17_ORIGINAL_SOURCE_REPORT_RANGES_ONLY",
   checks:results.reduce((n,x)=>n+x.checks,0),complete_reports:results,
   original_report_bytes:16398643,original_transport_parts:31,
   original_producer_sidecar_indexes:3,original_producer_sidecar_parts:14,
   storage_roster:packet.storage_roster,native_executed:false,qualification:"HOLD"};
 }
 need(value.checks===stage.checks,"all original phase checks "+name);
 const raw=serial(value);
 await equalCompleteResult(raw,stage.expected,name);
 return {name,status:value.status,checks:value.checks,whole:U.identity(raw),whole_result_byte_equal:true};
}
async function bindings(completed) {
 for(const [name,p]of Object.entries(packet.producer_sources))await read(p,"complete original source "+name);
 await read(packet.official_whole_log,"complete original job log (no chunk decode)");
 for(const [name,p]of Object.entries(packet.history))await read(p,"complete preserved "+name);
 const summaryCode=await read(packet.summary_generator,"complete summary generator");
 const generate=new Function(summaryCode+"\nreturn summarizeDptr3908ActualSourceSemanticReview;")();
 const rows=completed||packet.stages.map(s=>({name:s.name,status:s.name==="ranges"?"PASS_COMPLETE17_ORIGINAL_SOURCE_REPORT_RANGES_ONLY":"PASS_ACTUAL_CPYTHON_SOURCE_STAGE_ONLY",checks:s.checks,whole:s.expected.whole||pin(s.expected)}));
 const summary=serial(generate(packet,rows,U));
 need(summary===await read(packet.expected_semantic_receipt,"complete original semantic receipt"),"complete semantic summary byte equality");
 const qCode=await read(packet.qualification.generator,"complete qualification generator");
 const qInput=parse(await read(packet.qualification.input,"complete qualification input")).value;
 const tools=new Function(qCode+"\nreturn createDptr3908SourceQualificationTools;")()(U,parse);
 const prepared=tools.prepare(qInput),qRaw=await read(packet.qualification.template,"complete pending qualification");
 need(prepared.raw===qRaw,"complete pending qualification exact byte equality");
 const qb=parse(await read(packet.qualification.bindings,"complete consumer repository bindings")).value;
 need(equal(prepared.required_repository_inputs,qb.required_repository_inputs)&&equal(prepared.source_preflight_manifest,qb.source_preflight_manifest)&&prepared.qualification.publication===null,"all exact pending consumer bindings");
 need(equal(U.identity(summary),pin(packet.expected_semantic_receipt))&&equal(prepared.qualification.complete_semantic_receipt,U.identity(summary)),"whole semantic input of pending qualification");
 need(equal(prepared.qualification.source,packet.source)&&equal(prepared.qualification.Owner_source,packet.Owner_source)&&equal(prepared.qualification.RNG_source,packet.RNG_source),"exact candidate source family");
 return {semantic_receipt:U.identity(summary),pending_qualification:U.identity(qRaw),
  complete_qualification_repository_inputs:Object.keys(prepared.required_repository_inputs).length,
  publication:null,publication_pending:true,complete_stages_replayed_in_this_call:completed!==undefined,
  original_job_log_whole_read:true,compressed_log_redecoded:false,native_image:null};
}
const selected=options.phase===undefined?"all":options.phase;
need(selected==="all"||selected==="bindings"||packet.stages.some(x=>x.name===selected),"explicit fixed phase only");
const completed=[];let assembled=null;
if(selected==="all"){for(const s of packet.stages)completed.push(await phase(s.name));assembled=await bindings(completed);}
else if(selected==="bindings")assembled=await bindings();
else completed.push(await phase(selected));
return {
 schema:"heptatorch.main3908.dptr-inline.actual-source-semantic-replay-receipt.v1",
 status:selected==="all"?"PASS_COMPLETE_FRESH_ACTUAL_SOURCE_SEMANTIC_REPLAY_ONLY":selected==="bindings"?"PASS_COMPLETE_SOURCE_RECEIPT_AND_QUALIFICATION_BINDINGS_REPLAY_ONLY":"PASS_COMPLETE_FIXED_SEMANTIC_PHASE_REPLAY_ONLY",
 phase:selected,complete_stage_results:completed,
 checks_replayed:completed.reduce((n,x)=>n+x.checks,0),
 complete_receipt_bindings:assembled,
 complete_input_reads:reads,input_reads:reads.length,
 unique_blob_reads:new Set(reads.map(x=>x.blob_sha)).size,
 complete_input_read_bytes:reads.reduce((n,x)=>n+x.bytes,0),
 original_transport_redecoded:false,whole_HIA_reexecuted:false,Python_executed:false,native_executed:false,Torch_executed:false,
 source_only:true,native_qualification:"HOLD"
};
}
