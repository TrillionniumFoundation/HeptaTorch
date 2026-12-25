async function reviewNllTwoUnitComponent(IO,H,inputPin,derivationPin){
 "use strict";
 let checks=0;
 const rows=[],cache=new Map();
 function need(value,message){checks++;if(!value)throw Error("NLL component review: "+message);}
 function id(value){return {blob_sha:value.blob_sha,bytes:value.bytes,sha256:value.sha256};}
 function same(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
 async function whole(pin,role){
  need(pin&&typeof pin.path==="string"&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete input descriptor "+role);
  const key=pin.path+"@"+pin.blob_sha;
  if(cache.has(key))return cache.get(key);
  const raw=await IO.read(pin);need(typeof raw==="string","whole UTF8 "+role);
  const got=H.identity(raw);need(same(got,id(pin)),"all three identities "+role);
  rows.push({role,pin});cache.set(key,raw);return raw;
 }
 const inputRaw=await whole(inputPin,"input");
 const I=JSON.parse(inputRaw);
 need(I.schema==="heptatorch.nll-forward-dimensions-two-unit-component.input.v1"&&I.status==="STATIC_SOURCE_COMPONENT_ONLY","input schema/scope");
 const codecRaw=await whole(I.exact_json_codec,"original exact JSON parser only");
 const parseExact=Function(codecRaw+";return createStoppedDiagnosticSourceDecoder;")()(H).parseBody;
 const parse=raw=>parseExact(raw).value;
 const D=parse(await whole(derivationPin,"complete finite derivation"));
 need(D.schema==="heptatorch.nll-forward-dimensions-two-unit-derivation.v1"&&same(D.input,inputPin)&&same(D.program,I.program),"fixed derivation input/program");
 need(D.boundaries.new_complete_SOURCE_identity===null&&D.boundaries.new_manifest_identity===null&&D.boundaries.full_SOURCE_rebuilt===false,"no whole SOURCE qualification");
 need(I.new_complete_SOURCE_identity===null&&I.new_complete_manifest_identity===null&&!I.actual_execution&&!I.original_transform_executed&&!I.full_SOURCE_replay,"no expanded execution");
 need(same(D.complete_source_files,I.source_files)&&same(D.original_capsule,I.original_capsule)&&same(D.applied_BN_component,I.BN_component),"complete derivation bindings");
 const PI=parse(await whole(I.parent_SOURCE4397.input,"fixed SOURCE4397 input"));
 const PD=parse(await whole(I.parent_SOURCE4397.derivation,"fixed SOURCE4397 derivation"));
 const manifestRaw=await whole(I.parent_SOURCE4397.manifest,"fixed SOURCE4397 manifest");
 const PG=parse(await whole(I.parent_graph,"fixed complete parent graph"));
 need(PI.profile===I.source_profile&&same(PI.source82,PD.source82_after)&&same(PI.original14_limits,I.limits)&&same(PD.original14_limits,I.limits),"parent source and limits");
 need(Object.keys(PI.source82).length===82&&Object.keys(PI.client14).length===14&&Object.keys(I.limits).length===14,"fixed source/client/limit domains");
 need(same(PD.complete_static_call_graphs.after,I.parent_graph)&&same(H.identity(manifestRaw),PD.source82_after["tools/current_runtime/source/manifest.json"]),"fixed manifest and graph bindings");
 const BN=parse(await whole(I.BN_component.derivation,"published BN finite derivation"));
 const BNReady=parse(await whole(I.BN_component.ready,"published BN READY"));
 need(BNReady&&BN.schema&&same(BN.parent_SOURCE4397,I.parent_SOURCE4397),"published BN parent");
 const bnBefore=await whole(I.BN_component.before_unit,"original SOURCE4397 unit19");
 const bnAfter=await whole(I.BN_component.after_unit,"published BN unit19");
 const bnFunction=await whole(I.BN_component.after_function,"published BN function");
 need(same(H.identity(bnBefore),PI.source82["tools/current_runtime/source/units/scan3920v1_19.hepta"]),"BN original current source identity");
 const bnChange=BN.application.complete_function_replacement;
 need(bnChange.after===bnFunction&&bnBefore.split(bnChange.before).length===2&&bnBefore.replace(bnChange.before,bnChange.after)===bnAfter,"published whole BN delta retained");
 const sourceRaw={};
 for(const [name,pin] of Object.entries(I.source_files))sourceRaw[name]=await whole(pin,"component "+name);
 need(sourceRaw["compose_units.js"]===await whole(I.program,"composer")&&sourceRaw["before/units/scan3920v1_19.hepta"]===bnAfter,"composer and BN-before exact");
 const O={};
 need(I.original_capsule.files.length===47&&new Set(I.original_capsule.files.map(r=>r.relative_path)).size===47,"47 complete selected original inputs");
 for(const row of I.original_capsule.files){
  need(same(id(row.original),id(row.published)),"exact original alias "+row.relative_path);
  O[row.relative_path]=await whole(row.published,"original "+row.relative_path);
 }
 const index=parse(O["SOURCE_INDEX.json"]),lock=parse(O["LOCK.json"]);
 need(same(index.limits,I.limits),"original fourteen limits");
 for(const row of I.original_capsule.files)if(row.relative_path!=="LOCK.json"){
  const r=lock.files?lock.files[row.relative_path]:lock[row.relative_path];
  need(r&&r.bytes===row.published.bytes&&r.sha256===row.published.sha256,"original LOCK "+row.relative_path);
 }
 const C=Function("return ("+sourceRaw["compose_units.js"]+"\n)")()(H);
 const fullScope=parse(O[index.variants["nll-forward-dimensions"].full_scope_bodies.path]).fixed3e;
 const scopeFunctions={},scopeUnits=[];
 need(I.scope_units.length===17,"17 complete current scope units");
 for(const row of I.scope_units){
  need(same(row.whole,PI.source82[row.logical]),"current physical scope identity "+row.owner);
  let raw="";
  for(const part of row.physical){
   need(PI.files.some(p=>p.path===part.path&&same(id(p),id(part))),"physical source member "+part.path);
   raw+=await whole(part,"scope "+row.owner);
  }
  need(same(H.identity(raw),row.whole),"complete reconstructed scope "+row.owner);
  const unit=C.parse(raw,I.limits);need(unit.name===row.owner,"scope owner "+row.owner);
  scopeUnits.push({owner:row.owner,logical:row.logical,identity:row.whole});
  for(const [name,r]of Object.entries(fullScope))if(r.before_owner===row.owner){
   need(typeof unit.defs[name]==="string"&&unit.defs[name]===r.whole_body&&r.after_owner===row.owner,"complete original scope body "+name);
   need(!scopeFunctions[name],"unique scoped definition "+name);
   scopeFunctions[name]={owner:row.owner,raw:unit.defs[name]};
  }
 }
 need(Object.keys(scopeFunctions).length===62,"all 62 current scope bodies");
 const result=C.run({unit19:sourceRaw["before/units/scan3920v1_19.hepta"],alpha:sourceRaw["before/units/alpha_view_partition_r40_v1_extra_1.hepta"],bnFunction,index,originals:O,parentGraph:PG,scopeFunctions,parseExact,dimensionHelper:O["functions/new/capacity_f32_nll_dimensions_r46_v1.hepta"]});
 for(const [owner,body]of Object.entries(result.after_units))need(body===sourceRaw["after/units/"+owner+".hepta"],"whole published after "+owner);
 need(same(result.finding.before_unit_counts,D.local_counts.before)&&same(result.finding.after_unit_counts,D.local_counts.after)&&same(result.finding.delta,D.local_counts.delta),"complete local census");
 need(same(result.finding.other125_complete_functions,D.retained.complete_non_target_functions),"125 complete preserved functions");
 const dForward={scan3920v1_19:sourceRaw["before/units/scan3920v1_19.hepta"],alpha_view_partition_r40_v1_extra_1:sourceRaw["before/units/alpha_view_partition_r40_v1_extra_1.hepta"]};
 need(D.complete_forward_edits.length===8,"six replacements, exports line and helper append");
 for(const edit of D.complete_forward_edits){
  let raw=dForward[edit.owner];need(typeof raw==="string","derivation owner");
  if(edit.kind==="append_complete_function_to_final_LF"){need(raw.endsWith("\n")&&!raw.includes(edit.body),"derivation append");raw+=edit.body;}
  else{need(edit.before!==edit.after&&raw.split(edit.before).length===2,"derivation unique complete literal");raw=raw.replace(edit.before,edit.after);}
  dForward[edit.owner]=raw;
 }
 need(same(dForward,result.after_units),"complete independent D forward");
 for(const edit of D.complete_forward_edits.slice().reverse()){
  let raw=dForward[edit.owner];
  if(edit.kind==="append_complete_function_to_final_LF"){need(raw.endsWith(edit.body),"derivation inverse appended helper");raw=raw.slice(0,-edit.body.length);}
  else{need(raw.split(edit.after).length===2,"derivation inverse exact literal");raw=raw.replace(edit.after,edit.before);}
  dForward[edit.owner]=raw;
 }
 need(dForward.scan3920v1_19===sourceRaw["before/units/scan3920v1_19.hepta"]&&dForward.alpha_view_partition_r40_v1_extra_1===sourceRaw["before/units/alpha_view_partition_r40_v1_extra_1.hepta"],"both complete D inverses");
 const unique=new Map(rows.map(r=>[r.pin.blob_sha,r.pin]));
 return {schema:"heptatorch.nll-forward-dimensions-component-review.v1",status:"PASS_FINITE_TWO_UNIT_SOURCE_COMPONENT",checks:checks+result.finding.checks,component_checks:result.finding.checks,closure_checks:checks,whole_logical_files:rows.length,whole_logical_bytes:rows.reduce((n,r)=>n+r.pin.bytes,0),whole_unique_blobs:unique.size,whole_unique_bytes:[...unique.values()].reduce((n,r)=>n+r.bytes,0),input:inputPin,derivation:derivationPin,complete_reads:rows,scope_units:scopeUnits,component:result.finding,boundaries:{new_complete_SOURCE_identity:null,new_manifest_identity:null,full_SOURCE_rebuilt:false,remaining62_units_replayed:false,existing_parent_graph_reused_for_symbols_and_callers:true,original_CFG_typed_or_opaque_Python_run:false,closed_entry_replayed:false,native_or_CPython_or_Torch_run:false,Actions_logs_artifacts_ref_accessed:false,historical_object_image_gain_transferred:false}};
}
