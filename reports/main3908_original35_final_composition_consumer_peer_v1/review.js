async function reviewOriginal35FourSourceRepair(input,readBlobRaw){
"use strict";
const checks=[],reads=[],cache=new Map();
function need(value,label,detail){const row={label,passed:!!value};if(detail!==undefined)row.detail=detail;checks.push(row);if(!value)throw Error("independent Original35 source peer: "+label);}
const helperRows=await Promise.allSettled([input.identity,input.git_identity].map(p=>readBlobRaw(p.blob_sha)));
for(const x of helperRows)if(x.status!=="fulfilled")throw x.reason;
const U=new Function(helperRows[0].value)(),GB=new Function("return ("+helperRows[1].value+");")();
function id(raw){return{blob_sha:GB(raw,U),...U.identity(raw)};}
function pinOK(raw,p){const actual=id(raw);return actual.blob_sha===p.blob_sha&&actual.bytes===p.bytes&&actual.sha256===p.sha256;}
function render(v){return JSON.stringify(v,null,2)+"\n";}
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
function eq(a,b){return canonical(a)===canonical(b);}
for(let n=0;n<2;n++){const p=[input.identity,input.git_identity][n],raw=helperRows[n].value;need(typeof raw==="string"&&pinOK(raw,p),"whole immutable helper "+n);cache.set(p.blob_sha,raw);reads.push({role:n?"git_identity":"identity",...id(raw)});}
const fixed=input.complete_source_inputs;
need(new Set(fixed.map(p=>p.blob_sha)).size===fixed.length,"exact unique fixed SOURCE read list");
const settled=await Promise.allSettled(fixed.map(p=>readBlobRaw(p.blob_sha)));
for(let n=0;n<settled.length;n++){const r=settled[n],p=fixed[n];if(r.status!=="fulfilled")throw r.reason;need(typeof r.value==="string"&&pinOK(r.value,p),"complete fixed source "+p.blob_sha);cache.set(p.blob_sha,r.value);reads.push({role:p.role,...id(r.value)});}
function raw(sha){need(cache.has(sha),"explicitly read source exists "+sha);return cache.get(sha);}
function object(sha){return JSON.parse(raw(sha));}
const manifest=object(input.generator_manifest.blob_sha),authorReady=object(input.author_ready.blob_sha),authorRoster=object(input.author_roster.blob_sha);
need(manifest.schema==="heptatorch.original35.four-source-source-generators.v1"&&manifest.source_only===true,"fixed four-stage source-only manifest");
const T={encode:U.utf8},G={gitBlob(bytes){return GB(bytes,{utf8(value){return value===bytes?bytes:U.utf8(value);}});}};
const stages={},stageIdentities={};
for(const k of ["stage1","stage2","stage3"]){const s=manifest[k],p=JSON.parse(raw(s.input.blob_sha));const f=new Function(raw(s.program.blob_sha)+"\nreturn "+s.entry+";")();stages[k]=f(p,U,G,T);stageIdentities[k]=U.identity(render(stages[k]));need(eq(stageIdentities[k],manifest.expected_complete_outputs[k]),"entire source-generator output "+k);}
const input2=JSON.parse(raw(manifest.stage2.input.blob_sha));
need(eq(input2.pin_layer,stages.stage1),"stage2 consumes complete actual stage1");
const before4={};for(const [p,pin]of Object.entries(manifest.stage4.before))before4[p]={raw:raw(pin.blob_sha),pin};
const proofRaw=render(stages.stage2.proof);
need(proofRaw===raw(manifest.stage4.proof.blob_sha),"entire generated runtime alignment proof equals published source");
const in4={before:before4,source_rows:[...stages.stage1.complete_derivations,stages.stage2.coordinator,...stages.stage3.complete_derivations],proof:{raw:proofRaw,pin:manifest.stage4.proof}};
need(pinOK(render(in4),manifest.stage4.complete_reconstructed_input),"exact whole logical stage4 input reconstructed without aggregate GET");
stages.stage4=new Function(raw(manifest.stage4.program.blob_sha)+"\nreturn "+manifest.stage4.entry+";")()(in4,U,G,T);
stageIdentities.stage4=U.identity(render(stages.stage4));
need(eq(stageIdentities.stage4,manifest.expected_complete_outputs.stage4),"entire source-generator output stage4");
const rows=[...in4.source_rows,...stages.stage4.complete_derivations],byPath=Object.fromEntries(rows.map(r=>[r.path,r]));
need(rows.length===19&&new Set(rows.map(r=>r.path)).size===19,"nineteen exact existing source replacements");
const inv=[];
function verifyRow(row,label){
 const b=row.complete_before,a=row.complete_after;
 need(typeof b==="string"&&typeof a==="string"&&/^[\x00-\x7f]*$/.test(b+a),"complete ASCII source "+label);
 need(pinOK(b,row.before)&&pinOK(a,row.after),"whole independent before/after identities "+label);
 let f=b;
 for(let n=0;n<row.complete_edits.length;n++){const e=row.complete_edits[n],at=e.character_offset;
  need(Number.isSafeInteger(at)&&at===e.byte_offset&&at>=0&&e.before&&e.before!==e.after&&f.slice(at,at+e.before.length)===e.before&&f.indexOf(e.before)===at&&f.lastIndexOf(e.before)===at&&eq(U.identity(f),e.complete_input),"independent exact forward location "+label+"/"+n);
  f=f.slice(0,at)+e.after+f.slice(at+e.before.length);
  need(eq(U.identity(f),e.complete_output),"independent complete forward identity "+label+"/"+n);
 }
 need(f===a,"independent entire forward "+label);
 for(let n=row.complete_edits.length-1;n>=0;n--){const e=row.complete_edits[n],at=e.character_offset;need(f.slice(at,at+e.after.length)===e.after&&eq(U.identity(f),e.complete_output),"independent inverse input "+label+"/"+n);f=f.slice(0,at)+e.before+f.slice(at+e.after.length);need(eq(U.identity(f),e.complete_input),"independent inverse output "+label+"/"+n);}
 need(f===b,"independent whole beforeimage restored "+label);
 for(const e of row.complete_edits)f=f.slice(0,e.character_offset)+e.after+f.slice(e.character_offset+e.before.length);
 need(f===a,"independent second whole forward "+label);
 inv.push({path:row.path,label,before:row.before,after:row.after,edit_count:row.complete_edits.length,whole_forward:true,whole_reverse:true,whole_second_forward:true});
}
for(const r of rows){verifyRow(r,r.path);need(raw(r.before.blob_sha)===r.complete_before&&raw(r.after.blob_sha)===r.complete_after,"frozen current and parent source exactly match "+r.path);}
need(rows.reduce((n,r)=>n+r.complete_edits.length,0)===84,"all84 declared source edits closed");
need(stages.stage4.new_support_file.complete_raw===proofRaw&&pinOK(proofRaw,stages.stage4.new_support_file.pin),"twentieth new complete source proof");
const GEN="tools/current_runtime/main3908_generator131_v1/",Q="tools/current_runtime/main3908_original35_qualification_v1/",EX="tools/current_runtime/main3908_original35_execution_v1/",COORD="tests/main3908_original35_candidate_v1/coordinator-contract.json",HELP="tests/main3908_original35_candidate_v1/coordinator_generator.py";
const beforeSpec=JSON.parse(byPath[EX+"contract.json"].complete_before),spec=JSON.parse(byPath[EX+"contract.json"].complete_after),beforeCo=JSON.parse(byPath[COORD].complete_before),co=JSON.parse(byPath[COORD].complete_after),old402=JSON.parse(input2.original402.raw),gen=JSON.parse(byPath[GEN+"contract.json"].complete_after),oldGen=JSON.parse(byPath[GEN+"contract.json"].complete_before);
const paths=stages.stage1.changed_active402_paths;
need(paths.length===11&&eq(paths,stages.stage2.proof.changed_active402_paths),"exact eleven current402 changed members");
for(const [p,pin]of Object.entries(co.original_files))need(eq(pin,beforeCo.original_files[p])&&eq(pin,old402.original_files[p]),"all original lineage input identities preserved "+p);
const changedCurrent=[],changedHistorical=[];
for(const [p,pin]of Object.entries(co.package_files)){if(!eq(pin,beforeCo.package_files[p]))changedCurrent.push(p);if(!eq(pin,old402.package_files[p]))changedHistorical.push(p);need(eq(pin,spec.active402_package_inputs[p]),"current402 package input joins execution contract "+p);}
need(eq(changedCurrent.slice().sort(),paths.slice().sort())&&changedHistorical.length===15,"eleven current changes and fifteen historical differences");
need(Object.keys(co.original_files).length===285&&Object.keys(co.package_files).length===117&&co.complete_source_file_count===402,"strict original285 plus current117 census");
need(Object.values({...co.original_files,...co.package_files}).reduce((n,p)=>n+p.bytes,0)===co.complete_source_bytes&&co.complete_source_bytes===40008060,"entire current402 byte census");
need(eq(spec.fixed402_original_inputs,co.original_files)&&eq(spec.fixed402_parent_package_inputs,beforeSpec.fixed402_parent_package_inputs),"all historical402 and fixed285 manifests preserved");
const restore=JSON.parse(JSON.stringify(spec));restore.execution_sources=beforeSpec.execution_sources;restore.active402_package_inputs=beforeSpec.active402_package_inputs;restore.support_files=beforeSpec.support_files;delete restore.source_receipt_shape_repair;
need(eq(restore,beforeSpec),"whole execution contract inverse changes only allowed source pins and explicit proof");
for(const [p,pin]of Object.entries(spec.execution_sources)){const row=byPath[EX+p];if(row)need(eq(pin,row.after),"whole execution Python pin "+p);else need(eq(pin,beforeSpec.execution_sources[p]),"unchanged execution dependency "+p);}
const genRestore=JSON.parse(JSON.stringify(gen));for(const name of ["common.py","preparation.py","preparation_readback.py","bridge.py","source.py","run.py","check_source.py"]){need(eq(gen.package_inputs[name],byPath[GEN+name].after),"Generator package pin "+name);genRestore.package_inputs[name]=oldGen.package_inputs[name];}
need(eq(genRestore,oldGen),"entire Generator contract preserves original actual receipt and every numerical/resource limit");
const activation=object(input.original_activation.blob_sha),partial=object(input.original_partial.blob_sha);
need(eq(spec.actual_source_activation,beforeSpec.actual_source_activation)&&eq(spec.source_compatibility_layer,beforeSpec.source_compatibility_layer),"unchanged historical three-file activation and partial four-file proof pins");
need(activation.complete_derivations.length===3&&partial.complete_derivations.length===4,"three plus four original derivation populations");
for(const r of activation.complete_derivations)verifyRow(r,"historical-three/"+r.path);
for(const r of partial.complete_derivations)verifyRow(r,"historical-partial/"+r.path);
const partialCo=partial.complete_derivations.find(r=>r.path===COORD),actCo=activation.complete_derivations.find(r=>r.path===COORD),actGen=activation.complete_derivations.find(r=>r.path===GEN+"contract.json");
need(partialCo.complete_before===actCo.complete_after&&partialCo.complete_after===byPath[COORD].complete_before,"exact complete coordinator three-to-partial-to-repair order");
need(actGen.complete_after===byPath[GEN+"contract.json"].complete_before,"historical activated Generator is exact repaired beforeimage");
const core=byPath[GEN+"common.py"],edit=core.complete_edits[0],composition=object(input.composition.blob_sha),savedResult=object(input.saved_result.blob_sha),savedCheck=object(input.saved_check.blob_sha);
need(core.complete_edits.length===1&&edit.byte_offset===13342,"single exact original common consumer block");
const conjunction='    need(identity(sources["owners"]) == spec["Owner_source"]\n         and identity(sources["probe"]) == spec["original_probe"]\n         and identity(sources["joint"]) == result["joint_source"]\n         == check["joint_source"] == plan["joint_source"], "fixed complete original source identities")\n';
need(edit.before.endsWith(conjunction)&&edit.after.includes(conjunction),"entire original owners/probe/joint conjunction retained verbatim");
need(core.complete_before.includes("import re\n")&&core.complete_after.includes("import re\n"),"actual consumer re module already present");
need(composition.schema==="heptatorch.main3908.generator-probe64.composition.v1"&&composition.source_only===true&&composition.native_qualification==="HOLD"&&eq(Object.keys(composition.complete_sources).sort(),["frozen_probe","joint","owners","probe"]),"real final producer has exact four sources and SOURCE/HOLD");
for(const [role,declared]of Object.entries(composition.complete_sources)){need(eq(Object.keys(declared).sort(),["complete_text","identity"])&&eq(U.identity(declared.complete_text),declared.identity),"entire saved source role "+role);}
need(eq(composition.complete_sources.owners.identity,gen.Owner_source)&&eq(composition.complete_sources.probe.identity,gen.original_probe)&&eq(composition.complete_sources.joint.identity,savedResult.joint_source)&&eq(savedResult.joint_source,savedCheck.joint_source),"actual original identity conjunction joins saved complete reports");
need(eq(savedResult.complete_reports["composition.json"],U.identity(raw(input.composition.blob_sha)))&&eq(savedResult.complete_reports["source-check.json"],U.identity(raw(input.saved_check.blob_sha))),"saved result binds both complete producer reports");
const frozen=composition.complete_sources.frozen_probe.complete_text,probe=composition.complete_sources.probe.complete_text;
need(eq(U.identity(frozen),{bytes:gen.original_generator.frozen_probe.bytes,sha256:gen.original_generator.frozen_probe.sha256}),"independent frozen source pin");
const hits=[...frozen.matchAll(/(?<![A-Za-z_0-9])putw(?![A-Za-z_0-9])/g)];
need(hits.length===4&&frozen.split("putw").length-1===4&&!frozen.includes("cg_putw"),"exact four identifier sites and no prior replacement");
const edits=hits.map((m,i)=>({before_start:m.index,before_end:m.index+4,after_start:m.index+3*i,after_end:m.index+3*i+7,before:"putw",after:"cg_putw"}));
need(eq(edits,composition.original_four_probe_name_edits)&&frozen.replaceAll("putw","cg_putw")===probe&&probe.replaceAll("cg_putw","putw")===frozen,"all four coordinates and both full original source inverses");
const producer=raw(input.producer.blob_sha);
for(const fragment of ['ledger["complete_sources"]["frozen_probe"] = {','ledger["original_four_probe_name_edits"] = rename_edits','C.write(output / "composition.json", ledger)','probe.replace(new, old) == frozen','shift += len(new) - len(old)'])need(producer.includes(fragment),"actual producer source includes "+fragment);
function functions(source){const ms=[...source.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)];return Object.fromEntries(ms.map((m,n)=>[m[1],source.slice(m.index,n+1<ms.length?ms[n+1].index:source.length)]));}
const allowed={};
allowed[GEN+"common.py"]=["actual_source_gate"];allowed[EX+"source_receipts.py"]=["admit_Generator64"];allowed[EX+"activation.py"]=["final_composition_consumer_alignment","partial_source_alignment","activate","Generator_composition_controls"];allowed[EX+"check_source.py"]=["check"];allowed[EX+"run.py"]=["receipts"];
const kept=[];
for(const r of rows.filter(r=>r.path.endsWith(".py"))){const a=functions(r.complete_before),b=functions(r.complete_after),permitted=allowed[r.path]||[];for(const [name,body]of Object.entries(a)){if(!permitted.includes(name)){need(body===b[name],"unchanged complete original top-level source region "+r.path+"::"+name);kept.push({path:r.path,name,identity:U.identity(body)});}}for(const name of Object.keys(b))if(!Object.hasOwn(a,name))need(permitted.includes(name),"only declared new definition "+r.path+"::"+name);}
const privateOld=JSON.parse(byPath[Q+"generator-run-edits.json"].complete_before),privateNew=JSON.parse(byPath[Q+"generator-run-edits.json"].complete_after);
need(privateOld.complete_edits.length===4&&privateNew.complete_edits.length===4,"all four original private interpreter edits remain");
let privateRaw=byPath[GEN+"run.py"].complete_after;
for(let n=0;n<4;n++){const a=privateOld.complete_edits[n],b=privateNew.complete_edits[n];need(a.before===b.before&&a.after===b.after&&a.label===b.label,"private run exact original edit body "+n);need(eq(U.identity(privateRaw),b.complete_input),"private run new complete intermediate input "+n);const at=privateRaw.indexOf(b.before);need(at>=0&&privateRaw.lastIndexOf(b.before)===at&&eq(b.original_character_offsets,[at]),"private run unique actual coordinate "+n);privateRaw=privateRaw.slice(0,at)+b.after+privateRaw.slice(at+b.before.length);need(eq(U.identity(privateRaw),b.complete_output),"private run entire intermediate after "+n);}
need(privateRaw===byPath[Q+"generator-run.py"].complete_after,"complete private run controller remains the original four-edit transform");
const helper=byPath[HELP].complete_after;
for(const fragment of ['expected, python, flags = PRIVATE_RUN, self.torch_python, ["-B"]','expected, python, flags, extra = RUN, Path(sys.executable), ["-I", "-S", "-B"], []','CONTROLLER_TIMEOUT_SECONDS = {"qualify": 600, "custody": 600}','and self.preparation_proof["original11_compiles_claimed"] == 0','and self.preparation_proof["original71_processes_claimed"] == 0','and self.preparation_proof["actual_preparation_processes"] == 9','and counts["cases"] == 131 and counts["entry_tool_and_probe_processes"] == 71'])need(helper.includes(fragment),"exact preserved interpreter/process boundary "+fragment);
const a=byPath[EX+"activation.py"].complete_after,c=byPath[EX+"check_source.py"].complete_after,r=byPath[EX+"run.py"].complete_after,common=raw(input.execution_common.blob_sha),checker=raw(input.complete_checker.blob_sha);
for(const fragment of ['nodes = function.body[positions[0]:positions[0] + len(target)]','code = compile(ast.Module(body=nodes, type_ignores=[]),','for member in ("composition.json", "result.json", "source-check.json"):','projected_plan = {"joint_source":copy.deepcopy(result["joint_source"])}','"full_plan_admission_replaced":False','"native_executed":False,"Torch_executed":False,"numerical_qualification_granted":False'])need(a.includes(fragment),"real future CPython boundary is scoped "+fragment);
const controlBody=functions(a).Generator_composition_controls;
const labels=[...controlBody.matchAll(/^\s+reject\("([^"]+)", changed\)$/gm)].map(m=>m[1]);
need(labels.length===12&&new Set(labels).size===12,"twelve exact concrete negative SOURCE controls are present");
need(controlBody.includes('evaluate(old_code, copy.deepcopy(composition))')&&controlBody.includes('sources = evaluate(code, copy.deepcopy(composition))'),"old exact three-source rejection and new complete four-source acceptance retained");
for(const fragment of ['composition_boundary = modules["activation.py"].Generator_composition_controls(','"actual_Generator_source_control_executed":False','"complete_Generator_composition_controls":composition_boundary','sys.addaudithook(audit)'])need(c.includes(fragment),"actual check_source callable/scoping "+fragment);
for(const fragment of ['and source["complete_Generator_composition_controls"]["negative_control_count"] == 12','and source["complete_Generator_composition_controls"]["actual_consumer_identity"] ==','second = R.admit_Generator64(','first = R.admit_original402('])need(r.includes(fragment),"mandatory full receipts gate "+fragment);
const fresh=functions(a).admit_fresh_active402;
for(const fragment of ['"status"] == "PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY"','custody["complete_file_count"] == 402','custody["original_file_count"] == 285','custody["current_package_file_count"] == 117','set(compiled) == {name for name in expected if name.endswith(".py")}','"original402_report_reused_as_active":False','"native_or_numeric_qualified":False'])need(fresh.includes(fragment),"unchanged actual fresh402 requirement "+fragment);
need(common.includes('sys.version_info[:2] == (3, 12)')&&common.includes('sys.flags.no_site and sys.flags.dont_write_bytecode')&&common.includes('before.st_nlink == 1'),"unchanged isolated source runtime and physical custody");
need(checker.includes('report["complete_source_custody"] = package.bind_all(repository, inputs, args.contract_sha256)')&&checker.includes('code = compile(raw, str(repository / path), "exec", dont_inherit=True, optimize=0)')&&checker.includes('"preparation9_is_not_original11_or_original71": True'),"complete original checker really compiles final manifest and separates preparations");
function workflowMap(source){const m=source.match(/\n          pins = (\{[\s\S]*?\n          \})\n/);if(!m)throw Error("literal pins missing");return JSON.parse(m[1].split("\n").map((s,n)=>n?s.slice(10):s).join("\n"));}
const nativePath=".github/workflows/hia-main3908-original35-native.yml",sourcePath=".github/workflows/hia-main3908-original35-complete-source-preflight.yml",wf=byPath[nativePath],wf0=workflowMap(wf.complete_before),wf1=workflowMap(wf.complete_after);
need(Object.keys(wf0).length===509&&Object.keys(wf1).length===510,"strict509-to510 full workflow input map");
for(const [p,pin]of Object.entries(wf1)){const rr=byPath[p];const expected=rr?{bytes:rr.after.bytes,sha256:rr.after.sha256}:p===stages.stage4.new_support_file.path?{bytes:manifest.stage4.proof.bytes,sha256:manifest.stage4.proof.sha256}:wf0[p];need(eq(pin,expected),"whole workflow input edge "+p);}
need(Object.values(wf1).reduce((n,p)=>n+p.bytes,0)===85787987,"all510 fixed workflow bytes independently summed");
const steps=s=>[...s.matchAll(/^      -(?: name: ([^\n]+)|\s*)$/gm)].map(m=>m[1]||"<split>");
need(eq(steps(wf.complete_before),steps(wf.complete_after))&&steps(wf.complete_after).length===18,"all18 actual native workflow steps unchanged");
const sourceWf=byPath[sourcePath];need(eq(steps(sourceWf.complete_before),steps(sourceWf.complete_after))&&steps(sourceWf.complete_after).length===4,"all4 complete-source workflow steps unchanged");
need(wf.complete_after.includes("timeout-minutes: 360")&&sourceWf.complete_after.includes("timeout-minutes: 15"),"all original workflow deadlines unchanged");
const cli=[...wf.complete_after.matchAll(/--contract-sha256 ([0-9a-f]{64})/g)].map(m=>m[1]);need(cli.filter(s=>s===byPath[EX+"contract.json"].after.sha256).length===12&&!cli.includes(byPath[EX+"contract.json"].before.sha256),"all12 actual phase CLI contract bindings current");
for(const [key,value]of Object.entries({original_groups:35,original_comparisons:16365,separate_F64_view_comparisons:1124,separate_F64_view_sessions:1175,Generator_preparation_process_obligations:9,Generator_original_compile_obligations:11,Generator_original_process_obligations:71,Generator_original_comparison_obligations:131,candidate_units:64,candidate_calls:43583,candidate_actual_relocations:32732,Generator_joint_source_calls:43591,Generator_joint_external_calls:32739,strict_global_relocation_limit:32768}))need(spec[key]===value,"preserved original fixed obligation "+key);
need(eq(spec.original_group_order,beforeSpec.original_group_order)&&spec.original_group_order.length===35,"original35 complete suite order unchanged");
need(eq(spec.Generator_original_native_limits,beforeSpec.Generator_original_native_limits)&&eq(spec.Generator_original_process_limits,beforeSpec.Generator_original_process_limits)&&eq(spec.Generator_original_packing_limits,beforeSpec.Generator_original_packing_limits),"entire original native/process/packing limits unchanged");
need(spec.numerical_qualification===beforeSpec.numerical_qualification&&spec.full_project_status===beforeSpec.full_project_status&&spec.original_numeric_or_resource_predicates_modified===false,"SOURCE repair grants no numerical or full qualification");
return {schema:"heptatorch.original35.final-composition-independent-peer.v1",status:"PASS_COMPLETE20_SOURCE_INTERFACES_AND_WHOLE_INVERSES_ONLY",complete_checks:checks,check_count:checks.length,complete_read_roster:reads,complete_source_read_count:reads.length,complete_source_read_bytes:reads.reduce((n,p)=>n+p.bytes,0),complete_stage_output_identities:stageIdentities,complete_current_derivation_and_historical_inverse_rows:inv,complete_unchanged_top_level_source_regions:kept,actual_source_roles:Object.keys(composition.complete_sources).sort(),complete_frozen_source_edits:edits,complete_future_CPython_control_labels:labels,production_file_count:20,changed_current402_inputs:paths,unchanged_current402_inputs:391,unchanged_historical402_inputs:387,complete_fixed_input_count:510,complete_fixed_input_bytes:85787987,complete_current402_source_bytes:40008060,native_workflow_steps:steps(wf.complete_after),source_workflow_steps:steps(sourceWf.complete_after),original_failure_preserved:true,source_only:true,CPython_executed:false,native_executed:false,Torch_executed:false,original_job_log_read:false,actual_payload_read:false,archive_decoded:false,START_created:false,refs_written:false,actual_complete_source_preflight_required:true,original35_numerical_qualification:false,full_project_qualification:false};
}