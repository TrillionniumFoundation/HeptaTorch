function deriveRetainedPermuteNativeEntry(I,B,H){
 const checks=[],need=(v,m)=>{checks.push({check:m,passed:!!v});if(!v)throw Error(m);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b);
 const triple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function body(pin){const raw=B[pin.blob_sha];need(typeof raw==="string"&&same(H.identity(raw),triple(pin)),"whole physical input "+pin.path);return raw;}
 need(I.schema==="heptatorch.retained-permute.layout.entry-construction-input.v1","fixed input schema");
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
 need(fixture.schema==="heptatorch.retained-permute.layout.native-fixture-input.v1"&&fixture.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE","pending separate actual fixture");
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
 need(same(source.main,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45302,external_calls:31742,objects:64}),"actual complete retained source counts");
 need(source.probe.all_calls===45310&&source.probe.external_calls===31749&&source.added_functions.length===0&&source.complete_fixed_moves.length===0,"unchanged finite SOURCE population and probe");
 need(same(hia.changed_functions.map(r=>r.name).sort(),["f64ad_accumulate","f64ad_retained_sum"].sort())&&hia.added_functions.length===0&&hia.moves.length===0,"exact two retained-layout HIA changes");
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
 need(adapter.before.source===AR.before.source&&adapter.after.source===AR.after.source&&same(adapter.edits,AR.edits)&&AR.edits.length===2,"only final empty Owner count and label change");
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
 for(let n=18;n<=45;n++)need(steps(wf)[n-1]===steps(oldWF)[n-1].split("TYPED_PERMUTE_SCOPE").join("RETAINED_PERMUTE_SCOPE"),"complete original dtype/source step "+n);
 const fixturePin=output("fixture").pin;
 need(wf.includes(JSON.stringify(fixturePin))&&wf.includes("=="+(fixture.files.length+1))&&wf.includes("all54 strict comparisons"),"exact entire new fixture and both checkout census");
 need([...wf.matchAll(/--fixture-sha256 /g)].length===4&&wf.split("--fixture-sha256 ").slice(1).every(x=>x.startsWith(fixturePin.sha256)),"all exact caller fixture digests");
 need(!wf.includes("run_typed_permute.py")&&!wf.includes("TYPED_PERMUTE_SCOPE")&&!wf.includes("continuation/typed_permute_noad_v1/"),"no stale typed candidate live path");
 return {schema:"heptatorch.retained-permute.layout.complete-native-entry-construction.v1",status:"SOURCE_CONSTRUCTION_ONLY_PENDING_ACTUAL_CPYTHON_AND_NATIVE",checked:checks.length,checks,outputs,complete_forward_inverse:inverse,required_artifacts:I.required_artifacts,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,original_54_cases_and_comparator_unchanged:true,Version_candidate_included:false,full_PyTorch_qualification:false};
}
