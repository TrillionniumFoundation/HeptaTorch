function derivePermuteGradientVersionNativeEntry(I,B,H){
 const checks=[],need=(v,m)=>{checks.push({check:m,passed:!!v});if(!v)throw Error(m);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b);
 const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function body(pin){const raw=B[pin.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),triple(pin)),"whole physical input "+pin.path);return raw;}
 need(I.schema==="heptatorch.permute-gradient-version.entry-construction-input.v1","fixed input schema");
 need(I.rows.length===9&&new Set(I.rows.map(r=>r.role)).size===9,"nine complete executable/fixture/workflow derivations");
 const outputs=[],inverse=[];
 for(const row of I.rows){
  const before=body(row.before);let after=before;
  need(H.utf8(before).length===before.length,"original ASCII offsets "+row.role);
  for(const [index,e]of row.edits.entries()){
   need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after,"complete edit "+row.role+"/"+index);
   need(after.slice(e.offset,e.offset+e.before.length)===e.before,"actual forward span "+row.role+"/"+index);
   after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);
  }
  need(same(H.identity(after),triple(row.after)),"whole after identity "+row.role);
  let restored=after;
  for(const [index,e]of [...row.edits].reverse().entries()){
   need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"actual inverse span "+row.role+"/"+index);
   restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);
  }
  need(restored===before&&same(H.identity(restored),triple(row.before)),"entire before image recovered "+row.role);
  outputs.push({role:row.role,pin:row.after,raw:after});
  inverse.push({role:row.role,before:{pin:row.before,source:before},after:{pin:row.after,source:after},edits:row.edits,complete_inverse:restored,whole_inverse:true});
 }
 const output=role=>outputs.find(x=>x.role===role);
 const rawJSON=pin=>JSON.parse(body(pin));
 const fixture=JSON.parse(output("fixture").raw);
 need(fixture.schema==="heptatorch.permute-gradient-version.native-fixture-input.v1"&&fixture.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE","pending separate actual fixture");
 need(fixture.candidate_source_publication===I.expected.constructor_source_publication&&fixture.baseline_commit===I.expected.constructor_source_publication,"actual published SOURCE predecessor");
 need(fixture.paired_cases===27&&fixture.full_comparisons_planned===54&&fixture.native_only_controls===0&&fixture.empty_owner_proofs_per_cold_execution===1&&fixture.complete_empty_Owner_proofs_planned===2&&fixture.per_child_timeout_seconds===600,"original27 strict54 and complete original Owner control scope");
 need(fixture.files.length===I.expected.physical_runtime_files&&new Set(fixture.files.map(x=>x.path)).size===fixture.files.length,"complete unique runtime input population");
 const files=new Map(fixture.files.map(x=>[x.path,x]));
 for(const o of outputs.filter(x=>!["fixture","workflow"].includes(x.role))){
  need(same(fixture.programs[o.role],o.pin)&&same(files.get(o.pin.path),o.pin),"actual executable role and runtime input "+o.role);
 }
 for(const pin of Object.values(fixture.original_diagnostic))need(same(files.get(pin.path),pin),"whole original diagnostic dependency "+pin.path);
 const source=rawJSON(I.required_artifacts.source_return),hia=rawJSON(I.required_artifacts.HIA_component);
 need(same(fixture.source_construction,I.required_artifacts.source_return)&&same(fixture.candidate_component,I.required_artifacts.HIA_component),"entire SOURCE construction/component fixed pins");
 need(same(source.main,{core_functions:4010,native_definitions:4038,global_exports:4021,all_calls:45363,external_calls:31797,objects:64}),"actual complete combined retained and Version source counts");
 need(source.probe.all_calls===45371&&source.probe.external_calls===31804&&source.added_functions.length===5&&source.complete_fixed_moves.length===0,"fixed five helpers and exact original Owner probe call population");
 need(same(hia.changed_functions.map(r=>r.name).sort(),["f64ad_accumulate","f64ad_retained_sum","f64permview_plain_v1","f64mixed3128_linear_step","f64clonejoin_previous_backward","sd_permute_tensor"].sort())&&same(hia.added_functions.map(r=>r.name).sort(),["f64permute_axes_valid_v1","f64permute_grad_alias_v1","f64permute_seed_v1","f64permute_pullback_v1","f64permute_accumulate_v1"].sort())&&hia.moves.length===0,"six original functions and five exact helpers, both retained changes included");
 need(same(fixture.candidate_units,hia.candidate_units),"whole candidate units match original component");
 const qualifier=output("qualifier").raw;
 const literal=qualifier.match(/FIXED = json.loads\(r'''([\s\S]*?)'''\)/);
 need(!!literal,"complete strict qualifier fixed input literal");
 const Q=JSON.parse(literal[1]);
 for(const key of ["base_source","base_native","candidate_component","source_construction","runtime_base","source_spec","public_contract","native_tools"])need(same(Q[key],fixture[key]),"complete admission fixed field "+key);
 for(const [role,pin]of Object.entries(Q.dependencies))need(same(pin,fixture.dependencies[role]),"each exact admission dependency "+role);
 for(const role of ["prepare","build"])need(same(Q[role],fixture.programs[role]),"complete admission executable "+role);
 need(same(Q.candidate_source,source.candidate_source)&&same(Q.main,source.main)&&same(Q.probe,source.probe),"whole actual source/object/probe scope reused");
 const runtime=rawJSON(I.required_artifacts.runtime_component);
 const RR=inverse.find(x=>x.role==="runtime_candidate");
 need(same(runtime.before.pin,RR.before.pin)&&runtime.before.source===RR.before.source&&same(runtime.after.pin,RR.after.pin)&&runtime.after.source===RR.after.source&&same(runtime.edit,RR.edits[0]),"whole sole Runtime._load forward/inverse");
 need(same(runtime.changed_methods,["Runtime._load"])&&same(runtime.qualifier,fixture.programs.qualifier),"single loading layer and exact qualifier");
 need(runtime.edit.after.includes('candidate_scalar_profile = dict(original_scalar_profile, source=candidate["source"])')&&runtime.edit.after.includes('original_scalar_profile["source"] == spec["source"]'),"only original scalar profile source rebound to admitted candidate");
 const adapter=rawJSON(I.required_artifacts.adapter_component),AR=inverse.find(x=>x.role==="native_adapter");
 need(adapter.before.source===AR.before.source&&adapter.after.source===AR.after.source&&same(adapter.edits,AR.edits)&&AR.edits.length===0&&AR.before.source===AR.after.source,"complete retained NativeAPI and final empty Owner count reused unchanged");
 const plan=rawJSON(I.required_artifacts.original_plan),diagnostic=body(I.required_artifacts.original_diagnostic);
 need(same(fixture.plan,I.required_artifacts.original_plan)&&same(fixture.programs.suite,I.required_artifacts.original_diagnostic)&&plan.cases.length===27,"whole unchanged original plan and comparator");
 for(const name of ["collect_native","collect_reference","read_native","compare"])need(diagnostic.includes("def "+name+"(")&&output("driver").raw.includes("diagnostic."+name+"("),"actual unchanged diagnostic entry "+name);
 const d=output("driver").raw;
 for(const token of ["retained-permute-complete-original54-projections","complete_native","complete_Torch","original-comparison.json","original-comparison-retention.json","original_54_comparator_unchanged=True","SEMANTIC_DIFFERENCE_OBSERVED"])need(d.includes(token),"complete unchanged comparison preservation "+token);
 need(d.includes('need(compared["status"]=="MATCH_OBSERVED_DIAGNOSTIC_ONLY"')&&d.includes('supervisor.execute(argv,directory,600,cwd=root)'),"strict original comparison verdict and original process limit");
 function steps(raw){const m=[...raw.matchAll(/^      - name: .+$/gm)];return m.map((x,i)=>raw.slice(x.index,m[i+1]?.index??raw.length));}
 const wf=output("workflow").raw,oldWF=inverse.find(x=>x.role==="workflow").before.source;
 need(steps(wf).length===I.expected.workflow_steps&&steps(oldWF).length===49,"all original workflow phases remain");
 need(wf.startsWith("name: Unified4005 F64 MSE scalar view44 native\n")&&wf.includes("cancel-in-progress: false")&&wf.includes("timeout-minutes: 360"),"strict activation name and original job/concurrency boundaries");
 for(let n=18;n<=45;n++)need(steps(wf)[n-1]===steps(oldWF)[n-1].split("RETAINED_PERMUTE_SCOPE").join("VERSION_PERMUTE_SCOPE"),"complete original dtype/source step "+n);
 const fixturePin=output("fixture").pin;
 need(wf.includes(JSON.stringify(fixturePin))&&wf.includes("=="+(fixture.files.length+1))&&wf.includes("all54 strict comparisons"),"exact entire new fixture and both checkout census");
 need([...wf.matchAll(/--fixture-sha256 /g)].length===4&&wf.split("--fixture-sha256 ").slice(1).every(x=>x.startsWith(fixturePin.sha256)),"all exact caller fixture digests");
 need(!wf.includes("run_typed_permute.py")&&!wf.includes("TYPED_PERMUTE_SCOPE")&&!wf.includes("RETAINED_PERMUTE_SCOPE")&&!wf.includes("continuation/f64_permute_gradient_layout_v1/retained-native-qualification-v1/")&&!wf.includes("continuation/f64_permute_gradient_layout_v1/retained-source-fix-v1/"),"no stale typed or retained candidate execution path");
 const oldFixture=JSON.parse(inverse.find(x=>x.role==="fixture").before.source);
 for(const k of ["base_source","base_native","base_SOURCE_snapshot","source_snapshot","coherent_baseline_publication","native_tools","native_address_limit","runtime_base","source_spec","public_contract","native_contract","source_contract","values_source","original_roles","private_boundary","original_journal","native_observer","dtype_common","plan","fixed_reference","original_diagnostic","original_protocol"])need(same(fixture[k],oldFixture[k]),"complete original dependency/guard preserved "+k);
 for(const k of ["paired_cases","native_only_controls","per_child_timeout_seconds","actual_reference_processes_planned","actual_native_Runtime_processes_planned","full_comparisons_planned","complete_empty_Owner_proofs_planned","empty_owner_proofs_per_cold_execution","original_private_boundary_SOURCE_controls_planned","actual_supervised_smoke_processes_planned","actual_SOURCE_control_processes_planned","original_Prepared_SOURCE_controls_planned"])need(same(fixture[k],oldFixture[k]),"unchanged exact process and test population "+k);
 const oldTyped=body(I.required_artifacts.original_typed),newTyped=body(I.required_artifacts.candidate_typed);
 const ta='    need(len(done) == 4033, "all4005+18+10 complete scoped functions")\n',tb='    need(len(done) == 4038, "all4010+18+10 complete scoped functions")\n';
 need(oldTyped.indexOf(ta)===3643&&oldTyped.split(ta).length===2&&newTyped.split(tb).length===2&&oldTyped.replace(ta,tb)===newTyped&&newTyped.replace(tb,ta)===oldTyped,"whole candidate typed module changes only exact final scoped population tail");
 need(same(fixture.dependencies.candidate_typed_calls,I.required_artifacts.candidate_typed)&&same(files.get(I.required_artifacts.original_typed.path),I.required_artifacts.original_typed)&&same(files.get(I.required_artifacts.candidate_typed.path),I.required_artifacts.candidate_typed),"baseline and candidate typed modules both physically fixed");
 const pp=output("prepare").raw;
 for(const token of ['S["typed_calls"] == _typed_original_pin','I["dependencies"]["candidate_typed_calls"] == _typed_candidate_pin','_typed_before = bind(_typed_original_pin)','_typed_after = bind(_typed_candidate_pin)','_typed_before.find(_typed_old_tail) == 3643','_typed_before.replace(_typed_old_tail, _typed_new_tail, 1) == _typed_after','_typed_after.replace(_typed_new_tail, _typed_old_tail, 1) == _typed_before','base_facts["functions"] == 4005','len(candidate_definitions) == 4010 and len(old_definitions) == 4005','len(structure_rows) == len(calls) == 4038','highest <= 2047','packing, 32768','_entry_headers[0][len(_entry_prefix):-1] == _function_header[2]'])need(pp.includes(token),"strict original and candidate source guard "+token);
 function topBodies(raw){const m=[...raw.matchAll(/^(?:def|class) (\w+)[^\n]*$/gm)];return new Map(m.map((x,i)=>[x[1],raw.slice(x.index,m[i+1]?.index??raw.length)]));}
 const oldD=topBodies(inverse.find(x=>x.role==="driver").before.source),newD=topBodies(d);
 for(const name of ["need","identity","emit_complete_json","fixed","module","complete_error","fresh","boundary_environment","decode","dtype_inputs","ProgressAPI","TorchAPI","original_diagnostic","validate_suite","initialize_observer","verify_process","main"])need(oldD.get(name)===newD.get(name),"whole original driver helper or API remains exact "+name);
 for(const name of ["load_fixture","boundary_environment","stage_candidate","load_candidate","initialize_observer","verify_process"])need(oldD.get(name).split("\n")[0]===newD.get(name).split("\n")[0],"sibling16 exact original caller signature "+name);
 for(const p of I.required_artifacts.extra_fixed_sources)need(same(files.get(p.path),p)&&wf.includes("      - "+p.path+"\n"),"complete existing preparation/transport input and trigger "+p.path);
 for(const role of ["driver","prepare","build","gate"])need(wf.includes(output(role).pin.sha256+"  "+output(role).pin.path),"actual executable SHA gate "+role);
 const triggers=wf.slice(wf.indexOf("    paths:\n")+11,wf.indexOf("permissions:")).split("\n").filter(x=>x.startsWith("      - ")).map(x=>x.slice(8));
 const expectedTriggers=[...new Set([...fixture.files.map(x=>x.path),fixturePin.path,output("workflow").pin.path])].sort();
 need(same(triggers.slice().sort(),expectedTriggers),"exact full runtime inputs plus fixture and workflow trigger population");
 need(steps(wf)[2]===steps(oldWF)[2]&&steps(wf)[5]===steps(oldWF)[5],"whole original two same-commit checkouts unchanged");
 need(same(fixture.scope.changed_HIA_functions,hia.changed_functions.map(x=>x.name))&&fixture.scope.added_functions===5&&fixture.scope.Version_candidate_included===true,"full6+5 fixture scope is truthful");
 return {schema:"heptatorch.permute-gradient-version.complete-native-entry-construction.v1",status:"SOURCE_CONSTRUCTION_ONLY_PENDING_ACTUAL_CPYTHON_AND_NATIVE",checked:checks.length,checks,outputs,complete_forward_inverse:inverse,required_artifacts:I.required_artifacts,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,original_54_cases_and_comparator_unchanged:true,Version_candidate_included:true,full_PyTorch_qualification:false};
}
