"use strict";
function createForwardParameterConsumerReview(U){
 const cp=o=>JSON.parse(JSON.stringify(o));
 const semantic=o=>Array.isArray(o)?o.map(semantic):o&&typeof o==="object"?Object.fromEntries(Object.keys(o).sort().map(k=>[k,semantic(o[k])])):o;
 const eq=(a,b)=>JSON.stringify(semantic(a))===JSON.stringify(semantic(b));
 function apply(x,ops,reverse=false){
 let value=cp(x);const from=reverse?"after":"before",to=reverse?"before":"after",ordered=reverse?ops.slice().reverse():ops;
 for(const op of ordered){
  if(op.kind==="object_order")continue;
  let parent=value;for(const k of op.path.slice(0,-1))parent=parent[k];const key=op.path.at(-1);
  if(op.kind==="array_tail"){
   let a=value;for(const k of op.path)a=a[k];
   if(a.length!==op[from+"_length"]||!eq(a.slice(op.start),op[from]))throw Error("exact array tail");
   a.splice(op.start,a.length-op.start,...cp(op[to]));
  }else if(op.kind==="property"){
   if(Object.hasOwn(parent,key)!==op[from+"_present"]||(op[from+"_present"]&&!eq(parent[key],op[from])))throw Error("exact property");
   if(op[to+"_present"])parent[key]=cp(op[to]);else delete parent[key];
  }else if(op.kind==="value"){
   const a=op.path.length?parent[key]:value;if(!eq(a,op[from]))throw Error("exact JSON value");
   if(op.path.length)parent[key]=cp(op[to]);else value=cp(op[to]);
  }else throw Error("unknown operation");
 }
 for(const op of ordered){
  if(op.kind!=="object_order")continue;
  let parent=value;for(const k of op.path.slice(0,-1))parent=parent[k];const key=op.path.at(-1),o=op.path.length?parent[key]:value;
  if(!eq(Object.keys(o).sort(),op[to].slice().sort()))throw Error("exact JSON key population");
  const v=Object.fromEntries(op[to].map(k=>[k,o[k]]));if(op.path.length)parent[key]=v;else value=v;
 }
 return value;
}
 const pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
 function run(input,read){
  const checks=[],reads=[];let bytes=0;
  const need=(value,label)=>{if(!value)throw Error("finite consumer: "+label);checks.push(label);};
  const take=(p,label)=>{const raw=read(p);need(typeof raw==="string"&&eq(U.identity(raw),pin(p)),"whole physical "+label);reads.push({role:label,pin:p});bytes+=p.bytes;return raw;};
  const D=JSON.parse(take(input.derivation,"complete derivation"));
  need(D.schema==="heptatorch.forward-parameter.complete-consumer-derivation.v1"
    &&D.source_only===true&&D.actual_CPython===false&&D.actual_native===false,"SOURCE-only derivation");
  need(D.files.length===21&&D.complete_text_edits===103&&D.complete_JSON_operations===574,"finite exact consumer population");
  const rows=[],sources={};
  for(const row of D.files){
   const before=take(row.before,row.role+"/before"),after=take(row.after,row.role+"/after");
   let forward,reverse;
   if(row.kind==="text"){
    forward=before;
    for(const e of row.edits){need(Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,row.role+" literal before");forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
    reverse=after;
    for(const e of row.edits.slice().reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,row.role+" literal inverse");reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
   }else{
    need(row.kind==="JSON"&&row.before_encoding==="insertion"&&row.after_encoding==="insertion","exact whole JSON serialization");
    forward=JSON.stringify(apply(JSON.parse(before),row.edits),null,2)+"\n";
    reverse=JSON.stringify(apply(JSON.parse(after),row.edits,true),null,2)+"\n";
   }
   need(forward===after&&reverse===before,row.role+" entire before/after equality");
   sources[row.role]={before,after};
   rows.push({role:row.role,kind:row.kind,before:pin(row.before),after:pin(row.after),edits:row.edits.length,complete_forward_equal:true,complete_inverse_equal:true});
  }
  const S=JSON.parse(sources["SOURCE contract"].after),N=JSON.parse(sources["native contract"].after),
   oldS=JSON.parse(sources["SOURCE contract"].before),oldN=JSON.parse(sources["native contract"].before),
   I=JSON.parse(sources.interface.after),K=JSON.parse(sources.placement.after),M=JSON.parse(sources["consumer map"].after),
   cfg=JSON.parse(sources["fresh toolchain config"].after),W=JSON.parse(sources["workspace config"].after);
  need(eq(S.complete_counts,{all_calls:45211,changed_units:7,core_functions:4005,external_calls:32531,global_exports:4016,native_definitions:4033,objects:64,whole_unchanged_units:57}),"exact main census");
  need(S.qualification_only_counts.all_calls===45219&&S.qualification_only_counts.external_calls===32538,"exact Owner probe census");
  need(S.complete_units.length===64&&new Set(S.complete_units.map(p=>p.path)).size===64,"complete64 physical units");
  need(S.complete_units.filter((p,i)=>!eq(p,oldS.complete_units[i])).map(p=>p.name).join(",")==="main_callforward_3908_v1_33,main_callforward_3908_v1_49","only two current units");
  need(eq(S.limits,oldS.limits)&&S.limits.strict_external_calls===32768,"all source hard caps retained");
  for(const key of ["complete_parent_native_lineage","previous_complete_parent_native_lineage","earlier_native_parent_lineage","qualification","regression_population","original_source_object_stack_limits","explicit_existing_image16_profile","tools","reference_inputs"])
   need(eq(N[key],oldN[key]),"all original native predicate "+key);
  need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.native_qualification===null&&N.actual_native_image===null,"native template still unqualified");
  need(eq(pin(N.source_contract),U.identity(sources["SOURCE contract"].after))
   &&eq(pin(N.source_checker),U.identity(sources.checker.after))&&eq(N.candidate_source,S.source),"actual native SOURCE binding");
  need(eq(pin(M.source_contract),pin(N.source_contract))&&eq(pin(M.native_contract),U.identity(sources["native contract"].after)),"complete public consumer map bindings");
  need(eq(pin(S.canonical_component),U.identity(sources.placement.after))&&eq(pin(S.source_interface),U.identity(sources.interface.after)),"SOURCE exact placement and interface");
  need(K.replacements.length===8&&K.additions.length===0&&K.moves.length===1,"eight replacements and one historical move");
  need(eq(K.replacements.slice(0,6),JSON.parse(sources.placement.before).replacements),"all existing complete Saved/sub/view functions retained");
  need(eq(I.complete_units,S.complete_units)&&I.source.blob_sha===S.complete_source_identity.blob_sha,"interface complete units and aggregate");
  for(const role of ["source_contract","source_checker","native_template","consumer_map","consumer_checker","unit49_diagnostic"])
   need(eq(cfg[role],W[role]),"workspace/fresh exact shared "+role);
  const restored=cp(W);for(const k of ["activation_controller","activation_controls","active_repository"])restored[k]=cfg[k];delete restored.checkout_layout;delete restored.original_fresh_toolchain_contract;
  const sort=o=>Array.isArray(o)?o.map(sort):o&&typeof o==="object"?Object.fromEntries(Object.keys(o).sort().map(k=>[k,sort(o[k])])):o;
  need(JSON.stringify(sort(restored),null,2)+"\n"===sources["fresh toolchain config"].after,"whole workspace inverse");
  const unit=S.complete_units.find(p=>p.name==="main_callforward_3908_v1_49");
  need(sources["compile_unit49.py"].after.includes('UNIT_PATH = "'+unit.path+'"')
    &&sources["compile_unit49.py"].after.includes('UNIT_BLOB = "'+unit.blob_sha+'"')
    &&sources["compile_unit49.py"].after.includes('UNIT = dict(bytes='+unit.bytes+', sha256="'+unit.sha256+'")'),"diagnostic exact new49 complete identity");
  const wf=sources["independent14 workflow"].after;
  need((wf.match(/^      - name: /gm)||[]).length===14&&wf.includes("Compile the repaired forward-admission unit49"),"same14 steps and accurate diagnostic");
  need(wf.includes(cfg.native_template.sha256)&&wf.includes(U.identity(sources["fresh toolchain config"].after).sha256)&&wf.includes(cfg.unit49_diagnostic.sha256),"actual workflow SHA bindings");
  return {schema:"heptatorch.forward-parameter.finite-consumer-review.v1",status:"PASS_FINITE_SOURCE_DERIVATION_ONLY",checks:checks.length,complete_checks:checks,complete_files:rows,complete_callbacks:reads,complete_callback_bytes:bytes,complete_graph_rerun:false,actual_CPython:false,actual_native:false,actual_Torch:false,old_qualification_transferred:false,ref_write:false};
 }
 return Object.freeze({run});
}
