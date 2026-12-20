async function reviewDptrMetadataDurableIO(input) {
 "use strict";
 const U=new Function(input.identity)(),G=new Function(input.git+";return gitBlobSha;")(),git=raw=>G(raw,U);
 const UTF8=new Function(input.utf8+";return createStrictUtf8;")()(),parse=new Function(input.json)();
 const S=new Function(input.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
 const C=new Function(input.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const Adapter=new Function(input.adapter+";return createDptrMetadataDurableIO;")(),Base=new Function(input.base_io+";return createMain3908FiniteGithubIO;")();
 const fixture=new Function(input.fixture+";return createDptrMetadataNonNativeFixture;")();
 const checks=[],diagnostics=[],cases=[],need=(v,m)=>{if(!v)throw Error("NON_NATIVE dptr IO: "+m);checks.push(m);};
 const same=(a,b)=>S.canonical(a)===S.canonical(b),clone=v=>C.unpack(C.pack(v));
 const fake=(name,options)=>fixture(name,U,git,C,S,Adapter,Base,options);
 async function admit(f){await f.io.admit();await f.io.readBlobRaw(f.config.frozen_log);}
 async function reject(fn,label){
  let e;try{await fn();}catch(error){e=error;}need(!!e,label+" rejected");
  diagnostics.push({scenario:label,complete_error:{name:e.name,message:e.message,stack:e.stack||null},complete_tool_response:e.complete_tool_response??null,complete_detail:e.detail??null});
  return e;
 }
 function addRaw(f,path,bytes,kind="complete-original-inventory",extra={}){
  const entry={path,kind,bytes:bytes.length,identity:U.identity(bytes),...extra};f.config.publication_plan.push(entry);return entry;
 }
 async function persist(f,path,bytes,details){
  const identity=U.identity(bytes);f.io.capture({kind:"complete-original-bytes-before-publication",path,identity,complete_bytes:bytes.slice(),complete_details:clone(details)});
  const p=await f.io.publishOriginal(path,bytes,clone(details));f.io.capture({kind:"complete-original-publication-return",path,identity,complete_response:p});
  const raw=await f.io.readPublished(p);f.io.capture({kind:"complete-original-readback-return",path,identity,complete_response:raw});
  need(same(U.identity(raw),identity),"entire fake binary readback "+path);
  return {path,identity,complete_publication:p,full_remote_byte_readback_verified:true};
 }
 function filePlan(f,ordinal,path,parts){
  let start=0;const saved=[];
  for(const[index,bytes]of parts.entries()){
   const storage="parts/"+String(ordinal).padStart(5,"0")+"/"+String(index).padStart(4,"0")+".bin";
   const part={index,start,end:start+bytes.length,member:"NON_NATIVE/"+path+"/"+index,role:"NON_NATIVE",raw_identity:U.identity(bytes),encoded_characters:4*Math.ceil(bytes.length/3),chunk_count:1};
   addRaw(f,storage,bytes,"complete-original-raw-part",{file_ordinal:ordinal,file_path:path,part});saved.push({index,start,end:part.end,identity:part.raw_identity,storage_path:storage});start=part.end;
  }
  f.config.publication_plan.push({path,kind:"complete-original-file",bytes:start,identity:parts.length===1?U.identity(parts[0]):null,file_ordinal:ordinal,parts:saved});
 }
 async function file(f,ordinal,path,parts,wrongOffset=false){
  const saved=[],whole=new Uint8Array(parts.reduce((n,p)=>n+p.length,0));let offset=0;
  for(let index=0;index<parts.length;index++){
   const bytes=parts[index],p=f.config.publication_plan.find(r=>r.kind==="complete-original-raw-part"&&r.file_ordinal===ordinal&&r.part.index===index);
   const receipt=await persist(f,p.path,bytes,{kind:p.kind,file_ordinal:ordinal,file_path:path,part:p.part,transport:{NON_NATIVE:true}});
   saved.push({file_ordinal:ordinal,file_path:path,index,start:wrongOffset&&index===0?offset+1:offset,end:offset+bytes.length,identity:U.identity(bytes),receipt});
   whole.set(bytes,offset);offset+=bytes.length;
  }
  return persist(f,path,whole,{kind:"complete-original-file",original_inventory_file:{ordinal,path,complete_identity:U.identity(whole)},complete_transport_parts:parts.map(()=>({NON_NATIVE:true})),complete_saved_parts:saved});
 }
 for(const [bytes,b64]of [[[],""],[[0],"AA=="],[[0,255],"AP8="],[[0,1,255],"AAH/"]]){
  const data=Uint8Array.from(bytes);need(C.encodeBase64(data)===b64,"binary"+bytes.length+" canonical base64");need(same(U.identity(C.decodeBase64(b64)),U.identity(data)),"binary"+bytes.length+" complete decode");
 }
 for(const bad of ["A","AAAA=","AB==","AAF=","AA=A","AA==\n"])await reject(()=>C.decodeBase64(bad),"noncanonical base64 "+JSON.stringify(bad));
 const value={bytes:new Uint8Array([0,255,1]),nested:[new Uint8Array(0),{physical:{st_ctime_ns:{exact_integer:"1797685553986579978"}},decimal:{exact_decimal:"1.0000000000000001e-30"},original_raw:'{"st_ctime_ns":1797685553986579978}'}],large:1797685553986579978n,negative_zero:-0,absent:undefined};
 const back=C.parse(C.render(C.pack(value)));
 need(back.bytes instanceof Uint8Array&&back.bytes[1]===255&&back.nested[0].length===0,"nested binary paths roundtrip");
 need(back.nested[1].physical.st_ctime_ns.exact_integer==="1797685553986579978"&&back.nested[1].original_raw===value.nested[1].original_raw,"all unsafe integer lexemes and raw JSON preserved");
 need(back.nested[1].decimal.exact_decimal==="1.0000000000000001e-30"&&back.large===value.large&&Object.is(back.negative_zero,-0)&&Object.hasOwn(back,"absent")&&back.absent===undefined,"exact decimal and typed scalar capture");
 await reject(()=>C.pack({physical:1797685553986579978}),"unsafe direct Number capture");
 const f=fake("binary0123"),inv=new Uint8Array([7]),binary=[new Uint8Array(0),new Uint8Array([0]),new Uint8Array([0,255]),new Uint8Array([0,1,255])];
 addRaw(f,"complete-inventory.json",inv);for(let i=0;i<4;i++)filePlan(f,i,"binary-"+i+".bin",[binary[i]]);
 await admit(f);await persist(f,"complete-inventory.json",inv,{kind:"complete-original-inventory",transport:{NON_NATIVE:true}});
 for(let i=0;i<4;i++){const p=await file(f,i,"binary-"+i+".bin",[binary[i]]),index=S.parse(f.blobs.get(p.complete_publication.index.blob_sha),"fake complete index").value;need(index.storage.kind==="complete-saved-original-parts"&&index.storage.large_whole_blob_created===false,"binary"+i+" wholefile reuses saved part");}
 need(f.io.snapshot().next_original_publication===9&&f.io.snapshot().original_log_read_attempts===1,"complete ordered9 publications and one fake textual read");
 const captured=await f.io.persistCaptured();need(captured.record_count===27,"all27 full capture records saved");
 for(const row of captured.complete_records){const raw=row.parts.map(p=>f.blobs.get(p.blob_sha)).join("");need(same(U.identity(raw),row.identity),"whole captured record "+row.ordinal);C.parse(raw);}
 const release=f.io.releaseCapturedCopies(captured);
 need(release.released_record_count===27&&f.io.snapshot().resident_complete_capture_records===0,"release duplicate bodies only after27 complete immutable records");
 for(const row of captured.complete_records){
  const value=f.io.captureValue(row.key),stored=value.complete_remote_storage;
  need(value.complete_capture_raw===null&&stored.all_parts_whole_remote_readback_verified&&same(U.identity(stored.complete_parts.map(p=>f.blobs.get(p.blob_sha)).join("")),row.identity),"released complete capture remains recoverable "+row.ordinal);
 }
 need(f.io.snapshot().complete_released_capture_references.length===27,"all released captures retain complete storage backpointers");
 cases.push({name:"binary0123",publication_calls:9,captures:27,complete_operations:f.operations});
 const large=fake("maximum-four-parts"),chunks=[];
 for(const n of [675000,675000,675000,662657]){const b=new Uint8Array(n);for(let i=0;i<n;i++)b[i]=(i*31+7)&255;chunks.push(b);}
 addRaw(large,"complete-inventory.json",inv);filePlan(large,0,"NON_NATIVE-2687657.bin",chunks);
 await admit(large);await persist(large,"complete-inventory.json",inv,{kind:"complete-original-inventory",transport:{NON_NATIVE:true}});
 const big=await file(large,0,"NON_NATIVE-2687657.bin",chunks),bigIndex=S.parse(large.blobs.get(big.complete_publication.index.blob_sha),"large fake index").value;
 need(big.identity.bytes===2687657&&bigIndex.storage.parts.length===4&&bigIndex.storage.parts[3].end===2687657,"fixed maximum four-part wholefile and total EOF");
 need(large.operations.filter(r=>r.operation==="CREATE").every(r=>r.bytes<=1048576),"every actual fake Git object stays within1MiB");
 need(large.io.snapshot().total_captured_binary_bytes===10750630,"maximum four-part capture accounting includes exact binary originals twice");
 cases.push({name:"maximum-four-parts",whole:big.identity,parts:4,complete_operations:large.operations});
 for(const mode of ["found","not-found"]){
  const x=fake("unknown-"+mode,{unknownCreate:mode}),data=new Uint8Array([1,2]);addRaw(x,"complete-inventory.json",data);await admit(x);
  await reject(()=>x.io.publishOriginal("complete-inventory.json",data,{kind:"complete-original-inventory"}),"unknown create "+mode);
  const audit=x.io.snapshot(),creates=x.operations.filter(p=>p.operation==="CREATE"),tail=x.operations.slice(x.operations.findIndex(p=>p.operation==="CREATE")+1);
  need(creates.length===1&&tail.length===1&&tail[0].operation==="GET"&&tail[0].sha===creates[0].sha,"unknown "+mode+" one exact read-only probe");
  need(audit.stopped&&audit.complete_base_IO.quarantined&&audit.complete_base_IO.unknown_creates.length===1,"unknown "+mode+" strict stop even if object found");
  const response=audit.complete_base_IO.unknown_creates[0].complete_tool_response;
  need(response.structuredContent.error_data.original_nested.complete_message==="the entire original fake failure response"&&response.content[0].text==="NON_NATIVE unknown create complete body","unknown "+mode+" complete error response retained");
  const count=x.operations.length;await reject(()=>x.io.publishOriginal("complete-inventory.json",data,{kind:"complete-original-inventory"}),"no unknown retry "+mode);need(x.operations.length===count,"unknown "+mode+" zero subsequent IO");
  cases.push({name:"unknown-"+mode,complete_operations:x.operations,complete_failed_response:response});
 }
 const old=fake("old-start",{oldGuard:true});await reject(()=>old.io.admit(),"old durable guard");
 need(old.operations.length===0&&C.unpack(old.memory.get(old.config.namespace+":actual-guard")).status==="OLD_NON_NATIVE_START_MUST_BE_RETAINED","old guard unchanged and no IO");
 const early=fake("early-log");await reject(()=>early.io.readBlobRaw(early.config.frozen_log),"log before START");need(early.operations.length===0,"early log no Git read");
 const wrong=fake("wrong-hash"),data=new Uint8Array([2]);addRaw(wrong,"complete-inventory.json",data);wrong.config.publication_plan[0].identity=U.identity(new Uint8Array([3]));await admit(wrong);await reject(()=>wrong.io.publishOriginal("complete-inventory.json",data,{kind:"complete-original-inventory"}),"wrong raw SHA");need(!wrong.operations.some(r=>r.operation==="CREATE"),"wrong SHA before create");
 const offset=fake("wrong-offset");addRaw(offset,"complete-inventory.json",inv);filePlan(offset,0,"offset.bin",[data]);await admit(offset);await persist(offset,"complete-inventory.json",inv,{kind:"complete-original-inventory",transport:{NON_NATIVE:true}});
 await reject(()=>file(offset,0,"offset.bin",[data],true),"wrong wholefile part offset");need(offset.io.snapshot().next_original_publication===2,"bad wholefile does not publish an index or advance cursor");
 const cap=fake("capture-failure",{captureThrow:true});await reject(()=>cap.io.capture({kind:"NON_NATIVE_BINARY",complete_bytes:new Uint8Array([0,1,2])}),"synchronous capture failure");
 const capState=cap.io.snapshot(),pending=C.unpack(capState.complete_state_write_failures[0].complete_pending_value);
 need(capState.stopped&&cap.operations.length===0&&pending.complete_bytes instanceof Uint8Array&&pending.complete_bytes[2]===2,"capture failure retains complete reversible bytes before zero IO");
 for(const mode of ["response","throw"]){
  const f=fake("primary-secondary-"+mode,{failFrozenRead:mode,secondaryCaptureThrow:true});
  await f.io.admit();await reject(()=>f.io.readBlobRaw(f.config.frozen_log),"primary IO plus secondary capture "+mode);
  const s=f.io.snapshot(),p=s.complete_primary_IO_failure;
  need(!!p&&s.complete_state_write_failures.length>0,"first IO and secondary capture separately retained "+mode);
  const original=C.unpack(p.complete_reversible_original_IO_value);
  if(mode==="response")need(original.complete_response.structuredContent.error_code==="NON_NATIVE_PRIMARY_READ_FAILURE"&&original.complete_response.structuredContent.error_data.all_original_fields[4].value==="retained","complete original failed response precedes throwing capture");
  else {const thrown=s.complete_original_tool_throw_evidence[0];need(Array.isArray(original)&&original.at(-1).complete_exception.name==="DptrRecordedToolThrow"&&thrown.complete_original_throw.kind==="Error"&&thrown.complete_original_throw.complete_error.message==="NON_NATIVE_PRIMARY_READ_EXCEPTION"&&thrown.complete_original_throw.complete_error.complete_stack==="NON_NATIVE_PRIMARY_READ_EXCEPTION_STACK","original thrown read exception and full stack precede throwing capture");}
  need(s.complete_state_write_failures.some(r=>r.complete_error?.message==="NON_NATIVE_SECONDARY_STATE_FAILURE"),"complete secondary capture exception remains distinct "+mode);
  need(s.stopped&&s.secondary_capture_errors_do_not_replace_original_IO_evidence,"primary IO evidence not overwritten "+mode);
  cases.push({name:"primary-secondary-"+mode,complete_primary_IO_failure:p,complete_state_write_failures:s.complete_state_write_failures,complete_operations:f.operations});
 }
 return {summary:{schema:"heptatorch.main3908.dptr-inline.durable-IO-non-native-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_IO_CONTROLS",complete_checks:checks,check_count:checks.length,complete_cases:cases,all_real_Git_tools_used:false,actual_START_created:false,original_log_read:false,original_metadata_decoder_called:false,native_executed:false,Torch_executed:false,refs_changed:false},complete_failure_diagnostics:diagnostics};
}