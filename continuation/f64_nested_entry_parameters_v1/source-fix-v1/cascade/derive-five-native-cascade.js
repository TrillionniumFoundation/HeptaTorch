function buildFixedNestedEntryNativeCascade(I,B,H) {
"use strict";
const checks=[], reads=[], rows=[], fixtures={};
const encode=v=>JSON.stringify(v,null,2)+"\n";
const clone=v=>JSON.parse(JSON.stringify(v));
const stable=v=>JSON.stringify(v===null||typeof v!=="object"?v:Array.isArray(v)?v.map(x=>JSON.parse(stable(x))):Object.fromEntries(Object.keys(v).sort().map(k=>[k,JSON.parse(stable(v[k]))])));
const eq=(a,b)=>stable(a)===stable(b);
function need(v,label){if(!v)throw Error(label);checks.push(label);}
function read(p){need(p&&typeof p.path==="string"&&typeof B[p.blob_sha]==="string","whole fixed body "+(p&&p.path));const raw=B[p.blob_sha],actual=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>actual[k]===p[k]),"three identities "+p.path);reads.push(p);return raw;}
function json(p){return JSON.parse(read(p));}
function locate(o,p){const parts=p.split("/").slice(1);let parent=o;for(const k of parts.slice(0,-1))parent=parent[k];return [parent,parts.at(-1)];}
function jsonChange(role,pin,edits){const before=read(pin),v=JSON.parse(before);need(encode(v)===before,"whole original JSON encoding "+role);const applied=[];
for(const e of edits){const [o,k]=locate(v,e.pointer),present=Object.prototype.hasOwnProperty.call(o,k);need(present===e.existed,"exact property presence "+role+e.pointer);if(present)need(eq(o[k],e.before),"exact property before "+role+e.pointer);applied.push(clone(e));o[k]=clone(e.after);}
const after=encode(v),afterPin={path:pin.path,...H.identity(after)},inverse=clone(v);
for(const e of [...edits].reverse()){const [o,k]=locate(inverse,e.pointer);need(eq(o[k],e.after),"exact inverse property "+role+e.pointer);if(e.existed)o[k]=clone(e.before);else delete o[k];}
need(encode(inverse)===before,"whole JSON byte inverse "+role);
const row={role,before:pin,after:afterPin,complete_before:before,complete_after:after,complete_forward_inverse_edits:applied,whole_inverse_identity:H.identity(encode(inverse))};rows.push(row);return {pin:afterPin,value:v,raw:after};}
need(I.schema==="heptatorch.nested-entry-five-native-consumers.fixed-input.v1","fixed entry cascade schema");
const fixedEntryGuard=read(I.strict_entry_parameter_guard);
need(fixedEntryGuard.length===904,"whole fixed compiler entry-parameter guard");
need(eq(I.families.map(x=>x.name),["sub","binary","retained","depth3"]),"fixed four families");
for(const f of I.families){
 const before=json(f.before_fixture),s=f.source,si=json(s.input),sr=json(s.complete_return),component=json(s.component);
 read(s.constructor);const prepare=read(f.prepare);read(f.typed);
 need(eq(before.source_constructor,s.constructor),"unchanged actual constructor "+f.name);
 need(eq(si.base_source,before.base_source)&&eq(sr.base_SOURCE,before.base_source),"fixed baseline source "+f.name);
 need(si.base_SOURCE_snapshot===before.base_SOURCE_snapshot&&sr.base_SOURCE_snapshot===before.base_SOURCE_snapshot,"fixed actual source snapshot "+f.name);
 need(eq(si.component,s.component)&&eq(sr.component,s.component)&&eq(si.candidate_units,s.candidate_units),"complete component and units source binding "+f.name);
 need(sr.source_only===true&&sr.actual_CPython===false&&sr.actual_compiler===false&&sr.actual_native===false&&sr.actual_Torch===false,"exact source-only qualification "+f.name);
 const d=f.name==="depth3",core=d?4009:4007,defs=d?4037:4035;
 need(sr.checked===(d?212227:212005)&&sr.main.core_functions===core&&sr.main.native_definitions===defs&&sr.main.objects===64,"complete constructor population "+f.name);
 need(sr.main.all_calls===(d?45502:45405)&&sr.main.external_calls===(d?31794:31775),"original complete call budgets "+f.name);
 need(before.expected_case_names.length===f.cases&&new Set(before.expected_case_names).size===f.cases,"unchanged exact fixture cases "+f.name);
 need(prepare.includes(JSON.stringify(f.typed))&&prepare.includes('I["dependencies"]["candidate_typed_calls"] == _typed_successor_pin')&&prepare.includes('len(structure_rows) == len(calls) == '+defs),"actual strict prepare uses candidate typed identity and count "+f.name);
 need(f.prepare.path===before.programs.prepare.path,"canonical prepare path "+f.name);
 need(eq(before.dependencies.candidate_typed_calls,f.typed),"existing candidate typed population unchanged "+f.name);
 need(prepare.split(fixedEntryGuard).length-1===1&&prepare.includes("                structural.check_function(name, body)\n"+fixedEntryGuard),"original structural guard followed by exact entry-parameter check "+f.name);
 need(s.candidate_units.length===before.candidate_units.length&&s.candidate_units.length===3,"three original candidate unit roles "+f.name);
 for(let i=0;i<3;i++){const old=before.candidate_units[i],now=s.candidate_units[i];read(now.after);need(old.name===now.name&&old.production_path===now.production_path&&eq(old.before,now.before),"complete base unit role "+f.name+"/"+i);if(i===2)need(eq(old,now),"unchanged unit52 "+f.name);}
 const edits=[
 {pointer:"/programs/prepare",existed:true,before:before.programs.prepare,after:f.prepare},
 {pointer:"/source_construction",existed:true,before:before.source_construction,after:s.complete_return},
 {pointer:"/source_constructor_input",existed:true,before:before.source_constructor_input,after:s.input},
 {pointer:"/candidate_component",existed:true,before:before.candidate_component,after:s.component},
 {pointer:"/candidate_units",existed:true,before:before.candidate_units,after:s.candidate_units}];
 fixtures[f.name]=jsonChange(f.name+"_fixture",f.before_fixture,edits);
 const next=fixtures[f.name].value;
 need(eq(next.case_plan,before.case_plan)&&eq(next.expected_case_names,before.expected_case_names)&&eq(next.scope,before.scope)&&eq(next.native_tools,before.native_tools)&&next.native_address_limit===before.native_address_limit,"whole numerical case scope tools and limits unchanged "+f.name);
}
const ai=json(I.allocation.before_input),sub=I.families[0],subOld=json(sub.before_fixture),subNew=fixtures.sub;
need(eq(ai.main_fixture,sub.before_fixture)&&eq(ai.layout_sources.candidate_queue,subOld.candidate_units[1].after),"actual allocation main fixture and queue before");
fixtures.allocation=jsonChange("allocation_input",I.allocation.before_input,[
 {pointer:"/main_fixture",existed:true,before:ai.main_fixture,after:subNew.pin},
 {pointer:"/layout_sources/candidate_queue",existed:true,before:ai.layout_sources.candidate_queue,after:subNew.value.candidate_units[1].after}
]);
need(eq(fixtures.allocation.value.limits,ai.limits)&&eq(fixtures.allocation.value.scope,ai.scope)&&eq(fixtures.allocation.value.program,ai.program)&&eq(fixtures.allocation.value.outer_program,ai.outer_program)&&eq(fixtures.allocation.value.source_controls,ai.source_controls),"all allocation protocol search limits controls and failure classification unchanged");
function workflow(name,beforePin,f,allocation){
 const before=read(beforePin),edits=[];let text=before;
 const old=f.before_fixture,now=fixtures[f.name].pin;
 function replace(oldText,newText,count,label){
   need(oldText!==newText&&oldText.length>0,"effective workflow literal "+label);
   need(text.split(oldText).length-1===count,"exact workflow literal count "+name+"/"+label);
   for(let i=0;i<count;i++){const offset=text.indexOf(oldText);need(offset>=0,"workflow literal occurrence "+name+"/"+label+"/"+i);edits.push({offset,before:oldText,after:newText,label});text=text.slice(0,offset)+newText+text.slice(offset+oldText.length);}
 }
 const oldTuple="          FIXTURE="+JSON.stringify(old)+"\n",newTuple="          FIXTURE="+JSON.stringify(now)+"\n";
 const count=allocation?I.allocation.fixture_sha_occurrences:f.fixture_sha_occurrences;
 need(before.split(old.sha256).length-1===count&&count===(allocation?3:6),"all live fixture SHA256 locations "+name);
 replace(oldTuple,newTuple,1,"complete FIXTURE identity tuple");
 replace(old.sha256,now.sha256,count-1,"remaining exact fixture SHA256 arguments and gate");
 if(allocation){need(I.allocation.input_sha_occurrences===5,"five actual allocation input SHA256 locations");
 replace(I.allocation.before_input.sha256,fixtures.allocation.pin.sha256,5,"allocation fixed input SHA256 arguments and gate");}
 const priorFixture=json(f.before_fixture);
 const oldPaths=[priorFixture.source_constructor_input.path,priorFixture.source_construction.path,priorFixture.candidate_component.path,priorFixture.candidate_units[0].after.path,priorFixture.candidate_units[1].after.path];
 const newPaths=[f.source.input.path,f.source.complete_return.path,f.source.component.path,f.source.candidate_units[0].after.path,f.source.candidate_units[1].after.path];
 need(new Set(newPaths).size===5&&newPaths.every(p=>p.startsWith("continuation/f64_nested_entry_parameters_v1/source-fix-v1/")),"five exact new entry-repair runtime inputs "+name);
 need(new Set(oldPaths).size===5&&oldPaths.every(p=>p.startsWith("continuation/f64_nested_ssa_alpha_v1/source-fix-v1/")),"five prior SSA runtime dependency paths "+name);
 need(before.split("      - "+f.typed.path+"\n").length-1===1,"existing typed runtime trigger retained "+name);
 need(newPaths.every(p=>!before.includes("      - "+p+"\n")),"new entry runtime trigger paths were absent "+name);
 for(let i=0;i<5;i++)replace("      - "+oldPaths[i]+"\n","      - "+newPaths[i]+"\n",1,"exact runtime dependency trigger "+i);
 replace('base = "native/build/cold/" + side','base = "nested-build/cold/" + side',1,"original diagnostic reader uses actual nested-build path");
 let inverse=text;
 for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"workflow inverse span "+name+"/"+e.label);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===before,"whole workflow byte inverse "+name);
 const names=x=>x.split("\n").filter(l=>l.startsWith("      - name: "));
 need(names(before).length===(allocation?19:18)&&eq(names(before),names(text)),"whole original workflow step names and order "+name);
 need(text.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&text.includes("  native:\n")&&text.includes("  cancel-in-progress: false\n")&&text.includes("    timeout-minutes: 360\n"),"original activation context job and concurrency limits "+name);
 need(!text.includes(old.blob_sha)&&!text.includes(old.sha256),"no stale live fixture tuple or SHA256 "+name);
 if(allocation)need(!text.includes(I.allocation.before_input.sha256),"no stale live allocation input SHA256");
 const pin={path:beforePin.path,...H.identity(text)};
 rows.push({role:name+"_workflow",before:beforePin,after:pin,complete_before:before,complete_after:text,complete_forward_inverse_edits:edits,whole_inverse_identity:H.identity(inverse),original_steps:names(before),prior_runtime_dependency_trigger_paths:oldPaths,new_runtime_dependency_trigger_paths:newPaths});
 return pin;
}
const workflows={};
for(const f of I.families)workflows[f.name]=workflow(f.name,f.before_workflow,f,false);
workflows.allocation=workflow("allocation",I.allocation.before_workflow,I.families[0],true);
need(rows.length===10&&new Set(rows.map(r=>r.after.path)).size===10,"five complete inputs and five distinct workflow afterimages");
return {schema:"heptatorch.nested-entry-five-native-consumers.complete-cascade.v1",actual_publication_before:I.actual_publication_before,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,checked:checks.length,complete_checks:checks,complete_fixed_read_callbacks:reads,complete_forward_inverse_rows:rows,fixtures:Object.fromEntries(Object.entries(fixtures).map(([k,v])=>[k,v.pin])),workflows,production_role_count:10,scope:{four_fixture_source_and_prepare_identities:true,existing_fixed_typed_dependency_unchanged:true,allocation_main_fixture_and_queue_source_identity_only:true,only_workflow_fixture_identities_and_five_runtime_dependency_trigger_paths_plus_one_diagnostic_path:true,baseline_SOURCE_and_NATIVE_unchanged:true,numerical_cases_and_commands_unchanged:true,guard_and_timeout_semantics_unchanged:true,combined_public_workflow_unchanged:true,original_main27_and_31_allocation_source_controls_unchanged:true}};
}
