function reviewComplete3424SourceGate(p, identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("3424 source gate review: "+m);};
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const eq=(a,b,m)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),m);
const f=p.complete_source_files,c=p.complete_source_config,ns=c.namespace;
const get=n=>{const s=f[ns+"/"+n];need(typeof s==="string","whole file "+n);return s;};
function defs(s){const out={};for(const m of s.matchAll(/^def ([A-Za-z_]\w*)\([^\n]*\):\n(?:[ \t][^\n]*(?:\n|$)|\n)*/gm)){need(!out[m[1]],"unique definition");out[m[1]]=m[0];}return out;}
function edits(d){
 let s=d.complete_original_source;eq(identity(s),d.original,"whole original");
 const done=[];
 for(const e of d.edits){eq(identity(s),e.original,"stage parent");const at=e.positions||[e.at];need(s.split(e.before).length-1===at.length,"all edit occurrences");
  let n=s;for(let i=at.length-1;i>=0;i--){need(n.slice(at[i],at[i]+e.before.length)===e.before,"exact forward position");n=n.slice(0,at[i])+e.after+n.slice(at[i]+e.before.length);}
  need(n===s.split(e.before).join(e.after)&&n.split(e.after).join(e.before)===s,"complete global forward and inverse");
  let r=n;for(let i=at.length-1;i>=0;i--){const j=at[i]+i*(e.after.length-e.before.length);need(r.slice(j,j+e.after.length)===e.after,"exact inverse position");r=r.slice(0,j)+e.before+r.slice(j+e.after.length);}
  need(r===s,"complete positional inverse");eq(identity(n),e.derived,"stage child");done.push({original:e.original,derived:e.derived,positions:at,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});s=n;
 }
 need(s===d.complete_derived_source,"entire derived bytes");eq(identity(s),d.derived,"entire derived pin");return done;
}
need(ns==="tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1"&&c.component===ns,"exact single namespace");
eq(c.parent,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"exact parent3394");
eq(c.candidate,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"exact candidate3424");
const checker=get("check.py"),cd=p.complete_checker_derivation,checkerEdits=edits(cd);
eq(identity(cd.complete_original_source),{bytes:39040,sha256:"d17c757e74b7ed14510a9b40d62bfded119f388cdb42de8480187316934eef1e"},"corrected fixed original checker");
need(cd.complete_derived_source===checker,"actual checker complete derivation");
const old=defs(cd.complete_original_source),now=defs(checker),preserved={};
for(const [n,s]of Object.entries(old))if(!["run","emit_complete_reports"].includes(n)){need(now[n]===s,"whole unchanged helper "+n);preserved[n]=identity(s);}
need(Object.keys(now).length===Object.keys(old).length+1,"one new typed helper only");
const td=p.complete_typed_derivation;
const typedEdits=edits({...td,complete_original_source:td.complete_original_function,complete_derived_source:td.complete_derived_function});
need(now.typed_affected===td.complete_original_function&&now.typed_affected3424===td.complete_derived_function,"old helper and narrow fork whole bytes");
const m=/^CONFIG = json\.loads\(r'''([^\n]*)'''\)$/m.exec(checker);need(m,"whole CONFIG");eq(JSON.parse(m[1]),c,"every config field");
const rows=[...c.parent_parts,...c.candidate_parts,...c.new_component_files,...c.existing_inputs];
need(rows.length===21&&c.fixed_input_count===21&&new Set(rows.map(x=>x.path)).size===21,"all21 distinct complete input pins");
need(c.parent_parts.length===4&&c.candidate_parts.length===4&&c.new_component_files.length===8&&c.existing_inputs.length===5,"4+4+8+5 inputs");
eq(c.parent_parts,p.complete_original_config.candidate_parts,"all4 original3394 part pins");
for(let i=0;i<4;i++){const a=c.candidate_parts[i],b=p.complete_candidate_index.parts[i];need(a.path==="reports/rankn_f32_dag3424_v1/source-single-owner-v1/aggregate.part-"+i+".hepta","fixed literal part path");eq({bytes:a.bytes,sha256:a.sha256},{bytes:b.bytes,sha256:b.sha256},"whole candidate part pin");}
for(const r of c.new_component_files)eq(identity(f[r.path]),{bytes:r.bytes,sha256:r.sha256},"whole local "+r.path);
for(const r of c.existing_inputs)eq(identity(p.complete_original_inputs[r.path]),{bytes:r.bytes,sha256:r.sha256},"whole original "+r.path);
eq(c.original_limits,p.complete_original_config.original_limits,"all unchanged source budgets");
eq(c.protected_functions,p.complete_original_config.protected_functions,"all13 unchanged protected body pins");
need(Object.keys(c.protected_functions).length===13,"exact protected population");
const plan=JSON.parse(get("complete-plan.json"));
eq(plan.source,c.candidate,"complete source plan");
need(plan.complete_function_count===3424&&plan.units_planned===62&&plan.total_native_defined_functions===3452&&plan.global_exports===3435&&plan.complete_import_declarations_checked===3934,"complete actual module census");
need(plan.original_contiguous_grouping.units===65&&plan.original_contiguous_grouping.exceeds_original64_object_limit,"original65 refusal bound");
eq(plan.unchanged_original_builder_limits,c.original_limits,"unchanged plan hard budgets");
need(plan.all_core_bodies_matched&&plan.all_original_core_function_ABIs_preserved&&plan.whole_original_support_units_unchanged&&plan.support_helpers_appended_to_core===false,"whole core/support proof");
need(plan.unit_roster.length===62&&plan.unit_roster.reduce((n,r)=>n+r.functions,0)===3452,"complete unit population");
for(const r of plan.unit_roster)need(r.source.bytes<=1048576&&r.signatures<=256&&r.blocks<=2560&&r.instructions<=8192,"every original hard unit bound");
const plannerEdits=edits(p.complete_plan_derivation);
need(p.complete_plan_derivation.complete_derived_source===get("plan.js"),"complete planner program");
const pd=JSON.parse(get("partition-derivation.json")),a=get("original_partition_portable.py"),b=get("partition_portable.py"),e=pd.edit;
need(pd.complete_original_source===a&&pd.complete_derived_source===b,"whole Python partition source");
eq(identity(a),pd.original,"original partition pin");eq(identity(b),pd.current,"packed partition pin");
need(a.slice(e.at,e.at+e.before.length)===e.before&&b.slice(e.at,e.at+e.after.length)===e.after&&a.replace(e.before,e.after)===b&&b.replace(e.after,e.before)===a,"whole Python grouping global inverse");
need(a.slice(0,e.at)+e.after+a.slice(e.at+e.before.length)===b&&b.slice(0,e.at)+e.before+b.slice(e.at+e.after.length)===a,"whole Python grouping positional inverse");
eq(identity(get("build_portable.py")),{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"unchanged whole builder");
const graft=JSON.parse(get("source-graft.json"));
eq(graft.parent,c.parent,"graft parent");eq(graft.candidate,c.candidate,"graft candidate");
eq(graft.changed,c.changed_functions,"all5 edits");eq(graft.added,c.added_functions,"all30 additions");
need(graft.complete_edits.length===6&&graft.changed.length===5&&graft.added.length===30,"complete six-source-stage census");
const wanted=graft.complete_edits.map((x,i)=>({ordinal:i,kind:x.kind,name:x.name??null,offset:x.offset,complete_before:identity(x.before),complete_after:identity(x.after),original:x.original,derived:x.derived,whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true}));
eq(wanted,c.expected_whole_body_transactions,"every exact whole-body transaction");
const compose=get("compose.py"),fix=/^FIXED = json\.loads\(r'''([^\n]*)'''\)$/m.exec(compose);
need(fix,"complete literal composer pins");
eq(JSON.parse(fix[1]),{graft:identity(get("source-graft.json")),builder:identity(get("build_portable.py")),parent:c.parent,candidate:c.candidate},"all complete composer read-only inputs");
const composeDefs=defs(compose),composeHelpers={};
for(const name of ["need","pin","physical","whole","unique","document","encode","write"]){need(composeDefs[name]===old[name],"complete original composer helper "+name);composeHelpers[name]=identity(old[name]);}
need(compose.includes('restored = inverse(restored, edit)')&&compose.includes('need(restored == parent, "both full-source inverse chain restores every parent byte")'),"actual complete source inverse chain called");
need(now.run.includes('list(current) == list(old) + CONFIG["added_functions"]')&&now.run.includes('{n for n in old if old[n] != current[n]} == set(CONFIG["changed_functions"])'),"complete unchanged body and source order gates");
need(now.run.includes('strict = typed_affected3424(current, (*CONFIG["added_functions"], *CONFIG["changed_functions"]))'),"all35 derived typed checker called");
const primitives=new Function(p.complete_parser_code+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
const typed=new Function(p.complete_typed_reviewer_code+"\nreturn reviewTypedHiaFunction;")();
const suffix=primitives.strictSource(graft.complete_aggregate_header+graft.complete_edits.at(-1).after);
eq(Object.keys(suffix.definitions),c.added_functions,"all complete added bodies and order");
const affected={...suffix.definitions,...Object.fromEntries(graft.complete_edits.slice(0,5).map(x=>[x.name,x.after]))},strict={};
for(const name of [...c.added_functions,...c.changed_functions]){
 const raw=affected[name],t=typed(raw,p.complete_relevant_callee_signatures),h=/^fn \w+\([^\n]*\) -> \([^\n]*\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(raw);
 need(h,"complete affected header");
 const bs=[...raw.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)],targets={};
 for(const block of bs){targets[block[1]]=[];for(const line of block[3].trimEnd().split("\n"))if(line.startsWith("  jump ")||line.startsWith("  branch "))targets[block[1]].push(...[...line.matchAll(/(\w+)\(([^)]*)\)/g)].map(m=>m[1]));}
 const seen=new Set(),pending=[h[2]];while(pending.length){const n=pending.pop();if(seen.has(n))continue;need(targets[n],"all typed branch targets");seen.add(n);pending.push(...targets[n]);}
 need(seen.size===bs.length,"all affected blocks reachable");
 const effects=h[1]?h[1].split(","):[];
 for(const line of raw.split("\n")){
  if(/ = int\.(div|rem|shl)\.checked\(/.test(line))need(effects.includes("trap"),"complete checked primitive trap effect");
  if(line.includes(" = buffer.len("))need(effects.includes("read"),"complete buffer length read effect");
  if(line.includes(" = bit."))need(/^  \w+:u64 = bit\.(and|or)\(\w+,\w+\)$/.test(line),"complete preserved u64 bitwise primitive");
 }
 strict[name]={...identity(raw),blocks:t.blocks,edges:t.edges,assignments:t.instructions,terminators:t.blocks,instructions:t.instructions+t.blocks,calls:t.calls,maximum_block_arguments:Math.max(...bs.map(x=>x[2]?x[2].split(",").length:0)),effects};
}
eq(strict,c.strict_affected,"all35 exact expected Python gate records");
const wd=p.complete_workflow_derivation,w=JSON.parse(wd.complete_original_source);
for(const e of wd.complete_json_edits){let n=w;for(const k of e.path.slice(0,-1))n=n[k];eq(n[e.path.at(-1)],e.before,"whole workflow original field");n[e.path.at(-1)]=e.after;}
need(JSON.stringify(w,null,2)+"\n"===wd.complete_derived_source,"whole workflow byte forward");
for(const e of [...wd.complete_json_edits].reverse()){let n=w;for(const k of e.path.slice(0,-1))n=n[k];eq(n[e.path.at(-1)],e.after,"whole workflow derived field");n[e.path.at(-1)]=e.before;}
need(JSON.stringify(w,null,2)+"\n"===wd.complete_original_source,"whole workflow byte inverse");
const wf=JSON.parse(wd.complete_derived_source),ow=JSON.parse(wd.complete_original_source),steps=wf.jobs.source.steps;
need(wd.complete_derived_source===f[p.workflow_path],"actual whole workflow");
eq(wf.permissions,ow.permissions,"original read-only permissions");
need(wf.jobs.source["timeout-minutes"]===45&&steps.length===5&&wf.jobs.source["runs-on"]===ow.jobs.source["runs-on"],"original45min5stepsplatform");
eq(wf.on.push.branches,ow.on.push.branches,"original authorized continuation branch");
need(steps[0].uses===ow.jobs.source.steps[0].uses&&steps[0].with["persist-credentials"]===false&&steps[3].uses===ow.jobs.source.steps[3].uses,"original pinned checkout and upload");
need(steps[1].run.includes(JSON.stringify(identity(checker)))&&steps[1].run.includes(ns+"/check.py"),"actual whole checker pin");
need(steps[2].run.includes("python3.12 -I -S -B "+ns+"/check.py")&&steps[2].run.includes('--output "$SOURCE_OUTPUT"'),"actual isolated checker invocation");
const sparse=steps[0].with["sparse-checkout"].split("\n");
for(const r of rows)need(sparse.some(x=>r.path===x||r.path.startsWith(x+"/")),"every fixed input checked out");
need(steps[0].with["sparse-checkout-cone-mode"]===false&&steps[3].if==="always()"&&steps[4].if==="always()","all original custody always stages");
eq(steps[3].with["retention-days"],ow.jobs.source.steps[3].with["retention-days"],"original retention");
eq(steps[3].with["compression-level"],ow.jobs.source.steps[3].with["compression-level"],"original artifact compression");
need(now.invoke.includes("timeout=600")&&now.invoke===old.invoke,"whole original600s process supervision");
need(now.emit_complete_reports.includes('len(raw) <= 1048576')&&now.emit_complete_reports.includes('total <= 4194304')&&now.emit_complete_reports.includes("16384")&&now.emit_complete_reports.includes("COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),"all original inline codec bounds");
need(now.run.includes("slots.LIMIT == 2047")&&now.run.includes('builder.LIMITS == CONFIG["original_limits"]'),"unchanged original whole-source gates");
return {schema:"heptatorch.f32-dag3424.complete-source-package-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_PACKAGE_REVIEW_ONLY",parent:c.parent,candidate:c.candidate,complete_source_input_roster:rows,complete_local_file_identities:Object.fromEntries(Object.entries(f).map(([n,s])=>[n,identity(s)])),complete_checker_transactions:checkerEdits,complete_typed_transactions:typedEdits,complete_planner_transactions:plannerEdits,complete_original_helper_identities:preserved,complete_original_composer_helper_identities:composeHelpers,complete_35_typed_expected:strict,complete_workflow_fields:wd.complete_json_edits.map(e=>e.path),all_workflow_bytes_forward_and_inverse:true,original_inputs_received:Object.keys(p.complete_original_inputs),all21_fixed_input_pins_closed:true,hosted_partition:p.hosted_partition_custody,actual_hosted_whole_source_review:p.actual_hosted_whole_source_review,source_publication_commit:p.source_publication_commit,source_parts_complete_bytes_replayed_in_previous_fixed_whole_review:true,whole_sources_reloaded_by_this_small_program:false,Python_executed:false,compiler_executed:false,linker_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD: complete source package only; actual Python and native cold builds remain required."};
}
