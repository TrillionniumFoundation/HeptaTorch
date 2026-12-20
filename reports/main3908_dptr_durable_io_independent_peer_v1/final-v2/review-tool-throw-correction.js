function reviewDptrToolThrowCorrection(input,observed,once,U,G){
 "use strict";
 const checks=[],need=(v,m)=>{if(!v)throw Error("Dptr nullish correction independent peer: "+m);checks.push(m);},rows=Object.fromEntries(input.complete_sources.map(r=>[r.role,r]));
 const parse=new Function(rows.json.raw)(),UTF8=new Function(rows.utf8.raw+";return createStrictUtf8;")()(),S=new Function(rows.support.raw+";return createDptrMetadataSupport;")()(U,parse,UTF8,G),C=new Function(rows.capture.raw+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const same=(a,b)=>S.canonical(a)===S.canonical(b),git=v=>G(v,U),proof=JSON.parse(rows["tool-throw-derivation"].raw);
 const identity=v=>({blob_sha:git(v),...U.identity(v)}),revisionProof=[];
 for(const r of proof.complete_revisions){
  let current=r.before;const editProof=[];
  for(const [index,e]of r.edits.entries()){
   need(current.slice(e.offset,e.offset+e.before.length)===e.before,r.name+" exact before "+index);
   const before=identity(current);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
   editProof.push({index,edit:e,complete_before_identity:before,complete_after_identity:identity(current)});
  }
  need(current===r.after,r.name+" complete forward");
  for(let i=r.edits.length-1;i>=0;i--){const e=r.edits[i];need(current.slice(e.offset,e.offset+e.after.length)===e.after,r.name+" inverse "+i);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
  need(current===r.before,r.name+" entire inverse");
  revisionProof.push({name:r.name,complete_before_identity:identity(r.before),complete_after_identity:identity(r.after),complete_edits:editProof});
 }
 need(revisionProof.length===6&&revisionProof.reduce((n,r)=>n+r.complete_edits.length,0)===9&&proof.edit_count===9,"all six exact source stages and nine edits");
 const a=proof.complete_revisions[0],b=proof.complete_revisions[1];
 need(git(a.before)==="bce8935d69b68a6bd0714fa8404b87db04943b34"&&a.after===b.before&&b.after===rows.adapter.raw,"complete original adapter to final corrected adapter");
 need(git(b.after)==="05dd40d6d7ee159b2a4e6a1d6a2cf57cf9e47e63","exact final adapter identity");
 need(proof.complete_revisions.find(r=>r.name==="complete-manifest-exact-pin-cascade").after===rows.manifest.raw,"entire corrected manifest");
 need(proof.complete_revisions.find(r=>r.name==="legacy-control-original-exception-descriptor").after===rows.controls.raw,"legacy132 control body changed only to follow original Error through explicit wrapper");
 need(proof.complete_revisions.find(r=>r.name==="boundary-control-wrapper-location").after===rows["tool-throw-controls"].raw,"entire final12-scenario author control source");
 need(proof.unchanged_base.blob_sha===rows.base_io.pin.blob_sha&&proof.unchanged_runner.blob_sha===rows.runner.pin.blob_sha&&proof.unchanged_bootstrap.blob_sha===rows.bootstrap.pin.blob_sha,"base/runner/bootstrap exact unchanged pins");
 const adapter=rows.adapter.raw;
 const ordered=["const rawRecord={ordinal,operation:name,complete_request:completeRequest,complete_original_thrown_value:original};","rawToolThrows.push(rawRecord);","complete_original_throw:describeThrown(original)","toolThrowRecords.push(record);","const packed=Capture.pack(record);fallback.set(key,packed);","try{set(key,record);}","wrapped.name=\"DptrRecordedToolThrow\""];
 let last=-1;for(const t of ordered){const pos=adapter.indexOf(t);need(pos>last,"raw original and typed evidence precede external capture and wrapper: "+t);last=pos;}
 need(adapter.includes('return {kind:value===null?"null":typeof value,complete_reversible_value:Capture.pack(value)}'),"null and undefined are distinct reversible descriptors");
 need(adapter.includes('record.complete_secondary_capture_exception=describeThrown(secondary)')&&adapter.includes('fallback.set(key,Capture.pack(record));'),"secondary capture exception recorded separately before propagation");
 need(adapter.includes('const base=BaseFactory(U,git,boundedTools,{get,set},ns+":git")'),"original base receives only explicit guarded tool interface");
 need(adapter.includes('mcp__codex_apps__github_fetch_blob:request=>guardedTool("mcp__codex_apps__github_fetch_blob",request)')&&adapter.includes('mcp__codex_apps__github_create_blob:request=>guardedTool("mcp__codex_apps__github_create_blob",request)'),"both GET and CREATE are protected");
 need(adapter.includes('try{return await tools[name](request);}')&&(adapter.match(/await tools\[name\]\(request\)/g)||[]).length===1,"one original tool dispatch in wrapper with no retry");
 need(adapter.includes('originalToolThrows:()=>rawToolThrows.slice()'),"explicit raw local thrown-value inspection remains available");
 need(adapter.includes('native_stack_accessor_observed:!!stackDescriptor&&!Object.hasOwn(stackDescriptor,"value")'),"native Error stack accessor is expressly recorded");
 need(adapter.includes('if(key==="stack"&&!Object.hasOwn(d,"value")){properties[key]=completeError.complete_stack;continue;}'),"only native stack accessor obtains complete observed stack");
 need(adapter.includes('need(Object.hasOwn(d,"value"),"thrown Error other own properties must be data")'),"other accessor-bearing Error properties remain unsupported and stop");
 const manifest=JSON.parse(rows.manifest.raw);
 need(manifest.programs.adapter.blob_sha===rows.adapter.pin.blob_sha&&manifest.complete_non_native_controls.blob_sha===rows.controls.pin.blob_sha&&manifest.complete_tool_throw_controls.blob_sha===rows["tool-throw-controls"].pin.blob_sha,"all exact runtime and control pins follow final source");
 need(manifest.actual_START===null&&manifest.actual_Root_authorization===null&&manifest.actual_runner_START===null,"correction invents no actual authorization");
 const caseRows=[],persistentEarly=[];
 for(const [family,full]of [["all-later-state-failures",observed],["single-tool-record-state-failure",once]]){
  need(full.actual_STARTs===0&&full.actual_original_log_reads===0&&full.actual_decoder_calls===0&&full.real_tool_calls===0,family+" explicit non-native scope");
  need(full.production_source.blob_sha===rows.adapter.pin.blob_sha,family+" exact candidate source");
  need(full.case_count===(family==="all-later-state-failures"?8:4)&&full.cases.length===full.case_count,family+" exact independent population");
  for(const r of full.cases){
   const label=family+"/"+r.scenario,s=r.complete_snapshot,evidence=s.complete_original_tool_throw_evidence,expectedType=r.deliberate_original_throw.type;
   need(r.primary_tool_throw_executed&&r.caught&&r.complete_snapshot_failure===null,label+" actual fake throw caught and complete snapshot returned");
   need(evidence.length===1&&s.complete_raw_tool_throws_retained_locally===1,label+" one complete local original throw");
   const first=evidence[0],desc=first.complete_original_throw,value=C.unpack(desc.complete_reversible_value);
   need(desc.kind===expectedType&&(expectedType==="null"?value===null:value===undefined),label+" complete original null/undefined value, never a string surrogate");
   need(first.normalization==="DISTINCT_ERROR_WRAPPER_FOR_UNCHANGED_BASE_ONLY"&&first.original_thrown_value_replaced===false,label+" wrapper explicitly separate from original");
   const expectedOp=r.operation==="GET"?"mcp__codex_apps__github_fetch_blob":"mcp__codex_apps__github_create_blob";
   need(first.operation===expectedOp,label+" exact original tool operation");
   const dispatch=r.complete_operations.find(p=>p.operation===r.operation);
   need(same(first.complete_request,dispatch.complete_request),label+" every original request field retained");
   need(s.stopped&&s.next_original_publication===0,label+" stopped without a completed original publication");
   need(r.complete_caught_error?.name!=="TypeError",label+" original nullish tool exception is no longer replaced by TypeError");
   if(r.secondary_state_throw_enabled){
    need(first.complete_secondary_capture_exception!==null&&s.complete_state_write_failures.length>0,label+" secondary state exception separate");
    const d=first.complete_secondary_capture_exception;
    if(family==="single-tool-record-state-failure"){
     const k=r.operation==="GET"?"undefined":"null";
     need(d.kind===k&&(k==="undefined"?C.unpack(d.complete_reversible_value)===undefined:C.unpack(d.complete_reversible_value)===null),label+" exact secondary nullish value");
    }else need(d.kind==="Error"&&d.complete_error.message==="NON_NATIVE_SECONDARY_CAPTURE_STATE_FAILURE",label+" complete secondary Error");
   }else need(first.complete_secondary_capture_exception===null,label+" no fabricated secondary");
   const creates=r.complete_operations.filter(p=>p.operation==="CREATE");
   if(r.operation==="GET"){
    need(r.complete_operations.length===1&&creates.length===0&&!s.admitted&&s.original_log_read_attempts===0,label+" only one fake source GET; no START/log/CREATE");
   }else{
    need(creates.length===1&&s.complete_base_IO.quarantined&&s.complete_base_IO.unknown_creates.length===1,label+" unknown create quarantined without a second CREATE");
    const pos=r.complete_operations.findIndex(p=>p.operation==="CREATE"),tail=r.complete_operations.slice(pos+1);
    if(family==="all-later-state-failures"&&r.secondary_state_throw_enabled){
     need(tail.length===0,label+" persistent external state failure stops before optional recovery IO");
     persistentEarly.push(label);
    }else{
     need(tail.length===1&&tail[0].operation==="GET"&&tail[0].complete_request.blob_sha===git(creates[0].complete_request.content),label+" exactly one complete expected-SHA read-only probe then stop");
     const row=s.complete_base_IO.complete_IO.find(p=>p.operation==="CREATE_GIT_BLOB");
     need(row.readonly_recovery.whole_found===true,label+" finding an already-created body still does not permit success");
    }
   }
   caseRows.push({family,scenario:r.scenario,original_type:desc.kind,secondary_type:first.complete_secondary_capture_exception?.kind??null,
    complete_original_tool_record:first,complete_operations:r.complete_operations,
    complete_state_failure_count:s.complete_state_write_failures.length,primary_IO_alias_present:s.complete_primary_IO_failure!==null,
    complete_typed_original_present:true,caught_error_name:r.complete_caught_error.name,stopped:s.stopped,complete_publications:s.next_original_publication});
  }
 }
 need(caseRows.length===12&&persistentEarly.length===2,"all twelve independent nullish-tool scenarios and two stricter persistent-state stops");
 const complete={schema:"heptatorch.main3908.dptr-nullish-tool-correction-independent-peer.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_NULLISH_TOOL_CORRECTION_ONLY",complete_checks:checks,check_count:checks.length,complete_revision_proof:revisionProof,complete_observed_cases:caseRows,
  persistent_state_failure_boundary:{complete_cases:persistentEarly,recovery_probe_count:0,complete_typed_original_preserved:true,reason:"External state continues failing after the original tool throw. The unchanged base stops before its recovery read; this is not a completed one-probe path and is never reported as success.",new_CREATE_retries:0},
  scope:{actual_GET_or_CREATE:0,original_host_or_codec_calls:0,original_frozen_log_reads:0,actual_STARTs:0,native_or_Torch_execution:false,refs_changed:false},
  unsupported_nonserializable_throw_objects:"raw originals retained locally; arbitrary custom accessors/cycles and serialization-failure export are outside these twelve null/undefined tests",
  original_132_author_controls_not_reexecuted:true,author_96_tool_controls_not_reexecuted:true};
 const stackFields=[];
 function split(v,path){if(Array.isArray(v))return v.map((x,i)=>split(x,path.concat(i)));if(v&&typeof v==="object"){const out={};for(const[k,x]of Object.entries(v)){if((k==="complete_stack"||k==="stack")&&typeof x==="string"){const index=stackFields.length;stackFields.push({index,path:path.concat(k),complete_original_stack:x});out[k]={complete_engine_stack_index:index};}else out[k]=split(x,path.concat(k));}return out;}return v;}
 return {stable_result:split(complete,[]),complete_engine_stack_fields:stackFields,all_original_stack_fields_preserved:true};
}