function buildSingleOwner3424SourceGate(oldPacket, oldInput, oldDerivations, sourceIndex, repair, newPlanRaw, newPlanCode, identity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("single Owner source gate: "+m);};
const clone=x=>JSON.parse(JSON.stringify(x)),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n";
const oldNS="tools/current_runtime/rankn_f32_dag_partition3424_v1",ns="tools/current_runtime/rankn_f32_dag_partition3424_single_owner_v1";
const oldDir="reports/rankn_f32_dag3424_v1/source-v1",sourceDir="reports/rankn_f32_dag3424_v1/source-single-owner-v1";
const oldWF=".github/workflows/hia-rankn-f32-dag-source3424.yml",wfPath=".github/workflows/hia-rankn-f32-dag-source3424-single-owner.yml";
const old=Object.fromEntries(oldPacket.complete_files.map(x=>[x.path,x.content])),files={},wholeChanges=[];
need(same(sourceIndex.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}),"fixed complete new source");
need(same(oldInput.complete_source_config.candidate,sourceIndex.original),"exact old source");
function change(raw,before,after,label) {
 need(before!==after&&before&&after,"nonempty exact change "+label);
 const positions=[];let at=0;while((at=raw.indexOf(before,at))>=0){positions.push(at);at+=before.length;}
 need(positions.length>0,"all before positions "+label);
 const result=raw.split(before).join(after);need(result.split(after).length-1===positions.length&&result.split(after).join(before)===raw,"global inverse "+label);
 let positional=raw;for(let i=positions.length-1;i>=0;i--)positional=positional.slice(0,positions[i])+after+positional.slice(positions[i]+before.length);
 need(positional===result,"positional forward "+label);
 for(let i=positions.length-1;i>=0;i--){const j=positions[i]+i*(after.length-before.length);need(positional.slice(j,j+after.length)===after,"inverse position "+label);positional=positional.slice(0,j)+before+positional.slice(j+after.length);}
 need(positional===raw,"positional inverse "+label);
 const edit={label,before,after,positions,original:identity(raw),derived:identity(result)};
 return {result,edit};
}
function entire(path,raw,label) {
 const oldPath=path.replace(ns,oldNS).replace(wfPath,oldWF);
 if(Object.hasOwn(old,oldPath))wholeChanges.push({label,path,original_path:oldPath,original:identity(old[oldPath]),derived:identity(raw),complete_original_source:old[oldPath],complete_derived_source:raw});
 files[path]=raw;return raw;
}
const graft=JSON.parse(old[oldNS+"/source-graft.json"]);
need(graft.complete_edits.at(-1).after===repair.complete_body_edits.reduce((s,e)=>{need(s.split(e.after).length===2,"unique reversed append body");return s.replace(e.after,e.before);},repair.complete_candidate_additions),"repair complete append reverses to source graft");
graft.candidate=clone(sourceIndex.source);
graft.complete_edits.at(-1).after=repair.complete_candidate_additions;
graft.complete_edits.at(-1).derived=clone(sourceIndex.source);
const graftRaw=pretty(graft);
for(const name of ["partition_portable.py","build_portable.py","original_partition_portable.py","partition-derivation.json"])entire(ns+"/"+name,old[oldNS+"/"+name],"unchanged original file");
entire(ns+"/source-graft.json",graftRaw,"only exact appended HIA repair");
const plan=JSON.parse(newPlanRaw),oldPlan=JSON.parse(old[oldNS+"/complete-plan.json"]);
need(same(plan.source,sourceIndex.source)&&plan.units_planned===62&&plan.complete_function_count===3424&&plan.total_native_defined_functions===3452&&plan.global_exports===3435&&plan.complete_import_declarations_checked===3934,"complete unchanged source populations");
need(plan.unit_roster.filter((r,i)=>!same(r,oldPlan.unit_roster[i])).length===1,"only one packed unit differs");
const unit43=plan.unit_roster.find(r=>r.name==="f32dag_3424_v1_43");
need(same(unit43.source,identity(repair.complete_candidate_unit)),"entire source-derived repaired unit43");
need(same(plan.module_dependencies,oldPlan.module_dependencies)&&same(plan.whole_original_topological_function_order,oldPlan.whole_original_topological_function_order)&&same(plan.dependency_constrained_first_fit,oldPlan.dependency_constrained_first_fit),"all module dependencies ordering and packing assignments unchanged");
entire(ns+"/complete-plan.json",newPlanRaw,"regenerated complete plan");
const planPinBefore='const fixedSource={bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"};';
const planPinAfter='const fixedSource={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};';
const pc=change(old[oldNS+"/plan.js"],planPinBefore,planPinAfter,"only complete planner source identity");
need(pc.result===newPlanCode,"exact executed planner code");entire(ns+"/plan.js",newPlanCode,"unchanged complete planner algorithms");
const fixedOld=/^FIXED = json\.loads\(r'''([^\n]*)'''\)$/m.exec(old[oldNS+"/compose.py"]);need(fixedOld,"original composer whole pin declaration");
const fixed={graft:identity(graftRaw),builder:identity(files[ns+"/build_portable.py"]),parent:clone(graft.parent),candidate:clone(sourceIndex.source)};
const fixedNew="FIXED = json.loads(r'''"+JSON.stringify(fixed)+"''')";
const composeChange=change(old[oldNS+"/compose.py"],fixedOld[0],fixedNew,"only exact composer input pins");
entire(ns+"/compose.py",composeChange.result,"composer complete literal pins only");
const p=clone(oldInput),c=clone(oldInput.complete_source_config);
c.namespace=ns;c.component=ns;c.candidate=clone(sourceIndex.source);
c.candidate_parts=sourceIndex.parts.map((x,i)=>({path:sourceDir+"/aggregate.part-"+i+".hepta",bytes:x.bytes,sha256:x.sha256}));
c.new_component_files=c.new_component_files.map(r=>{const path=r.path.replace(oldNS,ns);return {path,...identity(files[path])};});
c.expected_whole_body_transactions=graft.complete_edits.map((x,i)=>({ordinal:i,kind:x.kind,name:x.name??null,offset:x.offset,complete_before:identity(x.before),complete_after:identity(x.after),original:x.original,derived:x.derived,whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true}));
const sig=p.complete_relevant_callee_signatures.ranknf32dag_run;need(same(sig[0],["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64"]),"original run ABI");sig[0].splice(1,1);
const primitives=new Function(p.complete_parser_code+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
const typed=new Function(p.complete_typed_reviewer_code+"\nreturn reviewTypedHiaFunction;")();
const suffix=primitives.strictSource(graft.complete_aggregate_header+graft.complete_edits.at(-1).after);
const affected={...suffix.definitions,...Object.fromEntries(graft.complete_edits.slice(0,5).map(x=>[x.name,x.after]))},strict={};
for(const name of [...c.added_functions,...c.changed_functions]){
 const raw=affected[name],t=typed(raw,p.complete_relevant_callee_signatures),h=/^fn \w+\([^\n]*\) -> \([^\n]*\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(raw);
 need(h,"complete affected header");
 const bs=[...raw.matchAll(/^block (\w+)\(([^)]*)\)\n([\s\S]*?)(?=^block |^end\n)/gm)];
 strict[name]={...identity(raw),blocks:t.blocks,edges:t.edges,assignments:t.instructions,terminators:t.blocks,instructions:t.instructions+t.blocks,calls:t.calls,maximum_block_arguments:Math.max(...bs.map(x=>x[2]?x[2].split(",").length:0)),effects:h[1]?h[1].split(","):[]};
}
need(Object.keys(strict).filter(name=>!same(strict[name],c.strict_affected[name])).join(",")==="ranknf32dag_run,ranknf32dag_execute","only two changed affected records");
c.strict_affected=strict;
const oldCheck=old[oldNS+"/check.py"],oldConfigLine=/^CONFIG = json\.loads\(r'''([^\n]*)'''\)$/m.exec(oldCheck);
need(oldConfigLine&&same(JSON.parse(oldConfigLine[1]),oldInput.complete_source_config),"whole original checker configuration");
const checkChange=change(oldCheck,oldConfigLine[0],"CONFIG = json.loads(r'''"+JSON.stringify(c)+"''')","only complete checker source/configuration binding");
entire(ns+"/check.py",checkChange.result,"all original checker predicates and budgets unchanged");
const derivations=clone(oldDerivations);
derivations.complete_checker_derivation.edits.push(checkChange.edit);
derivations.complete_checker_derivation.complete_derived_source=checkChange.result;
derivations.complete_checker_derivation.derived=identity(checkChange.result);
derivations.complete_plan_derivation.edits.push(pc.edit);
derivations.complete_plan_derivation.complete_derived_source=newPlanCode;
derivations.complete_plan_derivation.derived=identity(newPlanCode);
const wf=JSON.parse(old[oldWF]);
function mapped(v){if(typeof v==="string")return v.split(oldNS).join(ns).split(oldDir).join(sourceDir).split(oldWF).join(wfPath).split("hia-current3424-python-source").join("hia-current3424-single-owner-python-source");if(Array.isArray(v))return v.map(mapped);if(v&&typeof v==="object")return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,mapped(x)]));return v;}
const w=mapped(wf);w.name="Validate complete3424 single-Owner composition and original-budget62-unit partition";
const oldCheckPin=JSON.stringify(identity(oldCheck)),newCheckPin=JSON.stringify(identity(checkChange.result));
need(w.jobs.source.steps[1].run.split(oldCheckPin).length===2,"one whole workflow checker pin");
w.jobs.source.steps[1].run=w.jobs.source.steps[1].run.replace(oldCheckPin,newCheckPin);
const jsonEdits=[];function diff(a,b,path=[]){if(same(a,b))return;if(Array.isArray(a)&&Array.isArray(b)){need(a.length===b.length,"same complete workflow array population");for(let i=0;i<a.length;i++)diff(a[i],b[i],[...path,i]);}else if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){need(same(Object.keys(a),Object.keys(b)),"same workflow field population");for(const k of Object.keys(a))diff(a[k],b[k],[...path,k]);}else jsonEdits.push({path,before:clone(a),after:clone(b)});}
diff(wf,w);
const wd=derivations.complete_workflow_derivation;
wd.complete_json_edits.push(...jsonEdits);wd.complete_derived_source=pretty(w);wd.derived=identity(wd.complete_derived_source);
entire(wfPath,pretty(w),"same original workflow with exact source and namespace bindings");
entire(ns+"/README.md","# Complete single-Owner3424 source gate\n\nThis gate rebuilds the a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94 aggregate from the fixed 3394 parent using the original five body replacements and the repaired 30-function append. The original 21-input, block, SSA, call, effect, protected-body, composition-inverse, original65-refusal and packed62 gates remain intact. Only exact source/file identities, the private run signature, and the two affected typed records are rebound.\n\nThe original parser and planner regenerated all 62 complete units. Only f32dag_3424_v1_43 changes. Original helper code, 64-object limit, compiler budgets and source process supervision remain unchanged. This source preparation does not claim Python or native execution; the new workflow provides that separate observation.\n","new source scope");
const oldReview=old["reports/rankn_f32_dag3424_v1/source-gate-v1/review-source-gate.js"];
let review=oldReview;const reviewEdits=[];
for(const [a,b,label]of [[oldNS,ns,"fixed source namespace"],[oldDir,sourceDir,"fixed source part namespace"],['{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}','{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}',"fixed complete candidate"]]){const q=change(review,a,b,label);review=q.result;reviewEdits.push(q.edit);}
p.complete_source_config=c;p.complete_source_files=files;p.workflow_path=wfPath;
p.complete_candidate_index={...clone(sourceIndex),candidate:clone(sourceIndex.source),functions:3424};
p.source_publication_commit="8ffa529d852dc652e76a7d6beb70858eb715bf0c";
p.complete_review_program=review;
p.hosted_partition_custody={source:clone(sourceIndex.source),plan:identity(newPlanRaw),original_planner_algorithm_unchanged:true,all62_units_regenerated:true,only_changed_unit:"f32dag_3424_v1_43",all61_other_unit_bytes_unchanged:true,original_65_unit_negative_gate_preserved:true};
p.actual_hosted_whole_source_review={source:clone(sourceIndex.source),source_index:clone(sourceIndex),repair_original:repair.complete_original_unit,repair_current:repair.complete_derived_unit,scope:"Whole repaired source/parts and exact two-function derivation; prior fe13 numerical results are not transferred."};
Object.assign(p,derivations);
const result=new Function(review+"\nreturn reviewComplete3424SourceGate;")()(p,identity);
return {schema:"heptatorch.current3424.single-owner-complete-source-gate-derivation.v1",complete_source_files:files,complete_source_config:c,workflow_path:wfPath,complete_review_program:review,complete_review_result:result,complete_review_result_raw:pretty(result),complete_replay_inputs:p,complete_derivations:derivations,complete_root_rebinding:{complete_composer_change:composeChange,complete_checker_change:checkChange,complete_planner_change:pc,complete_review_edits:reviewEdits,complete_original_review:oldReview,complete_derived_review:review,complete_workflow_new_edits:jsonEdits,complete_file_changes:wholeChanges,only_two_HIA_functions_changed:true,original_guard_functions_and_budgets_unchanged:true},Python_executed:false,native_executed:false,Torch_executed:false};
}