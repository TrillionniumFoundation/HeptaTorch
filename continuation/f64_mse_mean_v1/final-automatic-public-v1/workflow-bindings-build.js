"use strict";
function createMseWorkflowBindingBuilder(U,G){
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const canonical=x=>Array.isArray(x)?x.map(canonical):(x&&typeof x==="object")?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 async function build(fixed,readWhole,capture){
  const checks=[],inputs=[],need=(ok,label)=>{if(!ok)throw Error("MSE workflow binding: "+label);checks.push({label,passed:true});};
  async function read(pin,label){const raw=await readWhole(pin,label);need(["blob_sha","bytes","sha256"].every(k=>id(raw)[k]===pin[k]),"whole "+label);inputs.push(pin);return raw;}
  need(fixed.schema==="heptatorch.mse3991.workflow-binding-input.v1","fixed input schema");
  const before=await read(fixed.before_workflow,"published3963 workflow");
  const parent=JSON.parse(await read(fixed.parent_activation_contract,"complete parent activation contract"));
  const active=JSON.parse(await read(fixed.activation_contract,"complete new automatic activation contract"));
  const generator=await read(fixed.workflow_generator,"complete deterministic workflow inverse generator");
  const dependencies=active.dependencies,local=active.local_inputs;
  const P=JSON.parse(await read(dependencies.interface_contract,"final public contract"));
  const N=JSON.parse(await read(dependencies.native_template,"complete immutable native template"));
  const gate=JSON.parse(await read(dependencies.cumsum_gate_contract,"complete independent126 gate"));
  const binding=JSON.parse(await read(dependencies.cumsum_image_binding,"complete exact-image126 binding"));
  const pair=x=>({bytes:x.bytes,sha256:x.sha256});
  need(active.workflow===".github/workflows/hia-public-training3991-mse-native.yml"&&active.source_kind==="training3991msejoint"&&active.repository==="TrillionniumFoundation/HeptaTorch"&&active.ref==="refs/heads/hia/continuation-20261215","exact workflow/repository/context");
  need(eq(active.source,pair(N.candidate_source))&&eq(active.source,P.candidate_source)&&active.native_image===null&&active.native_qualification_granted===false&&N.native_execution_enabled===false&&N.actual_source_qualification===null,"one source-only image and no inherited qualification");
  need(active.source.bytes===13219091&&active.source.sha256==="af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54","fixed actual3991 source identity");
  need(eq(local["workflow.js"],fixed.workflow_generator),"the actual contract binds this complete workflow generator");
  need(binding.schema==="heptatorch.cumsum-typed3991.exact-image-binding.v1"&&eq(pair(binding.public_contract),pair(dependencies.interface_contract))&&eq(pair(binding.native_contract),pair(dependencies.native_template))&&eq(pair(binding.source_contract),pair(dependencies.source_contract))&&binding.old_image_qualification_transferred===false,"complete same-image126 and public identities");
  need(P.cumsum126_gate.image_binding_path===dependencies.cumsum_image_binding.path&&eq(pair(P.cumsum126_gate.contract),pair(dependencies.cumsum_gate_contract)),"no guessed126 binding path");
  const sourceBegin=before.indexOf("  source:\n"),nativeBegin=before.indexOf("  native:\n"),receiptBegin=before.indexOf("\n  source_receipts:",nativeBegin);
  need(sourceBegin>0&&nativeBegin>sourceBegin&&receiptBegin>nativeBegin,"complete source/native/transport regions");
  const firstNativeStep=before.indexOf("      - name:",nativeBegin),nativeBlock=before.slice(firstNativeStep,receiptBegin);
  const matches=[...nativeBlock.matchAll(/^      - name: ([^\n]+)\n/gm)];
  const steps=matches.map((m,i)=>({name:m[1],body:nativeBlock.slice(m.index,matches[i+1]?.index??nativeBlock.length)}));
  need(steps.length===43,"whole original native plus126 steps");
  const pairs=[
   ["tools/public_tensor_training_f64_cumsum_main3908_v1","tools/public_tensor_training_f64_mse_main3908_v1"],
   ["tests/public_tensor_training_f64_cumsum_main3908_v1","tests/public_tensor_training_f64_mse_main3908_v1"],
   ["tools/current_runtime/main3908_unified_f64_cumsum_native_v1","tools/current_runtime/main3908_unified_f64_mse_mean_native_v1"],
   ["tools/current_runtime/main3908_unified_f64_cumsum_v1","tools/current_runtime/main3908_unified_f64_mse_mean_v1"],
   ["tools/public_tensor_cumsum_typed_training_v1","tools/public_tensor_cumsum_typed_training3991_v1"],
   ["tests/public_tensor_cumsum_typed_training_v1","tests/public_tensor_cumsum_typed_training3991_v1"],
   [".github/workflows/hia-public-training3963-native.yml",active.workflow],
   ["Unified3963 Module Linear Cumsum and typed optimizer native pipeline","Unified3991 F64 MSE Module Linear Cumsum and typed optimizer native pipeline"],
   ["current unified3963 image","current unified3991 MSE image"],
   ["complete unified3963 SOURCE","complete unified3991 MSE SOURCE"],
   ["full unified3963 SOURCE","full unified3991 MSE SOURCE"],
   ["Admit complete unified3963 SOURCE","Admit complete unified3991 MSE SOURCE"],
   ["unified3963 images","unified3991 MSE images"],
   ["same-image unified3963 Tensor Module Linear Cumsum and optimizer package","same-image unified3991 Tensor Module Linear Cumsum MSE and optimizer package"],
   ["complete unified3963 sources","complete unified3991 MSE sources"],
   ["complete unified3963 evidence","complete unified3991 MSE evidence"],
   ["hia-public-training3963-","hia-public-training3991-mse-"],
   ["hia-training3963","hia-training3991-mse"],
   ["training3963joint","training3991msejoint"],
   ["training3963-activation","training3991-mse-activation"],
   ["training3963-source-admission","training3991-mse-source-admission"]
  ];
  for(const role of ["native_template","interface_contract","typed_toolchain_toolchain-contract_json","exporter","exporter_controls","cumsum_gate_contract","cumsum_image_binding"]){
   need(parent.dependencies[role]&&dependencies[role],"complete hash binding "+role);
   pairs.push([parent.dependencies[role].sha256,dependencies[role].sha256]);
  }
  for(const role of ["common.py","reports.py","activate.py","controls.py"]){
   need(parent.local_inputs[role]&&local[role],"local activation binding "+role);
   pairs.push([parent.local_inputs[role].sha256,local[role].sha256]);
  }
  pairs.push([fixed.parent_activation_contract.sha256,fixed.activation_contract.sha256]);
  function transform(raw){for(const [a,b] of pairs)if(a!==b)raw=raw.split(a).join(b);return raw;}
  const edits=[];
  function region(before,after,label){need(before!==after,"substantive region "+label);edits.push({label,before,after,count:1});}
  let prefix=transform(before.slice(0,nativeBegin));
  const marker="            /validation/\n";
  need(prefix.split(marker).length===2,"source exact continuation checkout coordinate");
  prefix=prefix.replace(marker,marker+"            /continuation/\n");
  region(before.slice(0,nativeBegin),prefix,"new exact SOURCE/context/transport identity");
  region(before.slice(nativeBegin,firstNativeStep),transform(before.slice(nativeBegin,firstNativeStep)),"new native contract environment with original actual gates");
  let new126="",new135="";
  for(const index of [28,29,30,31,32,33,34,35,36,41,42]){
   let next=transform(steps[index].body);
   if(index===28){
    need(next.split(marker).length===2,"current checkout complete continuation coordinate");
    next=next.replace(marker,marker+"            /continuation/\n");
   }
   if(index===35){
    const original="tests/public_tensor_training_f64_mse_main3908_v1/run.py";
    need(next.split(original).length===2,"one actual135 runner");
    next=next.replace(original,"tests/public_tensor_training_f64_mse_main3908_v1/training_run.py");new135=next;
   }
   if(index===36){
    const old='"$RUNNER_TEMP/hia-training3991-mse/installation/installation.json")\n';
    need(next.split(old).length===2,"original unclosed outer shell quote");
    next=next.replace(old,'"$RUNNER_TEMP/hia-training3991-mse/installation/installation.json")"\n');
    next=next.replace("tools/public_tensor_training_f64_mse_main3908_v1/basis/cumsum-typed-image-binding.json",dependencies.cumsum_image_binding.path);
    new126=next;
   }
   if(index===41){
    const begin="          source_paths = [",endMarker="\n          present = ";
    const left=next.indexOf(begin),right=next.indexOf(endMarker,left),oldLeft=steps[index].body.indexOf(begin),oldRight=steps[index].body.indexOf(endMarker,oldLeft);
    need(left>=0&&right>left&&oldLeft>=0&&oldRight>oldLeft,"complete actual and historical archive source paths");
    const oldPaths=[...steps[index].body.slice(oldLeft,oldRight).matchAll(/"([^"\n]+)"/g)].map(m=>m[1]);
    const newPaths=[...new Set([...oldPaths,...oldPaths.map(transform),".optimizer/continuation/f64_mse_mean_v1",".optimizer/continuation/f64_postscan_v1"])];
    need(oldPaths.every(path=>newPaths.includes(path))&&newPaths.includes(".optimizer/tools/public_tensor_training_f64_mse_main3908_v1")&&newPaths.includes(".optimizer/tests/public_tensor_training_f64_mse_main3908_v1"),"whole old source archive population plus complete new MSE sources");
    const replacement="          source_paths = ["+newPaths.map((path,i)=>(i?"\n              ":"")+JSON.stringify(path)).join(",")+"]";
    next=next.slice(0,left)+replacement+next.slice(right);
   }
   region(steps[index].body,next,"complete current native step "+(index+1));
  }
  need(new126&&new135,"all original populations before new MSE");
  const dtypeLine=new135.split("\n").find(line=>line.includes('dtype_runtime="$('));
  need(typeof dtypeLine==="string"&&dtypeLine.endsWith('")"'),"exact already validated dtype directory acquisition");
  const M=[
   "      - name: Execute complete fixed21 MSE reference,15 same-image cases and shared-Parameter training",
   "        run: |","          set -euo pipefail",dtypeLine,
   "          python3.12 -I -S -B .optimizer/tests/public_tensor_training_f64_mse_main3908_v1/mse_run.py \\",
   '            --contract-sha256 "$OPTIMIZER_INTERFACE_CONTRACT_SHA256" \\',
   '            --installation "$RUNNER_TEMP/hia-training3991-mse/installation/installation.json" \\',
   '            --build "$RUNNER_TEMP/hia-training3991-mse/native" --dtype-runtime "$dtype_runtime" \\',
   '            --repository "$GITHUB_WORKSPACE/.optimizer" \\',
   '            --reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \\',
   '            --original135 "$RUNNER_TEMP/hia-training3991-mse/public" \\',
   '            --typed126 "$RUNNER_TEMP/hia-training3991-mse/cumsum-typed126" \\',
   '            --output "$RUNNER_TEMP/hia-training3991-mse/mse"',""
  ].join("\n");
  edits.push({label:"append MSE after complete135 and126 physical receipts",before:new126,after:new126+M,count:1});
  region(before.slice(receiptBegin),transform(before.slice(receiptBegin)),"same-run whole receipt and admission successor");
  const configuration={schema:"heptatorch.mse3991.automatic-workflow-input.v1",repository:active.repository,ref:active.ref,workflow:active.workflow,complete_text_edits:edits,complete_binding_inputs:inputs};
  const derive=new Function(generator+";return deriveMse3991AutomaticWorkflow;")();
  const generated=derive(before,fixed.before_workflow,configuration,U,G);
  need(generated.maximum_run_characters<=21000&&generated.original_dtype_steps_whole_unchanged===32,"complete exact original32 and all run length bounds");
  const result={schema:"heptatorch.mse3991.complete-workflow-binding-generation.v1",source_only:true,fixed,complete_input_pins:inputs,complete_checks:checks,checks:checks.length,workflow:generated,actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
  const raw=JSON.stringify(result,null,2)+"\n";if(capture)await capture("complete-workflow-binding-before-return",raw);return raw;
 }
 return{build};
}
