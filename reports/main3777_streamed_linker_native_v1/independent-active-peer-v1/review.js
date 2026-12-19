function reviewMain3777ActiveControllerPeer(input, identity) {
"use strict";
const checks=[]; function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;} const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
function need(ok,label,detail){if(!ok)throw Error(label);checks.push({label,passed:true,...(detail===undefined?{}:{detail})});}
function eq(a,b,label){need(same(a,b),label);}
function pin(raw,wanted,label){need(typeof raw==="string",label+" text");eq(identity(raw),{bytes:wanted.bytes,sha256:wanted.sha256},label+" whole pin");}
function offsets(raw,needle){const out=[];let at=0;while((at=raw.indexOf(needle,at))>=0){out.push(at);at+=needle.length;}return out;}
function derive(d,label){
 pin(d.complete_original,d.original,label+" parent");pin(d.complete_current,d.current,label+" candidate");
 let raw=d.complete_original;
 for(const [i,e]of d.edits.entries()){
  need(e.before.length>0&&e.after.length>0,label+" nonempty edit "+i);
  const positions=offsets(raw,e.before);eq(positions,e.old_offsets||[e.at],label+" old coordinates "+i);
  if(e.count!==undefined)eq(positions.length,e.count,label+" multiplicity "+i);
  eq(identity(raw),e.before_source,label+" input "+i);
  raw=raw.split(e.before).join(e.after);
  if(e.new_offsets)eq(offsets(raw,e.after),e.new_offsets,label+" new coordinates "+i);
  eq(identity(raw),e.after_source,label+" output "+i);
 }
 need(raw===d.complete_current,label+" full forward");
 let global=raw,coordinate=raw;
 for(const [i,e]of [...d.edits].reverse().entries()){
  eq(identity(global),e.after_source,label+" inverse input "+i);
  const positions=e.new_offsets||[e.at];eq(offsets(global,e.after),positions,label+" inverse coordinates "+i);
  global=global.split(e.after).join(e.before);
  for(const at of [...positions].reverse()){
   need(coordinate.slice(at,at+e.after.length)===e.after,label+" coordinate context "+i+":"+at);
   coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);
  }
  eq(identity(global),e.before_source,label+" inverse output "+i);
 }
 need(global===d.complete_original&&coordinate===d.complete_original,label+" complete two inverses");
 return{label,original:d.original,current:d.current,edits:d.edits.length,forward:true,global_inverse:true,coordinate_inverse:true};
}
function defs(raw){const ms=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],out={};
 for(let i=0;i<ms.length;i++){let end=ms[i+1]?.index??raw.length;const t=raw.indexOf("\nif __name__",ms[i].index);if(t>=0)end=Math.min(end,t);out[ms[i][1]]=raw.slice(ms[i].index,end);}return out;}
function contains(raw,phrases,label){for(const x of phrases)need(raw.includes(x),label+": "+x);}
const p=input.preparation,ns="tools/current_runtime/main3777_streamed_linker_native_v1",files=new Map(p.complete_files.map(r=>[r.path,r]));
eq(files.size,12,"twelve unique pending files");
for(const row of p.complete_files){pin(row.content,row,"pending "+row.path);need(input.fresh_pending[row.path]===row.content,"whole fresh readback "+row.path);}
const src=name=>files.get(ns+"/"+name).content;
const handoff=input.basis.complete_latest_author_handoff,oldFiles=new Map(input.basis.complete_original_WIP2.complete_files.map(r=>[r.path.split("/").pop(),r.content]));
oldFiles.set("linker.py",handoff.complete_latest_linker);
const inverses=[];
for(const[name,d]of Object.entries(p.complete_file_derivations)){
 need(d.complete_original===oldFiles.get(name),"original file binding "+name);
 need(d.complete_current===src(name),"candidate file binding "+name);
 inverses.push(derive(d,"production "+name));
}
eq(inverses.length,11,"all eleven complete file derivations");
for(const[k,d]of Object.entries(p.complete_generator_derivations)){
 const key={builder:"complete_builder_activation_generator",activation:"complete_activation_generator",workflow:"complete_workflow_generator"}[k];
 need(d.complete_original===handoff[key]&&d.complete_current===p[key],"complete generator source "+k);
 inverses.push(derive(d,"generator "+k));
}
need(input.guard_repair.complete_original===p.complete_workflow_generator,"guard binds original pending generator");
inverses.push(derive(input.guard_repair,"workflow guard"));
eq(input.guard_repair.edits.length,1,"one exact generation guard change");
eq(input.guard_repair.edits[0].before,"raw.includes('    env:\\n')","preserved false-positive substring guard");
eq(input.guard_repair.edits[0].after,"/^    env:\\r?$/m.test(raw)","only actual four-space job env matched");
const ev=x=>new Function("return ("+x+");")();
const activated=ev(p.complete_activation_generator)(p,input.actual,input.recovery,identity,ev(p.complete_original_edit_helper),ev(p.complete_builder_activation_generator),ev(input.guard_repair.complete_current));
eq(activated.complete_files.length,41,"all forty-one activation outputs");
const active=new Map(activated.complete_files.map(r=>[r.path,r]));eq(active.size,41,"unique publication paths");
const q=JSON.parse(input.active_raw.qualified),ledger=JSON.parse(input.active_raw.ledger),contract=JSON.parse(input.active_raw.contract);
for(const[file,key]of [["qualified-linker.json","qualified"],["native-build-edits.json","ledger"],["contract.json","contract"]])
 need(active.get(ns+"/"+file).content===input.active_raw[key],"complete reproduced "+file);
need(activated.complete_workflow_derivation.workflow===input.active_raw.workflow,"whole reproduced final workflow");
eq(q,input.qualification_bundle.complete_qualification,"qualified actual equals independent received bundle");
eq(activated.complete_contract,contract,"complete active contract");
const oldContract=JSON.parse(src("contract.json"));
eq(oldContract.native_execution_enabled,false,"pending execution was false");
for(const k of ["linker","qualified_streamed_linker","recorded_builder"])eq(oldContract[k],null,"pending "+k+" null");
eq(Object.keys(contract).filter(k=>!same(contract[k],oldContract[k])).sort(),["actual_native_identity","linker","local_inputs","native_execution_enabled","qualification","qualified_streamed_linker","recorded_builder","repository_inputs"].sort(),"only explicit activation contract fields");
for(const[k,v]of Object.entries(oldContract.local_inputs))eq(contract.local_inputs[k],v,"unchanged local pin "+k);
for(const[k,v]of Object.entries(oldContract.repository_inputs))eq(contract.repository_inputs[k],v,"unchanged repository pin "+k);
eq([Object.keys(contract.base_inputs).length,Object.keys(contract.local_inputs).length,Object.keys(contract.repository_inputs).length],[215,13,139],"complete215 baseline/13 local/139 repo populations");
const historical=[];
for(const[role,item]of Object.entries(input.actual.evidence)){
 const row=q.evidence[role];pin(item.raw,item.origin,"received "+role);
 need(active.get(row.path).content===item.raw,"whole original evidence retained "+role);
 eq(contract.repository_inputs[row.path],identity(item.raw),"full evidence pin "+role);
 historical.push({role,path:row.path,...item.origin});
}
eq(Object.keys(input.actual.evidence).sort(),["run","jobs","artifacts","source","comparison","behavior","whole_log","complete_transport_receipt"].sort(),"eight exact official/proof roles");
for(const[name,item]of Object.entries(input.actual.object_reports)){
 const row=q.object_reports[name];pin(item.raw,item.origin,"original object "+name);
 need(active.get(row.path).content===item.raw,"complete original object retained "+name);
 eq(contract.repository_inputs[row.path],identity(item.raw),"original object fixed pin "+name);
 historical.push({role:"object:"+name,path:row.path,...item.origin});
}
eq(historical.length,26,"all26 historical original files");
for(const[path,row]of files)if(!path.endsWith("/contract.json"))need(active.get(path).content===row.content,"all Python/README unchanged "+path);
const bd=activated.complete_actual_builder_derivation;
inverses.push(derive(bd.complete_derivation,"recorded builder"));
eq(ledger,bd.ledger,"whole eight-edit ledger");
eq(bd.complete_derivation.edits.length,8,"exact eight builder edits");
eq(bd.recorded_builder,{bytes:19784,sha256:"2ada46c48f90ebf8363b05f08287dc8f5137a0bcf2f9cb4d705e1aa211652b9c"},"fixed actual recorded builder");
eq(contract.recorded_builder,bd.recorded_builder,"contract builder pin");
eq(contract.linker,{bytes:454656,sha256:"410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196"},"actual qualified streamed image");
eq(contract.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"new21-import Owner");
eq(contract.original_Owner_source,{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},"old19-import Owner separately bound");
eq([ledger.Owner_support_unchanged,ledger.exact_Owner_support_identity_rebound],[false,true],"explicit controlled Owner identity change");
const beforeDefs=defs(bd.complete_derivation.complete_original),afterDefs=defs(bd.complete_derivation.complete_current);
eq(Object.keys(beforeDefs),Object.keys(afterDefs),"builder full function set");
eq(Object.keys(beforeDefs).filter(n=>beforeDefs[n]!==afterDefs[n]),["main"],"only original builder main body differs");
for(const n of Object.keys(beforeDefs).filter(n=>n!=="main"))need(beforeDefs[n]===afterDefs[n],"whole original predicate "+n);
const originalLimits=JSON.parse(bd.complete_derivation.complete_original.match(/^LIMITS = (\{[\s\S]*?\})\n/m)[1]);
eq(originalLimits,contract.limits,"every original native hard limit unchanged");

const plan=input.plan;
eq(contract.source_partition_limits,plan.unchanged_original_builder_limits,"original independent source limits");
eq(contract.source_packing_limits,{functions:65,instructions:3600,blocks:1000},"separate original conservative packing limits");
eq(plan.source,contract.candidate,"whole source/plan binding");
eq([plan.complete_function_count,plan.units_planned,plan.total_native_defined_functions,plan.global_exports,plan.complete_import_declarations_checked],[3777,63,3805,3788,5513],"actual full emission census");
eq(plan.source_call_prediction.external_calls,38026,"current source call prediction");
eq(contract.original_global_source_prediction.accepted,false,"old global refusal retained");
eq(contract.original_global_source_prediction.predicate,"external_calls < 32768","old strict threshold retained");
eq(plan.unit_roster.length,63,"full actual module roster");
for(const row of plan.unit_roster)eq(contract.repository_inputs[contract.source_namespace+"/"+row.path],row.source,"every actual module "+row.name);
eq(contract.repository_inputs[contract.source_plan_path],identity(input.plan_raw),"whole plan repository pin");
eq(plan.manifest_identity,identity(plan.manifest_raw),"whole manifest raw pin");
const sp=input.basis.complete_current_source_package;
eq(sp.source,contract.candidate,"source preparer same current source");
eq(sp.Owner,contract.Owner_source,"source preparer same current Owner");
const preparationRuntimeNames=["partition.py","build_portable.py","prepare.py","source-lock.json","packing-config.json","source-index.json"];
eq(Object.keys(sp.complete_small_production_files).map(p=>p.split("/").pop()).sort(),[...preparationRuntimeNames,"README.md"].sort(),"six runtime preparation files and separate documentation");
for(const name of preparationRuntimeNames){const path=contract.source_namespace+"/"+name;eq(contract.repository_inputs[path],identity(sp.complete_small_production_files[path]),"exact runtime source preparation input "+path);}
need(!(contract.source_namespace+"/README.md" in contract.repository_inputs),"source-package README is separate documentation, not falsely claimed as runtime input");
const wf=input.active_raw.workflow,blocks=wf.split("      -\n");
eq(blocks.length,16,"exact fifteen workflow steps");
need(!/^    env:\r?$/m.test(wf),"no actual job env");
need(/^        env:\r?$/m.test(wf),"valid finalization step env retained");
need(!blocks[0].includes("runner.temp")&&!blocks[0].includes("env:"),"no invalid job-level runner context");
contains(blocks[0],['timeout-minutes: 360','permissions:\n  contents: "read"','- "'+ns+'/**"','- "'+contract.source_namespace+'/**"','- "'+contract.workflow_path+'"'],"workflow header");
eq(blocks[2],p.complete_original_gate_workflow.split("      -\n")[2],"whole original baseline checkout unchanged");
eq(blocks[3],p.complete_original_gate_workflow.split("      -\n")[3],"whole original compiler source checkout unchanged");
const at=blocks[4].indexOf("          pins = "),end=blocks[4].indexOf("          for name, pin in pins.items():");
need(at>=0&&end>at,"complete literal workflow input table");
const workflowPins=JSON.parse(blocks[4].slice(at+"          pins = ".length,end).trim());
eq(workflowPins,activated.complete_workflow_derivation.full_preflight_pins,"all preflight pins equal full generator table");
eq(Object.keys(workflowPins).length,153,"153 whole preflight sources");
for(const[path,v]of Object.entries(contract.repository_inputs))eq(workflowPins[path],v,"workflow repo SHA "+path);
for(const[path,v]of Object.entries(contract.local_inputs))eq(workflowPins[ns+"/"+path],v,"workflow local SHA "+path);
eq(workflowPins[ns+"/contract.json"],identity(input.active_raw.contract),"workflow pins entire activated contract");
need(!(contract.workflow_path in contract.repository_inputs),"no circular workflow/contract content pin");
eq([...wf.matchAll(/\/run\.py --phase ([a-z-]+) --base/g)].map(m=>m[1]),["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"],"seven normal phases plus independent always custody");
for(const line of wf.split("\n").filter(x=>x.includes("/run.py --phase ")))contains(line,['--base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline"','--upstream "$GITHUB_WORKSPACE/.toolchain/hepta"','--root "$RUNNER_TEMP/hia-main3777-qualified-streamed"'],"identical actual producer workspace");
contains(wf,['--contract-sha256 '+identity(input.active_raw.contract).sha256,'path: "'+'$'+'{{ runner.temp }}/hia-main3777-qualified-streamed-artifact/"','FIRST_OUTCOME: "'+'$'+'{{ steps.upload.outcome }}"','RETRY_OUTCOME: "'+'$'+'{{ steps.retry.outcome }}"'],"actual archive/upload/finalization interface");
need(!wf.includes("--phase behavior"),"no historical finite behavior rerun");
for(const index of [11,12,13,15])contains(blocks[index],['if: "always()"'],"always evidence step "+index);
contains(blocks[14],['if: "always() && steps.upload.outcome == \'failure\'"','overwrite: true'],"single original upload retry");
const codes=Object.fromEntries([...files].map(([path,row])=>[path.split("/").pop(),row.content]));
for(const[name,raw]of Object.entries(codes))if(name.endsWith(".py")&&name!=="common.py")contains(raw,[identity(codes["common.py"]).sha256],"whole common import "+name);
for(const row of input.interface_clauses){need(codes[row.file]!==undefined,"interface source present "+row.file);contains(codes[row.file],row.exact_clauses,row.subject);}
const phaseStatuses=[["source","admission/result.json","PASS_MAIN3777_FROZEN63_SOURCE_ADMISSION_ONLY"],["linker-source","linker-source/result.json","PASS_QUALIFIED_STREAMED_LINKER_CURRENT_SOURCE"],["toolchain","streamed-linker/toolchain/build.json","PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"],["streamed-a","streamed-linker/cold-a/build.json","PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"],["streamed-b","streamed-linker/cold-b/build.json","PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD"],["linker-bind","linker-bind/result.json","PASS_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"],["cold","cold/result.json","PASS_EXACT_MAIN3777_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"]];
for(const[phase,path,status]of phaseStatuses)contains(codes["run.py"],['"'+phase+'": ("'+path+'", "'+status+'")'],"whole producer-consumer status "+phase);
need(codes["archive.py"].indexOf('save(output / "complete-archive.json", result)')<codes["archive.py"].indexOf("    export_reports(root, output)"),"full archive/index saved before bounded inline export");
need(codes["archive.py"].indexOf("total_encoded <= MAX_ENCODED")<codes["archive.py"].indexOf("    for member, role, raw, compressed, encoded in streams:"),"complete population encoded gate before printing");
eq([contract.units,contract.expected_application_compiler_linker_children,contract.current_fresh_linker_native_children],[63,128,8],"exact runtime/tool populations kept separate");
eq([contract.native_tool_timeout_seconds,contract.outer_phase_timeout_seconds,contract.original_toolchain_phase_timeout_seconds,contract.job_timeout_minutes],[120,1800,600,360],"all execution time budgets preserved");
eq([contract.compiler_executed,contract.linker_executed,contract.application_executed,contract.Torch_executed,contract.runtime_qualified],[false,false,false,false,false],"no current native or application qualification transferred");
return {
 schema:"heptatorch.main3777.active-controller-independent-source-peer.v1",
 status:"PASS_COMPLETE_FROZEN_SOURCE_INTERFACE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,
 complete_derivation_reviews:inverses,whole_activated_output_files:activated.complete_files.map(r=>({path:r.path,...identity(r.content)})),
 all26_original_qualification_inputs:historical,complete_workflow_phase_interfaces:phaseStatuses,
 complete_interface_clauses:input.interface_clauses,
 original_native_limits:originalLimits,original_packing_limits:contract.source_packing_limits,
 source:contract.candidate,Owner:contract.Owner_source,qualified_historical_linker:contract.linker,recorded_builder:contract.recorded_builder,
 source_functions:3777,source_modules:63,runtime_children_planned:128,fresh_linker_children_planned:8,historical_native_children_received:65,
 current_native_executed:false,Python_executed:false,HIA_VM_executed:false,Torch_executed:false,
 workflow_dispatched:false,refs_modified:false,syntax_compilation_executed:false,
 scope:"Complete immutable source and exact producer/consumer interfaces; current3777 native/application execution remains pending.",
 limitations:["No Python AST/bytecode/native execution in this source review.",
 "Historical finite native53-process evidence is bound without reexecuting it or independently downloading the binary archive.",
 "Inline export retains original1MiB stream/16MiB file/64MiB selected/4MiB encoded caps. Over-cap exports fail explicitly after preserving full archive and member index.",
 "Whole actual current3777 image/object size, stack, execution and Torch comparisons await actual3777 execution."]
};
}
