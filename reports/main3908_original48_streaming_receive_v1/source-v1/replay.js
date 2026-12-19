async function replayMain3908Fixed1071StreamingSource(input,io,U){
 const cache=new Map(),pins=new Map();
 const identity=raw=>U.identity(raw),equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,why){if(!ok)throw Error("fixed1071 whole source replay: "+why);}
 async function read(pin,label){
  need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{64}$/.test(pin.sha256),"whole immutable locator "+label);
  const expected={bytes:pin.bytes,sha256:pin.sha256};
  if(pins.has(pin.blob_sha))need(equal(pins.get(pin.blob_sha),expected),"one immutable blob identity "+label);else pins.set(pin.blob_sha,expected);
  if(!cache.has(pin.blob_sha))cache.set(pin.blob_sha,(async()=>{const raw=await io.readBlob(pin.blob_sha);need(typeof raw==="string"&&equal(identity(raw),expected),"complete remote bytes "+label);return raw;})());
  return await cache.get(pin.blob_sha);
 }
 async function many(rows){const settled=await Promise.allSettled(rows.map(([p,l])=>read(p,l)));for(let i=0;i<settled.length;i++)if(settled[i].status!=="fulfilled")throw Error("complete source read "+rows[i][1]+": "+String(settled[i].reason));return settled.map(r=>r.value);}
 const names=["construction_program","construction_input","construction_expected","boundary_program","boundary_input","boundary_expected","finite_program","finite_expected","production_roster","reviewer_correction"];
 const fetched=await many(names.map(k=>[input[k],k])),raw=Object.fromEntries(names.map((k,i)=>[k,fetched[i]]));
 const constructorInput=JSON.parse(raw.construction_input),boundaryInput=JSON.parse(raw.boundary_input);
 const boundaries=new Function(raw.boundary_program+";return applyFixed1071FiniteBoundaryCorrections;")()(boundaryInput,U);
 const boundaryRaw=JSON.stringify(boundaries,null,2)+"\n";need(boundaryRaw===raw.boundary_expected,"entire finite21-edit boundary result byte for byte");
 for(const [name,value] of Object.entries(constructorInput.complete_templates))need(boundaries.complete_sources[name]===value,"final template follows complete explicit boundary ledger "+name);
 need(boundaries.complete_sources["source-construction.js"]===raw.construction_program,"entire final generator is the explicit correction output");
 const construction=new Function(raw.construction_program+";return generateMain3908Fixed1071Streaming;")()(constructorInput,U);
 const completeRaw=JSON.stringify(construction,null,2)+"\n";need(completeRaw===raw.construction_expected,"entire complete28-file construction result byte for byte");
 const review=new Function(raw.finite_program+";return reviewMain3908Fixed1071StreamingInterfaces;")()(constructorInput,construction,boundaries,U);
 const reviewRaw=JSON.stringify(review,null,2)+"\n";need(reviewRaw===raw.finite_expected,"entire finite interface review byte for byte");
 const correction=JSON.parse(raw.reviewer_correction);let restored=correction.complete_after;
 for(const e of correction.complete_edits.slice().reverse()){need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"reviewer-only inverse coordinate");restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}
 need(restored===correction.complete_before&&correction.complete_after===raw.finite_program&&correction.production_changed===false,"whole narrow failed-reader correction and unchanged production");
 const roster=JSON.parse(raw.production_roster);need(Array.isArray(roster)&&roster.length===28&&new Set(roster.map(r=>r.path)).size===28,"full unique production roster");
 const bodies=await many(roster.map(r=>[r,"production "+r.path]));const bound=[];
 for(let i=0;i<roster.length;i++){const r=roster[i];need(bodies[i]===construction.complete_files[r.path],"entire separately received production "+r.path);bound.push({path:r.path,blob_sha:r.blob_sha,...identity(bodies[i]),entire_bytes_equal:true});}
 need(Object.keys(construction.complete_files).length===bound.length,"no omitted production output");
 const audit=Array.from(pins,([blob_sha,identity])=>({blob_sha,...identity})).sort((a,b)=>a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
 return{schema:"heptatorch.main3908.original48.fixed1071-complete-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_AND_ALL28_PRODUCTION_BYTES_ONLY",complete_construction_result:identity(completeRaw),complete_boundary_result:identity(boundaryRaw),complete_interface_result:identity(reviewRaw),complete_construction_report:construction.report,complete_interface_report:review,complete_production:bound,complete_unique_blob_readbacks:audit,unique_blobs:audit.length,complete_unique_bytes:audit.reduce((s,r)=>s+r.bytes,0),source_construction_checks:construction.report.checks,finite_interface_checks:review.checks,metadata_model_refusals:review.complete_specific_metadata_refusals.length,explicit_boundary_edits:boundaries.report.source_edits,whole_results_compared_byte_for_byte:true,actual_Python_executed:false,original_ZIP_or_TAR_read:false,original_payload_parts_received:0,actual_new_window_count:null,native_or_application_qualification:false};
}