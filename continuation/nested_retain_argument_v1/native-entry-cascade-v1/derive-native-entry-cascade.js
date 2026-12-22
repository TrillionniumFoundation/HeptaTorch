"use strict";
function deriveNestedRetainArgumentEntries(I,B,H){
 const checks=[],reads=[],rows=[],programs={},fixtures={},workflows={};
 const encode=v=>JSON.stringify(v,null,2)+"\n";
 const clone=v=>JSON.parse(JSON.stringify(v));
 const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
 const eq=(a,b)=>stable(a)===stable(b);
 function need(v,m){if(!v)throw Error(m);checks.push(m);}
 function read(pin){need(pin&&typeof pin.path==="string"&&typeof B[pin.blob_sha]==="string","whole fixed body "+(pin&&pin.path));const raw=B[pin.blob_sha],id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"complete three identities "+pin.path);reads.push(pin);return raw;}
 const json=pin=>JSON.parse(read(pin));
 need(I.schema==="heptatorch.nested-retain-argument.native-entry-cascade-input.v1","fixed cascade input schema");
 const F=json(I.fixed_before);
 need(F.schema==="heptatorch.nested-retain-argument.native-entry-fixed-before.v1","whole frozen before schema");
 need(F.actual_publication_before.commit==="d408e820e2503584658920125415fab5ddeaf717"&&F.actual_publication_before.tree==="798c03222da3677e1803aac0445d5d8913cdf32d","actual frozen publication and tree");
 need(eq(F.families.map(f=>f.name),["sub","binary","retained","depth3"])&&F.programs.length===13,"four fixed families and thirteen program roles");
 need(F.constraints.call_delta===7&&F.constraints.changed_functions_before===8&&F.constraints.changed_functions_after===9&&F.constraints.changed_units_before===3&&F.constraints.changed_units_after===4,"exact narrowly approved source delta");
 function literalRow(role,pin,edits){
  const before=read(pin);let after=before;const applied=[];
  for(const e of edits){
   need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.before!==e.after,"effective literal "+role);
   const count=e.occurrences===undefined?1:e.occurrences;
   need(Number.isSafeInteger(count)&&count>0&&after.split(e.before).length-1===count,"exact whole literal population "+role);
   for(let occurrence=0;occurrence<count;occurrence++){
    const offset=after.indexOf(e.before),offsetBytes=H.utf8(after.slice(0,offset)).length;
    applied.push({offset_in_current_characters:offset,offset_in_current_bytes:offsetBytes,before:e.before,after:e.after,reason:e.reason||"exact dependency identity",before_line:e.before_line||null,occurrence,expected_occurrences:count});
    after=after.slice(0,offset)+e.after+after.slice(offset+e.before.length);
   }
  }
  let inverse=after;
  for(const e of [...applied].reverse()){
   need(H.utf8(inverse.slice(0,e.offset_in_current_characters)).length===e.offset_in_current_bytes&&inverse.slice(e.offset_in_current_characters,e.offset_in_current_characters+e.after.length)===e.after,"exact inverse literal span "+role);
   inverse=inverse.slice(0,e.offset_in_current_characters)+e.before+inverse.slice(e.offset_in_current_characters+e.after.length);
  }
  need(inverse===before,"whole exact UTF8 inverse "+role);
  const pinAfter={path:pin.path,...H.identity(after)};
  const row={role,kind:"exact-literals",before:pin,after:pinAfter,complete_before:before,complete_after:after,edits:applied,complete_inverse:inverse,whole_inverse_identity:H.identity(inverse)};
  rows.push(row);return {pin:pinAfter,raw:after,row};
 }
 function resolve(o,pointer){const parts=pointer.split("/").slice(1);need(parts.length>0,"nonroot JSON pointer");let target=o;for(const k of parts.slice(0,-1)){need(Object.prototype.hasOwnProperty.call(target,k),"existing JSON parent "+pointer);target=target[k];}return [target,parts[parts.length-1]];}
 function jsonRow(role,pin,edits){
  const before=read(pin),value=JSON.parse(before);need(encode(value)===before,"whole original JSON encoding "+role);
  for(const e of edits){const [o,k]=resolve(value,e.pointer);need(Object.prototype.hasOwnProperty.call(o,k)&&eq(o[k],e.before),"whole JSON field before "+role+e.pointer);o[k]=clone(e.after);}
  const after=encode(value),inverse=clone(value);
  for(const e of [...edits].reverse()){const [o,k]=resolve(inverse,e.pointer);need(eq(o[k],e.after),"whole inverse JSON field "+role+e.pointer);o[k]=clone(e.before);}
  need(encode(inverse)===before,"whole original JSON byte inverse "+role);
  const pinAfter={path:pin.path,...H.identity(after)};
  const row={role,kind:"whole-JSON-fields",before:pin,after:pinAfter,complete_before:before,complete_after:after,edits:clone(edits),complete_inverse:encode(inverse),whole_inverse_identity:H.identity(encode(inverse))};
  rows.push(row);return {pin:pinAfter,value,raw:after,row};
 }
 function expectedProgramEdits(role,raw,old,next){
  const file=role==="allocation_run"?"run.py":role.endsWith("_prepare")?"prepare.py":role.endsWith("_build")?"build.py":"run.py";
  const map=Object.fromEntries(Object.keys(old).map(k=>[old[k],next[k]])),edits=[];
  const allowed=file==="prepare.py"?/sum\(row\["calls"\]|source_call_prediction|all_calls=.*actual_native=False/:
    file==="build.py"?/source_call_prediction|actual_relocation_count.*32768|C.need\(relocations ==/:
    /built\["private_probe"\]\["actual_relocations"\]/;
  const lines=raw.split("\n");
  for(let n=0;n<lines.length;n++){
   const line=lines[n];let after=line;
   if(file==="prepare.py"){
    after=after.replace("len(replacements) == 8","len(replacements) == 9").replace("eight exact replacements","nine exact replacements").replace("all sixty-one other whole units","all sixty other whole units");
   }
   if(allowed.test(line))after=after.replace(new RegExp("\\b(?:"+Object.keys(map).join("|")+")\\b","g"),x=>String(map[x]));
   if(after!==line)edits.push({before:line+"\n",after:after+"\n",before_line:n+1});
  }
  return edits;
 }
 for(const p of F.programs){
  const family=F.families.find(f=>p.role.startsWith(f.name+"_"))||F.families[0];
  const old=family.old_counts,next=family.new_counts;
  need(Object.keys(old).every(k=>next[k]===old[k]+7),"seven exact call/relocation increments "+p.role);
  const raw=read(p.before),expected=expectedProgramEdits(p.role,raw,old,next);
  need(eq(expected,p.edits.map(e=>({before:e.before,after:e.after,before_line:e.before_line}))),"fixed edits are only approved source population and call counts "+p.role);
  const count=p.role.endsWith("_prepare")?7:p.role.endsWith("_build")?4:1;
  need(p.edits.length===count,"exact complete edit population "+p.role);
  const r=literalRow(p.role,p.before,p.edits);programs[p.role]=r;
  if(p.role.endsWith("_prepare")){
   for(const s of ['structural.check_function(name, body)','complete function and entry parameters have identical names, types and order: ','whole typed-call checker forward and inverse preserve all original ABI and DAG predicates','strict_limit=32768, actual_ELF_rows_received=False'])need(r.raw.split(s).length===raw.split(s).length,"original strict prepare predicate unchanged "+p.role+"/"+s);
  }
 }
 need(rows.length===13,"all thirteen script afterimages derived without execution");

 const sourceJoins=[];
 for(const f of F.families){
  const before=json(f.before_fixture),sourceName=f.name==="retained"?"binary":f.name,s=I.source_successors[sourceName];
  need(s&&s.name===sourceName,"exact source successor family "+f.name);
  const si=json(s.input),sr=json(s.complete_return),component=json(s.component),oldComponent=json(before.candidate_component);
  read(s.constructor);read(f.programs.gate);read(f.typed);
  need(eq(si.base_source,before.base_source)&&eq(sr.base_SOURCE,before.base_source),"unchanged canonical base SOURCE "+f.name);
  need(si.base_SOURCE_snapshot===before.base_SOURCE_snapshot&&sr.base_SOURCE_snapshot===before.base_SOURCE_snapshot,"unchanged actual SOURCE snapshot "+f.name);
  need(eq(si.component,s.component)&&eq(sr.component,s.component)&&eq(si.candidate_units,s.candidate_units),"complete new source component and unit bindings "+f.name);
  need(sr.source_only===true&&sr.actual_CPython===false&&sr.actual_compiler===false&&sr.actual_native===false&&sr.actual_Torch===false,"complete source construction never grants native execution "+f.name);
  const definitions=f.core_functions+28;
  need(sr.main.core_functions===f.core_functions&&sr.main.native_definitions===definitions&&sr.main.objects===64,"unchanged complete definitions and all64 objects "+f.name);
  need(sr.main.all_calls===f.new_counts.all&&sr.main.external_calls===f.new_counts.external&&sr.probe.all_calls===f.new_counts.probe&&sr.probe.external_calls===f.new_counts.probe_external,"actual complete source return exactly binds seven-call budgets "+f.name);
  need(sr.main.external_calls<32768&&sr.probe.external_calls<32768,"original strict external relocation limits "+f.name);
  need(sr.main.global_exports===f.core_functions+11,"unchanged exact source export population required by original build "+f.name);
  need(component.changed_functions.length===9&&oldComponent.changed_functions.length===8,"one additional original function replacement "+f.name);
  need(eq(component.changed_functions.filter(x=>x.name!=="backward_command"),oldComponent.changed_functions),"all eight existing replacement bodies and inverses unchanged "+f.name);
  const added=component.changed_functions.filter(x=>x.name==="backward_command");
  need(added.length===1&&added[0].unit==="main_callforward_3908_v1_56","only additional original function is backward_command in unit56 "+f.name);
  need(eq(component.added_functions,oldComponent.added_functions)&&eq(component.moves,oldComponent.moves)&&eq(component.whole_original_queue_bodies,oldComponent.whole_original_queue_bodies),"all existing additions move and original queue bodies unchanged "+f.name);
  need(s.candidate_units.length===4&&eq(s.candidate_units.slice(0,3),before.candidate_units),"exact original three candidate units retained "+f.name);
  const unit56=s.candidate_units[3],S=json(before.base_source),original56=S.complete_units.find(x=>x.name==="main_callforward_3908_v1_56");
  need(unit56.name==="main_callforward_3908_v1_56"&&unit56.production_path===original56.path,"actual original unit56 role and source path "+f.name);
  need(eq(unit56.before,Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,original56[k]]))),"actual complete SOURCE unit56 before identity "+f.name);
  for(const u of s.candidate_units)read(u.after);
  need(before.expected_case_names.length===f.cases&&new Set(before.expected_case_names).size===f.cases,"exact fixed case population "+f.name);
  need(eq(before.programs,f.programs)&&eq(before.dependencies.candidate_typed_calls,f.typed),"all frozen before program and typed bindings "+f.name);
  const edits=[];
  for(const role of ["prepare","build","run"])edits.push({pointer:"/programs/"+role,before:before.programs[role],after:programs[f.name+"_"+role].pin});
  for(const [field,after] of [["source_constructor",s.constructor],["source_constructor_input",s.input],["source_construction",s.complete_return],["candidate_component",s.component],["candidate_units",s.candidate_units]])edits.push({pointer:"/"+field,before:before[field],after});
  for(const [field,k] of [["main_calls","all"],["main_external_calls","external"],["probe_calls","probe"],["probe_external_calls","probe_external"]]){
   need(before.scope[field]===f.old_counts[k],"exact prior declared call budget "+f.name+"/"+field);
   edits.push({pointer:"/scope/"+field,before:before.scope[field],after:f.new_counts[k]});
  }
  fixtures[f.name]=jsonRow(f.name+"_fixture",f.before_fixture,edits);
  const next=fixtures[f.name].value;
  need(eq(next.case_plan,before.case_plan)&&eq(next.expected_case_names,before.expected_case_names),"every complete original case and expected error code unchanged "+f.name);
  need(eq(next.native_tools,before.native_tools)&&next.native_address_limit===before.native_address_limit&&eq(next.dependencies,before.dependencies)&&eq(next.programs.gate,before.programs.gate),"original tools native limits all dependencies and gate unchanged "+f.name);
  const oldScope=clone(before.scope),newScope=clone(next.scope);
  for(const k of ["main_calls","main_external_calls","probe_calls","probe_external_calls"]){delete oldScope[k];delete newScope[k];}
  need(eq(oldScope,newScope),"all numeric lifecycle admission and qualification scope otherwise unchanged "+f.name);
  sourceJoins.push({family:f.name,source_family:sourceName,constructor:s.constructor,input:s.input,complete_return:s.complete_return,component:s.component,candidate_units:s.candidate_units,complete_return_identity:H.identity(read(s.complete_return)),source_constructor_checks:sr.checked,main:sr.main,probe:sr.probe});
 }
 const A=json(F.allocation.before_input),subOld=json(F.families[0].before_fixture),sub=fixtures.sub;
 read(F.allocation.gate);read(F.allocation.source_controls);
 need(eq(A.main_fixture,F.families[0].before_fixture)&&eq(A.program,F.allocation.program)&&eq(A.outer_program,F.allocation.gate)&&eq(A.source_controls,F.allocation.source_controls),"all original allocation entry bindings");
 need(eq(A.layout_sources.candidate_queue,subOld.candidate_units[1].after)&&eq(sub.value.candidate_units[1],subOld.candidate_units[1]),"shared original queue unit49 stays completely unchanged");
 fixtures.allocation=jsonRow("allocation_input",F.allocation.before_input,[
  {pointer:"/main_fixture",before:A.main_fixture,after:sub.pin},
  {pointer:"/program",before:A.program,after:programs.allocation_run.pin}
 ]);
 need(eq(fixtures.allocation.value.layout_sources,A.layout_sources)&&eq(fixtures.allocation.value.limits,A.limits)&&eq(fixtures.allocation.value.scope,A.scope)&&eq(fixtures.allocation.value.outer_program,A.outer_program)&&eq(fixtures.allocation.value.source_controls,A.source_controls),"allocation source layouts original limits gate and 31 SOURCE controls unchanged");

 function workflow(name,beforePin,f,allocation){
  const before=read(beforePin),old=f.before_fixture,now=fixtures[f.name].pin;
  const edits=[],fixtureOccurrences=allocation?3:6;
  need(before.split(old.sha256).length-1===fixtureOccurrences,"all original fixture SHA256 arguments "+name);
  edits.push({before:"          FIXTURE="+JSON.stringify(old)+"\n",after:"          FIXTURE="+JSON.stringify(now)+"\n",reason:"complete new fixture identity tuple"});
  edits.push({before:old.sha256,after:now.sha256,occurrences:fixtureOccurrences-1,reason:"all remaining exact fixture SHA256 arguments"});
  if(allocation){
   need(before.split(F.allocation.before_input.sha256).length-1===5,"all five allocation input SHA256 arguments");
   edits.push({before:F.allocation.before_input.sha256,after:fixtures.allocation.pin.sha256,occurrences:5,reason:"complete allocation input identity"});
   need(before.split(F.allocation.program.sha256).length-1===1,"one independent allocation program preflight SHA256");
   edits.push({before:F.allocation.program.sha256,after:programs.allocation_run.pin.sha256,reason:"actual allocation runner independent SHA256 preflight"});
  }
  const oldFixture=json(f.before_fixture),s=I.source_successors[f.name==="retained"?"binary":f.name];
  const oldTriggers=[oldFixture.source_constructor.path,oldFixture.source_constructor_input.path,oldFixture.source_construction.path,oldFixture.candidate_component.path];
  const newTriggers=[s.constructor.path,s.input.path,s.complete_return.path,s.component.path];
  for(let i=0;i<oldTriggers.length;i++){
   need(before.split("      - "+oldTriggers[i]+"\n").length-1===1,"original exact source construction trigger "+name+"/"+i);
   if(oldTriggers[i]!==newTriggers[i]){
    need(!before.includes("      - "+newTriggers[i]+"\n"),"new source dependency trigger was absent "+name+"/"+i);
    edits.push({before:"      - "+oldTriggers[i]+"\n",after:"      - "+newTriggers[i]+"\n",reason:"exact current source construction dependency trigger"});
   }
  }
  const extra=s.candidate_units[3].after.path,anchor="      - "+f.typed.path+"\n";
  need(before.split(anchor).length-1===1&&!before.includes("      - "+extra+"\n"),"existing typed trigger and new complete unit56 trigger "+name);
  edits.push({before:anchor,after:"      - "+extra+"\n"+anchor,reason:"new actual unit56 source file without evidence wildcard"});
  const r=literalRow(name+"_workflow",beforePin,edits);
  const stepNames=x=>x.split("\n").filter(l=>l.startsWith("      - name: "));
  need(stepNames(before).length===(allocation?19:18)&&eq(stepNames(before),stepNames(r.raw)),"every original workflow step and order unchanged "+name);
  need(r.raw.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&r.raw.includes("  native:\n")&&r.raw.includes("  cancel-in-progress: false\n")&&r.raw.includes("    timeout-minutes: 360\n"),"original activation identity job concurrency and deadline preserved "+name);
  need(r.raw.includes('base = "nested-build/cold/" + side')&&!r.raw.includes('base = "native/build/cold/" + side'),"existing corrected full diagnostic image path preserved "+name);
  need(!r.raw.includes(old.sha256)&&!r.raw.includes(old.blob_sha),"no stale actual fixture identity "+name);
  for(const role of ["prepare","build","run"]){
   const oldProgram=f.programs[role];
   need(!r.raw.includes(oldProgram.sha256)&&!r.raw.includes(oldProgram.blob_sha),"no stale literal program identity outside fully rebound fixture "+name+"/"+role);
  }
  if(allocation)need(!r.raw.includes(F.allocation.before_input.sha256)&&!r.raw.includes(F.allocation.program.sha256),"no stale allocation input or independent program identity");
  const newPrefix=r.raw.slice(0,r.raw.indexOf("  workflow_dispatch:")),oldPrefix=before.slice(0,before.indexOf("  workflow_dispatch:"));
  need(newPrefix.includes("      - "+extra+"\n"),"new actual unit56 event trigger present "+name);
  need((newPrefix.match(/^      - /gm)||[]).length===(oldPrefix.match(/^      - /gm)||[]).length+1,"only one additional exact trigger path "+name);
  for(const path of newTriggers)need(newPrefix.includes("      - "+path+"\n"),"all new source constructor dependencies triggered "+name+"/"+path);
  r.row.original_step_names=stepNames(before);r.row.previous_source_trigger_paths=oldTriggers;r.row.current_source_trigger_paths=newTriggers;r.row.added_unit56_trigger=extra;
  return r.pin;
 }
 for(const f of F.families)workflows[f.name]=workflow(f.name,f.before_workflow,f,false);
 workflows.allocation=workflow("allocation",F.allocation.before_workflow,F.families[0],true);
 need(rows.length===23&&new Set(rows.map(r=>r.after.path)).size===23,"thirteen exact program changes five input changes five workflows");
 const unchangedGates=F.families.map(f=>f.programs.gate).concat([F.allocation.gate]);
 need(new Set(unchangedGates.map(p=>p.path)).size===5,"five original complete gate modules unchanged");
 return {schema:"heptatorch.nested-retain-argument.native-entry-complete-cascade.v1",actual_publication_before:F.actual_publication_before,
  fixed_before:I.fixed_before,source_successors:I.source_successors,checked:checks.length,complete_checks:checks,complete_fixed_read_callbacks:reads,
  complete_forward_inverse_rows:rows,programs:Object.fromEntries(Object.entries(programs).map(([k,v])=>[k,v.pin])),
  fixtures:Object.fromEntries(Object.entries(fixtures).map(([k,v])=>[k,v.pin])),workflows,complete_source_joins:sourceJoins,
  unchanged_gates:unchangedGates,unchanged_allocation_SOURCE_controls:F.allocation.source_controls,production_role_count:23,
  source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,
  scope:{original_expected4_for_retain2_preserved:true,all_original_case_plan_bytes_preserved:true,all_original_numeric_and_Owner_commands_preserved:true,original_baseline_SOURCE_and_NATIVE_unchanged:true,all_five_gate_bytes_unchanged:true,all_original_typed_and_entry_parameter_guards_preserved:true,strict_external_limit:32768,source_call_delta_per_family:7,source_definition_delta:0,combined_public_workflow_unchanged:true,three_original_candidate_units_preserved:true,additional_candidate_unit:56}};
}
