function reviewNative17Component(packet, parents, identity) {
 const need=(ok,message)=>{if(!ok)throw new Error(message);};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const same=(raw,pin,label)=>need(equal(identity(raw),pin),label+" complete identity");
 const parentRecords=[["original13",packet.original13_packet],["original17",packet.original17_packet],["native_gate",packet.original_native_gate_packet]];
 const P={};
 for(const [name,locator] of parentRecords){need(typeof parents[name]==="string","whole parent "+name);same(parents[name],{bytes:locator.bytes,sha256:locator.sha256},"whole fixed "+name);P[name]=JSON.parse(parents[name]);}
 const files={}; for(const row of packet.complete_files){need(typeof row.path==="string"&&!files[row.path],"unique complete receiving path");same(row.content,{bytes:row.bytes,sha256:row.sha256},row.path);files[row.path]=row.content;}
 const NS="tests/rankn_double_matmul17_native3394_v1/";
 const get=name=>{need(typeof files[NS+name]==="string","complete file "+name);return files[NS+name];};
 const contract=JSON.parse(get("contract.json")), provenance=JSON.parse(get("source-provenance.json"));
 need(Object.keys(files).length===21&&Object.keys(contract.local_inputs).length===20,"complete21 receiving population");
 need(equal(Object.keys(files).sort(),[...Object.keys(contract.local_inputs).map(n=>NS+n),NS+"contract.json"].sort()),"entire local set");
 for(const [name,pin] of Object.entries(contract.local_inputs))same(get(name),pin,"local "+name);
 same(get("source-provenance.json"),contract.source_provenance,"redundant complete provenance pin");
 need(contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.full_pytorch_rewrite_complete===false,"candidate scope remains open");
 need(equal(contract.source,{bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"}),"exact3394 target");
 function transaction(original,ledger,current,label){
  same(original,ledger.original,label+" original");
  let value=original;
  for(const [i,e] of ledger.edits.entries()){
   const beforeId=e.original||e.before_source,afterId=e.current||e.after_source;
   same(value,beforeId,label+" transaction "+i+" before");
   need(e.before.length>0&&e.after.length>0&&value.indexOf(e.before)===e.at&&value.indexOf(e.before,e.at+1)===-1,label+" unique forward context "+i);
   value=value.slice(0,e.at)+e.after+value.slice(e.at+e.before.length);
   same(value,afterId,label+" transaction "+i+" after");
  }
  need(value===current,label+" whole forward target");same(value,ledger.current,label+" current");
  let global=value,positional=value;
  for(let i=ledger.edits.length-1;i>=0;i--){
   const e=ledger.edits[i],beforeId=e.original||e.before_source;
   need(global.split(e.after).length===2&&positional.slice(e.at,e.at+e.after.length)===e.after,label+" both inverse contexts "+i);
   global=global.replace(e.after,e.before);
   positional=positional.slice(0,e.at)+e.before+positional.slice(e.at+e.after.length);
   need(global===positional,label+" complete inverses equal "+i);same(global,beforeId,label+" inverse identity "+i);
  }
  need(global===original&&positional===original,label+" complete original restored");
  return {file:label,original:identity(original),current:identity(current),edits:ledger.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
 }
 const old13=Object.fromEntries(P.original13.files.map(f=>[f.path.split("/").at(-1),f.content]));
 const oldGate=Object.fromEntries(P.native_gate.files.map(f=>[f.path,f.content]));
 const transactions=provenance.whole_source_derivations.map(row=>{
  if(old13[row.file]!==undefined&&row.origin!=="new native17 authorship") {
   const declared=provenance.complete_original_native_sources[row.file];
   if(declared!==undefined)need(declared===old13[row.file],"fresh fixed parent complete "+row.file);
  }
  return transaction(row.complete_original,row.ledger,get(row.file),row.file);
 });
 need(transactions.length===9,"all nine complete component derivations");
 const originalSourceIds={};for(const [name,raw] of Object.entries(provenance.complete_original_native_sources)){need(raw===old13[name],"entire declared original from immutable parent "+name);originalSourceIds[name]=identity(raw);}

 function definition(raw,qualified){
  const parts=qualified.split("."),lines=raw.split("\n");
  function select(name,start,end,indent){
   const rx=new RegExp("^"+" ".repeat(indent)+"(?:def|class) "+name+"(?:\\(|:)");
   const hits=[];for(let i=start;i<end;i++)if(rx.test(lines[i]))hits.push(i);
   need(hits.length===1,"unique complete lexical definition "+qualified);
   const first=hits[0];let header=first;while(header<end&&!/:\s*(?:#.*)?$/.test(lines[header]))header++;
   need(header<end,"complete Python definition header "+qualified);
   let last=header+1;
   while(last<end){const s=lines[last];if(s.trim()&&s.length-s.trimStart().length<=indent)break;last++;}
   while(last>first&&!lines[last-1].trim())last--;
   return {start:first,end:last,body:lines.slice(first,last).join("\n")+"\n"};
  }
  if(parts.length===1)return select(parts[0],0,lines.length,0).body;
  need(parts.length===2,"only original top-level or class definitions");
  const cls=select(parts[0],0,lines.length,0);
  return select(parts[1],cls.start+1,cls.end,4).body;
 }
 const protectedDefinitions=[];
 for(const row of provenance.protected_original_definitions){
  const original=provenance.complete_original_native_sources[row.original_file],current=get(row.file);
  for(const name of row.names){
   const a=definition(original,name),b=definition(current,name);
   need(a===b,"complete unchanged original "+row.file+":"+name);
   protectedDefinitions.push({file:row.file,name,identity:identity(a)});
  }
 }
 need(protectedDefinitions.length===29,"all29 protected original definitions");
 for(const name of provenance.unchanged_entire_original_files)need(get(name)===old13[name],"entire unchanged "+name);
 need(equal(provenance.unchanged_entire_original_files,["failure.py","archive.py"]),"whole archival and failure source population");
 const bodyLiteral=raw=>{const m=raw.match(/(?:^|\n)SOURCE_ABI = (\{[\s\S]*?\n\})\n/);need(m,"whole unique69 literal");return {literal:m[1],map:JSON.parse(m[1])};};
 const a=bodyLiteral(old13["observer.py"]),b=bodyLiteral(get("observer.py"));
 need(a.literal===b.literal&&equal(a.map,provenance.complete_original69_ABI),"all69 whole ABI bodies retained byte for byte");
 const canonical=JSON.stringify(Object.fromEntries(Object.keys(a.map).sort().map(k=>[k,a.map[k]])));
 need(Object.keys(a.map).length===69,"exact original69 population");same(canonical,contract.original69_ABI,"whole original69 canonical map");
 const original17=P.original17;
 need(provenance.complete_source_model_runner===original17.complete_runner,"complete original17 runner");
 need(provenance.complete_original_source_capture===original17.complete_tensor_capture,"complete original source capture");
 need(provenance.complete_original_source_session===original17.complete_original_session,"complete original source session");
 need(provenance.complete_original_final_empty_reader===original17.complete_original_final_empty_Owner_reader,"complete original final empty reader");
 need(provenance.complete_original_independent_reference===original17.complete_reverse_reference,"complete original independent reference");
 need(equal(provenance.original17_cases,original17.complete_cases)&&equal(provenance.original17_reference_results,original17.complete_reference_results),"complete original17 recipes and reference results");
 const fixture=JSON.parse(get("fixtures.json")),plans=[],totals={public_frames:0,public_commands:0,refusals:0,owner_observations:0,tensors:0};
 const plan=new Function("return ("+provenance.complete_static_plan_generator+")")();
 need(fixture.cases.length===17,"all17 actual literal cases");
 for(let i=0;i<17;i++){
  const row=fixture.cases[i];
  need(equal(row.recipe,original17.complete_cases[i])&&equal(row.reference,original17.complete_reference_results[i].reference),"entire original case and reference "+i);
  const p=plan(row.recipe,i);need(equal(p,row.plan),"all event and observation fields in full order "+i);
  need(p.complete_noninitial_event_templates.every(e=>e.opcode!==93),"no new retention setter "+i);
  for(const key of Object.keys(totals))totals[key]+=p[key];
  plans.push({index:i,name:row.recipe.name,complete_plan_identity:identity(JSON.stringify(p)),frames:p.public_frames,owners:p.owner_observations,tensors:p.tensors,full_events_and_observations_equal:true});
 }
 need(equal(totals,contract.planned_population.per_cold),"complete fixed per-cold census");
 need(equal(totals,{public_frames:1544,public_commands:1527,refusals:202,owner_observations:1948,tensors:331}),"entire original planned population");
 need(fixture.cases[15].recipe.forward_refusal.error===7,"original third layer expected7 not changed to observed9");
 const originalContract=JSON.parse(P.original13.complete_original_native_contract);
 need(equal(contract.original_stage_inputs,originalContract.original_stage_inputs),"all17 original transport and reference inputs");
 for(const [key,value] of Object.entries(contract.supervision_seconds))need(originalContract.supervision_seconds[key]===value,"original application budget "+key);

 const revision=provenance.native_gate_revision;
 const gateNS="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1/";
 const workflowPath=".github/workflows/hia-rankn-f32-leaf-fill3394-native.yml";
 need(revision.publication===contract.native_gate.publication_commit&&revision.publication==="bc088b8509520857c5d772ee0444f520c47ca83d","exact V2 gate publication");
 need(revision.complete_original_contract===oldGate[gateNS+"contract.json"]&&revision.complete_original_workflow===oldGate[workflowPath],"complete original gate V1 input source");
 const gateTransactions=[
  transaction(revision.complete_original_contract,revision.contract_ledger,revision.complete_current_contract,"native-gate-v2/contract.json"),
  transaction(revision.complete_original_workflow,revision.workflow_ledger,revision.complete_current_workflow,"native-gate-v2/workflow")
 ];
 const gateFiles={...oldGate,[gateNS+"contract.json"]:revision.complete_current_contract,[workflowPath]:revision.complete_current_workflow};
 need(Object.keys(gateFiles).length===12&&equal(Object.keys(gateFiles).sort(),Object.keys(contract.producer_inputs).sort()),"complete12 gate producers");
 for(const [path,raw] of Object.entries(gateFiles))same(raw,contract.producer_inputs[path],"original native producer "+path);
 same(revision.complete_current_contract,contract.native_gate.contract,"complete V2 gate contract");
 const gate=JSON.parse(revision.complete_current_contract),gateOld=JSON.parse(revision.complete_original_contract);
 const changedKeys=Object.keys(gate).filter(k=>!equal(gate[k],gateOld[k])).sort();
 need(equal(changedKeys,["repository_inputs","source_publication_commit"]),"only fixed checker source pin and source publication changed");
 const changedInputs=Object.keys(gate.repository_inputs).filter(k=>!equal(gate.repository_inputs[k],gateOld.repository_inputs[k]));
 need(equal(changedInputs,["tools/current_runtime/rankn_f32_leaf_fill_partition3394_v1/check.py"]),"only corrected checker input differs");
 need(gate.source_publication_commit==="3601727be8bc62623d1209d57ccb799af57924c6"&&gate.source_publication_commit===contract.native_gate.source_publication_commit,"corrected source publication");
 need(equal(gate.candidate,contract.source)&&gate.functions===3394&&gate.units===62&&gate.cold_builds===2&&gate.expected_application_compiler_linker_children===126,"unchanged source and whole cold plan");
 need(gate.baseline_commit===contract.native_gate.baseline_commit&&gate.upstream_commit===contract.native_gate.upstream_commit,"distinct original native and upstream inputs");
 need(contract.baseline_commit===originalContract.baseline_commit&&contract.baseline_commit!==gate.baseline_commit,"original reference baseline distinct from native baseline");
 need(equal(gate.limits,contract.native_gate.original_limits)&&equal(gate.source_partition_limits,contract.native_gate.source_partition_limits),"all original native and partition ceilings");
 for(const key of ["native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"])need(gate[key]===contract.native_gate[key],"original native phase budget "+key);
 const coldTransaction=transaction(gateFiles[gateNS+"cold.py"],JSON.parse(get("cold-reader-edits.json")),get("complete-cold-reader.py"),"complete-cold-reader.py");
 need(coldTransaction.edits===4,"only four original execution-to-existing-receipt edits");
 const coldEdits=JSON.parse(get("cold-reader-edits.json")).edits;
 need(coldEdits.filter(e=>e.before.includes(".mkdir(")).length===2&&coldEdits.filter(e=>e.before.includes("supervisor.execute")).length===1&&coldEdits.filter(e=>e.before.includes("save(")).length===1,"original cold actions only; all acceptance predicates retained");
 const commonHash=identity(get("common.py")).sha256;
 for(const name of Object.keys(contract.local_inputs).filter(n=>n.endsWith(".py"))){
  const raw=get(name),match=raw.match(/COMMON_SHA = "([0-9a-f]{64})"/);
  if(match)need(match[1]===commonHash,"whole shared module pin "+name);
 }
 need(get("cold_binding.py").includes("reader.__file__ = str(producer_root / GATE / \"cold.py\") + \":native17-readonly\"")&&get("cold_binding.py").includes("G.need(rebuilt == original,"),"whole original current cold reconstruction and actual original paths");
 need(get("check.py").includes('if name == "complete-cold-reader.py":')&&get("check.py").includes("derived_cold_code(raw, producer_root"),"source import uses same producer-path cold derivation");
 need(get("native.py").includes("NOT_EXECUTED_AFTER_EARLIER_FAILURE"),"full original17 fail-fast remainder reported honestly");
 const selectedCase=fixture.cases[15].recipe;
 return {
  schema:"heptatorch.current3394.original17-native-application.hosted-component-review.v1",
  status:"PASS_COMPLETE_HOSTED_COMPONENT_RECONSTRUCTION_ONLY",qualification:"HOLD",
  complete_parent_files:parentRecords.map(([name,pin])=>({name,blob:pin.blob,...identity(parents[name])})),
  complete_receiving_files:packet.complete_files.map(({path,bytes,sha256})=>({path,bytes,sha256})),
  complete_contract:identity(get("contract.json")),complete_original_native_source_identities:originalSourceIds,
  whole_source_transactions:transactions,protected_original_definitions:protectedDefinitions,
  protected_definition_comparison_method:"Entire lexical function/class source byte equality on the pinned old and current modules. Full Python AST and actual CodeType admission remain the scheduled source gate; no Python parse or execution is claimed here.",
  unchanged_entire_files:provenance.unchanged_entire_original_files,
  complete_original69_ABI:contract.original69_ABI,
  all_original17_literal_recipes_and_references_unchanged:true,
  complete_plan_reconstructions:plans,per_cold_planned_population:totals,
  whole_native_gate_v2_transactions:gateTransactions,whole_cold_reader_transaction:coldTransaction,
  gate_inputs_complete:12,native_gate_publication:revision.publication,source_publication:gate.source_publication_commit,
  original_application_budgets:contract.supervision_seconds,
  known_source_case15:{name:selectedCase.name,unchanged_expected_status:7,observed_source_status9_reported_by_root:true,actual_native_attempt_received:false},
  host_executed:"Complete source transformations, both inverse directions, exact static public-event path construction and byte comparisons only",
  Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
  full_11MB_HIA_loaded_or_revalidated_here:false,
  actual_cold_images_qualified:false,actual17_trajectory_claimed:false,full_pytorch_rewrite_complete:false
 };
}
