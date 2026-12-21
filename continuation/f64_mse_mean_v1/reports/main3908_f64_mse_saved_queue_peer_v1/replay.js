async function replayMseSavedQueueBoundary(packet,U,G,readRaw,capture){
 if(typeof readRaw!=="function"||typeof capture!=="function")throw Error("explicit SOURCE reader/capture");
 const reads=[],checks=[];
 function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 async function read(pin){
  const raw=await readRaw(pin);capture("complete-read",{pin,complete_raw:raw});
  const actual=identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(actual[k]===pin[k],"whole SOURCE "+k+" "+pin.blob_sha);
  reads.push(pin);return raw;
 }
 const fixed=JSON.parse(await read(packet.fixed_input));
 const base=await Promise.allSettled([fixed.cut,fixed.reviewer,fixed.interpreter,fixed.interpreter_derivation,fixed.model_scope_correction].map(read));
 for(const r of base)if(r.status!=="fulfilled")throw r.reason;
 const [cutRaw,reviewRaw,interpreterRaw,derivationRaw,correctionRaw]=base.map(r=>r.value);
 const cut=JSON.parse(cutRaw),derivation=JSON.parse(derivationRaw),correction=JSON.parse(correctionRaw);
 const modelRaw=await read(derivation.parent_program);
 need(modelRaw.slice(derivation.extraction.start,derivation.extraction.end)===derivation.extraction.complete_before,"original complete interpreter extraction");
 let edited=derivation.extraction.complete_before;
 for(const e of derivation.edits){need(edited.split(e.before).length===2,"unique interpreter edit");edited=edited.replace(e.before,e.after);}
 need(edited===interpreterRaw&&edited===derivation.complete_after,"interpreter entire forward");
 for(const e of derivation.edits.slice().reverse()){need(edited.split(e.after).length===2,"unique interpreter reverse");edited=edited.replace(e.after,e.before);}
 need(edited===derivation.complete_inverse&&edited===derivation.extraction.complete_before,"interpreter entire inverse");
 let corrected=correction.complete_before;for(const e of correction.edits){need(corrected.split(e.before).length===2,"unique model-scope edit");corrected=corrected.replace(e.before,e.after);}
 need(corrected===reviewRaw&&corrected===correction.complete_after,"reviewer complete model-scope correction");
 for(const e of correction.edits.slice().reverse())corrected=corrected.replace(e.after,e.before);
 need(corrected===correction.complete_before&&corrected===correction.complete_inverse,"reviewer whole inverse");
 const rows=[...cut.original_functions,...cut.new_functions,fixed.additional_layout],selected=fixed.actual_executed_functions.map(n=>{const a=rows.filter(r=>r.name===n);need(a.length===1,"single actual execution body "+n);return a[0];});
 const pins=new Map(selected.map(r=>[r.unit.blob_sha,r.unit]));
 const entire=await Promise.allSettled([...pins.values()].map(async p=>({pin:p,raw:await read(p)})));
 for(const r of entire)if(r.status!=="fulfilled")throw r.reason;
 const wholes=new Map(entire.map(r=>[r.value.pin.blob_sha,r.value.raw]));
 for(const r of selected){need(wholes.get(r.unit.blob_sha).slice(r.start,r.end)===r.complete_body,"actual whole/range "+r.name);need(r.complete_body.startsWith("fn "+r.name+"(")&&r.complete_body.endsWith("end\n"),"complete function endpoints "+r.name);}
 const input={cut,additional_layout:fixed.additional_layout};
 const Interpreter=new Function(interpreterRaw+";return createMseQueuePeerInterpreter;")();
 const review=new Function(reviewRaw+";return reviewMseSavedQueueBoundary;")();
 const raw=review(input,U,G,Interpreter,(label,value)=>capture("complete-original-case-return",{label,value}));
 capture("complete-original-review-return",raw);
 const expected=await read(packet.expected_result);
 need(raw===expected,"complete original return byte equal");
 const result=JSON.parse(raw);
 return JSON.stringify({schema:"heptatorch.mse-saved-queue.independent-fresh-replay.v1",source_only:true,status:"PASS_REPRODUCED_BLOCKERS_NOT_PRODUCTION_PASS",counts:{replay_assertions:checks.length,complete_reads:reads.length,read_bytes:reads.reduce((s,p)=>s+p.bytes,0),original_assertions:result.counts.source_and_model_assertions,NON_NATIVE_cases:result.counts.cases},complete_original_return:identity(raw),reads,checks,scope:{actual_native:false,actual_Torch:false,actual_CPython:false,production_HIA_changed:false,whole64_graph_replayed:false,all_19_author_models_rerun:false,whole_units_read_only_for_18_executed_boundary_functions:true,other_full_function_bodies_retained_in_source_cut:true}},null,2)+"\n";
}
