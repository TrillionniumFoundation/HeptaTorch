async function replayMain3884ActualInlineReceipt(ready, U, readBlobRawString) {
 "use strict";
 const check=(ok,label)=>{if(!ok)throw Error("main3884 complete actual replay: "+label);};
 const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const fetched=new Map();
 async function read(row) {
  check(row&&/^[a-f0-9]{40}$/.test(row.blob_sha),"immutable Git input locator");
  if(fetched.has(row.blob_sha)){const cached=fetched.get(row.blob_sha);check(same(U.identity(cached),row),"consistent repeated whole input");return cached;}
  const raw=await readBlobRawString(row.blob_sha);
  check(typeof raw==="string"&&same(U.identity(raw),row),"complete raw bytes and SHA "+row.blob_sha);
  fetched.set(row.blob_sha,raw);return raw;
 }
 check(ready.schema==="heptatorch.main3884.actual-inline-recovery-ready.v1","fixed actual ready schema");
 const code=await read(ready.receiver);
 const inputs={};for(const row of ready.complete_original_inputs)inputs[row.key]=await read(row);
 const expectedRaw=await read(ready.complete_actual_result),expected=JSON.parse(expectedRaw);
 check(expected.status==="PASS_COMPLETE_80_ORIGINAL_EXPORTED_REPORT_FILES_TRANSPORT_ONLY"
   &&expected.complete_original_files.length===80&&expected.application_full_reports_received===false,"original bounded transport scope");
 const stored=new Map(expected.complete_part_storage_receipts.map(row=>[row.member,row]));
 check(stored.size===92,"complete92 immutable original streams");
 let calls=0;
 const observed=await new Function("return ("+code+");")()(inputs,U.identity,async(member,raw,pin)=>{
  const row=stored.get(member);
  check(row&&same(row,pin)&&raw===await read(row),"all original bytes equal already preserved actual part");
  calls++;
  return {blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256,whole_readback:true};
 });
 const observedRaw=JSON.stringify(observed,null,2)+"\n";
 check(calls===92&&observedRaw===expectedRaw&&same(U.identity(observedRaw),ready.complete_actual_result),
  "entire independently replayed receiver result equals complete original actual bytes");
 return {schema:"heptatorch.main3884.actual-inline-root-replay.v1",
  status:"PASS_COMPLETE_ORIGINAL80_REPORTS_REPLAY_ONLY",complete_result_identity:U.identity(observedRaw),
  complete_original_files:80,original_streams:92,original_chunks:226,original_bytes:13264051,
  original_checks:observed.check_count,unique_original_blobs_read:fetched.size,
  actual_receipt_executions_repeated:0,read_only_replay:1,
  native_or_Torch_reexecuted:false,complete_archive_received:false,full_application_qualified:false};
}
async function readMain3884ActualReport(ready, path, U, readBlobRawString) {
 "use strict";
 const row=ready.complete_original_reports.find(r=>r.path===path);
 if(!row)throw Error("No received complete original report "+path);
 let raw="",at=0;
 for(let ordinal=0;ordinal<row.parts.length;ordinal++) {
  const part=row.parts[ordinal],piece=await readBlobRawString(part.blob_sha),pin=U.identity(piece);
  if(part.ordinal!==ordinal||part.offset!==at||typeof piece!=="string"||pin.bytes!==part.bytes||pin.sha256!==part.sha256)
   throw Error("Complete original report part mismatch "+path);
  raw+=piece;at+=part.bytes;
 }
 const got=U.identity(raw);
 if(at!==row.bytes||got.bytes!==row.bytes||got.sha256!==row.sha256)throw Error("Complete whole report mismatch "+path);
 return raw;
}
