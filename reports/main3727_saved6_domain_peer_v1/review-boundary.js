function reviewMainSaved6Boundary(inputs, baseResult, identity) {
"use strict";
const checks=[];
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const need=(name,ok,details=null)=>{if(!ok)throw new Error("BOUNDARY_SOURCE: "+name+" "+JSON.stringify(details));checks.push({name,passed:true,details});};
const expected={
 closure:{bytes:659134,sha256:"6e00eac338982bcab8cdf7303210b8ed8b2cf947108bfe44daefdfd0415c641c"},
 followup:{bytes:20199,sha256:"36f63d46167c0b023db9c68cd11d6a781acf5cd32a48c8d17b21ff0e553dbf85"},
 handoff:{bytes:189148,sha256:"9e09c0cbc4f0718bfff63cc43bd24c1c76d078d246a1a9b9118d9fd571baeac4"},
 audit:{bytes:168392,sha256:"3286c71e295bc6a671dd63841daf6b7d30ae0b2671437e8e64887820aef6895a"},
 final_three:{bytes:11451,sha256:"f230bb498349833b6fd9ad7e0fc2926357b8dbea5ae7e97601af5051c61941d9"},
 seed:{bytes:69522,sha256:"17e37a48ee86a9c9a52dd5067221368c513285e5bda517be89dc9d2815627d57"}
};
for(const[n,p]of Object.entries(expected))need("complete input "+n,eq(identity(inputs[n]),p));
need("base complete1092result",eq(identity(JSON.stringify(baseResult,null,2)+"\n"),{bytes:427178,sha256:"0f9a52f8b44656df973d454fd36aa1cea8ecb3070198fc35dd202781133f263a"}));
const C=JSON.parse(inputs.closure),F=JSON.parse(inputs.followup),H=JSON.parse(inputs.handoff),A=JSON.parse(inputs.audit),P=JSON.parse(inputs.final_three),Q=JSON.parse(inputs.seed);
const selected=Object.fromEntries(C.complete_selected_function_facts.map(x=>[x.name,x.body]));
const old=Object.fromEntries(C.complete_old_exclusion63.map(x=>[x.name,x.body]));
const currentSeed=Object.fromEntries(Q.complete_current_bodies.map(x=>[x.name,x.body]));
const originalSeed=Object.fromEntries(Q.complete_original_bodies.map(x=>[x.name,x.body]));
const last=Object.fromEntries(P.complete_selected_bodies.map(x=>[x.name,x.complete_body]));
const callNames=b=>Array.from(b.matchAll(/^  \w+:\w+ = call\([^)]*\) \{"function":"(\w+)"\}$/gm),m=>m[1]);
function header(b){const m=b.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/);if(!m)throw new Error("header");const split=s=>s?s.split(","):[];return{name:m[1],ABI:[split(m[2]).map(x=>x.split(":")[1]),split(m[3]),split(m[4]).sort()],entry:m[5],raw:m[0]};}
function cfg(b){const a=Array.from(b.matchAll(/^block (\w+)\([^)]*\)\n/gm)),g={};for(let i=0;i<a.length;i++){const raw=b.slice(a[i].index,i+1<a.length?a[i+1].index:b.lastIndexOf("end\n"));const term=raw.trimEnd().split("\n").at(-1).trim();let to=[];let m;if(m=term.match(/^jump (\w+)\([^)]*\)$/))to=[m[1]];else if(m=term.match(/^branch \w+ (\w+)\([^)]*\) (\w+)\([^)]*\)$/))to=[m[1],m[2]];else if(!/^ret\([^)]*\)$/.test(term))throw new Error("terminator");g[a[i][1]]={raw,term,to};}for(const r of Object.values(g))if(r.to.some(x=>!Object.hasOwn(g,x)))throw new Error("CFG destination");return g;}
function reach(g,start,remove=[]){const blocked=new Set(remove),seen=new Set(),q=[start];while(q.length){const n=q.pop();if(seen.has(n)||blocked.has(n))continue;seen.add(n);q.push(...g[n].to);}return seen;}
const contains=(n,b,t)=>need(n,b.includes(t));
const h=H.complete_name_body_report;
const allnames=[...h.complete_same_body_names,...h.complete_changed_body_names_and_old_aliases.map(x=>x.name),...h.complete_current_names_added],nameSet=new Set(allnames);
need("complete main name inventory",allnames.length===3727&&nameSet.size===3727);
need("main identity across packages",eq(P.whole_source,C.parents.main.source)&&eq(Q.main,C.parents.main)&&H.main_source.bytes===P.whole_source.bytes&&H.main_source.sha256===P.whole_source.sha256);
for(const r of C.complete_reused_exclusion44)need("existing target "+r.name,nameSet.has(r.name));
for(const r of C.complete_draft_exclusion19)need("new name collision excluded "+r.name,!nameSet.has(r.name));
const facts=[];
for(const r of P.complete_selected_bodies){
 const b=r.complete_body,f=r.complete_fact,hd=header(b),cnt={};for(const n of callNames(b))cnt[n]=(cnt[n]||0)+1;
 need(r.name+" wholeidentity",eq(identity(b),r.body)&&eq(r.body,f.body));
 need(r.name+" wholeheader/ABI",hd.name===r.name&&hd.raw===f.header&&eq(hd.ABI,r.ABI)&&eq(r.ABI,f.ABI));
 need(r.name+" source extent",r.end-r.offset===r.body.bytes&&r.offset>=51&&r.end<=P.whole_source.bytes);
 need(r.name+" assignment census",(b.match(/^  \w+:\w+ = /gm)||[]).length===f.instructions);
 need(r.name+" blocks",Object.keys(cfg(b)).length===f.blocks);
 need(r.name+" every call consumed",callNames(b).length===(b.match(/"function":/g)||[]).length);
 need(r.name+" complete multiplicity",eq(Object.entries(cnt).sort((a,b)=>a[0].localeCompare(b[0])),f.calls)&&callNames(b).length===f.call_sites);
 need(r.name+" original emitted module",r.locator.whole_readback===true&&r.locator.path.endsWith(r.unit+".hepta"));
 facts.push({name:r.name,identity:r.body,offset:r.offset,end:r.end,ABI:r.ABI,callees:f.calls,unit:r.locator});
}
for(const r of [...Q.complete_current_bodies,...Q.complete_original_bodies]){
 need("seedcut identity "+r.name+" "+r.identity.sha256,eq(identity(r.body),r.identity));
 need("seedcut declaration "+r.name+" "+r.identity.sha256,header(r.body).name===r.name);
 need("seedcut calls "+r.name+" "+r.identity.sha256,eq([...new Set(callNames(r.body))],r.callees));
}
const selectorCallEdits={
 retainedfreed57_v1_select:{ranknf32dag_extended:"mainsaved6_scope_ranknf32dag_extended",ranknretain_v1_binding:"main3692dag_ranknretain_v1_binding"},
 saved6prefix_v1_select:{ranknf32dag_graph:"mainsaved6_scope_ranknf32dag_graph",ranknretain_v1_binding:"main3692dag_ranknretain_v1_binding",ranknf32dag_check:"main3692dag_ranknf32dag_check"}
};
for(const r of Q.complete_selectors){
 let forward=selected[r.name],reverse=r.complete_body;
 need("frozen mapped selector identity "+r.name,eq(identity(r.complete_body),r.whole));
 for(const [oldName,newName]of Object.entries(selectorCallEdits[r.name])){
   const a='"function":"'+oldName+'"',b='"function":"'+newName+'"';
   need("selector single old call "+r.name+" "+oldName,forward.split(a).length===2);
   need("selector single new call "+r.name+" "+newName,reverse.split(b).length===2);
   forward=forward.replace(a,b);reverse=reverse.replace(b,a);
 }
 need("complete mapped selector forward "+r.name,forward===r.complete_body);
 need("complete mapped selector inverse "+r.name,reverse===selected[r.name]);
}
need("seed/graph_saved_check fixed same-body reconciliation",["ranknmmad3128_seed","graph_saved_check","so_saved_check"].every(n=>h.complete_same_body_names.includes(n)));
need("seed current and original bytes identical",currentSeed.ranknmmad3128_seed===originalSeed.ranknmmad3128_seed&&last.ranknmmad3128_seed===originalSeed.ranknmmad3128_seed);
need("Saved checker exact parent/main",last.graph_saved_check===originalSeed.graph_saved_check);
need("DAG checker only declaration prefix",originalSeed.ranknf32dag_check.replace(/^fn ranknf32dag_check\(/,"fn main3692dag_ranknf32dag_check(")===last.main3692dag_ranknf32dag_check);
const auditModule=A.complete_files["audit.fragment.hepta"],audit=auditModule.slice(65),ag=cfg(audit),after=[...reach(ag,"retained_count_scan")];
need("wholeauditmodule",eq(identity(auditModule),{bytes:17538,sha256:"f16d1485554ba307c1878a1966a9c8b6a0c36cbd418a232e122405495bc3f8bc"}));
need("wholeauditfunction",eq(identity(audit),{bytes:17473,sha256:"239eaf63296a34c457b4e12e185a2ae080a092c61017d549cd53d14fedfb02bf"}));
need("main audit samebody reconciliation",h.complete_same_body_names.includes("ua2019_dtype_original_gradient_audit"));
need("original validation dominates count write",!reach(ag,header(audit).entry,["b31"]).has("retained_count_write"));
need("shared validation dominates count write",!reach(ag,header(audit).entry,["retained_shared_finish"]).has("retained_count_write"));
contains("original gate success only",ag.b31.term,"branch retained_all_valid retained_shared_scan(v189,v190,v360) b51(v189,v190,v360)");
contains("shared gate success only",ag.retained_shared_finish.term,"branch shared_finish_valid retained_count_scan(shared_finish_s,shared_finish_error,shared_finish_one) b51(shared_finish_s,shared_finish_error,shared_finish_one)");
const postCalls=[...new Set(after.flatMap(n=>callNames(ag[n].raw)))].sort();
need("postcount only dptr/getw/putw",eq(postCalls,["dptr","getw","putw"]));
need("no postcount graph-capable validation",!after.includes("retained_shared_verify")&&!after.some(n=>callNames(ag[n].raw).includes("ranknmmad3128_audit_shape")));
contains("384 binding count",ag.retained_count_binding.raw,'binding_offset:u64 = const() {"value":384}');
contains("416 count target",ag.retained_count_write.raw,'write_offset:u64 = const() {"value":416}');
contains("one per binding",ag.retained_count_write.raw,"write_count:u64 = int.add.wrap(write_previous,write_one)");
need("postcount return must pass complete cleanup scan",!reach(ag,"retained_count_write",["b51"]).has("b53"));
contains("cleanup writeszero416",ag.b58.raw,'v424:u64 = const() {"value":0}');
contains("cleanup correct target",ag.b58.raw,'v422:u64 = const() {"value":416}');
contains("cleanup putw",ag.b58.raw,'v425:u64 = call(v418,v423,v424) {"function":"putw"}');
contains("cleanup all descriptor rows",ag.b58.term,"jump b51(v418,v419,v427)");
need("postcount sole normal return error preserved",after.filter(n=>!ag[n].to.length).join(",")==="b53"&&ag.b53.term==="ret(v371)");

const seedCFG=cfg(last.ranknmmad3128_seed),checkCFG=cfg(last.main3692dag_ranknf32dag_check),savedCFG=cfg(last.graph_saved_check);
contains("seed implicit scalar1",seedCFG.implicit.raw,'v7:u64 = const() {"value":1}');
contains("seed explicit prior input check",seedCFG.explicit.raw,'{"function":"ranknmmad3128_input"}');
contains("seed requires0",seedCFG.plain.raw,"v17:bool = compare.eq(v15,v16)");
contains("seed exact shape",seedCFG.plain.raw,'{"function":"ranknmmad3128_shape_equal"}');
contains("seed joint requires0+shape",seedCFG.plain.raw,"v21:bool = bool.and(v17,v20)");
contains("seed invalid retains error2",seedCFG.shape_error.raw,'v23:u64 = const() {"value":2}');
contains("leaf bypasses operation check",checkCFG.start.term,"branch v6 one() released(start_s,v1,v4)");
contains("freed check precedes Saved",checkCFG.released.term,"branch v11 kind(released_s,released_p,released_kind) freed(released_s)");
contains("unsupported kind error9",checkCFG.bad.raw,'v37:u64 = const() {"value":9}');
contains("already freed error7",checkCFG.freed.raw,'v35:u64 = const() {"value":7}');
need("Saved checks leftthenright",eq(callNames(checkCFG.matmul.raw),["getw","graph_saved_check"])&&eq(callNames(checkCFG.right.raw),["getw","graph_saved_check"]));
contains("left failure bypasses right",checkCFG.matmul.term,"branch v28 right(matmul_s,matmul_p) zero()");
contains("null Saved succeeds",savedCFG.b0.term,"branch v3 b1(v0) b2(v0,v1)");
contains("Version code5 recognized",savedCFG.b2.raw,'v10:u64 = const() {"value":5}');
contains("Version code5 maps6",savedCFG.b3.raw,'v18:u64 = const() {"value":6}');
contains("other Saved errors map9",savedCFG.b5.raw,'v28:u64 = const() {"value":9}');
need("mainseed input changed and explicitly reviewed",h.complete_changed_body_names_and_old_aliases.some(x=>x.name==="ranknmmad3128_input"&&x.old_complete_body_preserved_under_aliases.includes("ranknf32triple_previous_input")));
need("old input full alias body",originalSeed.ranknmmad3128_input.replace(/^fn ranknmmad3128_input\(/,"fn ranknf32triple_previous_input(")===currentSeed.ranknf32triple_previous_input);
need("current plain wholebody unchanged",currentSeed.ranknmmad3128_plain===old.ranknmmad3128_plain);
need("classify original fullbody unchanged",currentSeed.ranknf64prefix_previous_ranknmmad3128_input===old.ranknf64prefix_previous_ranknmmad3128_input);
const cls=cfg(currentSeed.ranknf64prefix_previous_ranknmmad3128_input),inp=cfg(currentSeed.ranknmmad3128_input),alias=cfg(currentSeed.ranknf32triple_previous_input),doublePrev=cfg(currentSeed.ranknf64double_previous_ranknmmad3128_input);
contains("requires1 is only leaf classify",cls.classify.raw,"v9:bool = compare.eq(v7,v8)");
contains("requires0 plain classifier",cls.classify.term,"branch v9 leaf(classify_s,classify_node) plain(classify_s,classify_node)");
need("plain classifier invokes only original dptr/plain/getw",eq(callNames(cls.plain.raw),["dptr","ranknmmad3128_plain","getw"]));
contains("plain private grad400 zero",cls.plain.raw,"v19:bool = compare.eq(v17,v18)");
contains("current input returns old success before triple",inp.start.term,"branch v3 one() inner(start_s,start_node)");
contains("old alias returns plain success before double",alias.start.term,"branch v3 one() inner(start_s,start_node)");
contains("double previous returns plain success before prefix",doublePrev.start.term,"branch v3 one() prefix(start_s,start_node)");
const own=cfg(currentSeed.owned_rankn_adam_leaf);
contains("owned leaf requires1",own.state.raw,"v48:bool = compare.eq(v46,v47)");
contains("owned leaf requires1 in accepted conjunction",own.state.raw,"v56:bool = bool.and(v43,v48)");
contains("owned leaf requires1 is binding guard",own.state.term,"branch v57 binding(state_s,state_node) no()");
const currentSelected=C.complete_reused_exclusion44.find(x=>x.name==="ranknmmad3128_selected").body;
const scfg=cfg(currentSelected);
contains("shared selected exact op25",scfg.kind.raw,'v8:u64 = const() {"value":25}');
contains("shared selected exact requires1",scfg.kind.raw,"v14:bool = compare.eq(v12,v13)");
contains("selected both op25/req1 dominate remaining",scfg.kind.raw,"v21:bool = bool.and(v9,v14)");
contains("selected rejection returns0",scfg.no.raw,'v50:u64 = const() {"value":0}');
for(const name of ["ranknf64double_inner_direct","ranknf64double_inner_held"]){
 const g=cfg(currentSeed[name]);
 need(name+" first call exactly selected",eq(callNames(g.start.raw),["ranknmmad3128_selected"]));
 contains(name+" selected fail immediate0",g.start.term,"branch v3 basic(start_s,start_node) no()");
 contains(name+" no returns zero",g.no.raw,'v109:u64 = const() {"value":0}');
}
const cap=cfg(selected.main3692dag_ranknretain_v1_capture);
contains("disabled retained capture returns without worker",cap.flags.term,"branch disabled yes() enabled(flags_s,flags_node,flags_seed,flag)");
need("disabled capture no callees",callNames(cap.yes.raw).length===0);
contains("enabled capture exactflag1",cap.enabled.raw,"flag_valid:bool = compare.eq(enabled_flag,enabled_one)");
contains("enabled capture current main node",cap.enabled.raw,'{"function":"main3722retain_node"}');
need("normal target keeps current owned leaf",callNames(selected.main3692dag_ranknretain_v1_target)[0]==="ranknmmad3128_leaf");
need("error olddomain separately uses fixed oldleaf",C.complete_mapping.ranknmmad3128_leaf==="owned_rankn_adam_previous_ranknmmad3128_leaf");
need("default getter is getw-only",eq(callNames(selected.runtime_default_scalar_dtype_get),["getw"]));
contains("default4072 getter preserved",selected.runtime_default_scalar_dtype_get,'{"value":4072}');
need("default allowed values0/4",callNames(selected.runtime_default_scalar_dtype_valid).length===0&&selected.runtime_default_scalar_dtype_valid.includes('{"value":0}')&&selected.runtime_default_scalar_dtype_valid.includes('{"value":4}')&&selected.runtime_default_scalar_dtype_valid.includes("accepted:bool = bool.or(f32,f64)"));
need("no selector/probe direct4072writes",[selected.saved6prefix_v1_select,selected.saved6prefix_v1_probe,selected.retainedfreed57_v1_select].every(x=>!x.includes('"value":4072')));

need("complete terminal seed input",eq(identity(inputs.seed_tail),{bytes:20030,sha256:"7216f50bd0d364301a70759045fc164a34fc0f1253908e3e29fc63d1e3769ebd"}));
const T=JSON.parse(inputs.seed_tail),tail=Object.fromEntries(T.complete_bodies.map(x=>[x.name,x.body]));
need("terminal seed current source",eq(T.main,C.parents.main));
need("terminal exact population",eq(T.complete_bodies.map(x=>x.name),["ranknf32triple_inner_direct","ranknf32triple_inner_held","ranknf64suffix_local"]));
for(const r of T.complete_bodies){
 need("terminal wholeidentity "+r.name,eq(identity(r.body),r.identity));
 need("terminal header "+r.name,header(r.body).name===r.name);
 need("terminal ordered callees "+r.name,eq([...new Set(callNames(r.body))],r.callees));
}
for(const n of ["ranknf32triple_inner_direct","ranknf32triple_inner_held"]){
 const g=cfg(tail[n]);
 need(n+" begins with current op25 predicate only",eq(callNames(g.start.raw),["ranknmmad3128_selected"]));
 contains(n+" op0 fails before allother work",g.start.term,"branch v3 basic(start_s,start_node) no()");
 contains(n+" no exactzero",g.no.raw,'v109:u64 = const() {"value":0}');
}
const suffix=cfg(tail.ranknf64suffix_local);
contains("prefix op14",suffix.fields.raw,'v18:u64 = const() {"value":14}');
contains("prefix op15",suffix.fields.raw,'v20:u64 = const() {"value":15}');
contains("prefix requires1",suffix.fields.raw,"v79:bool = compare.eq(v77,v78)");
contains("prefix kind required in conjunction",suffix.fields.raw,"v90:bool = bool.and(v22,v65)");
contains("prefix req1 required in conjunction",suffix.fields.raw,"v94:bool = bool.and(v93,v79)");
contains("prefix op0 goeszero",suffix.fields.term,"branch v98 parent(fields_s,fields_node,v14,v17) zero()");
contains("prefix failed exactzero",suffix.zero.raw,'v144:u64 = const() {"value":0}');
for(const n of ["retainedfreed57_v1_select","saved6prefix_v1_select"]){
 const g=cfg(selected[n]);
 contains(n+" explicit dtype/op0 gate before seedcall",g.seed_type.term,"branch rf_seed_type_plain_f32 shape(rf_seed_type_type_s,rf_seed_type_type_root,rf_seed_type_type_seed) restore(rf_seed_type_type_s)");
 need(n+" seedshape reachable only via typegate",!reach(g,"start",["seed_type"]).has("shape"));
 contains(n+" seedcallee success only",g.shape.term,"branch rf_shape_valid binding(rf_shape_shape_s,rf_shape_shape_root) restore(rf_shape_shape_s)");
}
const seedConclusion={
  conditions:["canonical stable disjoint valid Owner descriptors","selector explicit seed dtype0/op0","seed helper additionally requires requires_grad0 and complete shape match","normal returns only"],
  current_input_changed:true,
  seed_and_plain_wholebody_unchanged:true,
  unchanged_plain_first_path:["ranknmmad3128_input","ranknf32triple_previous_input","ranknf64double_previous_ranknmmad3128_input","ranknf64prefix_previous_ranknmmad3128_input","ranknmmad3128_plain"],
  nonplain_failures:{owned_leaf:"requires1 contradicts final seed requires0",double:"current selected op25 contradicts upfront seed op0",triple:"both direct/held first use current selected op25",prefix:"suffix requires op14/15 and requires1"},
  accepted_explicit_seed_domain:"same complete ordinary plain-F32 predicate and exact shape, within stated conditions",
  body_only_equivalence_was_not_used:true
};
const obligations=[
 "Final whole composition must bind original error7 extended and error6 graph/probe mark/local calls to the exact isolated63 mapping. This peer is not review of an unseen final composer.",
 "Keep current main owned-aware leaf/any/private/descriptor wrappers, normal target/capture, default-scalar state_header and non-F32/unary/triple fallback bodies. Numeric workers require final source bindings.",
 "Audit/probe cleanup findings cover canonical stable disjoint Owner descriptors and normal HIA returns. No trap-unwind or arbitrary malformed-memory guarantee is made.",
 "Final Owner prefix copy, growth retry, decline and partial error commit must bind current main state_header and preserve default4072=4 after public60080 setter. Source/native/Torch regression remains pending.",
 "No whole aggregate, source VM, native, Torch or Owner memory observer was run here; original actual experiment conclusions and failed reports remain unchanged."
];
return {
 schema:"heptatorch.main3727.saved6-boundary-independent-source-review.v2",
 status:"PASS_LIMITED_SOURCE_DOMAIN_AND_NORMAL_CLEANUP_FINAL_COMPOSITION_HOLD",
 parents:C.parents,
 input_identities:{...expected,seed_tail:identity(inputs.seed_tail)},
 base_review:baseResult,
 additional_checks:checks,
 additional_check_count:checks.length,
 total_check_count:baseResult.check_count+checks.length,
 additional_complete_body_facts:facts,
 complete_main_name_inventory:allnames,
 audit:{body:identity(audit),reachable_after_count:after,callees_after_count:postCalls,current_range_attested_by_source_provider:[6616520,6633993]},
 seed_indirect_domain:seedConclusion,
 resolved_base_obligations:["explicit seed/check complete source cuts now read and pinned","current input broadenings analyzed to complete rejection guards under selector seed preconditions","current audit416 full CFG count/cleanup barrier bound"],
 remaining_obligations:obligations,
 execution:{JavaScript_source_checks:true,Python:false,HIA_VM:false,native:false,Torch:false,Owner_memory_observer:false,whole_aggregate_loaded:false,refs_written:false}
};
}
