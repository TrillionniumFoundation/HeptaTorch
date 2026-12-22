function deriveJointActual47And52(input, bodies, H) {
  const checks = [], outputs = [], inverses = [];
  const encode = x => JSON.stringify(x, null, 2) + "\n";
  const clone = x => JSON.parse(JSON.stringify(x));
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const logicalSame = (a,b) => {
    const order = x => Array.isArray(x) ? x.map(order) :
      x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k=>[k,order(x[k])])) : x;
    return JSON.stringify(order(a)) === JSON.stringify(order(b));
  };
  const need = (x,m) => {if(!x) throw Error(m);checks.push(m);};
  const pin = (path,raw) => ({path,...H.identity(raw)});
  const id3 = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const read = p => {const raw=bodies[p.blob_sha];need(typeof raw==="string"&&logicalSame(H.identity(raw),id3(p)),"whole input "+p.path);return raw;};
  const all = Object.fromEntries(Object.entries(input.inputs).map(([k,p])=>[k,{pin:p,raw:read(p)}]));
  for (const p of input.extra_inputs) read(p);
  const records = {};
  const jsonBegin = key => {
    const q=all[key], value=JSON.parse(q.raw);
    need(encode(value)===q.raw,"exact original JSON serialization "+key);
    return {key, before:q, value, edits:[]};
  };
  const change = (q,path,after) => {
    let owner=q.value;
    for(const key of path.slice(0,-1)) owner=owner[key];
    const leaf=path[path.length-1], exists=Object.prototype.hasOwnProperty.call(owner,leaf);
    const before=exists ? clone(owner[leaf]) : null;
    q.edits.push({kind:"whole_JSON_field",path,existed_before:exists,before,after:clone(after)});
    owner[leaf]=clone(after);
  };
  const jsonFinish = q => {
    const raw=encode(q.value), after=pin(q.before.pin.path,raw), restored=clone(q.value);
    for(const e of [...q.edits].reverse()){
      let owner=restored;for(const key of e.path.slice(0,-1))owner=owner[key];
      const leaf=e.path[e.path.length-1];
      need(logicalSame(owner[leaf],e.after),"complete JSON inverse after "+q.key+" "+e.path.join("/"));
      if(e.existed_before)owner[leaf]=clone(e.before);else delete owner[leaf];
    }
    need(encode(restored)===q.before.raw,"whole JSON inverse "+q.key);
    const row={role:q.key,path:after.path,before:q.before.pin,after,complete_UTF8:raw};
    outputs.push(row);records[q.key]=row;
    inverses.push({role:q.key,path:after.path,kind:"JSON",before:q.before.pin,after,edits:q.edits,
      complete_before_UTF8:q.before.raw,complete_after_UTF8:raw,complete_restored_UTF8:encode(restored)});
    return after;
  };
  need(all.saved_before.raw.replace(input.saved_edit.before,input.saved_edit.after)===all.saved_after.raw &&
    all.saved_after.raw.replace(input.saved_edit.after,input.saved_edit.before)===all.saved_before.raw,
    "exact Saved consumer single-edit whole forward and inverse");
  need(all.saved_before.raw.split(input.saved_edit.before).length===2 &&
    all.saved_after.raw.split(input.saved_edit.after).length===2,"one Saved consumer field extraction only");
  const savedPin=pin(input.saved_canonical_path,all.saved_after.raw);
  outputs.push({role:"saved_worker",path:savedPin.path,before:all.saved_before.pin,after:savedPin,complete_UTF8:all.saved_after.raw});
  const producer=pin(input.optimizer_actual_path,all.optimizer_after.raw);
  outputs.push({role:"optimizer_successor",path:producer.path,before:null,after:producer,complete_UTF8:all.optimizer_after.raw});
  const checker=pin(input.checker_actual_path,all.checker.raw);
  outputs.push({role:"source_checker_successor",path:checker.path,before:null,after:checker,complete_UTF8:all.checker.raw});
  const descriptor=clone(input.optimizer_successor);
  need(logicalSame(descriptor.actual_role,producer),"new actual optimizer role has whole reviewed bytes");
  const proof=JSON.parse(all.optimizer_component.raw);
  need(proof.complete_before_UTF8===all.optimizer_before.raw &&
    proof.complete_after_UTF8===all.optimizer_after.raw &&
    proof.complete_restored_UTF8===all.optimizer_before.raw &&
    proof.edits.length===1,"complete fixed optimizer component");
  const oe=proof.edits[0];
  need(all.optimizer_before.raw.replace(oe.before,oe.after)===all.optimizer_after.raw &&
    all.optimizer_after.raw.replace(oe.after,oe.before)===all.optimizer_before.raw,
    "original optimizer whole reviewed inverse");
  const checkerProof=JSON.parse(all.checker_proof.raw);
  let forward=all.old_checker.raw;
  for(const e of checkerProof.literal_edits){
    need(forward.split(e.before).length===2,"checker forward unique");
    need(H.utf8(forward.slice(0,forward.indexOf(e.before))).length===e.offset_bytes,"checker sequential offset");
    forward=forward.replace(e.before,e.after);
  }
  need(forward===all.checker.raw&&checkerProof.complete_after_UTF8===forward,"complete new checker forward");
  for(const e of [...checkerProof.literal_edits].reverse()) forward=forward.replace(e.after,e.before);
  need(forward===all.old_checker.raw&&checkerProof.complete_restored_UTF8===forward,"complete new checker inverse");
  let q=jsonBegin("E");
  need(logicalSame(q.value.population_modules.optimizer_cases,descriptor.parent_role),"old actual optimizer role");
  need(logicalSame(q.value.execution_modules.source_checker,all.old_checker.pin),"old execution SOURCE checker");
  change(q,["population_modules","optimizer_cases"],producer);
  change(q,["execution_modules","source_checker"],checker);
  change(q,["entry_points","SOURCE","path"],checker.path);
  change(q,["basis_files",producer.path],id3(producer));
  change(q,["basis_files",descriptor.complete_forward_inverse.path],id3(descriptor.complete_forward_inverse));
  change(q,["production_files",checker.path],id3(checker));
  change(q,["python_compile_population"],[...q.value.python_compile_population,producer.path,checker.path].sort());
  change(q,["optimizer_population_successor"],descriptor);
  need(logicalSame(q.value.historical_complete_sources,JSON.parse(all.E.raw).historical_complete_sources),
       "all actual historical optimizer aliases unchanged");
  need(q.value.python_compile_population.length===24&&new Set(q.value.python_compile_population).size===24,
       "all old22 compile sources plus two explicit new producers");
  const E=jsonFinish(q);
  q=jsonBegin("R19");change(q,["basis_files","parent_execution_contract"],E);const R19=jsonFinish(q);
  q=jsonBegin("scalar");change(q,["basis_files","parent_execution_contract"],E);
  change(q,["basis_files","parent_reductions19_execution"],R19);const scalar=jsonFinish(q);
  q=jsonBegin("saved");change(q,["parent_scalar_execution"],scalar);
  change(q,["production_files","worker"],savedPin);const saved=jsonFinish(q);
  q=jsonBegin("view");change(q,["parent_scalar_execution"],scalar);const view=jsonFinish(q);
  q=jsonBegin("permute");change(q,["parent_scalar_execution"],scalar);const permute=jsonFinish(q);
  const active={E,R19,scalar,saved,view,permute};
  q=jsonBegin("downstream");
  change(q,["execution_contract"],E);
  change(q,["original_population_SOURCE_checker"],checker);
  change(q,["reductions19_contract"],R19);
  change(q,["scalar61_contract"],scalar);
  change(q,["separate_root_retained_Saved_diagnostic","execution_contract"],saved);
  change(q,["separate_root_retained_Saved_diagnostic","worker"],savedPin);
  change(q,["separate_nonzero_view_diagnostic","execution_contract"],view);
  const replacements=[savedPin,E,R19,scalar,saved,view,permute];
  const byPath=Object.fromEntries(replacements.map(p=>[p.path,p]));
  let updated=0;
  const rows=q.value.source_files.map(p=>{
    if(!byPath[p.path])return p; updated++;
    return Object.fromEntries(Object.keys(p).map(k=>[k,byPath[p.path][k]]));
  });
  need(updated===7,"seven existing live SOURCE pins updated");
  for(const p of [producer,checker,descriptor.complete_forward_inverse]){
    need(!rows.some(r=>r.path===p.path),"new runtime bound source is a new unique path "+p.path);
    rows.push(p);
  }
  rows.sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
  need(rows.length===447&&new Set(rows.map(p=>p.path)).size===447,"all447 complete current SOURCE inputs");
  change(q,["source_files"],rows);
  change(q,["source_files_count"],447);
  change(q,["actual47_52_execution_successor"],{
    schema:"heptatorch.actual47-52.complete-source-successor.v1",
    before_downstream:all.downstream.pin,optimizer_population_successor:descriptor,
    new_SOURCE_checker:checker,retained_saved_consumer:{before:all.saved_before.pin,after:savedPin},
    current_execution_declarations:active,source_files_before:444,source_files_after:447,
    immutable_parent_P_S_N_and_runtime_unchanged:true,
    all_historical_source_aliases_and_derivations_unchanged:true,
    original135_126_21_and_all_diagnostic_populations_unchanged:true,
    all_original_strict_Owner_EOF_process_and_saved_proof_guards_retained:true,
    actual_CPython:false,actual_native:false,actual_Torch:false
  });
  const downstream=jsonFinish(q);

  const literal = (q,before,after,required=false) => {
    const offsets=[];let pos=q.raw.indexOf(before);
    while(pos!==-1){offsets.push(pos);pos=q.raw.indexOf(before,pos+before.length);}
    if(!offsets.length){need(!required,"required complete literal "+before);return;}
    need(before!==after,"actual literal change");
    q.edits.push({kind:"sequential_ASCII_literal",before,after,occurrences:offsets.length,
      offsets_in_current_before_bytes:offsets,
      offsets_in_current_after_bytes:offsets.map((x,i)=>x+i*(after.length-before.length))});
    q.raw=q.raw.split(before).join(after);
  };
  const rebind = (q,old,next) => {
    if(!q.raw.includes(old.sha256))return;
    for(const space of ["", " "]){
      const a='"bytes":'+space+old.bytes+','+space+'"sha256":'+space+'"'+old.sha256+'"';
      const b='"bytes":'+space+next.bytes+','+space+'"sha256":'+space+'"'+next.sha256+'"';
      literal(q,a,b);
    }
    const bound='len(config_raw) == '+old.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+old.sha256+'"';
    const newer='len(config_raw) == '+next.bytes+' and hashlib.sha256(config_raw).hexdigest() == "'+next.sha256+'"';
    literal(q,bound,newer);
    literal(q,old.sha256,next.sha256);
    need(!q.raw.includes(old.sha256),"no stale active workflow digest "+q.key+" "+old.path);
  };
  const expectedSteps={combined:67,installation:10,permute_source:4,interfaces:50};
  const oldNew=[[all.E.pin,E],[all.R19.pin,R19],[all.scalar.pin,scalar],[all.saved.pin,saved],
    [all.view.pin,view],[all.permute.pin,permute],[all.downstream.pin,downstream],
    [all.saved_before.pin,savedPin]];
  for(const key of ["combined","installation","permute_source","interfaces"]){
    const original=all[key], row={key,raw:original.raw,edits:[]};
    need(!/[^\x00-\x7f]/.test(original.raw),"exact ASCII workflow offsets "+key);
    for(const[old,next]of oldNew)rebind(row,old,next);
    if(key!=="permute_source"){
      literal(row,all.old_checker.pin.path,checker.path,true);
      rebind(row,all.old_checker.pin,checker);
    }
    if(key==="combined"||key==="interfaces"){
      literal(row,'config["source_files_count"] == len(config["source_files"]) == 444',
        'config["source_files_count"] == len(config["source_files"]) == 447',true);
      literal(row,'len({pin["path"] for pin in config["source_files"]}) == 444',
        'len({pin["path"] for pin in config["source_files"]}) == 447',true);
      literal(row,'all444 ','all447 ',true);
    }
    const after=pin(original.pin.path,row.raw), restoredSteps=original.raw.split(/^      - name:/m);
    const currentSteps=row.raw.split(/^      - name:/m);
    need(restoredSteps.length===expectedSteps[key]+1&&currentSteps.length===restoredSteps.length,
      "all original workflow steps retained "+key);
    const originalNames=(original.raw.match(/^      - name:.*$/gm)||[]);
    need(same(originalNames,row.raw.match(/^      - name:.*$/gm)||[]),"all original workflow names/order "+key);
    let reverse=row.raw;
    for(const e of [...row.edits].reverse()){
      for(const offset of [...e.offsets_in_current_after_bytes].reverse()){
        need(reverse.slice(offset,offset+e.after.length)===e.after,"exact sequential inverse offset "+key);
        reverse=reverse.slice(0,offset)+e.before+reverse.slice(offset+e.after.length);
      }
    }
    need(reverse===original.raw,"whole complete workflow inverse "+key);
    outputs.push({role:key,path:after.path,before:original.pin,after,complete_UTF8:row.raw});
    records[key]=outputs[outputs.length-1];
    inverses.push({role:key,path:after.path,kind:"complete_workflow_literal_edits",
      before:original.pin,after,edits:row.edits,
      complete_before_UTF8:original.raw,complete_after_UTF8:row.raw,complete_restored_UTF8:reverse,
      unchanged_step_indices:currentSteps.slice(1).map((x,i)=>x===restoredSteps[i+1]?i:null).filter(x=>x!==null),
      original_step_count:expectedSteps[key],after_step_count:expectedSteps[key]});
  }
  const unchanged=["P","T","B","sub12","sub18","mse20","python_source"];
  for(const key of unchanged)need(!outputs.some(x=>x.path===all[key].pin.path),"unchanged scope "+key);
  need(outputs.length===14&&new Set(outputs.map(x=>x.path)).size===14,"exact14 production outputs");
  const savedInverse=JSON.parse(all.saved_component.raw);
  need(savedInverse.complete_before_UTF8===all.saved_before.raw &&
       savedInverse.complete_after_UTF8===all.saved_after.raw &&
       savedInverse.complete_restored_UTF8===all.saved_before.raw,"complete saved component body closure");
  return {
    schema:"heptatorch.actual47-52.complete-canonical-successor-return.v1",
    outputs,inverses,checks,check_count:checks.length,optimizer_population_successor:descriptor,
    changed_existing_production:12,new_execution_paths:2,
    unchanged_current_roles:unchanged.map(key=>({role:key,pin:all[key].pin})),
    source_files_before:444,source_files_after:447,
    producer_Runtime_and_EventJournal_unchanged:true,
    all_original_numeric_counts_and_guards_retained:true,
    actual_CPython:false,actual_native:false,actual_Torch:false
  };
}
