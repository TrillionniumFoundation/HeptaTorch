function generateScalarBroadcastComponent(I,U,G) {
  const checks=[], edits=[], replacements=[], additions=[], derivations=[];
  function need(x,label){ checks.push({label,pass:!!x});if(!x)throw new Error(label); }
  function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
  function edit(raw,before,after,label,ledger) {
    const at=raw.indexOf(before);
    need(before.length>0&&at>=0&&raw.indexOf(before,at+before.length)<0,label+": unique before");
    const result=raw.slice(0,at)+after+raw.slice(at+before.length);
    need(result.slice(0,at)+before+result.slice(at+after.length)===raw,label+": full inverse");
    ledger.push({label,offset:at,before,after,before_identity:id(before),after_identity:id(after)});
    return result;
  }
  function apply(name,list) {
    const row=I.functions[name];need(!!row,name+": complete original");
    need(JSON.stringify(id(row.raw))===JSON.stringify(row.identity),name+": original identity");
    let raw=row.raw;const own=[];
    for(const [before,after,label] of list) raw=edit(raw,before,after,name+" / "+label,own);
    let inverse=raw;
    for(const e of [...own].reverse()) {
      need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,name+": exact reverse position");
      inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);
    }
    need(inverse===row.raw,name+": complete before restored");
    replacements.push({name,unit:row.unit,source_unit:row.source_unit,source_range:row.range,before:row.raw,after:raw,before_identity:row.identity,after_identity:id(raw),edits:own});
    edits.push(...own.map(e=>({function:name,...e})));
    return raw;
  }
  const M=I.manual;
  for(const [role,name,unit] of [
    ["word","mse_scalar_broadcast_v1_word",19],
    ["shape","mse_scalar_broadcast_v1_shape_matches",49],
    ["geometry","mse_scalar_broadcast_v1_geometry",49],
    ["contributionWord","mse_scalar_broadcast_v1_contribution_word",49],
    ["contribution","mse_scalar_broadcast_v1_contribution",49]
  ]) {
    need(typeof M[role]==="string"&&M[role].startsWith("fn "+name+"(")&&M[role].endsWith("end\n"),name+": complete new function");
    additions.push({name,unit:"main_callforward_3908_v1_"+String(unit).padStart(2,"0"),body:M[role],identity:id(M[role]),origin:"explicit new implementation"});
  }
  const names={
    mse_f64_v1_cascade_lane:"mse_scalar_broadcast_v1_contribution_cascade",
    mse_f64_v1_group_lane:"mse_scalar_broadcast_v1_contribution_group",
    mse_f64_reduction_v1_sum_word:"mse_scalar_broadcast_v1_contribution_sum"
  };
  for(const oldName of Object.keys(names)) {
    const row=I.functions[oldName];let after=row.raw;
    need(JSON.stringify(id(after))===JSON.stringify(row.identity),oldName+": derivation identity");
    after=after.replace(/\b([A-Za-z0-9_]+)_x\b/g,"$1_node");
    after=after.replace(/\b([A-Za-z0-9_]+)_y(:u64)?\b/g,(_,prefix,decl)=>prefix+"_gradient"+(decl||"")+","+prefix+"_side"+(decl||""));
    for(const [old,nw] of Object.entries(names))after=after.replace(new RegExp("\\b"+old+"\\b","g"),nw);
    after=after.replace(/\bmse_f64_v1_square_word\b/g,"mse_scalar_broadcast_v1_contribution_word");
    const own=[];
    if(oldName==="mse_f64_reduction_v1_sum_word") {
      after=edit(after,
        '  v2:bool = compare.eq(a_lanes,v1)\n  v3:u64 = const() {"value":8}\n  v4:bool = compare.eq(a_lanes,v3)\n  v5:bool = bool.or(v2,v4)\n',
        '  v5:bool = compare.eq(a_lanes,v1)\n',
        "scalar gradient reduction admits only fixed lane4",own);
    }
    need(after.startsWith("fn "+names[oldName]+"(")&&!/\b[A-Za-z0-9_]+_x\b|\b[A-Za-z0-9_]+_y\b/.test(after),oldName+": complete formal transport");
    additions.push({name:names[oldName],unit:"main_callforward_3908_v1_49",body:after,identity:id(after),origin:"same complete fixed native cascade, per-element MSE gradient in place of square"});
    derivations.push({source:oldName,source_unit:row.source_unit,source_range:row.range,before:row.raw,before_identity:row.identity,after,after_identity:id(after),argument_transport:"x -> node; y -> gradient,side; exactly one mutbuf retained",additional_edits:own});
  }
  apply("mse_f64_v1_square_word",[
    ['  v1:u64 = call(a_s,a_x,a_i) {"function":"tget"}\n','  v1:u64 = call(a_s,a_x,a_i) {"function":"mse_scalar_broadcast_v1_word"}\n',"left scalar-aware access"],
    ['  v2:u64 = call(a_s,a_y,a_i) {"function":"tget"}\n','  v2:u64 = call(a_s,a_y,a_i) {"function":"mse_scalar_broadcast_v1_word"}\n',"right scalar-aware access"]
  ]);
  apply("mse_f64_v1_node_valid",[
    ['  v292:u64 = call(shape_s,shape_left,shape_right) {"function":"gradient_shape_matches"}\n','  v292:u64 = call(shape_s,shape_left,shape_right) {"function":"mse_scalar_broadcast_v1_shape_matches"}\n',"exact or scalar geometry only"],
    ['  v301:u64 = const() {"value":8}\n  v302:u64 = int.add.wrap(v284,v301)\n',
     '  broadcast_geometry:u64 = call(shape_s,shape_left,shape_right) {"function":"mse_scalar_broadcast_v1_geometry"}\n  broadcast_p:u64 = call(shape_s,broadcast_geometry) {"function":"dptr"}\n  v301:u64 = const() {"value":8}\n  v302:u64 = int.add.wrap(broadcast_p,v301)\n',"count from broadcast geometry"],
    ['  output_shape:u64 = call(output_s,output_node,output_left) {"function":"gradient_shape_matches"}\n',
     '  output_geometry:u64 = call(output_s,output_left,output_right) {"function":"mse_scalar_broadcast_v1_geometry"}\n  output_shape:u64 = call(output_s,output_node,output_geometry) {"function":"gradient_shape_matches"}\n',"none result matches broadcast geometry"]
  ]);
  const oldStart=I.functions.mse_f64_reduction_v1_contribution.raw.split("block mean(")[0].split("\n").slice(1).join("\n");
  need(oldStart.startsWith("block start(")&&oldStart.endsWith("\n"),"complete old reduction entry");
  const renamedStart=oldStart.replace(/^block start\(/,"block original_start(").replace(/\ba_/g,"original_");
  const dispatch='block start(a_s:mutbuf,a_left:u64,a_right:u64,a_gradient:u64,a_side:u64,a_node:u64)\n'
    +'  original_shape:u64 = call(a_s,a_left,a_right) {"function":"gradient_shape_matches"}\n'
    +'  original_one:u64 = const() {"value":1}\n'
    +'  original_same:bool = compare.eq(original_shape,original_one)\n'
    +'  branch original_same original_start(a_s,a_left,a_right,a_gradient,a_side,a_node) scalar_broadcast(a_s,a_left,a_right,a_gradient,a_side,a_node)\n'
    +renamedStart
    +'block scalar_broadcast(b_s:mutbuf,b_left:u64,b_right:u64,b_gradient:u64,b_side:u64,b_node:u64)\n'
    +'  broadcast_gradient:u64 = call(b_s,b_left,b_right,b_gradient,b_side,b_node) {"function":"mse_scalar_broadcast_v1_contribution"}\n'
    +'  ret(broadcast_gradient)\n';
  apply("mse_f64_reduction_v1_contribution",[[oldStart,dispatch,"new branch only for unequal shapes; complete original entry preserved with formal rename"]]);
  apply("mse_f64_v1_make",[
    ['  v12:u64 = call(shape_s,shape_left,shape_right) {"function":"gradient_shape_matches"}\n','  v12:u64 = call(shape_s,shape_left,shape_right) {"function":"mse_scalar_broadcast_v1_shape_matches"}\n',"scalar geometry admission"],
    ['  v22:u64 = call(count_s,count_left) {"function":"dptr"}\n',
     '  count_geometry:u64 = call(count_s,count_left,count_right) {"function":"mse_scalar_broadcast_v1_geometry"}\n  v22:u64 = call(count_s,count_geometry) {"function":"dptr"}\n',"normalization uses expanded element count"]
  ]);
  apply("mse_f64_reduction_v1_make",[
    ['  shape_valid:u64 = call(shape_s,shape_left,shape_right) {"function":"gradient_shape_matches"}\n','  shape_valid:u64 = call(shape_s,shape_left,shape_right) {"function":"mse_scalar_broadcast_v1_shape_matches"}\n',"scalar geometry admission"],
    ['  left_p:u64 = call(count_s,count_left) {"function":"dptr"}\n',
     '  count_geometry:u64 = call(count_s,count_left,count_right) {"function":"mse_scalar_broadcast_v1_geometry"}\n  left_p:u64 = call(count_s,count_geometry) {"function":"dptr"}\n',"none allocation and sum count use broadcast geometry"],
    ['  left_requires_at:u64 = int.add.wrap(flags_p,requires_offset)\n',
     '  original_left_p:u64 = call(flags_s,flags_left) {"function":"dptr"}\n  left_requires_at:u64 = int.add.wrap(original_left_p,requires_offset)\n',"preserve left scalar gradient flag independent of geometry parent"]
  ]);
  const parse=new Function("return ("+I.parser+");")();
  const all=[...replacements.map(r=>({name:r.name,unit:r.unit,body:r.after})),...additions];
  for(const r of all){
    const fs=parse(r.body);need(fs.length===1&&!fs[0].external&&fs[0].name===r.name&&fs[0].body===r.body,r.name+": complete parse");
    r.ABI={parameters:fs[0].args.map(a=>a.type),results:fs[0].returns,effects:fs[0].effects.slice().sort()};
    const replacement=replacements.find(x=>x.name===r.name);if(replacement)replacement.ABI=r.ABI;
    need(fs[0].args.filter(a=>a.type==="mutbuf").length===1,r.name+": exactly one state mutbuf");
    const blocks=[...r.body.matchAll(/^block ([^(]+)\(([^)]*)\)$/gm)];
    need(blocks.length<=256&&blocks.every(b=>b[2].split(",").filter(Boolean).length<=16),r.name+": original per-function block/argument limits");
  }
  for(const r of replacements) {
    const before=parse(r.before)[0];
    need(JSON.stringify(before.args.map(a=>a.type))===JSON.stringify(r.ABI.parameters)&&JSON.stringify(before.returns)===JSON.stringify(r.ABI.results),r.name+": original ABI unchanged");
  }
  const component={
    schema:"heptatorch.f64-mse-scalar-broadcast.function-component.v1",
    status:"SOURCE_CANDIDATE_NOT_INTEGRATED_OR_EXECUTED",
    source_only:true,
    namespace:"tools/current_runtime/main3908_f64_mse_scalar_broadcast_v1",
    parent:I.parent,
    scope:{dtype:4,width:8,ranks:[0,1,2,3,4],contiguous:true,geometry:"original exact shape or at least one rank0 Tensor",modes:{mean:0,none:1,sum:2},wire_unchanged:[16,60121],kind_unchanged:63292,lanes:4,reference_threads:1,max_numel:16777216,general_nonscalar_broadcast:false,python_tensor_arithmetic:false},
    replacements,additions,moves:[],
    derivations,
    original_protected_functions:I.protected_functions,
    official_sources:I.official_sources,
    arithmetic:{forward:"original square/cascade and rounding order with scalar index0",backward:"norm * (target - other) * upstream per expanded element, then original serial lane4 sum only for scalar parent",empty:"expanded count0; scalar gradient sum(empty)=+0; mean forward follows unchanged zero/zero",same_shape:"complete original contribution branch remains; rank0/rank0 never enters new scalar reduction"},
    source_checks:checks,
    counts:{replacements:replacements.length,additions:additions.length,moves:0,literal_edits:edits.length},
    pending:["complete64 unit composition and compiler limits","independent SOURCE peer","new-image compilation/native gate","independent fixed-Torch population","public adapter binding"],
    native_execution:false,qualification:null
  };
  need(component.counts.replacements===5&&component.counts.additions===8&&component.counts.literal_edits===11,"finite exact edit population");
  return component;
}
