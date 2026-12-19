function reviewSaved6Component(i,U){
 const checks=[];const need=(ok,label,details=null)=>{checks.push({label,passed:!!ok,details});if(!ok)throw Error("Saved6 component source: "+label);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const id=s=>U.identity(s);
 const build=new Function(i.complete_builder+"\nreturn buildSaved6Prefix;")();
 const generated=build(i.complete_builder_input,U);
 need(eq(generated,i.complete_draft),"complete generator output equals frozen draft");
 const d=i.complete_draft,H=d.complete_helpers,O=d.complete_original_inputs,old=O.original_F32_functions;
 need(eq(i.parent_index.source,{bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}),"exact chosen latest3439 parent");
 need(eq(i.parent_index.source,i.parent_lock.source)&&i.parent_index.functions===3439,"parent index and complete original lock agree");
 need(eq(id(O.original_Owner),i.parent_lock.Owner)&&eq(id(O.original_Owner),i.parent_index.Owner),"exact original retained-aware Owner23247");
 need(eq(id(Object.values(O.original_retained_helpers).join("")),{bytes:O.original_retained_helpers_identity.bytes,sha256:O.original_retained_helpers_identity.sha256}),"complete original four error7 helpers unchanged input");
 need(Object.keys(H).length===6&&eq(id(Object.values(H).join("")),d.fragment_identity),"six complete unique helpers form fragment exactly");
 const byIdentity={};
 for(const raw of [O.original_Owner,...Object.values(O.original_retained_helpers),...Object.values(old)])byIdentity[id(raw).sha256]=raw;
 for(const [k,e]of d.complete_source_ledgers.entries()){
  const a=byIdentity[e.whole_before.sha256];need(typeof a==="string"&&eq(id(a),e.whole_before),"ledger source exact "+k);
  need(a.split(e.before).length===2&&a.indexOf(e.before)===e.offset,"ledger unique full old fragment "+k);
  const b=a.replace(e.before,e.after);need(eq(id(b),e.whole_after),"ledger whole forward "+k);
  need(b.split(e.after).length===2&&b.replace(e.after,e.before)===a,"ledger whole global inverse "+k);
  need(b.slice(0,e.offset)+e.before+b.slice(e.offset+e.after.length)===a,"ledger coordinate inverse "+k);
  byIdentity[id(b).sha256]=b;
 }
 need(d.complete_source_ledgers.length===23,"exact23 original source edits");
 for(const[n,s]of Object.entries(H)){need(eq(id(s),d.helper_identities[n]),"whole helper identity "+n);if(n!=="saved6prefix_v1_prepare")need(byIdentity[id(s).sha256]===s,"derived helper full ledger "+n);}
 need(byIdentity[id(d.complete_candidate_Owner).sha256]===d.complete_candidate_Owner,"complete Owner ledger");
 function blocks(s){
  const header=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(s);need(!!header,"complete function header "+s.slice(0,50));
  const rows=[...s.matchAll(/^block (\w+)\(([^)]*)\)\n/gm)],b={};for(let k=0;k<rows.length;k++){let end=k+1<rows.length?rows[k+1].index:s.lastIndexOf("end\n");b[rows[k][1]]=s.slice(rows[k].index,end);}
  const edges={},calls={};for(const[n,v]of Object.entries(b)){const lines=v.trimEnd().split("\n"),term=lines[lines.length-1];edges[n]=term.trimStart().startsWith("ret(")?[]:[...term.matchAll(/(?:branch \w+ |jump | (?=\w+\())(\w+)\(([^)]*)\)/g)].map(x=>x[1]);calls[n]=[...v.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]);for(const x of edges[n])need(Object.hasOwn(b,x),"complete declared CFG edge "+header[1]+"."+n+"."+x);}
  return {name:header[1],entry:header[5],blocks:b,edges,calls};
 }
 function reachable(g,from){const seen=new Set(),todo=[from];while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);todo.push(...g.edges[n]);}return seen;}
 function dominates(g,a,b){const seen=new Set(),todo=[g.entry];while(todo.length){const n=todo.pop();if(n===a||seen.has(n))continue;if(n===b)return false;seen.add(n);todo.push(...g.edges[n]);}return true;}
 const graphs=Object.fromEntries(Object.entries(H).map(([n,s])=>[n,blocks(s)]));
 const run=graphs.saved6prefix_v1_run,oldRun=blocks(old.ranknf32dag_run);
 for(const n of Object.keys(oldRun.blocks)){if(n==="ready")need(run.blocks[n]===oldRun.blocks[n].replace("branch v26 apply(","branch v26 sv6_saved_check("),"only ready target differs in original run block");
 else need(run.blocks[n]===oldRun.blocks[n],"complete original run block preserved "+n);}
 need(eq(Object.keys(run.blocks).filter(n=>!oldRun.blocks[n]),["sv6_saved_check","sv6_saved_failure","sv6_witness"]),"only three new run blocks");
 need(eq(run.calls.sv6_saved_check,["ranknf32dag_check","getw"]),"Saved witness originates only at original check and error read");
 for(const text of [
  "rc_good:bool = bool.and(rc_ok,rc_clean)",
  "branch rc_good apply(",
  "re_failed:bool = compare.eq(re_checked,re_zero)",
  "re_version:bool = compare.eq(re_error,re_six)",
  're_leaf_offset:u64 = const() {"value":16}',
  "re_leaf_done:bool = compare.gt(re_leaf_count,re_zero)",
  "re_selected:bool = bool.and(re_origin,re_leaf_done)",
  "branch re_selected sv6_witness() zero()"
 ])need(H.saved6prefix_v1_run.includes(text),"exact Saved6 plus completed-leaf witness "+text);
 need(run.blocks.sv6_witness.includes('rw_six:u64 = const() {"value":6}')&&run.blocks.sv6_witness.includes("ret(rw_six)"),"private explicit6 witness only");
 need(dominates(run,"sv6_saved_check","sv6_witness")&&dominates(run,"sv6_saved_failure","sv6_witness"),"failed original Saved check dominates new witness");
 const exe=graphs.saved6prefix_v1_execute,oldExe=blocks(old.ranknf32dag_execute);
 for(const n of Object.keys(oldExe.blocks)){if(n==="run"){let expected=oldExe.blocks[n].replace('"function":"ranknf32dag_run"','"function":"saved6prefix_v1_run"').replace('v66:u64 = const() {"value":1}','v66:u64 = const() {"value":6}').replace("branch v67 clear(","branch v67 sv6_error_gate(");need(exe.blocks[n]===expected,"executor only exact6 enters unchanged cleanup");}else need(exe.blocks[n]===oldExe.blocks[n],"complete original executor block preserved "+n);}
 need(eq(Object.keys(exe.blocks).filter(n=>!oldExe.blocks[n]),["sv6_error_gate","sv6_clean_error"]),"only exact error gate and clear block inserted");
 need(eq(exe.calls.sv6_error_gate,["getw"])&&eq(exe.calls.sv6_clean_error,["putw"]),"only actual header6 is cleared before cleanup");
 need(exe.blocks.sv6_error_gate.includes("eg_expected:bool = compare.eq(eg_error,eg_six)")&&exe.blocks.sv6_error_gate.includes("branch eg_expected sv6_clean_error("),"exact header6 gate");
 for(const n of ["sv6_error_gate","sv6_clean_error","clear","release","finish"])need(dominates(exe,n,"one"),"cleanup gate dominates successful prepare result "+n);
 need(eq(exe.calls.clear,["ranknf64partial_clear"])&&eq(exe.calls.release,["hold_release"])&&eq(exe.calls.finish,["finish_command","getw"]),"original complete private gradient Hold and floor cleanup order");
 need(exe.blocks.failed===oldExe.blocks.failed&&exe.blocks.capacity===oldExe.blocks.capacity&&exe.blocks.capacity_error===oldExe.blocks.capacity_error,"all other executor errors and resource bound unchanged");
 const prep=graphs.saved6prefix_v1_prepare;
 for(const n of ["start","select_root","preaudit","seed","execute","clear_alias","audit"])need(dominates(prep,n,"prepared"),"full selected cleanup and postaudit dominate commit witness "+n);
 need(eq(prep.calls.preaudit,["retainedfreed57_v1_audit"])&&eq(prep.calls.audit,["retainedfreed57_v1_audit"]),"same complete original audit before and after execution");
 need(prep.blocks.execute.includes('e_retain:u64 = const() {"value":1}')&&prep.blocks.execute.includes("e_good:bool = bool.and(e_done,e_clean)"),"execution retain1 and clean success required");
 need(eq(prep.calls.clear_alias,["putw","saved6prefix_v1_probe"])&&prep.blocks.clear_alias.includes('f_at:u64 = const() {"value":80}')&&prep.blocks.clear_alias.includes("f_still_stale:bool = compare.eq(f_probed,f_two)"),"only original allocation alias cleared and original stale graph still structurally valid");
 need(eq(prep.calls.failed,["getw"])&&prep.blocks.failed.includes("branch j_missing refuse(j_s,j_corrupt) no()"),"unexpected clean failure becomes refusal9");
 const req=graphs.saved6prefix_v1_request;need(H.saved6prefix_v1_request===O.original_retained_helpers.retainedfreed57_v1_request.replace("fn retainedfreed57_v1_request(","fn saved6prefix_v1_request(").replace("compare.le(rf_fields_retain,rf_fields_one)","compare.eq(rf_fields_retain,rf_fields_one)"),"whole request only retain1 narrowing");
 const sel=graphs.saved6prefix_v1_select;
 for(const n of ["canonical","root","descriptor","graph","seed","seed_type","shape","binding","sv6_root_saved","sv6_probe"])need(dominates(sel,n,"selected"),"selector complete original preconditions dominate selection "+n);
 need(eq(sel.calls.shape,["ranknmmad3128_seed"])&&eq(sel.calls.sv6_root_saved,["ranknf32dag_check"])&&eq(sel.calls.sv6_probe,["saved6prefix_v1_probe"]),"shape before root Saved before ancestor probe");
 need(sel.blocks.start.includes("branch rf_start_clean canonical(")&&sel.blocks.restore.includes('rf_restore_zero:u64 = const() {"value":0}'),"restoring selector entered with error0 only");
 const probe=graphs.saved6prefix_v1_probe,oldGraph=blocks(old.ranknf32dag_graph);
 for(const n of ["start","select_root","preflight","preflight_word","mark_root","mark_word","mark_edges","mark_next","cleanup_begin","cleanup","cleanup_word","return"])need(probe.blocks[n]===oldGraph.blocks[n],"entire original graph preflight marking cleanup preserved "+n);
 need(probe.blocks.mark_loop===oldGraph.blocks.mark_loop.replace("validate(mark_loop_s,mark_loop_root,mark_loop_saved,v24)","validate(mark_loop_s,mark_loop_root,mark_loop_saved,v24,v22)"),"probe adds only zero initial stale flag at traversal entry");
 need(probe.blocks.validate_node.includes('pn_cleared:u64 = call(pn_s,pn_at,pn_zero) {"function":"putw"}')&&probe.blocks.validate_node.indexOf('"function":"putw"')<probe.blocks.validate_node.indexOf('"function":"ranknf32dag_node_local"'),"node marker cleared before original local validation");
 need(probe.blocks.node_retention_flag.includes("pf_disabled:bool = compare.eq(pf_flag,pf_zero)")&&probe.blocks.saved_remember.includes("jump validate_next(pm_s,pm_root,pm_saved,pm_index,pm_one)"),"inactive nonleaf retain flag and stale flag in SSA only");
 need(eq(probe.calls.saved_check,["ranknf32dag_check","getw"])&&eq(probe.calls.saved_remember,["putw"]),"probe Version checks do not alter data or Saved rows");
 for(const t of ["saved_remember","cleanup_begin"])need(reachable(probe,t).has("return"),"normal probe path reaches complete restoration "+t);
 const defs=s=>Object.fromEntries([...s.matchAll(/^fn (\w+)\([^\n]* entry\([^\n]+\)\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
 const oa=defs(O.original_Owner),ob=defs(d.complete_candidate_Owner);need(eq(Object.keys(oa),Object.keys(ob))&&Object.keys(oa).length===10,"all10 original Owner definitions retained");
 for(const n of Object.keys(oa))if(n!=="step_impl")need(oa[n]===ob[n],"complete other Owner definition unchanged "+n);
 const og=blocks(oa.step_impl),ng=blocks(ob.step_impl);
 for(const[n,s]of Object.entries(og.blocks)){let e=s;if(n==="retained_decline")e=s.replace(" execute("," saved6_prepare(");need(ng.blocks[n]===e,"complete original Owner block preserved "+n);}
 let copied=["retained_prepare","retained_decline","retained_commit"].map(n=>og.blocks[n]).join("").replaceAll("retained_prepare","saved6_prepare").replaceAll("retained_decline","saved6_decline").replaceAll("retained_commit","saved6_commit").replaceAll("rf57_","sv6_").replace('"function":"retainedfreed57_v1_prepare"','"function":"saved6prefix_v1_prepare"').replace('{"value":7}','{"value":6}');
 need(["saved6_prepare","saved6_decline","saved6_commit"].map(n=>ng.blocks[n]).join("")===copied,"three new Owner blocks exact original copied ABI loan retry commit structure");
 const oldImports=[...O.original_Owner.matchAll(/^fn .+ external\(\)\n/gm)].map(m=>m[0]),newImports=[...d.complete_candidate_Owner.matchAll(/^fn .+ external\(\)\n/gm)].map(m=>m[0]);
 need(oldImports.every(x=>newImports.includes(x))&&newImports.length===oldImports.length+1,"original20 Owner imports unchanged and only one exact new import");
 need(newImports.includes('fn saved6prefix_v1_prepare(q:readbuf,s:mutbuf,capacity:u64) -> (u64) effects(read,write,trap) external()\n'),"new Owner ABI matches exact helper");
 need(ng.calls.saved6_prepare.join(",")==="saved6prefix_v1_prepare,getw,getw,getw","prepare result and original status/growth hints fully read");
 need(ng.blocks.saved6_prepare.includes("_ = loan.end(sv6_saved6_prepare_loan)")&&ng.blocks.saved6_prepare.indexOf("loan.end(")<ng.blocks.saved6_prepare.indexOf("branch "),"mutbuf loan ends before branch and original Owner use");
 need(ng.blocks.saved6_commit.includes('{"value":6}')&&ng.edges.saved6_commit[0]==="semantic_header","semantic6 uses original validated commit path");
 need(ng.blocks.refusal===og.blocks.refusal&&ng.blocks.retry===og.blocks.retry&&ng.blocks.failed===og.blocks.failed,"capacity3 old-state retry and nonselected rollback fully preserved");
 const newEdges={};for(const[n,g]of Object.entries(graphs)){newEdges[n]=[...new Set(Object.values(g.calls).flat().filter(x=>H[x]))];for(const c of Object.values(g.calls).flat())need(!!H[c]||!!i.complete_original_dependencies[c],"all direct ABI source bodies available "+n+"->"+c);}
 const active=new Set(),done=new Set();function visit(n){need(!active.has(n),"no new helper cycle "+n);if(done.has(n))return;active.add(n);for(const x of newEdges[n])visit(x);active.delete(n);done.add(n);}for(const n of Object.keys(H))visit(n);
 for(const[n,s]of Object.entries(i.complete_original_dependencies)){need(!/saved6prefix_v1_/.test(s),"old direct body does not call a new helper "+n);}
 const checkTyped=new Function(i.complete_typed_checker+"\nreturn reviewTypedHiaFunction;")(),typed=Object.values(H).map(s=>checkTyped(s,i.complete_signatures));need(eq(typed,i.complete_typed_reports),"all six original strict typed reports fully reproduced");
 const cn=i.complete_new_contract;need(cn.complete_expected_negative_events.length===29&&cn.all22_original_cases_retained&&cn.original_profile_status==="FAIL_PRESERVED","all22 cases and29 original negative events retained separately from new profile");
 need(cn.complete_expected_negative_events.filter(x=>x.policy==="audited-Saved6-prefix-leaf-commit").length===2,"only two actual Saved6 contract events revised");
 need(eq(cn.selected_cases,[13,21])&&cn.selected_public_opcode===57&&cn.selected_retain===1&&cn.selected_error===6,"new contract exact selected case/opcode/retain/error");
 need(cn.complete_original_fourteen_fields.length===14&&cn.original27_negatives_and_capacity_retry_atomic===true,"whole14 field comparison and27 atomic refusals retained");
 return {schema:"heptatorch.saved6_prefix_commit.source_review.v1",status:"PASS_SCOPED_SOURCE_GENERATION_CFG_AND_TYPED_ONLY",check_count:checks.length,complete_checks:checks,source: i.parent_index.source,candidate_helpers:d.helper_identities,candidate_Owner:d.Owner_identity,complete_new_helper_edges:newEdges,complete_typed_results:typed,original_Owner_definition_count:10,original_other_Owner_definitions_preserved:9,original_imports:20,new_imports:21,source_edits:23,scope:{canonical_disjoint_stable_descriptor_map_required:true,normal_return_restoration_only:true,trap_finally_claim:false,all_parent_bodies_rebound_to_whole_source:false,Owner_original_compiler_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false},qualification:"HOLD_PENDING_EXACT_WHOLE_PARENT_BINDING_AND_NEW_ACTUAL_TRAJECTORY"};
}
