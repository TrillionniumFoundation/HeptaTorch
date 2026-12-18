function reviewRetained3215ScopedPartitionFix(parent, current, originalModule, identity) {
 const need=(v,m)=>{if(!v)throw Error("scoped3215 review: "+m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 function ledger(original,l){
  need(same(identity(original),l.original),"whole original ledger input");
  let g=original,p=original;
  for(const e of l.edits){need(g===p&&same(identity(g),e.before_source)&&g.split(e.before).length===2&&g.indexOf(e.before)===e.at,"exact forward context");g=g.replace(e.before,e.after);p=p.slice(0,e.at)+e.after+p.slice(e.at+e.before.length);need(g===p&&same(identity(g),e.after_source),"entire forward stage");}
  need(same(identity(g),l.current),"entire resulting file");const result=g;
  for(const e of [...l.edits].reverse()){need(g.split(e.after).length===2&&p.slice(e.at,e.at+e.after.length)===e.after,"both inverse contexts");g=g.replace(e.after,e.before);p=p.slice(0,e.at)+e.before+p.slice(e.at+e.after.length);need(g===p&&same(identity(g),e.before_source),"entire inverse stage");}
  need(g===original&&p===original,"complete inverse");return result;
 }
 const oldFiles=parent.complete_files,files=current.complete_files,oldContract=JSON.parse(parent.complete_contract),contract=JSON.parse(current.complete_contract);
 const oldDoc=JSON.parse(oldFiles["source-derivations.json"]),doc=JSON.parse(files["source-derivations.json"]),record=doc.partition_check;
 need(Object.keys(files).length===17&&Object.keys(oldFiles).length===16,"one dedicated local module");
 const unchanged=[];
 for(const[name,raw]of Object.entries(oldFiles))if(!["source.py","source-derivations.json","README.md"].includes(name)){need(files[name]===raw,"entire unchanged original receiver "+name);unchanged.push({name,...identity(raw)});}
 need(unchanged.length===13,"all13 unchanged original receivers including decoder/control/native/runtime/replay");
 need(ledger(oldFiles["source.py"],current.source_ledger)===files["source.py"],"entire source receiver forward/inverse");
 need(ledger(parent.complete_workflow,current.workflow_ledger)===current.complete_workflow,"entire14-stage workflow forward/inverse");
 const originalRecord={...doc};delete originalRecord.partition_check;need(same(originalRecord,oldDoc),"all original interface derivations byte content preserved");
 const module=ledger(originalModule,record.whole_module_ledger),body=ledger(record.complete_original_body,record.whole_function_ledger);
 need(body===record.complete_derived_body&&originalModule.split(record.complete_original_body).length===2&&originalModule.replace(record.complete_original_body,body)===module,"module changes only whole partition checker");
 const starts=[...originalModule.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\):/gm)];
 const oldFunctions=Object.fromEntries(starts.map((m,i)=>[m[1],originalModule.slice(m.index,i+1<starts.length?starts[i+1].index:originalModule.length)]));
 need(starts.length===24&&same(starts.map(m=>m[1]).filter(n=>n!=="check_partition"),record.unchanged_original_top_level_functions),"all24 original function names and23 unchanged");
 need(body.includes('len(manifest["units"]) == len(expected["units"]) == 60')&&record.complete_original_body.includes('len(manifest["units"]) == len(expected["units"]) == 55'),"explicit original55 and scoped60 populations");
 need(body.includes('contract["functions"] == 3215 and contract["units"] == 60')&&body.includes('71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5'),"new exact source-domain guard");
 need(record.whole_function_ledger.edits.length===3&&record.whole_module_ledger.edits.length===3,"only exact domain guard/count/message edits");
 const reconstructedDoc={...doc};delete reconstructedDoc.partition_check;
 need(JSON.stringify(reconstructedDoc,null,2)+"\n"===oldFiles["source-derivations.json"],"entire old derivation JSON inverse");
 const inverseContract=JSON.parse(current.complete_contract);
 delete inverseContract.local_inputs["scoped_checks.py"];
 for(const name of ["source.py","source-derivations.json","README.md"])inverseContract.local_inputs[name]=oldContract.local_inputs[name];
 need(JSON.stringify(inverseContract,null,2)+"\n"===parent.complete_contract,"entire original contract inverse; all unrelated fields unchanged");
 const forwardContract=JSON.parse(parent.complete_contract);
 for(const name of ["source.py","source-derivations.json","scoped_checks.py","README.md"])forwardContract.local_inputs[name]=identity(files[name]);
 need(JSON.stringify(forwardContract,null,2)+"\n"===current.complete_contract,"entire new contract forward");
 need(same(contract.base_inputs,oldContract.base_inputs)&&Object.keys(contract.base_inputs).length===215&&same(contract.repository_inputs,oldContract.repository_inputs)&&Object.keys(contract.repository_inputs).length===14,"all215 baseline and14 repository identities unchanged");
 need(same(contract.cases,oldContract.cases)&&same(contract.planned_population,oldContract.planned_population)&&same(contract.limits,oldContract.limits)&&same(contract.source_partition_limits,oldContract.source_partition_limits),"all six full plans/populations/compiler/linker/unit/object/stack limits unchanged");
 for(const[name,raw]of Object.entries(files))need(same(identity(raw),contract.local_inputs[name]),"whole local contract pin "+name);
 const w=JSON.parse(current.complete_workflow),oldW=JSON.parse(parent.complete_workflow),steps=w.jobs.native.steps;
 need(steps.length===14&&same(steps.map(s=>s.name),oldW.jobs.native.steps.map(s=>s.name)),"all14 original steps/order/name preserved");
 const restored=JSON.parse(current.complete_workflow);restored.jobs.native.steps[3].run=oldW.jobs.native.steps[3].run;restored.jobs.native.steps[12].run=oldW.jobs.native.steps[12].run;need(same(restored,oldW),"workflow changes only receiving pins and complete archive contract pin");
 const match=steps[3].run.match(/^expected = (.+)$/m),pins=JSON.parse(match[1]),dir="tools/current_runtime/rankn_retain3215_native_v1/";
 const expected=Object.fromEntries(Object.entries(files).map(([name,raw])=>[dir+name,identity(raw)]));expected[dir+"contract.json"]=identity(current.complete_contract);
 need(same(pins,expected)&&Object.keys(pins).length===18,"all18 complete workflow receiving pins");
 need(steps[12].run.includes("--contract-sha256 "+identity(current.complete_contract).sha256),"archive exact new whole contract");
 need(files["source.py"].includes('old = scoped.bind(old, inputs.read(base / path, contract["base_inputs"][path]),')&&files["source.py"].includes('contract, document["partition_check"])'),"one central dedicated original-helper binding");
 need((files["source.py"].match(/old\.retained3215_partition_check_binding/g)||[]).length===2,"source admission and every subsequent source bind retain complete scoped proof");
 need(files["cold.py"].includes("check_receipt, check_partition, check_native = old.check_receipt, old.check_partition, old.check_native")&&files["cold.py"].includes("SOURCE_MODULE.originals(inputs, base, contract)")&&files["runtime.py"].includes("source.originals(inputs, base, contract)")&&files["runtime.py"].includes("old.check_partition("),"source/cold/runtime consumers all receive scoped checker through original central interface");
 need(files["scoped_checks.py"].includes('snapshot = dict(original_module.__dict__)')&&files["scoped_checks.py"].includes('scoped.__dict__.update(snapshot)')&&files["scoped_checks.py"].includes('original_module.check_partition is original_function')&&files["scoped_checks.py"].includes('return scoped'),"new separate namespace preserves original55 object");
 const nativeBuilder=doc.native_builder.complete_recorded_source;
 const stale=/\b(?:55|56|110|112|2877|2908|3070)\b/;
 const currentCountCensus=Object.entries(files).filter(([n])=>n.endsWith(".py")).map(([name,raw])=>({name,complete_source:identity(raw),matching_lines:raw.split("\n").map((text,i)=>({line:i+1,text})).filter(row=>stale.test(row.text))}));
 need(!stale.test(nativeBuilder),"complete recorded native builder has no old fixed source counts");
 const activeOriginalNames=["need","unique","decode","identity","state","read","module","relative","check_receipt","check_native","custody"];
 const activeOriginal=activeOriginalNames.map(name=>{const raw=oldFunctions[name];need(raw,"complete active original helper "+name);const matches=raw.split("\n").filter(s=>stale.test(s));need(matches.length===0,"active unchanged helper old count "+name);return{name,...identity(raw),old_fixed_count_matches:matches};});
 return{schema:"heptatorch.native-retain3215.scoped-partition-fix-review.v1",status:"PASS_COMPLETE_SOURCE_FIX_REVIEW_PYTHON_EXECUTION_PENDING",candidate:contract.candidate,original_helper_module:identity(originalModule),derived_helper_module:identity(module),original_partition_function:identity(record.complete_original_body),derived_partition_function:identity(body),unchanged_original_base_functions:record.unchanged_original_top_level_functions,whole_module_edits:record.whole_module_ledger.edits,whole_function_edits:record.whole_function_ledger.edits,unchanged_receivers:unchanged,current_receiver_count_census:currentCountCensus,active_original_helper_count_census:activeOriginal,recorded_native_builder:{...identity(nativeBuilder),old_fixed_count_matches:[]},explicit_inactive_original_legacy_counts_preserved:["original_contract retains2877/55/112 for its original domain","bind_composed retains55 for its original domain","native_pair retains55/112 for its original domain; the receiving cold.py executes its own already-derived exact60/122 native_pair"],all14_workflow_steps_preserved:true,all18_workflow_receiving_pins:pins,all215_baseline_inputs_unchanged:true,all14_repository_inputs_unchanged:true,all_six_case_plans_unchanged:true,decoder_and_controls_bytes_unchanged:true,all_original_native_limits_unchanged:true,source_scope_guard_added:true,original55_file_or_namespace_modified:false,whole_contract_forward_and_inverse:true,whole_derivation_document_inverse:true,actual_Python_compile_or_execution_by_reviewer:false,actual_internal_manifest_bytes_received:false,native_execution:false,Torch_execution:false,full_pytorch_rewrite_complete:false,qualification:"HOLD"};
}
