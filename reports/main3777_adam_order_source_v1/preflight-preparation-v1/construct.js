function assembleMain3777AdamOrderPreflight(input,U) {
"use strict";
const checks=[],transactions=[];
function need(v,label){if(!v)throw Error("Adam preflight construction: "+label);checks.push({label,passed:true});}
function id(raw){need(typeof raw==="string","complete string input");return U.identity(raw);}
function pin(raw,expected,label){need(expected&&JSON.stringify(id(raw))===JSON.stringify({bytes:expected.bytes,sha256:expected.sha256}),"whole pinned source "+label);}
const copy=v=>JSON.parse(JSON.stringify(v)),json=v=>JSON.stringify(v,null,2)+"\n";
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const same=(a,b)=>equal(canonical(a),canonical(b));
need(input.schema==="heptatorch.main3777-adam-order.preflight-construction-input.v1","exact complete construction schema");
pin(input.complete_root_ready,{bytes:33070,sha256:"e86f43cc03903a3b0d18b636a4d0b272db72cdc1338134f9dc7d92301cb6e845"},"fixed source ready");
pin(input.complete_root_roster,{bytes:23970,sha256:"1649977f13b18c4d58521bd5585896c33c14560e2245ae554cf2c3a6c9a905c8"},"fixed87 source publication roster");
pin(input.complete_source_contract,{bytes:78962,sha256:"28d398cd68f14fd7072acc6cd6cd5a0787746084f51038ce7293c7fa1ed22d54"},"immutable source contract");
pin(input.complete_parent_verify,{bytes:15630,sha256:"db393d933c7825bb74be9dc41d452ef7d20ce7c3d2dc1e79b38bb48017974413"},"unchanged original preflight receiver");
pin(input.complete_parent_input_pins,{bytes:21528,sha256:"43740bbbbb34274ff0f21b69cac201f21a36c2099a6f7b131257708b71284d59"},"unchanged original99 input contract");
pin(input.complete_parent_workflow,{bytes:15262,sha256:"3818aba7bd580e75285a10e8aaa96ca21272e388cd76ad6f95005d0c012e4301"},"original nine-step source workflow");
pin(input.complete_parent_prepare,{bytes:18924,sha256:"38f8b7cd3323f17aa2b563ae6b02d479c74256076b29b13f7ee4aa75130e1e7c"},"unchanged ancestor producer");
pin(input.complete_parent_builder,{bytes:18770,sha256:"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"},"unchanged original independent builder");
pin(input.complete_parent_partition,{bytes:12459,sha256:"eb568252fcb70e1115cc465798664fa852741ca69d83fa8bf9cedd1f0996fb57"},"unchanged original partition source");
pin(input.complete_parent_lock,{bytes:27255,sha256:"171e4ed0ff5b2995ac8d07f2ea987d8ddde135ccf42138c7275d8182fd99ff94"},"unchanged original parent source lock");
pin(input.complete_original_report_writer,{bytes:14029,sha256:"d2748b333d63187b1ac7910e2e2b54f9dc21cd356dc3853091fe961779aad320"},"original complete report writer");
const ready=JSON.parse(input.complete_root_ready),rootRoster=JSON.parse(input.complete_root_roster);
const C=JSON.parse(input.complete_source_contract),P=JSON.parse(input.complete_parent_input_pins),L=JSON.parse(input.complete_parent_lock);
const ns="tools/current_runtime/main3777_adam_order_source_v1",parentNS="tools/current_runtime/main3777_streamed_linker_source_v1";
const wfPath=".github/workflows/hia-main3777-adam-order-source-preflight.yml";
need(input.source_publication==="76019302fd5c021ad9395f123f3c1c5b4d6cddad"&&input.workflow_path===wfPath,"exact independent publication and workflow");
need(ready.namespace===C.namespace&&C.namespace===ns&&ready.complete_publication_roster.length===84,"all83 immutable source files and whole source report");
need(rootRoster.complete_files.length===86,"complete fixed86 listed publication files plus immutable roster itself");
const sourceRows=ready.complete_publication_roster;
const byPath=Object.fromEntries(rootRoster.complete_files.map(r=>[r.path,r]));
for(const row of sourceRows)need(byPath[row.path]&&same(byPath[row.path],row),"entire published input row "+row.path);
need(C.source.bytes===12195074&&C.source.sha256==="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"
 &&C.parent_source.bytes===12194906&&C.parent_source.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42","whole fixed parent and successor");
pin(input.complete_source_index,sourceRows.find(r=>r.path===ns+"/source-index.json"),"current source index");
pin(input.complete_source_manifest,sourceRows.find(r=>r.path===ns+"/manifest.json"),"current manifest");
pin(input.complete_root_composer,sourceRows.find(r=>r.path===ns+"/compose.js"),"root complete literal composition");
need(Object.keys(input.complete_patch_files).length===9,"all nine complete original patch files");
for(const row of C.original_patch_inputs)pin(input.complete_patch_files[row.path.split("/patch/")[1]],{bytes:row.bytes,sha256:row.sha256},"unchanged original patch "+row.path);
need(same(P.source,C.parent_source)&&same(P.Owner_source,C.Owner_source)&&Object.keys(P.inputs).length===99,"all original ancestor source inputs");
need(same(P.limits,{single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216}),"entire original source report bounds");
need(same(C.original_builder_limits,L.original_builder_limits)&&same(C.original_packing_limits,L.original_packing_limits),"all original compiler/packing budgets");
const inputs=copy(P.inputs);
const originalInputPath="tools/current_runtime/main3777_source_preflight_v1/input-pins.json";
need(!Object.hasOwn(inputs,originalInputPath),"separate original pin manifest");
inputs[originalInputPath]=id(input.complete_parent_input_pins);
for(const row of sourceRows){need(!Object.hasOwn(inputs,row.path),"new immutable source path "+row.path);inputs[row.path]={bytes:row.bytes,sha256:row.sha256};}
need(!Object.hasOwn(inputs,ns+"/prepare.py"),"new producer path separate from fixed source package");
inputs[ns+"/prepare.py"]=id(input.complete_prepare);
const sortedInputs=Object.fromEntries(Object.keys(inputs).sort().map(k=>[k,inputs[k]]));
const inputCount=Object.keys(sortedInputs).length,inputBytes=Object.values(sortedInputs).reduce((s,r)=>s+r.bytes,0);
const pythonCount=Object.keys(sortedInputs).filter(n=>n.endsWith(".py")).length;
need(inputCount===185&&pythonCount===9,"complete185 fixed inputs and nine Python inputs");
const inputContract={
 schema:"heptatorch.main3777-adam-order.python-source-preflight-inputs.v1",
 source_publication:input.source_publication,source_namespace:ns,parent_namespace:parentNS,
 parent_source_publication:C.baseline_source_publication,repository:P.repository,branch:P.branch,workflow_path:wfPath,
 source:C.source,parent_source:C.parent_source,Owner_source:C.Owner_source,
 source_contract:{path:ns+"/source-contract.json",identity:id(input.complete_source_contract)},
 original_input_manifest:{path:originalInputPath,identity:id(input.complete_parent_input_pins)},
 changed_functions:C.changed_functions,unchanged_functions:3775,
 expected:{functions:3777,blocks:40065,instructions:171458,units:63,global_exports:3788,
   complete_source_call_sites:42252,predicted_external_source_call_sites:38028,unchanged_units:62,changed_units:1,
   original_patch_controls:4,original_ancestor_inputs:99},
 original_builder_limits:copy(C.original_builder_limits),original_packing_limits:copy(C.original_packing_limits),
 input_count:inputCount,input_bytes:inputBytes,Python_source_count:pythonCount,inputs:sortedInputs,
 limits:copy(P.limits),old_strict_global_prediction_accepted:false,actual_new_native_image:null,
 scope:"Execute the original3777 ancestor prepare and the unchanged historical nine-file patch checker/four controls; compose exactly two complete current bodies; check every current function, ABI, SSA slot, call/DAG, all63 fixed units and the original check-only builder. The original common3700 patch contract remains historical and immutable; its complete3700 gate is not claimed. New native, Torch/Adam16 and whole-runtime qualification remain HOLD."
};
const contractRaw=json(inputContract),contractId=id(contractRaw);
let verify=input.complete_parent_verify;
const verifyEdits=[];
function replace(label,a,b,count=1){
 const actual=verify.split(a).length-1;need(actual===count,"exact old source occurrence "+label);
 const before=verify,positions=[];let cursor=0,index;
 while((index=verify.indexOf(a,cursor))>=0){positions.push(index);cursor=index+a.length;}
 verify=verify.split(a).join(b);
 verifyEdits.push({label,before:a,after:b,count,offsets:positions,before_identity:id(before),after_identity:id(verify)});
}
replace("description",'"""Run and preserve complete source-only main3777 preflight custody and reports."""','"""Run and preserve complete source-only main3777 Adam-order preflight custody and reports."""');
replace("fixed new execution input manifest",'MANIFEST_PIN = {"bytes":21528,"sha256":"43740bbbbb34274ff0f21b69cac201f21a36c2099a6f7b131257708b71284d59"}','MANIFEST_PIN = '+JSON.stringify(contractId));
replace("new execution manifest path",'MANIFEST_PATH = "tools/current_runtime/main3777_source_preflight_v1/input-pins.json"','MANIFEST_PATH = "'+ns+'/preflight-inputs.json"');
replace("new source namespace",'SOURCE_NS = "'+parentNS+'"','SOURCE_NS = "'+ns+'"');
const reportNames=[
"input-custody-before.json","ancestor/composition.json","ancestor/composition.json.parts.json",
"ancestor/source-admission.json","ancestor/source-admission.json.parts.json","focused-patch.json",
"source/composition.json","source/composition.json.parts.json","source/source-admission.json",
"source/source-admission.json.parts.json","source/partition.json","source/partition.json.parts.json",
"source/manifest.json","source/facts.json","source/reference-composition.json","source/failure.json",
"independent/build.json","independent/manifest.json","input-custody-after.json","result.json","workflow-context.json"];
const reportStart=verify.indexOf("REPORT_NAMES = ("),reportEnd=verify.indexOf("\n\n\ndef need",reportStart);
need(reportStart>=0&&reportEnd>reportStart,"entire original fixed report roster");
replace("complete new and original reports plus all bounded part indexes",verify.slice(reportStart,reportEnd),"REPORT_NAMES = (\n"+reportNames.map(n=>"    "+JSON.stringify(n)+",").join("\n")+"\n)");
replace("error namespace","main3777 source preflight: ","main3777 Adam order source preflight: ");
const oldExtent='    need(len(rows) == 99 and sum(row["identity"]["bytes"] for row in rows.values()) == 52262375,\n         "exact complete input extent")\n';
const newExtent='    need(len(rows) == manifest["input_count"] == 185\n         and sum(row["identity"]["bytes"] for row in rows.values()) == manifest["input_bytes"]\n         and sum(name.endswith(".py") for name in rows) == manifest["Python_source_count"] == 9,\n         "exact complete successor and original input extent")\n    original_raw, _ = read(workspace / manifest["original_input_manifest"]["path"])\n    need(identity(original_raw) == manifest["original_input_manifest"]["identity"],\n         "entire immutable original99 input manifest")\n    original = decode(original_raw)\n    need(len(original["inputs"]) == 99\n         and sum(row["bytes"] for row in original["inputs"].values()) == 52262375\n         and all(manifest["inputs"].get(name) == row for name, row in original["inputs"].items()),\n         "all99 original inputs and exact bytes preserved")\n';
replace("all185 inputs preserve every original99 row",oldExtent,newExtent);
replace("actual compiled Python population","Python_sources_compiled=7","Python_sources_compiled=manifest[\"Python_source_count\"]");
replace("actual complete fixed input byte extent","input_bytes=52262375","input_bytes=manifest[\"input_bytes\"]");
replace("new fixed output root","hia-main3777-source-preflight","hia-main3777-adam-order-source-preflight");
replace("explicit CPython implementation",'need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated','need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12) and sys.flags.isolated');
const schemaCount=verify.split("heptatorch.main3777.source-preflight.").length-1;
replace("independent source-preflight report schemas","heptatorch.main3777.source-preflight.","heptatorch.main3777-adam-order.source-preflight.",schemaCount);
const statusCount=verify.split("MAIN3777_SOURCE_PREFLIGHT").length-1;
replace("independent source-preflight export statuses","MAIN3777_SOURCE_PREFLIGHT","MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT",statusCount);
const inputStatusCount=verify.split("MAIN3777_PREFLIGHT").length-1;
replace("independent source input status","MAIN3777_PREFLIGHT","MAIN3777_ADAM_ORDER_PREFLIGHT",inputStatusCount);
const oldContext='         and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]) is not None,\n         "exact repository branch and current commit context")';
const newContext='         and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]) is not None\n         and os.environ["GITHUB_JOB"] == "source_preflight"\n         and os.environ["GITHUB_WORKFLOW_REF"] == manifest["repository"] + "/" + manifest["workflow_path"]\n             + "@refs/heads/" + manifest["branch"],\n         "exact repository branch workflow and current commit context")';
replace("exact independent workflow context",oldContext,newContext);
const oldAfter=verify.slice(verify.indexOf("def after("),verify.indexOf("\n\ndef export("));
replace("complete new actual report/interface/whole-unit validation",oldAfter,input.complete_after.trimEnd()+"\n");
let inverse=verify;
for(const e of [...verifyEdits].reverse()){
 need(inverse.split(e.after).length-1===e.count,"global inverse occurrence "+e.label);
 inverse=inverse.split(e.after).join(e.before);
 need(same(id(inverse),e.before_identity),"complete global inverse "+e.label);
}
need(inverse===input.complete_parent_verify,"entire original verifier global inverse");
inverse=verify;
for(const e of [...verifyEdits].reverse()){
 const delta=e.after.length-e.before.length;
 for(let j=e.offsets.length-1;j>=0;j--){const pos=e.offsets[j]+j*delta;need(inverse.slice(pos,pos+e.after.length)===e.after,"coordinate inverse "+e.label+"/"+j);inverse=inverse.slice(0,pos)+e.before+inverse.slice(pos+e.after.length);}
 need(same(id(inverse),e.before_identity),"complete coordinate inverse identity "+e.label);
}
need(inverse===input.complete_parent_verify,"entire original verifier coordinate inverse");
transactions.push({path:ns+"/preflight.py",complete_before:input.complete_parent_verify,complete_after:verify,edits:verifyEdits,global_inverse:true,coordinate_inverse:true});
const wf=JSON.parse(input.complete_parent_workflow),oldWF=copy(wf),job=wf.jobs.source_preflight,steps=job.steps;
need(steps.length===9&&job["timeout-minutes"]===30&&same(wf.permissions,{contents:"read"}),"entire original nine-step source workflow limits");
const rootOut="hia-main3777-adam-order-source-preflight",newVerify=ns+"/preflight.py",newPins=ns+"/preflight-inputs.json";
wf.name="HIA main3777 Adam order complete CPython source preflight";
wf.on.push.paths=[ns+"/**",wfPath];
steps[0].name="Checkout exact Adam successor and all185 complete fixed source inputs";
steps[0].with["sparse-checkout"]=[...Object.keys(sortedInputs),newVerify,newPins,ns+"/PREFLIGHT.md"].sort().map(p=>"/"+p).join("\n");
steps[1].name="Verify complete new controller and every original and successor source input";
const bootstrap=steps[1].run;
const match=bootstrap.match(/^expected = (.*)$/m);need(!!match,"complete original bootstrap pin dictionary");
const bootstrapPins={[newVerify]:id(verify),[newPins]:contractId};
steps[1].run=bootstrap.replace(match[0],"expected = "+JSON.stringify(bootstrapPins))
 .replaceAll("tools/current_runtime/main3777_source_preflight_v1/verify.py",newVerify)
 .replaceAll("hia-main3777-source-preflight",rootOut)
 .replaceAll("PASS_COMPLETE_MAIN3777_PREFLIGHT_CONTROLLER_PINS","PASS_COMPLETE_MAIN3777_ADAM_ORDER_PREFLIGHT_CONTROLLER_PINS");
steps[2].name="Execute the unchanged original3777 two-parent source producer";
steps[2].run=steps[2].run.replaceAll("hia-main3777-source-preflight/source",rootOut+"/ancestor");
steps[3].name="Run original four patch controls then compose and check every current source function";
steps[3].run='set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B '+ns+'/patch/check_source.py --package "'+ns+'/patch" --output "$RUNNER_TEMP/'+rootOut+'/focused-patch.json"\npython3.12 -I -S -B '+ns+'/prepare.py --producer-root "$GITHUB_WORKSPACE" --ancestor-output "$RUNNER_TEMP/'+rootOut+'/ancestor" --focused-patch-report "$RUNNER_TEMP/'+rootOut+'/focused-patch.json" --output "$RUNNER_TEMP/'+rootOut+'/source"\n';
steps[4].name="Execute unchanged original independent63-unit builder with check-only";
steps[4].run=steps[4].run.replaceAll("hia-main3777-source-preflight",rootOut).replaceAll(rootOut+"/partition",rootOut+"/source");
steps[5].name="Verify all complete current reports two-body inverses63 units and unchanged input custody";
steps[5].run=steps[5].run.replaceAll("tools/current_runtime/main3777_source_preflight_v1/verify.py",newVerify).replaceAll("hia-main3777-source-preflight",rootOut);
steps[6].name="Export all complete original and successor source reports and failures";
steps[6].run=steps[6].run.replaceAll("tools/current_runtime/main3777_source_preflight_v1/verify.py",newVerify).replaceAll("hia-main3777-source-preflight",rootOut);
steps[7].with.name=steps[7].with.name.replace("main3777-source-preflight","main3777-adam-order-source-preflight");
steps[7].with.path=steps[7].with.path.replace("hia-main3777-source-preflight",rootOut);
steps[8].run=steps[8].run.replaceAll("COMPLETE_MAIN3777_SOURCE_PREFLIGHT_ARTIFACT","COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT_ARTIFACT");
const workflowRaw=json(wf),workflowChanges=[];
function diff(a,b,path){
 if(same(a,b))return;
 if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length){for(let i=0;i<a.length;i++)diff(a[i],b[i],path.concat(i));return;}
 if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)&&same(Object.keys(a).sort(),Object.keys(b).sort())){for(const k of Object.keys(a))diff(a[k],b[k],path.concat(k));return;}
 workflowChanges.push({path,before:a,after:b});
}
diff(oldWF,wf,[]);
function set(root,path,value){let o=root;for(const k of path.slice(0,-1))o=o[k];o[path[path.length-1]]=copy(value);}
const forward=copy(oldWF),back=copy(wf);for(const e of workflowChanges)set(forward,e.path,e.after);for(const e of [...workflowChanges].reverse())set(back,e.path,e.before);
need(same(forward,wf)&&same(back,oldWF),"all complete workflow objects and full inverse");
need(job["runs-on"]==="ubuntu-24.04"&&job["timeout-minutes"]===30&&steps.length===9&&same(wf.permissions,oldWF.permissions),"original runner, timeout, step population and permissions");
need(steps[7].if===oldWF.jobs.source_preflight.steps[7].if&&steps[6].if===oldWF.jobs.source_preflight.steps[6].if
 &&steps[8].if===oldWF.jobs.source_preflight.steps[8].if&&same(steps[8].env,oldWF.jobs.source_preflight.steps[8].env),"all original always custody and artifact interfaces");
need(steps[0].uses===oldWF.jobs.source_preflight.steps[0].uses&&steps[7].uses===oldWF.jobs.source_preflight.steps[7].uses,"unchanged exact checkout and archive action commits");
need(!workflowRaw.includes("--compiler")&&!workflowRaw.includes("--linker")&&!workflowRaw.includes("workflow_run"),"only source preflight; no native or chained workflow");
transactions.push({path:wfPath,complete_before:input.complete_parent_workflow,complete_after:workflowRaw,edits:workflowChanges,complete_object_forward:true,complete_object_inverse:true});
const readme=[
"# Fixed main3777 Adam/AMSGrad source preflight","",
"This entry checks the complete published 12,195,074-byte successor, SHA-256 "+C.source.sha256+". It keeps the existing source-contract.json, all nine historical patch files, the original parent prepare/builder/partition sources, and both support modules unchanged.","",
"## Actual CPython sequence","",
"1. Admit every one of the original99 fixed inputs and the complete successor inputs. Compile all nine fixed Python inputs under CPython3.12 -I -S -B with assertions. Preserve complete before/after physical file identities.",
"2. Execute the unchanged original main3777 prepare.py CLI from the same checkout. This fully reconstructs and checks the original two-parent source before the new producer receives it.",
"3. Execute the unchanged nine-file patch/check_source.py CLI, including its four original rejection controls. Its common3700 parent and unfinished whole-common3700 qualification remain historical facts, not the current execution target.",
"4. Execute prepare.py. Replace exactly two complete original bodies, prove global and coordinate inverses for both the full runtime and unit38, compare all five published source parts, all3777 function ABIs and order, all3775 unchanged bodies, every original structure/2047-SSA/call/DAG check, complete normalized facts, and every one of63 full units.",
"5. Execute the unchanged original build_portable.py CLI with --check-only. It must start no compiler/linker child and must check all complete core bodies, declarations, imports, exports, module DAG and original limits.",
"6. Verify all complete reports, report part indexes, source outputs, units and input custody. Export bounded chunks and always preserve the complete output tree, including any real failure.","",
"## Preserved scope and limits","",
"Exactly one unit changes: main_saved6_3777_v1_38, 219,934 bytes,65 functions,203 signatures,702 blocks,3,090 instructions. All other62 units and the original26,483-byte Owner remain byte-identical. No function is cloned, deleted or reordered. The original61 core groups and two support modules remain fixed.","",
"The actual source prediction becomes42,252 total calls and38,028 cross-unit calls. The unchanged old strict32768 global prediction is still refused. This source preflight grants no streamed-linker, object, executable, Torch, Adam16 or whole-PyTorch qualification. Those require their own actual results.","",
"Source checks keep the original1MiB source/object,256 signatures,2560 blocks,8192 instructions,16 parameters,3 results,64 objects,8MiB link/stack and4096 reserve bounds. The original65/3600/1000 packing bounds also remain. No execution or size limit is raised.","",
"The inherited report transport retains8MiB per report,32MiB total raw reports,900000-byte parts,16384-character chunks and16MiB encoded total. Every full report is kept in the artifact even if a real export bound refuses. There is no truncation or implicit size exception.","",
"## Invocation and evidence","",
"Only .github/workflows/hia-main3777-adam-order-source-preflight.yml executes this entry. The other queued/current workflows are unchanged. The workflow pins preflight.py and preflight-inputs.json; the latter binds all185 complete inputs. Its source publication is "+input.source_publication+".","",
"prepare.py accepts --producer-root, --ancestor-output, --focused-patch-report and --output. The ancestor, focused patch report and successor are separate siblings under the fresh runner temporary root. No output writes to the checkout.","",
"Complete outputs include ancestor composition/admission and parts, focused-patch.json, successor composition/admission/partition and parts, full normalized facts, the immutable hosted composition report, all source/units, the independent builder result, input custody, result, workflow context and the complete export index.","",
"The new publication is SOURCE_ONLY/HOLD until actual CPython runs and all reports are received. No Python, HIA VM, native compiler/linker/runtime or Torch process was executed during its hosted JavaScript construction.",""
].join("\n");
const files={
 [ns+"/prepare.py"]:input.complete_prepare,
 [newVerify]:verify,
 [newPins]:contractRaw,
 [ns+"/PREFLIGHT.md"]:readme,
 [wfPath]:workflowRaw
};
const report={
 schema:"heptatorch.main3777-adam-order.complete-preflight-construction.v1",status:"PASS_SOURCE_CONSTRUCTION_ONLY",
 source_publication:input.source_publication,source:C.source,parent_source:C.parent_source,
 production_files:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,id(s)])),
 source_contract_unchanged:true,nine_patch_files_unchanged:true,original_parent_sources_unchanged:true,
 complete_input_count:inputCount,complete_input_bytes:inputBytes,Python_source_count:pythonCount,
 unchanged_original_inputs:99,unchanged_current_source_files:83,whole_hosted_composition_input:1,
 report_population:reportNames,original_report_limits_unchanged:true,original_builder_limits_unchanged:true,
 complete_derivations:transactions,complete_checks:checks,check_count:checks.length,
 Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
 actual_new_native_image:null,old_strict_global_prediction_accepted:false,qualification:"HOLD"
};
return {complete_files:files,complete_execution_contract:inputContract,complete_workflow:wf,complete_report:report};
}
