async function replayActual3908SourceQualification(ready,readBlobRawString,U){
 const need=(x,m)=>{if(!x)throw Error("3908 source receipt replay: "+m);},cache=new Map(),readback=[];let fetchedBytes=0;
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pinOf=p=>({bytes:p.bytes,sha256:p.sha256});
 async function get(pin,label){need(pin&&/^[a-f0-9]{40}$/.test(pin.blob)&&Number.isInteger(pin.bytes)&&pin.bytes>0&&pin.bytes<=8388608&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete bounded immutable pin "+label);
   if(cache.has(pin.blob)){const row=cache.get(pin.blob);need(same(row.identity,pinOf(pin)),"one identity per immutable blob "+label);return row.raw;}
   const raw=await readBlobRawString(pin.blob);need(typeof raw==="string","entire raw string "+label);const identity=U.identity(raw);need(same(identity,pinOf(pin)),"whole identity "+label);
   fetchedBytes+=identity.bytes;need(fetchedBytes<=33554432,"fixed replay aggregate raw input budget");cache.set(pin.blob,{raw,identity});readback.push({blob:pin.blob,...identity});return raw;
 }
 need(ready.schema==="heptatorch.main3908.actual-source-receipt-ready.v1"&&ready.source_publication==="3d0a00ea6dab5a34c67dcb9399724001f7681098","fixed source ready");
 need(same(U.identity(ready.complete_identity_source),pinOf(ready.identity)),"entire identity helper");
 const parse=new Function(await get(ready.strict_JSON,"strict lossless original JSON"))();
 const input=parse(await get(ready.semantic_input,"complete semantic inputs")).value;
 const semanticRaw=await get(ready.semantic_program,"complete semantic reviewer"),semantic=new Function("return ("+semanticRaw+");")();
 need(same(U.identity(semanticRaw),pinOf(input.semantic_reviewer)),"original fixed reviewer");
 const rosterRaw=await get(ready.report_roster,"entire report roster"),roster=parse(rosterRaw).value,transportRaw=await get(ready.transport_receipt,"entire original transport receipt"),transport=parse(transportRaw).value;
 need(same(U.identity(rosterRaw),pinOf(input.report_roster))&&same(U.identity(transportRaw),pinOf(input.transport_receipt)),"entire immutable actual evidence");
 const raws={};
 for(const row of roster.complete_original_files){need(!Object.hasOwn(raws,row.path),"unique original path");let at=0;const pieces=[];
   for(let n=0;n<row.complete_parts.length;n++){const part=row.complete_parts[n];need(part.index===n&&part.start===at&&part.end-part.start===part.storage.bytes&&part.storage.bytes<=900000,"contiguous original storage interval");
     const piece=await get(part.storage,row.path+" part "+n);need(/^[\x00-\x7f]*$/.test(piece)&&piece.length===part.storage.bytes&&same(U.identity(piece),part.identity),"exact original ASCII JSON bytes");pieces.push(piece);at=part.end;}
   const whole=pieces.join("");need(at===row.identity.bytes&&same(U.identity(whole),row.identity),"whole original report reconstructed");raws[row.path]=whole;
 }
 const official={};for(const [name,pin] of Object.entries(input.official))official[name]=await get(pin,"complete official "+name);
 const fixed={};for(const [name,pin] of Object.entries(input.complete_fixed_inputs))fixed[name]=await get(pin,"complete fixed source basis "+name);
 const result=semantic(input,raws,fixed,official,roster,transport,U,parse),resultRaw=JSON.stringify(result,null,2)+"\n";
 need(resultRaw===await get(ready.semantic_result,"complete recorded semantic result"),"full93749 result reproduced byte for byte");
 const qRaw=await get(ready.qualified_source_candidate,"complete source qualification candidate"),q=parse(qRaw).value;
 need(q.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_SOURCE_REPORTS_ONLY"&&q.actual_CPython_source_report_qualification===true&&q.complete_reports_independently_received===true
   &&q.current_native_image===null&&q.publication===null&&q.publication_binding_pending===true,"candidate has actual source qualification and no fabricated evidence publication or image");
 need(same(q.complete_original_reports,roster.complete_original_files)&&same(q.complete_semantic_receipt,U.identity(resultRaw))&&same(q.complete_transport_receipt,U.identity(transportRaw))
   &&same(q.complete_original_job_log,U.identity(official.log)),"entire original report and receipt bindings");
 const expectedRoleRaw={"official/run":official.run,"official/jobs":official.jobs,"official/artifacts":official.artifacts,"official/whole_log":official.log,"review/transport":transportRaw,"review/semantic":resultRaw,"review/report_roster":rosterRaw};
 need(q.complete_evidence.length===7&&new Set(q.complete_evidence.map(x=>x.role)).size===7,"all seven exact evidence roles");
 for(const row of q.complete_evidence){need(Object.hasOwn(expectedRoleRaw,row.role)&&same(U.identity(expectedRoleRaw[row.role]),pinOf(row)),"whole source qualification evidence "+row.role);need(cache.has(row.blob)&&same(cache.get(row.blob).identity,pinOf(row)),"whole evidence immutable storage "+row.role);}
 const activationInputRaw=await get(ready.activation_input,"entire activation input and published before-images"),activationInput=parse(activationInputRaw).value;
 const activationProgram=await get(ready.activation_program,"bounded native activation generator");
 need(same(U.identity(activationProgram),pinOf(activationInput.exact_activation_program))&&activationInput.complete_qualified_source_candidate===qRaw,"activation exact source/qualification binding");
 const activate=new Function("return ("+activationProgram+");")();let rejected=false;try{activate(activationInput,null,[],U);}catch(e){need(String(e.message).includes("exact newly published evidence commit required"),"only missing evidence-publication guard");rejected=true;}
 need(rejected,"no activation without exact evidence publication and full33 tree rows");
 const interruption=parse(await get(ready.previous_interruption,"complete original interrupted attempt")).value;need(interruption.status==="UNKNOWN_NO_RESULT_FROM_INTERRUPTED_EXEC","previous unknown retained");
 return {schema:"heptatorch.main3908.actual-source-receipt-replay.v1",status:"PASS_COMPLETE_ACTUAL3908_SOURCE_RECEIPT_REPLAY_ONLY",source_publication:ready.source_publication,
 whole_semantic_result:U.identity(resultRaw),semantic_checks:result.checks,original_transport_checks:transport.checks,original_transport_reexecuted:false,original_transport_full_receipt_retained:true,
 original_reports:17,original_parts:26,original_chunks:136,original_raw_bytes:10680173,complete_unique_blob_readback:readback.sort((a,b)=>a.blob.localeCompare(b.blob)),complete_unique_input_bytes:fetchedBytes,
 source:result.source,Owner_source:result.Owner_source,RNG_source:result.RNG_source,source_prediction:result.current_strict_source_prediction,original_refusal:result.original_global_prediction_refusal,
 qualified_source_candidate:U.identity(qRaw),activation_source:U.identity(activationProgram),positive_native_activation_executed:false,missing_publication_rejected:true,
 previous_interruption:ready.previous_interruption,native_executed:false,Torch_executed:false,actual_native_identity:null,runtime_qualification:"HOLD",refs_modified:false};
}
