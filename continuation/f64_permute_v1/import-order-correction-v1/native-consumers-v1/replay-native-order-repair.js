// Exact immutable-source replay for the 92-byte unit54 import-order repair.
// This program executes JavaScript source derivations only. It does not compile or run HIA.
function createImportOrderNativeReplay(U) {
 "use strict";
 const copy=x=>JSON.parse(JSON.stringify(x));
 async function run(I,readWhole,capture) {
  const checks=[],reads=[],captures=[],need=(ok,label)=>{if(!ok)throw Error("native import-order replay: "+label);checks.push(label);};
  async function take(pin,label){const raw=await readWhole(pin);need(typeof raw==="string","complete UTF8 "+label);const got=U.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>got[k]===pin[k]),"whole physical identity "+label);reads.push({label,pin:copy(pin)});return raw;}
  async function captured(role,raw){const identity=U.identity(raw);captures.push({role,identity});if(capture)await capture(role,raw);}
  need(I.schema==="heptatorch.import-order.native-fixed-replay-input.v1","exact current input schema");
  const dc=await take(I.programs.core,"unchanged core utilities"),mc=await take(I.programs.mapCI,"unchanged map and CI builder"),pc=await take(I.programs.repair,"current import-order successor");
  const D=Function("U",dc+";return createJointNativeConsumerDeriver(U)")(U),M=Function("D",mc+";return createJointNativeMapDeriver(D)")(D),P=Function("D","M","U",pc+";return createImportOrderNativeSuccessor(D,M,U)")(D,M,U);
  const previousCode=await take(I.previous.replayer,"entire unchanged previous native replayer"),previousInput=JSON.parse(await take(I.previous.input,"entire unchanged previous native input")),previousCaptured={};
  const previousRunner=Function("U",previousCode+";return createJointNativeConsumerReplay(U)")(U);
  const previous=await previousRunner.run(previousInput,p=>take(p,"previous native callback"),async(role,raw)=>{previousCaptured[role]=raw;});
  need(previousCaptured.complete_replay_return===await take(I.previous.complete_return,"entire previous expected return"),"entire previous native return reproduced");
  need(previousCaptured.complete_derivation===await take(I.previous.complete_inverse,"entire previous expected inverse"),"entire previous native inverse reproduced");
  need(previous.production_count===23&&previous.changed_production_count===12&&previous.whole_unchanged_production_count===11&&previous.actual_native===false&&previous.old_qualification_transferred===false,"previous complete population retained without qualification transfer");
  await captured("previous_complete_return",previousCaptured.complete_replay_return);
  await captured("previous_complete_inverse",previousCaptured.complete_derivation);
  const B={files:{}},X=copy(I.current_parameters);
  for(const [key,pin]of Object.entries(I.before))B[key]={pin,raw:await take(pin,"current before "+key)};
  for(const [key,pin]of Object.entries(I.before_python))B.files[key]={pin,raw:await take(pin,"current whole before Python "+key)};
  for(const [key,pin]of Object.entries(I.current_records))X[key]={pin,raw:await take(pin,"current whole input "+key)};
  const R=P.run(B,X);
  need(R.checks_count===210&&R.production_count===23&&R.changed_count===6&&R.unchanged_Python_roles.length===17,"entire bounded current generation");
  const generation=D.encode(R),manifest=JSON.parse(await take(I.complete_generation_manifest,"complete current generation manifest"));
  need(manifest.schema==="heptatorch.complete-utf8-ordered-parts.v1"&&manifest.part_count===manifest.parts.length&&manifest.logical_blob_created===false,"actual physical ordered-parts manifest");
  let joined="",offset=0;
  for(let i=0;i<manifest.parts.length;i++){const part=manifest.parts[i];need(part.ordinal===i&&part.offset_bytes===offset&&part.pin.bytes<=650000,"part order and exact byte offset "+i);const body=await take(part.pin,"complete generation part "+i);joined+=body;offset+=part.pin.bytes;}
  need(offset===manifest.complete_identity.bytes&&D.equal(U.identity(joined),manifest.complete_identity),"complete logical generation identity");
  need(generation===joined,"whole generated return equals every saved byte");
  await captured("complete_generation_return",generation);
  const previousInverse=JSON.parse(previousCaptured.complete_derivation),files=[],productionChecks=[];
  const beforeByRole={"native contract":B.native,"source/native consumer map":B.sourceMap,"fresh toolchain contract":B.fresh,"workspace toolchain contract":B.workspace,"standalone14 workflow":B.workflow,"native CI integration":B.ciMap,...B.files};
  need(I.production.length===23&&new Set(I.production.map(r=>r.path)).size===23,"all unique actual production paths");
  for(const o of R.files){
   const row=I.production.find(r=>r.path===o.pin.path),old=beforeByRole[o.role],parent=previousInverse.files.find(r=>r.role===o.role);
   need(!!row&&row.role===o.role&&D.equal(row.before,old.pin)&&D.equal(row.after,o.pin),"actual before/after identity "+o.role);
   need(o.raw===await take(row.after,"entire actual production after "+o.role),"entire actual produced bytes "+o.role);
   need(!!parent&&D.equal(parent.after,old.pin),"complete preceding inverse joins immediate before "+o.role);
   const d=copy(o.derivation);let restored=o.raw,forward=old.raw;
   if(d.kind==="JSON"){
    need(d.original_encoding_is_canonical===true&&D.encode(JSON.parse(old.raw))===old.raw,"whole original canonical JSON encoding "+o.role);
    restored=D.encode(D.apply(JSON.parse(o.raw),d.edits,true));forward=D.encode(D.apply(JSON.parse(old.raw),d.edits,false));
    const e=d.complete_raw_edit;need(old.raw.slice(e.offset,e.offset+e.before.length)===e.before&&o.raw.slice(e.offset,e.offset+e.after.length)===e.after&&old.raw.slice(0,e.offset)+e.after+old.raw.slice(e.offset+e.before.length)===o.raw&&o.raw.slice(0,e.offset)+e.before+o.raw.slice(e.offset+e.after.length)===old.raw,"whole raw JSON edit forward and inverse "+o.role);
    delete d.complete_raw_edit;d.exact_raw_inverse="The complete original encoding was canonical. Invert all complete JSON field edits and encode with the unchanged original canonical encoder.";
   }else{
    need(d.kind==="text","known original text derivation "+o.role);
    for(const e of d.edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward text offset "+o.role);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
    for(const e of [...d.edits].reverse()){need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse text offset "+o.role);restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}
   }
   need(forward===o.raw&&restored===old.raw,"whole forward and inverse byte equality "+o.role);
   files.push(d);productionChecks.push({role:o.role,path:o.pin.path,before:row.before,after:row.after,whole_forward_equal:true,whole_inverse_equal:true,entire_actual_after_equal:true,previous_inverse_contiguous:true,edit_count:d.edits.length});
  }
  const inverse={schema:"heptatorch.source-import-order.complete-native-inverse.v1",program:I.programs.repair,prior_complete_inverse:I.previous.complete_inverse,full_generation_return:I.complete_generation_manifest,files,production_count:23,changed_count:6,unchanged_Python_count:17,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false},inverseRaw=D.encode(inverse);
  need(inverseRaw===await take(I.complete_inverse,"entire current production inverse"),"entire saved current inverse reproduced");
  await captured("complete_production_inverse",inverseRaw);
  const result={schema:"heptatorch.import-order.complete-native-replay-return.v1",status:"PASS_COMPLETE_SOURCE_ONLY_NATIVE_BINDING_REPLAY",source_snapshot:X.source_publication,source_tree:X.source_tree,canonical_production_before:X.canonical_before,checks:checks.length,complete_checks:checks,complete_input_reads:reads,complete_captures:captures,previous_native_return:U.identity(previousCaptured.complete_replay_return),previous_native_inverse:U.identity(previousCaptured.complete_derivation),current_generation:U.identity(generation),current_generation_checks:R.checks_count,current_inverse:U.identity(inverseRaw),complete_production_checks:productionChecks,production_count:23,changed_count:6,whole_unchanged_Python_count:17,source_change:{unit:"main_callforward_3908_v1_54",moved_external_header_bytes:92,changed_function_bodies:0,changed_ABIs:0,changed_call_sites:0,aggregate_unchanged:true},all_original_native_populations_and_controls_preserved:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualified:false,old_qualification_transferred:false,refs_written:false};
  if(capture)await capture("complete_replay_return",D.encode(result));
  return result;
 }
 return {run};
}
