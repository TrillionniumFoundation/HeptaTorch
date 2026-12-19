function reviewSaved6Independent(input,U,scopedRaw,primitiveRaw) {
 const checks=[],eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 function canon(x){return Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;}
 function check(ok,label,evidence=null){checks.push({ordinal:checks.length,label,pass:!!ok,evidence});if(!ok)throw Error("Saved6 peer: "+label);}
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 const fixed={
 "draft":[218380,"bd4ddb6febe3cc0f4f094762882eaffa5b84e70ff953c5b3b01161c698051270"],
 "helpers":[42797,"058a6abb3f30adc148bb9e8127506a840be24b2697aa7859eef1cb6f4a917777"],
 "Owner":[26483,"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"],
 "math-input":[1855677,"6688b0b2513c487a2b4f2e99f3783c38527e3184d4a8dc84e7225bc8da1394a5"],
 "math-report":[280457,"0505242c7b690057c2caee01a9a8674aff7833bc8e39b4d468eb341054258820"],
 "typed-proof":[98714,"445b16a06d2626cb19be161d9ee96250013f78c788379931432d5b13c8448c07"],
 "negative-contract":[124985,"dfc5216987104a7e85160607368856cf8a02a645004acd5a0a17aff4c14076a3"],
 "dependency-supplement":[148486,"0344110e9ea7944d6f74d0a1f7e1be3e38d75f1d0175a6dbf89dd85cb5898a48"],
 "audit-supplement":[66215,"f1fa2f8333337ee5395f1d327cd4f923f2a1b869a4d9cd9eccb4fae05cc3f259"],
 "gc-extra":[6579,"482952a4430c72ea3deb22fa1e052300b53eb52f0cd66ca7377b21cfbb725ed9"],
 "vjp-supplement":[19968,"ede8d59e544e106a1e9f9936216e62ccf49251c27e39ea4fff57115febe98597"]
 };
 const raw=input.complete_raw_inputs,objects={};
 for(const [name,[bytes,sha256]] of Object.entries(fixed)){
   check(typeof raw[name]==="string"&&eq(U.identity(raw[name]),{bytes,sha256}),"complete fixed input "+name,{bytes,sha256});
   if(!["helpers","Owner"].includes(name))objects[name]=JSON.parse(raw[name]);
 }
 check(eq(U.identity(scopedRaw),{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"}),"exact original complete scoped parser");
 check(eq(U.identity(primitiveRaw),{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}),"exact original complete source primitives");
 const S=new Function(scopedRaw+"\nreturn createScopedSupportReview;")()(U.identity);
 const P=new Function(primitiveRaw+"\nreturn makeRetainProductionReviewPrimitives;")()(U.identity);
 const d=objects.draft,orig=d.complete_original_inputs,h=d.complete_helpers,mi=objects["math-input"],mp=objects["math-report"],sup=objects["dependency-supplement"],au=objects["audit-supplement"],lock=sup.complete_latest_parent_lock,neg=objects["negative-contract"];
 check(eq(lock.source,{bytes:11299969,sha256:"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}),"target is exact latest3439, not main3727",lock.source);
 check(d.complete_fragment===raw.helpers&&Object.values(h).join("")===raw.helpers,"six helpers are the full exact fragment");
 check(d.complete_candidate_Owner===raw.Owner&&eq(U.identity(raw.Owner),d.Owner_identity),"standalone Owner exactly equals draft");
 check(eq(U.identity(orig.original_Owner),pin(orig.original_Owner_identity))&&eq(pin(orig.original_Owner_identity),lock.Owner),"old 23247 Owner exact original");
 check(eq(U.identity(Object.values(orig.original_retained_helpers).join("")),pin(orig.original_retained_helpers_identity)),"all four original error7 helpers exact aggregate");
 check(Object.keys(h).length===6&&Object.keys(orig.original_retained_helpers).length===4,"six new and four original helpers remain separate");
 const helperParsed=S.parse("hia-asm.v1 hepta.hia.program.v8 saved6prefix_peer\n"+raw.helpers,false);
 const ownerNew=S.parse(raw.Owner,true),ownerOld=S.parse(orig.original_Owner,true);
 check(Object.keys(helperParsed.definitions).length===6&&Object.keys(helperParsed.imports).length===0,"strict full helper parse");
 check(Object.keys(ownerOld.definitions).length===10&&Object.keys(ownerNew.definitions).length===10,"ten complete Owner definitions retained");
 check(Object.keys(ownerOld.imports).length===20&&Object.keys(ownerNew.imports).length===21,"exact one new Owner import");
 for(const [name,sig] of Object.entries(ownerOld.imports))check(eq(sig,ownerNew.imports[name]),"old Owner import ABI unchanged "+name,sig);
 check(eq(ownerNew.imports.saved6prefix_v1_prepare,helperParsed.signatures.saved6prefix_v1_prepare),"new Owner prepare import exact helper ABI");
 check(eq(ownerOld.exports,ownerNew.exports)&&eq(ownerNew.exports,["step","close"]),"Owner exports unchanged");
 const ledger=d.complete_source_ledgers;
 check(ledger.length===23,"complete 23 exact source edits");
 const groups=[
 {name:"request",from:orig.original_retained_helpers.retainedfreed57_v1_request,to:h.saved6prefix_v1_request,indices:[0,1]},
 {name:"probe",from:orig.original_F32_functions.ranknf32dag_graph,to:h.saved6prefix_v1_probe,indices:[2,3,4]},
 {name:"select",from:orig.original_retained_helpers.retainedfreed57_v1_select,to:h.saved6prefix_v1_select,indices:[5,6,7,8,9,10,11,12]},
 {name:"run",from:orig.original_F32_functions.ranknf32dag_run,to:h.saved6prefix_v1_run,indices:[13,14,15]},
 {name:"execute",from:orig.original_F32_functions.ranknf32dag_execute,to:h.saved6prefix_v1_execute,indices:[16,17,18,19]},
 {name:"Owner",from:orig.original_Owner,to:raw.Owner,indices:[20,21,22]}
 ],derivations=[];
 for(const group of groups){
   let cur=group.from;const stages=[];
   for(const i of group.indices){
     const e=ledger[i],before=cur;
     check(eq(U.identity(before),e.whole_before),"whole original edit identity "+i,e.whole_before);
     check(Number.isInteger(e.offset)&&e.offset>=0&&before.slice(e.offset,e.offset+e.before.length)===e.before,"exact original source interval "+i,{label:e.label,offset:e.offset});
     check(e.before!==e.after&&e.before.length>0&&e.after.length>0&&before.split(e.before).length===2,"one complete source replacement "+i);
     const after=before.slice(0,e.offset)+e.after+before.slice(e.offset+e.before.length);
     check(eq(U.identity(after),e.whole_after),"whole derived edit identity "+i,e.whole_after);
     check(after.split(e.after).length===2&&after.split(e.after).join(e.before)===before,"global whole-body inverse "+i);
     check(after.slice(0,e.offset)+e.before+after.slice(e.offset+e.after.length)===before,"coordinate whole-body inverse "+i);
     cur=after;stages.push({index:i,label:e.label,offset:e.offset,before:e.whole_before,after:e.whole_after});
   }
   check(cur===group.to,"full target equality "+group.name,U.identity(cur));
   let reverse=cur;
   for(const i of [...group.indices].reverse()){const e=ledger[i];check(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"reverse original interval "+i);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
   check(reverse===group.from,"complete reverse sequence "+group.name);
   derivations.push({name:group.name,original:U.identity(group.from),derived:U.identity(group.to),stages});
 }
 const bodies={},origins={},unlocked=[];
 function add(name,body,origin,declared=null){
   check(typeof body==="string"&&body.startsWith("fn "+name+"(")&&body.endsWith("\nend\n"),"full dependency body "+origin+":"+name);
   const ident=U.identity(body);
   if(declared)check(eq(ident,pin(declared)),"declared complete body identity "+origin+":"+name,ident);
   if(bodies[name])check(body===bodies[name],"duplicate source body equality "+name+" from "+origin);
   else bodies[name]=body;
   (origins[name]??=[]).push(origin);
   const oldPin=lock.complete_retained_closure[name]??lock.helpers?.[name];
   if(oldPin)check(eq(ident,pin(oldPin)),"latest3439 lock body equality "+name+" from "+origin,ident);
   else unlocked.push({name,origin,identity:ident});
 }
 for(const [n,b] of Object.entries(objects["typed-proof"].complete_direct_dependency_bodies))add(n,b,"typed direct dependencies");
 for(const [n,b] of Object.entries(orig.original_retained_helpers))add(n,b,"unchanged original error7 helpers");
 for(const [n,b] of Object.entries(orig.original_F32_functions))add(n,b,"original F32 clone base");
 for(const unit of sup.complete_small_unit_selections)for(const [n,r] of Object.entries(unit.complete_bodies))add(n,r.complete_body,"fresh small unit "+unit.unit.name,r.identity);
 for(const [n,r] of Object.entries(sup.complete_original_scheduler_and_cleanup))add(n,r.complete_body,"original scheduler/cleanup",r.identity);
 for(const [n,r] of Object.entries(au.complete_bodies))add(n,r.complete_body,"fresh audit supplement",r.identity);
 for(const [n,r] of Object.entries(mi.complete_original_ordinary57_packet.complete_current_support_functions))add(n,r.body??r.complete_body,"fixed ordinary57 original support",{bytes:r.bytes,sha256:r.sha256});
 for(const [n,r] of Object.entries(mi.complete_historical_scheduler_bodies))add(n,r.complete_body,"historical scheduler copy",r.identity);
 for(const [n,r] of Object.entries(objects["gc-extra"].complete_bodies))add(n,r.body,"previously frozen body matched latest3439 lock",r.identity);
 for(const r of objects["vjp-supplement"].complete_functions)add(r.name,r.complete_body,"fresh original3434 VJP source",r.identity);
 const combined={...bodies,...h},header=n=>combined[n].split("\n",1)[0];
 function abi(body){const x=/^fn [^(]+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)/.exec(body);if(!x)throw Error("missing signature");return [x[1]?x[1].split(",").map(z=>z.split(":")[1]):[],x[2]?x[2].split(","):[],x[3]?x[3].split(",").sort():[]];}
 const directBoundary=[];
 for(const [n,b] of Object.entries(h)){
   P.originalFunctionChecks(n,b);check(true,"new full function syntax/SSA scopes/block-target arities "+n);
   for(const target of [...new Set([...b.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]))]){
     check(Object.hasOwn(combined,target),"complete directly called source body "+n+" -> "+target);
     const sig=abi(combined[target]);check(eq(sig,objects["typed-proof"].complete_signatures[target]),"exact direct ABI "+n+" -> "+target,sig);
     directBoundary.push({caller:n,callee:target,identity:U.identity(combined[target]),ABI:sig});
   }
 }
 function blocks(body){
   const matches=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\)\n/gm)],out={};
   for(let i=0;i<matches.length;i++){
     const m=matches[i],end=i+1<matches.length?matches[i+1].index:body.length-4,z=body.slice(m.index,end);
     const lines=z.trimEnd().split("\n"),last=lines.at(-1),edges=[];
     if(last.startsWith("  jump ")||last.startsWith("  branch "))for(const r of last.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g))edges.push({to:r[1],args:r[2]?r[2].split(","):[]});
     else check(last.startsWith("  ret("),"explicit terminal or branch "+m[1],last);
     out[m[1]]={name:m[1],body:z,params:m[2]?m[2].split(","):[],edges,last,calls:[...z.matchAll(/"function":"([^"]+)"/g)].map(r=>r[1])};
   }
   for(const b of Object.values(out))for(const edge of b.edges)check(out[edge.to]&&out[edge.to].params.length===edge.args.length,"CFG exact destination/arity "+b.name+" -> "+edge.to);
   return out;
 }
 const H=Object.fromEntries(Object.entries(h).map(([n,b])=>[n,blocks(b)]));
 const oldBlocks={graph:blocks(orig.original_F32_functions.ranknf32dag_graph),run:blocks(orig.original_F32_functions.ranknf32dag_run),execute:blocks(orig.original_F32_functions.ranknf32dag_execute),Owner:blocks(ownerOld.definitions.step_impl)};
 const nb=blocks(ownerNew.definitions.step_impl);
 const B=n=>H["saved6prefix_v1_"+n];
 function includes(b,s,label){check(b.body.includes(s),label,{block:b.name,required:s});}
 function callseq(b,expected,label){check(eq(b.calls,expected),label,b.calls);}
 function successors(b,expected,label){check(eq(b.edges.map(e=>e.to),expected),label,b.edges.map(e=>e.to));}
 function reaches(g,from,to,removed=new Set()){const seen=new Set(),q=[from];while(q.length){const x=q.pop();if(removed.has(x)||seen.has(x))continue;if(x===to)return true;seen.add(x);for(const e of g[x].edges)q.push(e.to);}return false;}
 function dominates(g,start,must,target,label){check(reaches(g,start,target)&&!reaches(g,start,target,new Set([must])),label,{start,must,target});}
 const req=B("request"),probe=B("probe"),select=B("select"),run=B("run"),ex=B("execute"),prep=B("prepare");
 includes(req.start,'{"value":96}',"request exactly 96-byte public frame");
 includes(req.start,'{"value":64}',"request requires full 64-byte entry response capacity");
 includes(req.header,'{"value":57}',"request requires ordinary public57");
 includes(req.fields,"compare.eq(rf_fields_retain,rf_fields_one)","request restricts explicit retain1");
 for(const v of ["rf_fields_reserved0","rf_fields_reserved1","rf_fields_reserved2","rf_fields_reserved3"])check(req.fields.body.includes(v),"request reserved word retained "+v);
 callseq(req.header,["frame_valid","getr","getr"],"original complete public frame validation retained");
 for(const k of ["preflight","preflight_word","mark_root","mark_word","mark_edges","mark_next","cleanup_begin","cleanup","cleanup_word","return"])
   check(probe[k].body===oldBlocks.graph[k].body,"probe original marking/cleanup block retained "+k);
 dominates(probe,"mark_root","cleanup_begin","return","every normal marked path enters complete scratch cleanup");
 includes(probe.saved_decline,'{"value":6}',"probe remembers only Saved Version error6");
 includes(probe.saved_decline,"bool.and(pd_failed,pd_version)","probe requires both check failure and exact6");
 includes(probe.saved_remember,'call(pm_s,pm_zero,pm_zero) {"function":"putw"}',"probe clears transient error while remembering only SSA flag");
 includes(probe.saved_remember,"jump validate_next(pm_s,pm_root,pm_saved,pm_index,pm_one)","stale flag stays SSA, not in Owner storage");
 callseq(probe.node_retention,["retained_row"],"each marked nonleaf has complete retained row");
 includes(probe.node_retention_flag,'{"value":56}',"probe checks original retention bit offset56");
 includes(probe.node_retention_flag,"compare.eq(pf_flag,pf_zero)","probe requires no enabled nonleaf retention");
 check(!probe.saved_remember.body.includes("416"),"Saved flag does not reuse the 416 graph mark");
 dominates(select,"start","shape","selected","seed shape gate precedes any selected prefix");
 dominates(select,"start","sv6_root_saved","selected","root Saved freshness gate dominates selection");
 dominates(select,"start","sv6_probe","selected","complete ancestor probe dominates selection");
 includes(select.sv6_probe,'{"value":2}',"selection requires at least one stale ancestor");
 includes(select.descriptor,'{"value":4}',"public root rank lower bound remains5 via rank greater than4");
 includes(select.descriptor,"compare.gt(rf_descriptor_rank,rf_descriptor_inline_limit)","extended root excludes inline ranks");
 includes(select.descriptor,'{"value":64}',"public root rank upper bound remains64");
 includes(select.descriptor,"compare.eq(rf_descriptor_freed,rf_descriptor_zero)","selected root itself is not freed");
 check(!h.saved6prefix_v1_select.includes("retained_enabled"),"enabled-retention selection branch not reused");
 callseq(select.binding,["ranknretain_v1_binding","getw"],"root binding and clean error gate retained");
 callseq(run.sv6_saved_check,["ranknf32dag_check","getw"],"new per-node check has direct error provenance");
 successors(run.ready,["sv6_saved_check","bad"],"ready path must pass new Saved gate before apply");
 successors(run.sv6_saved_check,["apply","sv6_saved_failure"],"apply only follows exact check success");
 includes(run.sv6_saved_failure,'{"value":6}',"run witness requires actual Saved status6");
 includes(run.sv6_saved_failure,'{"value":16}',"witness reads original completed-leaf statistic");
 includes(run.sv6_saved_failure,"bool.and(re_origin,re_leaf_done)","witness additionally needs completed leaf");
 successors(run.sv6_saved_failure,["sv6_witness","zero"],"all other failures return zero marker");
 includes(run.sv6_witness,'{"value":6}',"only selected failing check returns six witness");
 for(const k of Object.keys(oldBlocks.run))if(k!=="ready")check(run[k].body===oldBlocks.run[k].body,"original worker block unchanged "+k);
 check(run.consume.body.indexOf('"function":"ranknf64partial_count"')<run.consume.body.indexOf('"function":"ranknf64partial_edges"'),"completed leaf count updated before original parent-edge scheduling");
 includes(run.consume,'compare.eq(consume_kind,v58)',"only original kind-zero leaf increments leaf statistic");
 for(const k of Object.keys(oldBlocks.execute))if(k!=="run")check(ex[k].body===oldBlocks.execute[k].body,"original executor block unchanged "+k);
 dominates(ex,"start","sv6_error_gate","sv6_clean_error","header error6 gate dominates transient error reset");
 dominates(ex,"start","clear","one","unconsumed temporary gradients cleared before success marker");
 dominates(ex,"start","release","one","saved work Hold released before success marker");
 dominates(ex,"start","finish","one","original floor collection and clean error required before success");
 includes(ex.run,'{"value":6}',"unexpected ordinary run success is not a prefix-commit witness");
 includes(ex.sv6_error_gate,'{"value":6}',"run witness independently agrees with error header6");
 callseq(ex.clear,["ranknf64partial_clear"],"original full gradient-array cleanup is reused");
 callseq(ex.release,["hold_release"],"original exact saved work-Hold release is reused");
 callseq(ex.finish,["finish_command","getw"],"original collection and post-cleanup header check are reused");
 includes(ex.capacity,'{"value":461168601842738788}',"original work-size overflow bound retained");
 includes(ex.allocate,'{"value":40}',"original five work arrays allocation factor retained");
 includes(ex.allocate,'{"value":56}',"original header and statistics tail allocation retained");
 dominates(prep,"start","preaudit","prepared","full pre-audit dominates possible commit preparation");
 dominates(prep,"start","execute","prepared","actual worker execution dominates commit preparation");
 dominates(prep,"start","clear_alias","prepared","alias clear and stale re-probe dominate commit preparation");
 dominates(prep,"start","audit","prepared","full post-audit dominates preparation result1");
 includes(prep.execute,'{"value":1}',"prepare passes retain1 to worker");
 includes(prep.clear_alias,'{"value":80}',"obsolete allocator alias cleared only after complete cleanup");
 includes(prep.clear_alias,'{"value":2}',"post-cleanup probe still requires original stale Saved graph");
 check(prep.failed.body.includes('{"value":9}')&&prep.failed.edges.some(e=>e.to==="refuse"),"unexpected clean internal failure becomes corruption refusal");
 for(const [n,b] of Object.entries(ownerOld.definitions))if(n!=="step_impl")check(b===ownerNew.definitions[n],"complete unchanged Owner definition "+n);
 for(const k of Object.keys(oldBlocks.Owner))if(k!=="retained_decline")check(nb[k].body===oldBlocks.Owner[k].body,"complete original step block unchanged "+k);
 callseq(nb.saved6_prepare,["saved6prefix_v1_prepare","getw","getw","getw"],"Owner reads prepare/error/capacity hints within one complete trial loan");
 check(nb.saved6_prepare.body.indexOf("loan.end(")<nb.saved6_prepare.body.indexOf("branch "),"new trial loan ends before branching");
 successors(nb.retained_decline,["saved6_prepare","refusal"],"new path only follows original retained7 clean decline");
 successors(nb.saved6_decline,["execute","refusal"],"clean Saved6 decline executes original entry; error declines to original refusal");
 includes(nb.saved6_commit,'{"value":6}',"only new commit branch supplies response6");
 includes(nb.retained_commit,'{"value":7}',"old retained-freed response7 intact");
 dominates(nb,"saved6_commit","semantic_header","semantic_commit","committed prefix still requires exact original state_header");
 includes(nb.retry,"owner.drop(trial11)","growth retry discards entire trial");
 includes(nb.retry,"jump attempt(s11,o11,original11,ns11,np11,rw_retry)","growth retry clones original committed Owner");
 includes(nb.refusal,'{"value":3}',"original capacity status3 gate retained");
 includes(nb.semantic_commit,"owner.drop(cold)","only audited semantic success drops original Owner");
 includes(nb.failed,"ret(originalf,resultf)","all noncommitted refusals return original complete Owner");
 includes(nb.execute,'"function":"native_targeted_grad_commit_error"',"original public142 semantic-error path remains complete");
 const clean=bodies.ranknf64partial_clear;
 check(clean.includes('{"value":400}')&&clean.includes('compare.eq(v12,v13)')&&clean.includes('compare.le(v17,v18)'),"old temporary cleanup requires no private binding and only raw public0/1");
 check(bodies.graph_collect_since.includes('"function":"gradient_gc_enqueue"')&&bodies.graph_collect_since.includes('{"value":400}'),"old collection uses complete binding-aware GC gate");
 check(bodies.ranknf32dag_deposit.includes('"function":"ranknf32dag_sum"')&&bodies.ranknf32dag_deposit.includes('"function":"bump_version"'),"existing fresh-sum versus owned-inplace Version policy retained");
 check(!raw.helpers.includes('"function":"bump_version"')&&!raw.helpers.includes('"function":"version_set"'),"new helpers do not manually reset or bump tensor Versions");
 check(bodies.graph_saved_check.includes('{"value":5}')&&bodies.graph_saved_check.includes('{"value":6}')&&bodies.graph_saved_check.includes('"function":"so_saved_check"'),"complete original Saved Version mismatch translates5 to public6");
 check(bodies.so_saved_check.includes('{"value":32}')&&bodies.so_saved_check.includes('{"value":16}')&&bodies.so_saved_check.includes("compare.ne(v18,v21)"),"Saved check compares recorded versus current Version counters");
 check(bodies.so_audit_records.includes('"function":"so_saved_live"')&&!bodies.so_audit_records.includes('"function":"so_saved_check"'),"full original records audit verifies Saved liveness without requiring fresh Saved counters");
 check(bodies.rankn_previous_so_audit.includes("block b13(")&&blocks(bodies.rankn_previous_so_audit).b13.calls[0]==="so_fill_range","full old audit always clears its tally region on normal audit exit");
 check(U.identity(bodies.state_header).bytes===995,"exact current3439 state header is the 995-byte original, not main default-scalar928");
 const mat=blocks(bodies.ranknf32dag_matmul_backward);
 callseq(mat.deposit_left,["ranknf64partialversion_matmul_owned","ranknf32dag_deposit"],"left VJP retains original ownership predicate before deposit");
 callseq(mat.deposit_right,["ranknf64partialversion_matmul_owned","ranknf32dag_deposit"],"right VJP retains original ownership predicate before deposit");
 check(bodies.ranknf32dag_contribution.includes('"function":"ranknf32dag_allocate"')&&bodies.ranknf32dag_contribution.includes('"function":"ranknf64partialversion_raw_layout"'),"actual contribution is allocate/layout/contract, no invented pair helper");
 const own=blocks(bodies.ranknf64partialversion_matmul_owned);
 check(own.loop.edges[1].to==="zero"&&own.partner.edges[0].to==="one","original batch ownership requires a nontrivial broadcast axis; equal singleton batch axes end at0");
 const dep=blocks(bodies.ranknf32dag_deposit);
 successors(dep.ownership,["inplace_gate","fresh"],"only owned prior1 uses inplace branch, prior0 allocates fresh sum");
 callseq(dep.fresh,["ranknf32dag_sum"],"shared-C first merge with owned0 uses original fresh sum");
 check(!bodies.ranknf32dag_allocate.includes('"function":"bump_version"')&&!bodies.ranknf32dag_sum.includes('"function":"bump_version"'),"fresh sum/allocate bodies do not bump tensor Version");
 const missingClosure=[...new Set(Object.values(bodies).flatMap(b=>[...b.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1])).filter(n=>!Object.hasOwn(combined,n)))].sort();
 const sourceReview={target:lock.source,helper_identity:U.identity(raw.helpers),Owner_identity:U.identity(raw.Owner),old_Owner:U.identity(orig.original_Owner),derivations,complete_new_helper_headers:Object.fromEntries(Object.keys(h).map(n=>[n,header(n)])),direct_calls:directBoundary,dependency_identities:Object.fromEntries(Object.entries(bodies).map(([n,b])=>[n,{identity:U.identity(b),origins:origins[n]}])),provided_bodies_without_direct_latest532_lock_row:unlocked,explicit_transitive_boundary:missingClosure,full_target_parent_composition_verified_here:false,normal_return_cleanup_only:true,trap_or_arbitrary_corrupt_Owner_equivalence:false};
 return finishSaved6PeerMath({checks,check,eq,objects,sourceReview},U);
}

function finishSaved6PeerMath(ctx,U) {
 const {checks,check,eq,objects,sourceReview}=ctx,mi=objects["math-input"],mp=objects["math-report"],neg=objects["negative-contract"];
 check(eq(U.identity(mi.complete_original_diagnostic_raw),mi.diagnostic_identity),"complete original actual diagnostic pin");
 check(eq(U.identity(mi.complete_original_fixture_raw),mi.fixture_identity),"complete unchanged original22 fixture pin");
 for(const [path,r] of Object.entries(mi.complete_original_source_files))check(eq(U.identity(r.content),r.identity),"complete original source file "+path,{repository:r.repository,commit:r.commit,path:r.path,blob:r.blob,identity:r.identity});
 const diagnostic=JSON.parse(mi.complete_original_diagnostic_raw),fixtures=JSON.parse(mi.complete_original_fixture_raw);
 check(fixtures.cases.length===22&&diagnostic.complete_negative_events.length===29,"complete original22 cases and all29 negative events retained");
 check(diagnostic.original_failure_reclassified===false&&neg.original_profile_status==="FAIL_PRESERVED","actual original failure preserved");
 check(neg.original_profile_predicate_not_deleted===true&&neg.new_profile_status==="PENDING_IMPLEMENTATION_AND_EXECUTION","new intended negative contract is separate from unchanged original predicate");
 check(mi.complete_original_source_files["cases.py"].content.includes('first = call([57, root, seed, 1], "backward-first-retained", expected)'),"actual original source request has explicit seed and retain1");
 check(neg.complete_expected_negative_events.length===29,"new contract carries all29 complete original negative events");
 const selected=[];
 for(let i=0;i<29;i++){
   const r=neg.complete_expected_negative_events[i],e=diagnostic.complete_negative_events[i];
   check(eq(r.complete_original_actual_event,e),"full original negative event and source order "+i,{case_index:e.case_index,event_ordinal:e.event_ordinal,label:e.label});
   const chosen=[13,21].includes(e.case_index)&&e.label==="backward-first-retained";
   check(r.policy===(chosen?"audited-Saved6-prefix-leaf-commit":"original-whole-Owner-atomic-refusal"),"only exact two observed Version6 events change intended commit policy "+i);
   if(chosen)selected.push(e);
 }
 check(selected.length===2&&selected[0].case_index===13&&selected[1].case_index===21,"exact two selected observations");
 const arithmetic=[],mathCases=[];let maxBits=0;
 const norm=(n,e)=>{if(n===0n)return{n:0n,e:0};while(n%2n===0n){n/=2n;e++;}return{n,e};};
 const show=x=>({numerator:x.n.toString(),power2:x.e});
 const exact=(x,label)=>{const a=x.n<0n?-x.n:x.n,b=a?a.toString(2).length:0;maxBits=Math.max(maxBits,b);check(b<=24&&(a===0n||(x.e+b-1>=-126&&x.e+b-1<=127)),"exact finite normal F32 arithmetic "+label,{...show(x),significand_bits:b});return x;};
 function add(a,b,label){const e=Math.min(a.e,b.e),z=norm((a.n<<BigInt(a.e-e))+(b.n<<BigInt(b.e-e)),e);exact(z,label);arithmetic.push({op:"add",label,a:show(a),b:show(b),out:show(z)});return z;}
 function mul(a,b,label){const z=norm(a.n*b.n,a.e+b.e);exact(z,label);arithmetic.push({op:"mul",label,a:show(a),b:show(b),out:show(z)});return z;}
 function decode(hex){
   check(typeof hex==="string"&&/^(?:[0-9a-f]{8})+$/.test(hex),"exact complete F32 hex encoding");
   const out=[];
   for(let i=0;i<hex.length;i+=8){let u=0n;for(let j=0;j<4;j++)u|=BigInt(parseInt(hex.slice(i+j*2,i+j*2+2),16))<<BigInt(8*j);
     const sign=(u>>31n)?-1n:1n,exp=Number((u>>23n)&255n),frac=u&8388607n;
     check(exp!==255,"finite fixed fixture F32 word");
     out.push(norm(sign*(exp===0?frac:8388608n+frac),exp===0?-149:exp-150));
   }return out;
 }
 function hexOf(v){
   return v.map(x=>{if(x.n===0n)return"00000000";const sign=x.n<0n?1n:0n,n=x.n<0n?-x.n:x.n,b=n.toString(2).length,E=x.e+b-1;
     if(b>24||E < -126||E>127)throw Error("nonexact F32 final");const significand=n<<BigInt(24-b),word=(sign<<31n)|(BigInt(E+127)<<23n)|(significand-8388608n);
     return [0,1,2,3].map(i=>Number((word>>BigInt(8*i))&255n).toString(16).padStart(2,"0")).join("");}).join("");
 }
 function matrix(item,label){check(item.dtype===0&&item.shape.length===5&&item.shape.slice(0,3).every(x=>x===1)&&item.offset===0,"exact rank5 matrix fixture "+label);
   const [r,c]=item.shape.slice(-2),v=decode(item.physical_hex);check(v.length===r*c&&item.storage_elements===r*c,"all physical matrix values "+label);return {r,c,v};}
 const T=a=>({r:a.c,c:a.r,v:Array.from({length:a.r*a.c},(_,i)=>a.v[(i%a.r)*a.c+Math.floor(i/a.r)])});
 function MM(a,b,label){check(a.c===b.r,"matrix product dimensions "+label);const out={r:a.r,c:b.c,v:[]};
   for(let i=0;i<a.r;i++)for(let j=0;j<b.c;j++){let q=norm(0n,0);for(let k=0;k<a.c;k++)q=add(q,mul(a.v[i*a.c+k],b.v[k*b.c+j],label+":"+i+","+j+","+k),label+":sum"+i+","+j+","+k);out.v.push(q);}return out;}
 function MA(a,b,label){check(a.r===b.r&&a.c===b.c,"shared contribution dimensions "+label);return{r:a.r,c:a.c,v:a.v.map((x,i)=>add(x,b.v[i],label+":"+i))};}
 const matView=m=>({rows:m.r,cols:m.c,logical_hex:hexOf(m.v),exact_dyadics:m.v.map(show)});
 for(const e of selected){
   const i=e.case_index,caseRow=fixtures.cases[i],r=caseRow.recipe,reference=caseRow.reference;
   check(eq(r.pre_backward_mutation,{input:"a",public_opcode:201,no_grad:1,value:0.25})&&r.backward_expected_error===6,"exact original public mutation contract "+i);
   const a=matrix(r.inputs.a,i+":a"),b=matrix(r.inputs.b,i+":b"),c=matrix(r.inputs.c,i+":c"),g=matrix(r.seed,i+":seed");
   const m=MM(a,b,i+":m"),y=MM(m,c,i+":y");
   check(hexOf(m.v)===reference.forward.m.logical_hex&&hexOf(y.v)===reference.forward.y.logical_hex,"independent forward values equal exact unmodified fixture "+i);
   let result,formula,contributions;
   if(i===13){check(eq(r.operations,[{name:"m",kind:"matmul",a:"a",b:"b"},{name:"y",kind:"matmul",a:"m",b:"c"}]),"exact two-layer operation graph13");result=MM(T(m),g,"13:c");formula="transpose(m) @ seed";contributions=[matView(result)];}
   else {check(eq(r.operations,[{name:"m",kind:"matmul",a:"a",b:"b"},{name:"y",kind:"matmul",a:"m",b:"c"},{name:"third",kind:"matmul",a:"y",b:"c"}]),"exact three-layer shared-C operation graph21");
     const third=MM(y,c,"21:third");check(hexOf(third.v)===reference.forward.third.logical_hex,"independent third forward equals exact fixture21");
     const direct=MM(T(y),g,"21:c-direct"),up=MM(g,T(c),"21:y-incoming"),indirect=MM(T(m),up,"21:c-indirect");
     result=MA(direct,indirect,"21:c-total");formula="transpose(y) @ seed + transpose(m) @ (seed @ transpose(c))";contributions=[matView(direct),matView(indirect)];
   }
   const observed=e.complete_original_event.actual_leaf_gradients_after,prior=e.complete_original_event.actual_leaf_gradients_before,expected=hexOf(result.v),author=mp.cases.find(x=>x.index===i);
   check(eq(prior,{a:null,b:null,c:null})&&observed.a===null&&observed.b===null,"actual Torch before and uncompleted a/b bindings "+i);
   check(observed.c!==null&&observed.c.logical_bytes_hex===expected&&observed.c.storage_bytes_hex===expected,"independent exact C bytes equal complete actual Torch observation "+i,{formula,expected});
   check(reference.leaf_gradients.c.logical_hex===expected&&author.expected_c.logical_hex===expected,"independent closed form agrees with both separately frozen mathematical records "+i);
   const C=observed.c;
   check(eq(C.shape,[1,1,1,2,2])&&eq(C.strides,[4,4,4,2,1])&&C.dtype==="torch.float32"&&C.version===0&&C.storage_bytes===16&&C.storage_offset_elements===0&&C.is_leaf===true&&C.is_view===false&&C.requires_grad===false,"complete relevant actual C layout/Version policy "+i);
   const bytes=new Uint8Array(expected.match(/../g).map(z=>parseInt(z,16)));
   check(U.digest(bytes)===C.logical_sha256&&C.logical_sha256===C.storage_sha256,"complete actual C byte digest "+i);
   for(const side of ["a","b"]){const f=e.complete_actual_native_frames[side].complete_original_frame;check(f.opcode===57&&f.expected_status===6&&f.complete_Owner_unchanged===true&&eq(f.before,f.after)&&f.before.bytes===699024,"original native whole-Owner refusal preserved "+i+":"+side);}
   check(e.complete_original_event.actual_exception.type==="RuntimeError"&&e.complete_original_event.actual_all_leaf_gradients_none===false,"actual exception and nonempty partial gradient remain recorded "+i);
   check(neg.complete_original_fourteen_fields.every(k=>Object.hasOwn(C,k)),"all original fourteen tensor fields retained "+i);
   const pending=Object.fromEntries([...Object.keys(r.inputs),...r.operations.map(x=>x.name)].map(n=>[n,0])),byName=Object.fromEntries(r.operations.map((x,k)=>[x.name,{...x,order:k}]));
   for(const op of r.operations){pending[op.a]++;pending[op.b]++;}
   const initial={...pending},queue=[r.operations.at(-1).name],order=[],trace=[];
   while(queue.length){queue.sort((u,v)=>(Number(!byName[v])-Number(!byName[u]))||((byName[v]?.order??0)-(byName[u]?.order??0)));
     const n=queue.shift();order.push(n);
     check(pending[n]===0,"normal abstract scheduler pops only zero-pending node "+i+":"+n);
     if(n==="m"){trace.push({node:n,action:"stop before VJP at original Saved(a) Version mismatch",remaining_queue:[...queue]});break;}
     if(byName[n]){const op=byName[n];for(const parent of [op.a,op.b]){check(pending[parent]>0,"one decrement for each real graph edge "+i+":"+n+"->"+parent);pending[parent]--;if(pending[parent]===0)queue.push(parent);}}
     trace.push({node:n,action:byName[n]?"completed matrix VJP and all edge decrements":"completed leaf accumulation",pending:{...pending},queue:[...queue]});
   }
   check(eq(order,i===13?["y","c","m"]:["third","y","c","m"])&&eq(order,author.predicted_order),"independent abstract priority order "+i,order);
   check(initial.c===(i===13?1:2),"shared-C incoming edge multiplicity "+i,initial);
   mathCases.push({index:i,name:r.name,formula,forward:{m:matView(m),y:matView(y)},contributions,expected_c:matView(result),original_complete_event:e,initial_pending:initial,abstract_source_order:order,complete_abstract_trace:trace,actual_new_candidate_trace_observed:false,discarded_original_native_trial_observed:false});
 }
 return {schema:"heptatorch.saved6prefix.independent-source-cfg-math-peer.v1",status:"PASS_SOURCE_CFG_AND_INDEPENDENT_MATH_ONLY",check_count:checks.length,checks,source:sourceReview,independent_math:{max_exact_F32_significand_bits:maxBits,complete_arithmetic:arithmetic,cases:mathCases},original_negative_events:29,unchanged_original_negative_policy:27,new_selected_negative_policy:2,original_failures_preserved:true,qualification:"SOURCE_ONLY_RUNTIME_PENDING",boundaries:{parent_scope:"latest3439 9e6dc820; main3727/default-scalar4 integration not claimed",normal_returns_only:true,complete_parent_source_not_loaded:true,complete_parent_composition_and_all_transitive_callees_pending:true,helper_compile_in_native_pending:true,candidate_runtime_pending:true,arbitrary_trap_cleanup_not_proven:true,full_original_six_reports_received_here:false,original_actual_diagnostic_received_complete:true,discarded_trial_not_observed:true},execution:{source_review_JavaScript:true,closed_form_BigInt_math:true,original_author203_reexecuted:false,HIA_VM:false,Python:false,native:false,Torch:false,memory_observation:false,ref_changed:false}};
}
