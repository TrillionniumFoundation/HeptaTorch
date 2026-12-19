function reviewMainSaved6Domain(closureRaw, followupRaw, identity) {
  "use strict";
  const checks=[];
  const check=(name,condition,details=null)=>{if(!condition)throw new Error("SOURCE_REVIEW: "+name+" "+JSON.stringify(details));checks.push({name,passed:true,details});};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const C=JSON.parse(closureRaw),F=JSON.parse(followupRaw);
  check("fixed complete closure",eq(identity(closureRaw),{bytes:659134,sha256:"6e00eac338982bcab8cdf7303210b8ed8b2cf947108bfe44daefdfd0415c641c"}));
  check("fixed complete followup",eq(identity(followupRaw),{bytes:20199,sha256:"36f63d46167c0b023db9c68cd11d6a781acf5cd32a48c8d17b21ff0e553dbf85"}));
  check("same current source",eq(C.parents.main,F.source));
  check("main3727 exact whole identity",eq(C.parents.main.source,{bytes:11992049,sha256:"98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836"}));
  check("donor3439 exact whole identity",eq(C.parents.donor.source,{bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}));
  const old=C.complete_old_exclusion63,reuse=C.complete_reused_exclusion44,draft=C.complete_draft_exclusion19,map=C.complete_mapping;
  check("exact 63/44/19 populations",old.length===63&&reuse.length===44&&draft.length===19);
  const O=Object.fromEntries(old.map(x=>[x.name,x]));
  const T=Object.fromEntries([...reuse,...draft].map(x=>[x.name,x]));
  const S=Object.fromEntries(C.complete_selected_function_facts.map(x=>[x.name,x]));
  const X=Object.fromEntries(F.complete_bodies.map(x=>[x.name,x]));
  check("no duplicated original or target names",Object.keys(O).length===63&&Object.keys(T).length===63);
  check("63 exact mapping keys",eq(Object.keys(map).sort(),Object.keys(O).sort()));
  check("63 injective destinations",new Set(Object.values(map)).size===63&&Object.values(map).every(x=>Object.hasOwn(T,x)));
  const inverse=Object.fromEntries(Object.entries(map).map(([a,b])=>[b,a]));
  function header(body) {
    const m=body.match(/^fn ([A-Za-z_0-9]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/);
    if(!m)throw new Error("whole function header");
    const fields=s=>s? s.split(",").map(t=>t.trim()):[];
    const params=fields(m[2]).map(t=>{const a=t.split(":");if(a.length!==2)throw new Error("parameter");return {name:a[0],type:a[1]};});
    return {name:m[1],parameters:params,abi:{params:params.map(x=>x.type),results:fields(m[3]),effects:fields(m[4])},entry:m[5],raw:m[0]};
  }
  function calls(body) {
    return Array.from(body.matchAll(/^  ([A-Za-z_0-9]+):([A-Za-z_0-9]+) = call\(([^)]*)\) \{"function":"([A-Za-z_0-9]+)"\}$/gm),
      m=>({result:m[1],result_type:m[2],args:m[3]?m[3].split(","):[],target:m[4],line:m[0],offset:m.index}));
  }
  function renamed(body,mapping) {
    return body.replace(/^fn ([A-Za-z_0-9]+)(?=\()/,(_m,n)=>"fn "+(mapping[n]||n))
      .replace(/"function":"([A-Za-z_0-9]+)"/g,(_m,n)=>'"function":"'+(mapping[n]||n)+'"');
  }
  function edits(body,mapping) {
    const rows=[],name=header(body).name;
    if(mapping[name]!==name)rows.push({before_offset:3,before:name,after:mapping[name]});
    for(const m of body.matchAll(/"function":"([A-Za-z_0-9]+)"/g)) {
      if(mapping[m[1]]!==m[1])rows.push({before_offset:m.index+12,before:m[1],after:mapping[m[1]]});
    }
    rows.sort((a,b)=>a.before_offset-b.before_offset);
    let delta=0;
    for(const r of rows){r.after_offset=r.before_offset+delta;delta+=r.after.length-r.before.length;}
    return rows;
  }
  const records=[];
  for(const o of old) {
    const t=T[map[o.name]],a=header(o.body),b=header(t.body),ren=renamed(o.body,map),rows=edits(o.body,map);
    check(o.name+": full original identity",eq(identity(o.body),o.identity));
    check(o.name+": exact original name",a.name===o.name);
    check(o.name+": exact target name",b.name===map[o.name]&&t.name===map[o.name]);
    if(t.identity)check(o.name+": existing target identity",eq(identity(t.body),t.identity));
    check(o.name+": full name-only forward",ren===t.body);
    check(o.name+": full global name-only inverse",renamed(t.body,inverse)===o.body);
    let f="",at=0;
    for(const r of rows){check(o.name+": token before "+r.before_offset,o.body.slice(r.before_offset,r.before_offset+r.before.length)===r.before);f+=o.body.slice(at,r.before_offset)+r.after;at=r.before_offset+r.before.length;}
    f+=o.body.slice(at);
    check(o.name+": position forward",f===t.body);
    let back=t.body;
    for(const r of rows.slice().reverse()){check(o.name+": token after "+r.after_offset,back.slice(r.after_offset,r.after_offset+r.after.length)===r.after);back=back.slice(0,r.after_offset)+r.before+back.slice(r.after_offset+r.after.length);}
    check(o.name+": position inverse",back===o.body);
    check(o.name+": identical ABI/effects",eq(a.abi,b.abi)&&a.entry===b.entry);
    const oc=calls(o.body),tc=calls(t.body);
    check(o.name+": all function-call attributes consumed",(o.body.match(/"function":/g)||[]).length===oc.length);
    check(o.name+": every callee within complete closed domain",oc.every(q=>Object.hasOwn(O,q.target)));
    check(o.name+": exact ordered call args/results",eq(oc.map(q=>({target:map[q.target],args:q.args,result:q.result,type:q.result_type})),tc.map(q=>({target:q.target,args:q.args,result:q.result,type:q.result_type}))));
    check(o.name+": caller/callee ABI",oc.every(q=>{const h=header(O[q.target].body);return q.args.length===h.abi.params.length&&h.abi.results.length===1&&q.result_type===h.abi.results[0];}));
    records.push({original:o.name,target:t.name,existing:reuse.some(x=>x.name===t.name),original_identity:identity(o.body),target_identity:identity(t.body),abi:a.abi,complete_name_token_edits:rows,complete_calls:oc.map(q=>({target:q.target,mapped_target:map[q.target],args:q.args,result:q.result,result_type:q.result_type}))});
  }
  const color=new Map(),order=[],visiting=[];
  function visit(n){if(color.get(n)===2)return;if(color.get(n)===1)throw new Error("source call cycle "+[...visiting,n].join("→"));color.set(n,1);visiting.push(n);for(const c of calls(O[n].body))visit(c.target);visiting.pop();color.set(n,2);order.push(n);}
  for(const n of Object.keys(O))visit(n);
  check("all63 complete call DAG",order.length===63);
  const fullFactRecords=[];
  for(const [kind,rows]of [["selected",C.complete_selected_function_facts],["followup",F.complete_bodies]]) {
    for(const r of rows){check(kind+":"+r.name+" complete identity",eq(identity(r.body),r.identity));check(kind+":"+r.name+" exact header",header(r.body).name===r.name);fullFactRecords.push({kind,name:r.name,identity:r.identity,origin:r.origin||"main3727",callees:calls(r.body).map(x=>x.target)});}
  }
  function blockRows(body) {
    const a=Array.from(body.matchAll(/^block ([A-Za-z_0-9]+)\(([^)]*)\)\n/gm));
    return a.map((m,i)=>({name:m[1],params:m[2],body:body.slice(m.index,i+1<a.length?a[i+1].index:body.lastIndexOf("end\n"))}));
  }
  function CFG(body) {
    const rows=blockRows(body),names=rows.map(x=>x.name),out={};
    for(const r of rows){
      const term=r.body.trimEnd().split("\n").at(-1).trim();
      let targets=[];
      if(term.startsWith("jump ")){const m=term.match(/^jump ([A-Za-z_0-9]+)\(([^)]*)\)$/);if(!m)throw new Error("jump");targets=[m[1]];}
      else if(term.startsWith("branch ")){const m=term.match(/^branch [A-Za-z_0-9]+ ([A-Za-z_0-9]+)\(([^)]*)\) ([A-Za-z_0-9]+)\(([^)]*)\)$/);if(!m)throw new Error("branch");targets=[m[1],m[3]];}
      else if(!/^ret\([^)]*\)$/.test(term))throw new Error("return "+term);
      if(targets.some(x=>!names.includes(x)))throw new Error("missing target");
      out[r.name]={successors:targets,terminator:term,body:r.body};
    }
    return out;
  }
  function reachable(g,start,end,removed=[]) {
    const seen=new Set(removed),q=[start];
    while(q.length){const n=q.pop();if(seen.has(n))continue;if(n===end)return true;seen.add(n);q.push(...g[n].successors);}
    return false;
  }
  function has(name,body,text){check(name,body.includes(text));}
  function exactCalls(name,body,expected){check(name,eq(calls(body).map(x=>x.target),expected));}
  const graph=O.ranknf32dag_graph.body,probe=S.saved6prefix_v1_probe.body,select=S.saved6prefix_v1_select.body,err7=S.retainedfreed57_v1_select.body;
  const g=CFG(graph),p=CFG(probe),s=CFG(select),e=CFG(err7);
  for(const [tag,b,cf]of [["oldgraph",graph,g],["probe",probe,p]]) {
    check(tag+": sole normal return restores original error",Object.entries(cf).filter(([,x])=>x.successors.length===0).map(([n])=>n).join(",")==="return");
    has(tag+": saved error restored",cf.return.body,'call(return_s,v76,return_saved) {"function":"putw"}');
    check(tag+": no return bypass after first mark",!reachable(cf,"mark_root","return",["cleanup_begin"]));
    check(tag+": preflight fail has no 416 write",calls(cf.preflight_word.body).every(x=>x.target!=="putw"));
    has(tag+": preflight scans descriptor416",cf.preflight_word.body,'v10:u64 = const() {"value":416}');
    has(tag+": preflight nonzero returns before mark",cf.preflight_word.terminator,"return(preflight_word_s,preflight_word_saved,v13)");
    has(tag+": descending cleanup to root",cf.cleanup_begin.body,"cleanup_begin_root,cleanup_begin_result)");
    has(tag+": cleanup writes zero416",cf.cleanup_word.body,'v73:u64 = call(cleanup_word_s,v72,v70) {"function":"putw"}');
    has(tag+": cleanup decrements",cf.cleanup_word.body,"int.sub.wrap(cleanup_word_index,v74)");
    check(tag+": clears current node before validation",cf.validate_node.body.indexOf('{"function":"putw"}')<cf.validate_node.body.indexOf('{"function":"ranknf32dag_node_local"}'));
  }
  has("probe selected retention must be disabled",p.node_retention_flag.body,"pf_disabled:bool = compare.eq(pf_flag,pf_zero)");
  has("probe rejects retained selected node",p.node_retention_flag.terminator,"cleanup_begin(pf_s,pf_root,pf_saved,pf_zero)");
  has("probe stale witness check0",p.saved_decline.body,"pd_failed:bool = compare.eq(pd_checked,pd_zero)");
  has("probe stale witness error6",p.saved_decline.body,'pd_six:u64 = const() {"value":6}');
  has("probe witness conjunction",p.saved_decline.body,"pd_stale:bool = bool.and(pd_failed,pd_version)");
  has("probe remembers witness only SSA",p.saved_remember.body,"jump validate_next(pm_s,pm_root,pm_saved,pm_index,pm_one)");
  exactCalls("probe remember only restores header",p.saved_remember.body,["putw"]);
  has("probe success result2",p.validate.body,"pv_result:u64 = select(pv_stale,pv_two,pv_one)");
  has("probe preserves found over clean nodes",p.saved_check.terminator,"validate_next(pc_s,pc_root,pc_saved,pc_index,pc_found)");
  has("select root Saved must pass before probe",s.sv6_root_saved.terminator,"branch sr_good sv6_probe(sr_s,sr_root) restore(sr_s)");
  exactCalls("select original graph guard",s.graph.body,["ranknf32dag_graph"]);
  exactCalls("select root check unchanged callee",s.sv6_root_saved.body,["ranknf32dag_check"]);
  has("select requires probe2",s.sv6_probe.body,'sp_two:u64 = const() {"value":2}');
  has("select root must not be freed",s.descriptor.body,"rf_descriptor_already_freed:bool = compare.eq(rf_descriptor_freed,rf_descriptor_zero)");
  has("select both root Saved handles nonzero",s.descriptor.body,"rf_descriptor_no_saved:bool = bool.and(sv6_saved_left,sv6_saved_right)");
  for(const [tag,b]of [["error6",select],["error7",err7]]) {
    has(tag+": root rank>4",b,"rf_descriptor_extended:bool = compare.gt(rf_descriptor_rank,rf_descriptor_inline_limit)");
    has(tag+": root rank<=64",b,'rf_descriptor_rank_limit:u64 = const() {"value":64}');
    has(tag+": root F32",b,"rf_descriptor_f32:bool = compare.eq(rf_descriptor_dtype,rf_descriptor_zero)");
    has(tag+": root op25",b,'rf_descriptor_matmul_kind:u64 = const() {"value":25}');
    has(tag+": root requires1",b,"rf_descriptor_differentiated:bool = compare.eq(rf_descriptor_requires,rf_descriptor_one)");
    has(tag+": explicit plain F32 seed",b,"rf_seed_type_plain_f32:bool = bool.and(rf_seed_type_a,rf_seed_type_b)");
    has(tag+": exact seed validator",b,'{"function":"ranknmmad3128_seed"}');
    check(tag+": no literal4072 access",!b.includes('"value":4072'));
    has(tag+": canonical family guard",b,'rf_canonical_family_at:u64 = const() {"value":4088}');
    has(tag+": original slot bound4096",b,'rf_canonical_original_audit_limit:u64 = const() {"value":4096}');
  }
  check("error7 original extended preserved as distinct semantic predicate",calls(err7).some(x=>x.target==="ranknf32dag_extended")&&!calls(err7).some(x=>x.target==="ranknf32dag_graph"));
  const extended=CFG(O.ranknf32dag_extended.body);
  has("extended rejects original previous_node",extended.old.terminator,"branch v6 finish(old_s,old_saved,v7) graph(old_s,old_node,old_saved)");
  exactCalls("extended graph restores error before graph",extended.graph.body,["putw","ranknf32dag_graph"]);
  has("extended returns with saved error",extended.finish.body,'{"function":"putw"}');
  const oldBasic=O.ranknmmad3128_basic.body,ownedBasic=S.owned_rankn_adam_basic.body,oldGeometry=O.ranknmmad3128_geometry.body,ownedGeometry=S.owned_rankn_adam_geometry.body;
  has("old basic312 participates in zero OR",oldBasic,"v53:u64 = bit.or(v49,v52)");
  has("old basic336 participates in zero OR",oldBasic,"v57:u64 = bit.or(v53,v56)");
  has("owned basic312 no longer forcedzero",ownedBasic,"v53:u64 = bit.or(v49,v9)");
  has("owned basic336 no longer forcedzero",ownedBasic,"v57:u64 = bit.or(v53,v9)");
  has("old geometry312 participates in zero OR",oldGeometry,"v210:u64 = bit.or(v206,v209)");
  has("owned geometry312 no longer forcedzero",ownedGeometry,"v210:u64 = bit.or(v206,v150)");
  check("entire owned geometry differs only header and312OR",oldGeometry.replace(/^fn ranknmmad3128_geometry\(/,"fn owned_rankn_adam_geometry(").replace("v210:u64 = bit.or(v206,v209)","v210:u64 = bit.or(v206,v150)")===ownedGeometry);
  let oldToOwned=oldBasic.replace(/^fn ranknmmad3128_basic\(/,"fn owned_rankn_adam_basic(").replace('"function":"ranknmmad3128_geometry"','"function":"owned_rankn_adam_geometry"').replace("v53:u64 = bit.or(v49,v52)","v53:u64 = bit.or(v49,v9)").replace("v57:u64 = bit.or(v53,v56)","v57:u64 = bit.or(v53,v9)").replace("  v270:u64 = select(v267,v268,v269)","  owned_counts:u64 = call(metadata_s,v4) {\"function\":\"owned_rankn_adam_counts\"}\n  owned_exact:bool = compare.eq(owned_counts,v268)\n  owned_accepted:bool = bool.and(v267,owned_exact)\n  v270:u64 = select(owned_accepted,v268,v269)");
  check("entire owned basic five source changes accounted",oldToOwned===ownedBasic);
  check("isolated leaf uses exact old leaf alias",map.ranknmmad3128_leaf==="owned_rankn_adam_previous_ranknmmad3128_leaf");
  check("isolation mapping does not enter owned branch",!records.some(r=>r.complete_calls.some(x=>["owned_rankn_adam_leaf","owned_rankn_adam_basic","owned_rankn_adam_counts","owned_rankn_adam_geometry"].includes(x.mapped_target))));
  const normalTarget=S.main3692dag_ranknretain_v1_target.body,normalCapture=S.main3692dag_ranknretain_v1_capture.body;
  exactCalls("main normal target unchanged widened leaf/node",normalTarget,["ranknmmad3128_leaf","main3722retain_node"]);
  has("main normal capture retains node validation",normalCapture,'{"function":"main3722retain_node"}');
  has("main normal capture retains numeric copy and accumulate",normalCapture,'{"function":"main3692dag_ranknretain_v1_accumulate"}');
  check("normal graph differs from original only its explicit names",renamed(graph,{ranknf32dag_graph:"main3692dag_ranknf32dag_graph",ranknf32dag_selected:"main3692dag_ranknf32dag_selected",ranknf32dag_mark_parent:"main3692dag_ranknf32dag_mark_parent",ranknf32dag_node_local:"main3692dag_ranknf32dag_node_local"})===X.main3692dag_ranknf32dag_graph.body);
  exactCalls("main current state_header retains legacy then scalar validation",S.state_header.body,["default_scalar_previous_state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid"]);
  has("scalar getter4072",S.runtime_default_scalar_dtype_get.body,'{"value":4072}');
  has("scalar setter4072",X.runtime_default_scalar_dtype_set.body,'{"value":4072}');
  has("scalar setter accepts onlyvalid",X.runtime_default_scalar_dtype_set.body,'{"function":"runtime_default_scalar_dtype_valid"}');
  has("scalar command exact60080",X.runtime_default_scalar_dtype_command.body,'{"value":60080}');
  has("scalar command remaining6words checked",X.runtime_default_scalar_dtype_command.body,'two:u64 = const() {"value":2}');
  has("scalar command record8words",X.runtime_default_scalar_dtype_command.body,'limit:u64 = const() {"value":8}');
  has("scalar query argumentzero",X.runtime_default_scalar_dtype_command.body,"get_valid:bool = compare.eq(garg,get_zero)");
  check("migrate has no direct logical4072write",!X.so_state_migrate.body.includes('"value":4072'));
  return {
    schema:"heptatorch.main3727.saved6-domain-independent-source-review.v1",
    status:"PASS_LIMITED_SOURCE_DOMAIN_MAPPING_FINAL_WIRING_HOLD",
    input_identities:{closure:identity(closureRaw),followup:identity(followupRaw)},
    parents:C.parents,checks,check_count:checks.length,
    complete_mapping_records:records,complete_callee_first_order:order,
    complete_selected_body_inventory:fullFactRecords,
    exact_populations:{original_closed_bodies:63,reused_exact_main_bodies:44,isolated_name_only_bodies:19,selected_bodies:C.complete_selected_function_facts.length,additional_current_bodies:F.complete_bodies.length},
    obligations:[
      "Final selectors must bind error7 extended, error6 graph, probe mark_parent and node_local to this isolated domain; this review does not execute or approve a not-yet-frozen final composer.",
      "The 63-body equivalence covers the closed exclusion domain. Explicit seed/check helpers and final Owner/source binding require their own complete-source evidence.",
      "Retain the complete main owned-aware wrappers, normal numerical workers, audit/current state_header and default-scalar command. Do not replace them with donor validators.",
      "The ordinary-return cleanup proof assumes canonical stable disjoint Owner descriptors, bounded live root and normal HIA returns; it is not a trap-unwind or arbitrary-memory proof.",
      "Default dtype4 preservation across Owner prefix-copy, capacity retry, partial commit and decline still needs final Owner source binding and later authorized public60080 trajectories."
    ],
    execution:{JavaScript_source_checks:true,Python:false,HIA_VM:false,native:false,Torch:false,Owner_memory_observer:false,whole_aggregate_loaded:false,refs_written:false}
  };
}
