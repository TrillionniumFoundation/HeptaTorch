function reviewCurrent3393ProductionSource(input, generated, parentSource, currentSource, identity) {
"use strict";
const need=(ok,label)=>{if(!ok)throw Error("current3393 source review: "+label);};
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b,label)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),label);
const positions=(s,x)=>{need(x.length>0,"nonempty transaction");const r=[];for(let at=0;(at=s.indexOf(x,at))>=0;at+=x.length)r.push(at);return r;};
const ns=generated.config.namespace,component=generated.config.component,files=generated.files;
const wholeFileRows=Object.entries(files).map(([path,raw])=>({path,...identity(raw)}));
function inverse(label,ledger,original,expected){
 need(ledger.original_text===original&&ledger.current_text===expected,"complete ledger endpoints "+label);
 same(identity(original),ledger.original,"original ledger identity "+label);
 let global=original,coordinate=original;
 for(const row of ledger.edits){
  same(identity(global),row.input,"complete transaction input "+label);
  same(positions(global,row.before),row.positions_before,"every forward occurrence "+label);
  let next=coordinate;
  for(const at of row.positions_before.toReversed()){need(next.slice(at,at+row.before.length)===row.before,"coordinate forward body");next=next.slice(0,at)+row.after+next.slice(at+row.before.length);}
  global=global.split(row.before).join(row.after);coordinate=next;
  need(global===coordinate,"both complete forwards "+label);
  same(positions(global,row.after),row.positions_after,"every inverse occurrence "+label);
  same(identity(global),row.output,"complete transaction output "+label);
 }
 need(global===expected&&coordinate===expected,"entire receiving source "+label);
 for(const row of ledger.edits.toReversed()){
  same(positions(global,row.after),row.positions_after,"all reverse contexts "+label);
  global=global.split(row.after).join(row.before);
  for(const at of row.positions_after.toReversed()){need(coordinate.slice(at,at+row.after.length)===row.after,"coordinate inverse body");coordinate=coordinate.slice(0,at)+row.before+coordinate.slice(at+row.after.length);}
  same(identity(global),row.input,"complete global inverse stage "+label);
  same(identity(coordinate),row.input,"complete coordinate inverse stage "+label);
 }
 need(global===original&&coordinate===original,"every original source byte restored "+label);
 return {edits:ledger.edits.length,original:identity(original),current:identity(expected),whole_global_forward:true,whole_coordinate_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
}
const inverseReport={composer:inverse("composer",generated.ledgers.composer,input.originals.composer,files[component+"/compose.py"]),checker:inverse("checker",generated.ledgers.checker,input.originals.checker,files[ns+"/check.py"]),workflow:inverse("workflow",generated.ledgers.workflow,input.originals.workflow,files[".github/workflows/hia-current-f32-opcode69-source3393.yml"])};
function pyfn(raw,name){const at=raw.indexOf("def "+name+"(");need(at>=0&&positions(raw,"def "+name+"(").length===1,"unique Python definition "+name);const end=raw.indexOf("\ndef ",at+1);return raw.slice(at,end<0?raw.length:end+1);}
const unchanged={composer:{},checker:{},strict:{}};
for(const name of ["need","identity","physical","receive","main"]){
 const before=pyfn(input.originals.composer,name),after=pyfn(files[component+"/compose.py"],name);
 need(before===after,"whole original composer helper "+name);unchanged.composer[name]=identity(after);
}
for(const name of ["need","pin","physical","whole","unique","document","encode","write","invoke","main"]){
 const before=pyfn(input.originals.checker,name),after=pyfn(files[ns+"/check.py"],name);
 need(before===after,"whole original source checker helper "+name);unchanged.checker[name]=identity(after);
}
for(const name of ["parameters","typed_affected","exact_call_bridge"]){
 const before=pyfn(input.originals.strict_composer,name),after=pyfn(files[ns+"/check.py"],name);
 need(after.startsWith(before),"complete unchanged strict helper "+name);
 if(name!=="exact_call_bridge")need(before===after,"whole strict helper boundary "+name);
 else need(after===before+"\n\n","exact strict helper and module separator");
 unchanged.strict[name]=identity(before);
}
const checker=files[ns+"/check.py"],configMatch=/^CONFIG = json.loads\(r'''([^\n]*)'''\)$/m.exec(checker);
need(configMatch,"complete checker config literal");same(JSON.parse(configMatch[1]),generated.config,"all actual checked input fields");
const rows=[...generated.config.parent_parts,...generated.config.candidate_parts,...generated.config.new_component_files,...generated.config.existing_inputs];
need(rows.length===22&&new Set(rows.map(r=>r.path)).size===22,"all22 distinct physical inputs");
need(!/[^\x00-\x7f]/.test(parentSource)&&!/[^\x00-\x7f]/.test(currentSource),"full HIA sources ASCII");
same(identity(parentSource),generated.config.parent,"whole actual parent bytes");same(identity(currentSource),generated.config.candidate,"whole actual candidate bytes");
const sourceParts={};
for(const [source,list]of [[parentSource,generated.config.parent_parts],[currentSource,generated.config.candidate_parts]]){
 let at=0;
 for(const row of list){const raw=source.slice(at,at+row.bytes);same(identity(raw),{bytes:row.bytes,sha256:row.sha256},"whole ordered source part "+row.path);sourceParts[row.path]=raw;at+=row.bytes;}
 need(at===source.length,"exact whole source part coverage");
}
const external={};
for(const[key,path]of [["rng","tools/current_runtime/source/units/rng03.hepta"],["owners","tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"],["basis_source","tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py"],["basis_calls","tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py"],["basis_slots","tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py"]])external[path]=input.originals[key];
const checkedInputs=rows.map(row=>{const raw=files[row.path]??sourceParts[row.path]??external[row.path];need(typeof raw==="string","complete source input bytes "+row.path);same(identity(raw),{bytes:row.bytes,sha256:row.sha256},"whole fixed input "+row.path);return {path:row.path,...identity(raw)};});
const originals=[...parentSource.matchAll(/^fn rng_command\([^\n]*\n[\s\S]*?^end\n/gm)];
need(originals.length===1,"unique whole original caller");
const original=originals[0][0],replacement=files[component+"/rng_command.hepta"],helper=files[component+"/helper.hepta"];
need(positions(parentSource,original).length===1&&parentSource.replace(original,replacement)+helper===currentSource,"full literal production-composer byte reconstruction");
need(currentSource.endsWith(helper),"exact full appended helper");
const head=currentSource.slice(0,-helper.length),at=originals[0].index;
need(positions(head,replacement).length===1&&head.replace(replacement,original)===parentSource,"whole HIA global inverse");
need(head.slice(at,at+replacement.length)===replacement&&head.slice(0,at)+original+head.slice(at+replacement.length)===parentSource,"whole HIA coordinate inverse");
const oldBodies=Object.fromEntries([...parentSource.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
const currentBodies=Object.fromEntries([...currentSource.matchAll(/^fn ([A-Za-z_]\w*)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
need(Object.keys(oldBodies).length===3392&&Object.keys(currentBodies).length===3393,"complete function populations");
same(Object.keys(oldBodies).filter(n=>oldBodies[n]!==currentBodies[n]),["rng_command"],"only complete changed caller");
same(Object.keys(currentBodies).filter(n=>!Object.hasOwn(oldBodies,n)),["owner69_f32_strided_view"],"only complete added helper");
same(identity(currentBodies.rng_strided_view),generated.config.exact_call_bridge.unchanged_original_constructor,"current original constructor body");
const plan=JSON.parse(files[ns+"/complete-plan.json"]);
same(plan.source,generated.config.candidate,"plan and full source binding");
same(plan.unchanged_original_builder_limits,generated.config.original_limits,"all original source budgets");
need(plan.units_planned===62&&plan.original_contiguous_grouping.units===65&&plan.unit_roster.length===62&&plan.total_native_defined_functions===3421&&plan.global_exports===3404,"whole plan population");
const wf=JSON.parse(files[".github/workflows/hia-current-f32-opcode69-source3393.yml"]),oldWF=JSON.parse(input.originals.workflow),steps=wf.jobs.source.steps;
need(wf.jobs.source["timeout-minutes"]===45&&steps.length===5&&!wf.jobs.source.env,"original workflow budget and valid step contexts");
same(wf.permissions,oldWF.permissions,"minimal unchanged source permissions");
need(steps[0].uses===oldWF.jobs.source.steps[0].uses&&steps[3].uses===oldWF.jobs.source.steps[3].uses,"fixed original actions");
const sparse=steps[0].with["sparse-checkout"].split("\n");
need(rows.every(r=>sparse.some(p=>r.path===p||r.path.startsWith(p+"/"))),"every fixed input actually checked out");
const wantedPin=JSON.stringify(identity(checker));
need(steps[1].run.includes("=="+wantedPin+"\n")&&steps[1].run.includes('compile(raw,str(p),"exec",dont_inherit=True,optimize=0)'),"entire checker pin and actual compile gate");
need(steps[2].run.includes("python3.12 -I -S -B "+ns+'/check.py --repository "$GITHUB_WORKSPACE" --output "$SOURCE_OUTPUT"'),"actual complete checker invoked");
same(steps[3].with.path,steps[2].env.SOURCE_OUTPUT+"/","source output exactly uploaded");
need(steps[3].if==="always()"&&steps[4].if==="always()","complete attempts retained after failures");
need(!wf.on.push.paths.includes("reports/current_f32_opcode69_view_source_v1/current3393-source-v1/**")&&wf.on.push.paths.includes("reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-*.hepta"),"report-only commits do not retrigger");
return {schema:"heptatorch.current3393.production-source-pipeline.complete-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_AND_WORKFLOW_REVIEW_ACTUAL_PYTHON_PENDING",complete_files:wholeFileRows,source_derivations:inverseReport,unchanged_whole_helpers:unchanged,complete22_input_pins:checkedInputs,whole_parent:identity(parentSource),whole_candidate:identity(currentSource),whole_literal_composer_bytes_equal:true,whole_literal_global_and_coordinate_inverses:true,original3391_function_bodies_unchanged:true,new_function:"owner69_f32_strided_view",changed_function:"rng_command",unit_count:62,original_refusal_unit_count:65,defined_native_functions:3421,global_exports:3404,complete_import_declarations:plan.complete_import_declarations_checked,manifest:plan.manifest_identity,original_budgets:plan.unchanged_original_builder_limits,whole_original_parser_and_partition_files_unchanged:true,source_workflow_steps:5,source_workflow_minutes:45,source_process_seconds:600,whole_report_cap:1048576,total_inline_encoded_cap:4194304,inline_chunk_characters:16384,Python_executed:false,HIA_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
