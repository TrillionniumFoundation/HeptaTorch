async function replayAbsoluteValueComponent(packet, readBlobRawString) {
 const U=new Function(packet.utilities.identity.raw)();
 const UTF8=new Function(packet.utilities.utf8.raw+"\nreturn createStrictUtf8;")()();
 const G=new Function("return ("+packet.utilities.git_identity.raw+");")()(UTF8);
 function check(raw,p,label){
  if(typeof raw!=="string"||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!/^[0-9a-f]{64}$/.test(p.sha256))throw Error("whole raw/pin "+label);
  const got=U.identity(raw);
  if(got.bytes!==p.bytes||got.sha256!==p.sha256||G.gitBlob(UTF8.encode(raw))!==p.blob_sha)throw Error("complete Git/bytes/SHA "+label);
 }
 for(const [name,row]of Object.entries(packet.utilities))check(row.raw,row.pin,"utility "+name);
 if(packet.schema!=="heptatorch.public.tensor-main3908.abs-component-replay-input.v1")throw Error("fixed packet schema");
 const names=Object.keys(packet.inputs),rows={},readRows=[];
 const readResults=await Promise.allSettled(names.map(async role=>{
  const p=packet.inputs[role],raw=await readBlobRawString(p.blob_sha);check(raw,p,role);return{role,p,raw};
 }));
 for(let i=0;i<readResults.length;i++){
  const result=readResults[i];if(result.status!=="fulfilled")throw Error("input "+names[i]+": "+String(result.reason));
  const row=result.value;rows[row.role]=row.raw;readRows.push({role:row.role,...row.p});
 }
 const before={API:{raw:rows.before_API,pin:packet.inputs.before_API},profile:{raw:rows.before_profile,pin:packet.inputs.before_profile},fixture:{raw:rows.before_fixture,pin:packet.inputs.before_fixture}};
 const after={API:{raw:rows.after_API,pin:packet.inputs.after_API},profile:{raw:rows.after_profile,pin:packet.inputs.after_profile},fixture:{raw:rows.after_fixture,pin:packet.inputs.after_fixture}};
 const api=new Function("return ("+rows.API_generator+");")()(before.API.raw,before.profile.raw,U);
 if(api.API!==after.API.raw||api.profile!==after.profile.raw||JSON.stringify(api,null,2)+"\n"!==rows.API_derivation)throw Error("whole API generator replay");
 const fixture=new Function("return ("+rows.fixture_generator+");")()(before.fixture.raw,U);
 if(fixture.raw!==after.fixture.raw)throw Error("whole fixture generator replay");
 const fd={schema:"heptatorch.public.tensor-abs-complete-fixture-derivation.v1",parent_fixture:fixture.parent_fixture,current_fixture:fixture.current_fixture,complete_fixture_before:fixture.complete_fixture_before,complete_fixture_after:fixture.complete_fixture_after,whole_fixture_inverse:true,counts:fixture.counts,actual_native_executed:false,actual_Torch_executed:false};
 if(JSON.stringify(fd,null,2)+"\n"!==rows.fixture_derivation)throw Error("whole fixture derivation replay");
 const md=JSON.parse(rows.math_derivation);
 if(md.before!==rows.parent_math_reviewer||md.after!==rows.math_reviewer)throw Error("actual mathematical reader parent/child");
 let forward=md.before;
 for(const r of md.complete_edits){if(forward.slice(r.offset,r.offset+r.before.length)!==r.before)throw Error("math before span");forward=forward.slice(0,r.offset)+r.after+forward.slice(r.offset+r.before.length);}
 if(forward!==md.after)throw Error("math whole forward");
 let reverse=md.after;
 for(const r of [...md.complete_edits].reverse()){if(reverse.slice(r.offset,r.offset+r.after.length)!==r.after)throw Error("math after span");reverse=reverse.slice(0,r.offset)+r.before+reverse.slice(r.offset+r.after.length);}
 if(reverse!==md.before)throw Error("math whole inverse");
 const evidence=JSON.parse(rows.HIA_evidence),plan=JSON.parse(rows.original_plan),bindings=[];
 const bp=JSON.parse(before.profile.raw);
 if(JSON.stringify(plan.source)!==JSON.stringify(bp.source)||plan.unit_roster.length!==64||plan.complete_function_count!==3908||plan.total_native_defined_functions!==3936)throw Error("actual original current3908 source plan");
 for(const p of evidence.complete_selected_module_origins){
  const raw=await readBlobRawString(p.blob_sha);check(raw,p,p.path);
  const unit=plan.unit_roster.find(x=>"tools/current_runtime/main3884_call_forwarders_source_v1/"+x.path===p.path);
  const rec=unit&&plan.unit_storage_receipts.find(x=>x.path===unit.path);
  if(!rec||rec.blob_sha!==p.blob_sha||rec.bytes!==p.bytes||rec.sha256!==p.sha256)throw Error("complete plan module join "+p.path);
  const selected=evidence.complete_selected_functions.filter(x=>x.module===p.path);
  for(const row of selected){
   if(!unit.exports.includes(row.name)||!unit.complete_defined_function_order.includes(row.name)||
      raw.slice(row.offset,row.offset+row.body.length)!==row.body||
      raw.indexOf("fn "+row.name+"(")!==row.offset||
      raw.indexOf("fn "+row.name+"(",row.offset+1)>=0)throw Error("complete actual function span "+row.name);
  }
  bindings.push({path:p.path,pin:{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},complete_verified_function_names:selected.map(x=>x.name),all_original_spans_equal:true});
  readRows.push({role:"original_module:"+p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 }
 const reviewInput={before,after,API_derivation:rows.API_derivation,fixture_derivation:rows.fixture_derivation,
  baseline:{raw:rows.baseline,pin:packet.inputs.baseline},evidence,complete_module_bindings:bindings,
  execution:{Python_executed:false,native_executed:false,Torch_executed:false,refs_written:false}};
 const sourceReview=new Function("return ("+rows.source_reviewer+");")()(reviewInput,U);
 const mathReview=new Function("return ("+rows.math_reviewer+");")()(after.fixture.raw,U);
 const sourceRaw=JSON.stringify(sourceReview,null,2)+"\n",mathRaw=JSON.stringify(mathReview,null,2)+"\n";
 if(sourceRaw!==rows.source_result||mathRaw!==rows.math_result)throw Error("complete author source/math result differs");
 const result={schema:"heptatorch.public.tensor-main3908.abs-component-fresh-replay.v1",
  status:"PASS_COMPLETE_ABS_COMPONENT_SOURCE_REPLAY_ONLY",
  complete_source_review:sourceReview,complete_fixture_mathematics:mathReview,
  complete_fresh_input_reads:readRows,
  complete_module_bindings:bindings,
  complete_afterimages:{API:packet.inputs.after_API,profile:packet.inputs.after_profile,fixture:packet.inputs.after_fixture},
  complete_API_forward_reverse:true,complete_profile_inverse:true,complete_fixture_inverse:true,complete_mathematical_reader_inverse:true,
  component_only:true,production_replacement_permitted:false,
  reference_contract_workflow_integration:"PENDING_SEPARATE_EXPLICIT_MERGE",
  actual_Python_executed:false,actual_HIA_executed:false,actual_native_executed:false,actual_Torch_executed:false,
  actual_signed_zero_reference_and_native:"HOLD",full_frontend_qualified:false};
 for(const key of Object.keys(rows))delete rows[key];
 return result;
}