function reviewOriginal94Combined3439Publication(subject,input,identity,lossless){
 const checks=[];const need=(ok,name)=>{if(!ok)throw Error(name);checks.push(name)};
 const equal=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));};
 const read=raw=>lossless(raw).value;
 const app=subject.complete_application,files=app.files,c=app.contract;
 for(const [name,raw] of Object.entries(files))need(typeof raw==="string"&&raw.endsWith("\n"),"whole final file EOF "+name);
 need(equal(JSON.parse(files["contract.json"]),c),"entire generated contract");
 need(Object.keys(c.local_inputs).length===16&&Object.keys(files).length===17,"exact complete local population");
 for(const [name,pin]of Object.entries(c.local_inputs))need(equal(identity(files[name]),pin),"whole local contract pin "+name);
 const original=input.complete_original_suite,idx=read(original["source-index.json"].content);
 need(Object.keys(original).length===41&&Object.keys(idx.files).length===40,"all original source files and complete index");
 for(const [name,row]of Object.entries(original)){
  need(equal(identity(row.content),{bytes:row.bytes,sha256:row.sha256}),"entire immutable original "+name);
  need(equal(c.original_suite_inputs[name],identity(row.content)),"all original contract inputs "+name);
  if(name!=="source-index.json")need(equal(idx.files[name],identity(row.content)),"original source index pin "+name);
 }
 const fixtureRaw=original["basis-native/cases94-original.json"].content,fixture=read(fixtureRaw);
 need(equal(identity(fixtureRaw),c.original94_fixture)&&fixture.cases.length===94,"entire original94 literal lexemes");
 need(fixture.success_cases===80&&fixture.refusal_cases===14,"old population untouched");
 let referenceCases=[];for(let i=0;i<94;i++){
  const row=fixture.cases[i];if(row.actual_reference)referenceCases.push(row);
  need((i<80&&row.error===0)||(i>=80&&i<91&&(row.error===2||row.error===7))||(i===91&&row.name==="refuse_UInt64"&&row.error===7)||(i>=92&&!row.actual_reference&&row.error===2),"original recipe scope "+i);
 }
 need(referenceCases.length===92,"92 reference cases exclude only the two resource controls");
 const refRows=input.complete_reference_sources_and_actual_reports;
 const rawAt=suffix=>{const rows=Object.values(refRows).filter(row=>row.path.endsWith("/"+suffix));need(rows.length===1,"one complete fixed reference member "+suffix);return rows[0].content;};
 const ref=JSON.parse(files["reference-inputs.json"]);
 for(const [name,wanted]of Object.entries(ref.files))need(equal(identity(rawAt(name)),wanted),"entire original reference/source "+name);
 const referencePlan=read(rawAt("reference/025.raw")),actual=read(rawAt("reference/024.raw")),suite=read(rawAt("reference/005.raw"));
 need(equal(referencePlan.cases,referenceCases),"all92 exact original specs and arbitrary-precision literals");
 need(equal(actual.rows.map(r=>r.spec),referenceCases),"same actual historical92 full input specs/order");
 need(actual.rows.length===92&&actual.cases===92&&actual.status==="OBSERVED_ALL92_ACTUAL_FIXED_TORCH_MATMUL","original full actual92 report status");
 need(suite.status==="PASS_COMPLETE_FIXED_TORCH92_AND_FULL_CUSTODY","original recorded reference suite outcome");
 need(equal(identity(rawAt("reference/024.raw")),c.fixed_reference.actual_matmul_report)&&equal(identity(rawAt("reference/000.raw")),c.fixed_reference.actual_eleven_report),"whole original actual reference identities");
 need(Object.keys(ref.mapping_values).length===26&&ref.custody_parts.length===43,"26 full mappings and43 ordered parts");
 let offset=0;for(let i=0;i<43;i++){const row=ref.custody_parts[i];need(row.path==="parts/custody-part-"+String(i).padStart(4,"0")+".b64"&&row.raw.bytes===Math.min(45000,ref.gzip.bytes-offset),"whole contiguous custody transport interval "+i);offset+=row.raw.bytes;}
 need(offset===1909932&&ref.custody.bytes===12636109&&ref.custody.sha256==="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92","whole original custody identity; no decompression claim");
 const proof=JSON.parse(files["source-provenance.json"]);
 for(const [name,d]of Object.entries(proof.complete_production_derivations)){
  let source=d.complete_original;need(equal(identity(source),d.original),"whole derivation original "+name);
  const history=[];
  for(let n=0;n<d.edits.length;n++){
   const row=d.edits[n],positions=[];let at=0;
   need(row.before&&row.after&&row.before!==row.after,"explicit complete source edit "+name+"/"+n);
   while((at=source.indexOf(row.before,at))>=0){positions.push(at);at+=row.before.length;}
   need(positions.length===(row.count??1)&&!source.includes(row.after)&&equal(identity(source),row.before_source),"whole forward context "+name+"/"+n);
   if(row.at!==undefined)need(positions.length===1&&positions[0]===row.at,"unique original coordinate "+name+"/"+n);
   if(row.original_occurrence_offsets)need(equal(positions,row.original_occurrence_offsets),"all original source coordinates "+name+"/"+n);
   source=source.split(row.before).join(row.after);need(equal(identity(source),row.after_source),"whole forward identity "+name+"/"+n);history.push({row,positions});
  }
  need(source===files[name]&&source===d.complete_current&&equal(identity(source),d.current),"entire final derived source "+name);
  let global=source,coordinate=source;
  for(const {row,positions}of history.reverse()){
   need(global.split(row.after).length-1===positions.length,"full inverse count "+name);
   global=global.split(row.after).join(row.before);
   for(let i=positions.length-1;i>=0;i--){const at=positions[i]+i*(row.after.length-row.before.length);need(coordinate.slice(at,at+row.after.length)===row.after,"whole inverse coordinate "+name);coordinate=coordinate.slice(0,at)+row.before+coordinate.slice(at+row.after.length);}
  }
  need(global===d.complete_original&&coordinate===d.complete_original,"complete two inverse restorations "+name);
 }
 const native=JSON.parse(subject.complete_native_gate_contract);
 need(equal(c.native_gate.contract,identity(subject.complete_native_gate_contract))&&equal(c.source,native.candidate),"current3439 exact whole source and native contract");
 need(native.functions===3439&&native.units===62&&native.expected_application_compiler_linker_children===126,"fixed62 double-cold population");
 need(equal(c.native_gate.limits,native.limits)&&equal(c.native_gate.source_partition_limits,native.source_partition_limits),"every original compiler/linker/source limit");
 need(c.execution_location==="same-producer-workspace-only"&&c.copied_artifact_physical_records_accepted===false&&c.new_compiler_linker_children_in_application_stage===0&&c.workflow_fresh_compiler_linker_children===126,"explicit same-job fresh-build and read-only application separation");
 need(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.Torch_executed_this_run===false,"future qualification not fabricated");
 need(c.planned_population.native_processes===190&&c.planned_population.native_recipe_processes===188&&c.planned_population.prerequisite_factory_processes===2,"both94 plus two original prerequisite native processes");
 need(equal(c.budgets.original_side_phases,[600,600,600,5400,10800,1800,5400])&&c.budgets.workflow_timeout_minutes===360&&c.budgets.stack_kib===8192,"all original application and job budgets");
 const wf=JSON.parse(subject.complete_workflow.source),oldWF=JSON.parse(subject.complete_native_gate_workflow);
 need(!wf.jobs.native.env&&wf.jobs.native["timeout-minutes"]===360&&wf.permissions.contents==="read"&&wf.concurrency["cancel-in-progress"]===false,"workflow contexts, limits and no cancellation");
 need(equal(wf.on.push.paths,[app.namespace+"/**",c.workflow_path])&&wf.jobs.native.steps.length===24,"isolated original94 workflow24steps");
 const indices=subject.complete_workflow.original_step_indices;
 for(let i=1;i<13;i++)need(equal(wf.jobs.native.steps[indices[i]],oldWF.jobs.native.steps[i]),"whole original native workflow step "+i);
 const checkout=wf.jobs.native.steps[0];
 for(const path of oldWF.jobs.native.steps[0].with["sparse-checkout"].trim().split("\n"))
  need(checkout.with["sparse-checkout"].split("\n").includes(path),"complete original native checkout path "+path);
 for(const name of Object.keys(files))need(equal(subject.complete_workflow.complete_preflight_pins[app.namespace+"/"+name],identity(files[name])),"workflow whole application pin "+name);
 need(subject.complete_workflow.reference_input_paths.length===71,"entire reference checkout needed for complete recovery");
 const sideSteps=wf.jobs.native.steps.filter(s=>s.id==="original94_a"||s.id==="original94_b");
 need(sideSteps.length===2&&sideSteps.every(s=>s.if.includes("original94_prepare.outcome")&&s.run.includes("os.execv")&&s.run.includes("row['identity']['sha256']")),"both actual sides use the exact completed preparation pins");
 const source=files["adapt.py"],run=files["run.py"],stage=files["stage.py"],join=files["qualify.py"];
 for(const literal of ["count=2846 if a.baseline else 3439","build['units_planned']==62",'pair[\'independently_produced_objects\']==124',"a.build.parent.parent/'result.json'","whole_reference","same_producer_workspace_only"])
  if(literal!=="whole_reference")need(source.includes(literal),"precise current native source bridge "+literal);
 need(source.includes('original94_fixture"]==PLAN')&&source.includes('contract()["local_inputs"]["historical-reference-block.py"]'),"current native only after whole original historical reference binding");
 need(source.includes("old_relocations")&&source.includes("exact original21 relocation population")&&source.includes("all ten complete original AsStrided"),"complete source/relocation contracts retained");
 need(run.includes('native_Torch_tensor_field_comparisons"]==3668')&&run.includes('original_raw_replay_complete=True')&&run.includes('Torch_executed_this_run=False'),"original single-side full qualification preserved");
 need(stage.includes('receipt.get("stdout_EOF") is True')&&stage.includes('receipt.get("stderr_EOF") is True')&&stage.includes('compiler_linker_children_started_by_stage=0'),"complete actual preparation receipts and no rebuild");
 need(join.includes("if event in")&&join.includes("sys.addaudithook(audit)")&&join.includes('native_Torch_tensor_field_comparisons=7336'),"pure final join and both full14field results");
 const auditStart=join.indexOf("import sys\n"),auditEnd=join.indexOf("import argparse\n");
 need(join.slice(auditStart,auditEnd)===subject.complete_original_pure_audit,"entire original process/Torch refusal hook");
 need(files["archive.py"].includes("complete_payload_inline=False")&&files["archive.py"].includes("complete independent archive readback")&&files["archive.py"].includes("fact[\"stat\"] == row[\"physical\"]"),"whole archive/readback retained; metadata never substitutes for inner bytes");
 for(const [name,source]of Object.entries(files).filter(([name])=>name.endsWith(".py")))
  need(!source.includes("__COMMON_SHA__")&&/^[\x00-\x7f]*$/.test(source),"fully rendered actual Python source "+name);
 return{schema:"heptatorch.original94-combined3439.whole-source-review.v1",
  status:"PASS_COMPLETE_SOURCE_DERIVATIONS_AND_WORKFLOW_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
  exact_source:c.source,application_files:Object.fromEntries(Object.entries(files).map(([n,s])=>[n,identity(s)])),
  workflow:identity(subject.complete_workflow.source),
  original94_fixture:identity(fixtureRaw),historical92_specs_exact:true,
  original_source_files:41,reference_sources_received:26,
  complete_custody_decompressed_here:false,Python_executed:false,native_executed:false,
  Torch_executed_this_run:false,qualification:"HOLD"};
}