"use strict";
function deriveTypedNoADRootRelease(I,B,H) {
  const checks=[];
  const need=(v,m)=>{if(!v)throw Error(m);checks.push(m);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function identity(raw){return H.identity(raw);}
  function take(p,label){
    const raw=B[p.blob_sha]; need(typeof raw==="string","whole input: "+label);
    const q=identity(raw);
    for(const k of ["blob_sha","bytes","sha256"])need(q[k]===p[k],"input "+label+" "+k);
    return raw;
  }
  function one(raw,old,value,label){
    const at=raw.indexOf(old);
    need(at>=0&&raw.indexOf(old,at+1)<0,"unique complete edit: "+label);
    return {offset:at,before:old,after:value,result:raw.slice(0,at)+value+raw.slice(at+old.length)};
  }
  function functions(raw){
    const rows=[];
    for(const m of raw.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\)[^\n]* entry\([^\n]*\)\n/gm)){
      const end=raw.indexOf("\nend\n",m.index); if(end<0)throw Error("missing whole function end");
      rows.push({name:m[1],offset:m.index,source:raw.slice(m.index,end+5)});
    }
    if(new Set(rows.map(x=>x.name)).size!==rows.length)throw Error("duplicate function");
    return rows;
  }
  const calls=raw=>[...raw.matchAll(/"function"\s*:\s*"([A-Za-z_]\w*)"/g)].map(m=>m[1]);
  const sortedSet=xs=>[...new Set(xs)].sort();
  function blocks(body){
    const ms=[...body.matchAll(/^block ([A-Za-z_]\w*)\(([^\n]*)\)\n/gm)];
    return ms.map((m,n)=>({name:m[1],parameters:m[2],source:body.slice(m.index,n+1<ms.length?ms[n+1].index:body.lastIndexOf("end\n"))}));
  }
  function structure(name,body){
    const ff=functions(body); need(ff.length===1&&ff[0].name===name&&ff[0].source===body,"one complete function "+name);
    const bs=blocks(body), defs=[...body.matchAll(/^  ([A-Za-z_]\w*):[A-Za-z0-9_]+ =/gm)].map(x=>x[1]);
    const ps=bs.flatMap(b=>b.parameters?b.parameters.split(",").map(p=>p.split(":")[0]):[]);
    need(new Set(bs.map(b=>b.name)).size===bs.length,"unique block labels "+name);
    need(new Set([...defs,...ps]).size===defs.length+ps.length,"unique SSA definitions "+name);
    need(bs.every(b=>(b.parameters?b.parameters.split(",").length:0)<=16),"original block argument bound "+name);
    const header=body.match(/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/);
    need(!!header&&bs.find(b=>b.name===header[5])?.parameters===header[2],"exact header-entry parameters "+name);
    let edges=0;
    for(const line of body.split("\n")){
      const j=line.startsWith("  jump "),b=line.startsWith("  branch ");
      if(!j&&!b)continue;
      const ts=[...line.matchAll(/([A-Za-z_]\w*)\(([^()]*)\)/g)];
      need(ts.length===(j?1:2),"whole edge syntax "+name+" "+edges);
      for(const t of ts){
        const block=bs.find(x=>x.name===t[1]), n=t[2]?t[2].split(",").length:0;
        need(!!block&&(block.parameters?block.parameters.split(",").length:0)===n,"declared target and arity "+name+" "+edges);
        edges++;
      }
    }
    return {blocks:bs.length,definitions:defs.length,block_parameters:ps.length,edges,calls:calls(body).length};
  }
  need(I.schema==="heptatorch.typed-permute-noad.root-release.fixed-input.v1","fixed input schema");
  const raw=take(I.roles.original_unit49,"original unit49");
  const parentText=take(I.roles.parent_component,"parent component"),parent=JSON.parse(parentText);
  const fixture=JSON.parse(take(I.roles.actual_fixture,"actual fixture"));
  const actual=JSON.parse(take(I.roles.actual_failure,"actual failure"));
  const construction=JSON.parse(take(I.roles.parent_construction,"parent construction"));
  take(I.roles.original_structure,"original structure checker");
  need(fixture.paired_cases===70&&fixture.native_only_controls===15&&fixture.full_comparisons_planned===140,"original 70/15/140 population unchanged");
  need(fixture.per_child_timeout_seconds===600&&fixture.empty_owner_proofs_per_cold_execution===16,"original timeout and Owner proof population");
  need(actual.case_name==="float16/root-first","original observed failing case");
  need(parent.changed_functions.length===2&&parent.added_functions.length===0&&parent.moves.length===0,"exact two-function typed parent");
  need(construction.complete_unit_metrics.find(x=>x.name===I.unit_name).pin.blob_sha===I.roles.original_unit49.blob_sha,"actual typed image used original unit49");
  need(construction.main.core_functions===4005&&construction.main.native_definitions===4033&&construction.main.objects===64,"parent core/native/object counts");
  for(const p of I.roles.parent_units){
    const unit=take(p,"unchanged typed unit "+p.path);
    const item=parent.unit_rows.find(x=>x.after.blob_sha===p.blob_sha);
    need(!!item&&same(item.after,p),"typed parent whole unit pin");
    for(const f of parent.changed_functions.filter(x=>x.unit===item.name)){
      need(unit.includes(f.after.source),"parent typed after function present "+f.name);
      need(identity(f.after.source).sha256===f.after.sha256,"parent typed whole function identity "+f.name);
    }
  }
  const oldFunctions=functions(raw),before=oldFunctions.find(x=>x.name===I.function_name);
  need(!!before&&identity(before.source).blob_sha==="29de0df847839db04aeb389d02291a896748c876","fixed whole original half release function");
  need(oldFunctions.length===99,"original unit49 complete 99 definitions");
  const old='  v12:bool = bool.or(v9,v11)\n';
  const replacement=
    '  view_requires_offset:u64 = const() {"value":32}\n'+
    '  view_requires_address:u64 = int.add.wrap(v4,view_requires_offset)\n'+
    '  view_requires:u64 = call(classify_s,view_requires_address) {"function":"main3884calls_getw_49"}\n'+
    '  view_has_grad:bool = compare.ne(view_requires,v8)\n'+
    '  view_hold_offset:u64 = const() {"value":600}\n'+
    '  view_hold_address:u64 = int.add.wrap(v4,view_hold_offset)\n'+
    '  view_hold_count:u64 = call(classify_s,view_hold_address) {"function":"main3884calls_getw_49"}\n'+
    '  view_not_held:bool = compare.eq(view_hold_count,v8)\n'+
    '  leaf_admission:bool = bool.or(view_has_grad,view_not_held)\n'+
    '  retained_leaf:bool = bool.and(v9,leaf_admission)\n'+
    '  v12:bool = bool.or(retained_leaf,v11)\n';
  const edit=one(before.source,old,replacement,"half kind0 classification");
  need(edit.offset===742,"fixed source offset");
  const after=edit.result,reverse=one(after,replacement,old,"whole function inverse");
  need(reverse.result===before.source,"whole function inverse bytes");
  const unitEdit=one(raw,before.source,after,"unit49 whole function");
  const afterRaw=unitEdit.result;
  const unitReverse=one(afterRaw,after,before.source,"whole unit49 inverse");
  need(unitReverse.result===raw,"whole original unit49 restored");
  const afterFunctions=functions(afterRaw);
  need(same(oldFunctions.map(x=>x.name),afterFunctions.map(x=>x.name)),"all original definitions and order");
  for(let n=0;n<oldFunctions.length;n++){
    if(oldFunctions[n].name===I.function_name)continue;
    need(oldFunctions[n].source===afterFunctions[n].source,"unchanged whole unit49 function "+oldFunctions[n].name);
  }
  need(raw.slice(0,oldFunctions[0].offset)===afterRaw.slice(0,afterFunctions[0].offset),"whole exports imports and declarations unchanged");
  const aBlocks=blocks(before.source),bBlocks=blocks(after);
  need(same(aBlocks.map(x=>x.name),bBlocks.map(x=>x.name)),"all original block labels and order");
  need(same(aBlocks.filter(x=>x.name!=="classify"),bBlocks.filter(x=>x.name!=="classify")),"all non-classify blocks byte-identical including AD validators");
  need(before.source.split("\n")[0]===after.split("\n")[0],"original function ABI effects and entry unchanged");
  const oldStats=structure(I.function_name,before.source),newStats=structure(I.function_name,after);
  need(newStats.calls-oldStats.calls===2&&newStats.definitions-oldStats.definitions===10,"exact two reads and ten SSA definitions");
  need(same(sortedSet(calls(before.source)),sortedSet(calls(after))),"same complete callee set");
  const getw=oldFunctions.find(x=>x.name==="main3884calls_getw_49");
  need(!!getw&&getw.source==='fn main3884calls_getw_49(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"getw"}\n  ret(v2)\nend\n',"existing local read-only getter ABI and whole body");
  const unitOldCalls=calls(raw),unitNewCalls=calls(afterRaw),local=new Set(oldFunctions.map(x=>x.name));
  need(unitNewCalls.length===unitOldCalls.length+2,"whole unit exact call-site delta");
  need(unitNewCalls.filter(x=>!local.has(x)).length===unitOldCalls.filter(x=>!local.has(x)).length,"whole unit external call count unchanged");
  const truth=[];
  for(const kind of [0,25,17,51])for(const requires of [0,1,2])for(const holds of [0,1,4294967295])for(const outer of [false,true]){
    const oldSelect=outer&&(kind===0||kind===25);
    const newSelect=outer&&((kind===0&&(requires!==0||holds===0))||kind===25);
    const changed=oldSelect!==newSelect;
    need(changed===(outer&&kind===0&&requires===0&&holds!==0),"bounded selector class "+truth.length);
    truth.push({kind,requires,root_hold_count:holds,outer_guards_accept:outer,before_selects_AD_validator:oldSelect,after_selects_AD_validator:newSelect,changed});
  }
  const afterUnit={path:I.output_prefix+"units/"+I.unit_name+".hepta",...identity(afterRaw)};
  const changedFunction={
    name:I.function_name,unit:I.unit_name,
    before:{...identity(before.source),source:before.source},
    after:{...identity(after),source:after},
    literal_edit:{offset:edit.offset,before:old,after:replacement},
    before_unit:I.roles.original_unit49,after_unit:afterUnit
  };
  const component=JSON.parse(parentText);
  component.schema="heptatorch.typed-permute-noad.root-first-release.complete-component.v1";
  component.status="PASS_COMPLETE_SOURCE_INVERSE_PENDING_ACTUAL_NATIVE";
  component.parent_component=I.roles.parent_component;
  component.original_failure=I.roles.actual_failure;
  component.changed_functions=[changedFunction,...parent.changed_functions];
  component.unit_rows=[{name:I.unit_name,production_path:I.roles.original_unit49.path,before:I.roles.original_unit49,after:afterUnit},...parent.unit_rows];
  component.source_profile={...parent.source_profile,additional_calls:parent.source_profile.additional_calls+2,root_release:{
    changed_function:I.function_name,no_new_function:true,no_new_callee:true,
    added_local_reads:2,added_external_calls:0,added_blocks:0,
    only_newly_delegated_class:"selected half kind0 with requires_grad=0 and positive root view holds; original public/incoming guards retained",
    target:"original halfmmad2962_previous_tensor_row_release fallback and original generic held-root release chain",
    AD_leaf_and_matmul_validation_bodies_unchanged:true,original_reference_counts_and_Storage_Version_release_bodies_unchanged:true,
    actual_native_after_change:false
  }};
  component.root_release_function_checks={before:oldStats,after:newStats,all_other_unit49_functions_unchanged:98,selector_classes:truth.length};
  const componentText=JSON.stringify(component,null,2)+"\n";
  need(same(component.changed_functions.slice(1),parent.changed_functions),"two original typed function records unchanged");
  need(same(component.unit_rows.slice(1),parent.unit_rows),"two original typed whole units unchanged");
  const expectedMain={...construction.main,all_calls:construction.main.all_calls+2};
  const expectedProbe={...construction.probe,all_calls:construction.probe.all_calls+2};
  return {
    schema:"heptatorch.typed-permute-noad.root-release.complete-generation.v1",
    status:"PASS_FINITE_SOURCE_DERIVATION_PENDING_FULL64_AND_ACTUAL",
    input:identity(JSON.stringify(I,null,2)+"\n"),
    checked:checks.length,checks,
    function_change:changedFunction,
    complete_function_inverse:{...identity(reverse.result),source:reverse.result},
    complete_unit_forward_inverse:{
      before:{pin:I.roles.original_unit49,source:raw},
      after:{pin:afterUnit,source:afterRaw},
      inverse:{...identity(unitReverse.result),source:unitReverse.result},
      offset:unitEdit.offset
    },
    complete_component:{pin:{path:I.output_prefix+"complete-component.json",...identity(componentText)},source:componentText},
    original_parent_component_whole_inverse:{...identity(parentText),source:parentText},
    selector_truth_classes:truth,
    source_call_delta_only:{main:expectedMain,probe:expectedProbe,full64_graph_recomputed:false},
    unchanged_actual_gates:{paired_per_cold:70,native_only_per_cold:15,cross_backend_pairs:140,empty_Owner_per_cold:16,per_child_timeout_seconds:600},
    actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,original_native_failure_preserved:true,
    actual_Owner_rollback_proven:false,numerical_qualification:false
  };
}
