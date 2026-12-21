function buildCumsum3912Workflow(input,U,G){
 const need=(x,m)=>{if(!x)throw Error(m)},id=s=>({blob_sha:G(s,U),...U.identity(s)});
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&(!b.blob_sha||a.blob_sha===b.blob_sha);
 for(const key of ["dtype_workflow","exp_workflow","parent_tensor_contract"])need(same(id(input[key].complete_raw),input[key].pin),"whole fixed source "+key);
 const dtype=input.dtype_workflow.complete_raw,exp=input.exp_workflow.complete_raw;
 const split=s=>{const ms=[...s.matchAll(/^      -(?:[ \t]+name:[^\n]*|[ \t]*)\n/gm)];return ms.map((m,n)=>({offset:m.index,raw:s.slice(m.index,n+1<ms.length?ms[n+1].index:s.length)}));};
 const dtypeNative=dtype.slice(dtype.indexOf("\n  native:\n")),steps=split(dtypeNative);
 need(steps.length===42,"complete original own3924 native42");
 const preserved=steps.slice(0,28).concat(steps.slice(36,40));
 need(preserved.length===32,"complete original32 dtype steps");
 const original32=preserved.map(x=>x.raw);
 const expNative=exp.slice(exp.indexOf("\n  native:\n")),ep=split(expNative);
 need(ep.length===27,"complete original Exp27 native steps;36 total workflow steps");
 const find=label=>{const matches=ep.filter(x=>x.raw.includes('name: "'+label+'"'));need(matches.length===1,"one original step "+label);return matches[0].raw;};
 const originalCurrent=find("Check out Exp3908 source and independently qualified new native controller");
 const marker="          sparse-checkout: |\n";need(originalCurrent.includes(marker),"full inherited checkout");
 const checkout=originalCurrent.replace('name: "Check out Exp3908 source and independently qualified new native controller"','name: "Check out the complete current cumsum3912 and inherited fixed source closure"')
   .replace('          ref: "${{ github.sha }}"\n','          ref: "${{ github.sha }}"\n          path: ".cumsum"\n')
   +["            tools/current_runtime/main3908_cumsum_autograd_f32_v1/","            tests/main3908_cumsum_autograd_f32_v1/"].join("\n")+"\n";
 need(checkout.includes('          path: ".cumsum"'),"separate source checkout");
 const base=find("Check out the fixed original toolchain and all215 inputs");
 const upstream=find("Check out the fixed upstream HIA compiler source");
 const tensor=JSON.parse(input.parent_tensor_contract.complete_raw);
 need(Object.keys(tensor.production_files).length===62&&Object.keys(tensor.installed_package).length===15,"entire original Tensor15 and62 sources");
 const tensorPaths=[...new Set(Object.keys(tensor.production_files).concat(["tools/public_tensor_autograd_main3908_frontend_v1/contract.json"]))].sort();
 const tensorCheckout=[
 '      - name: Check out all exact parent Tensor15 installation sources without image promotion',
 '        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803',
 '        with:',
 '          ref: 65034a8794ff07a0d92eda57ca901d13fa0f148c',
 '          path: .tensor-parent',
 '          persist-credentials: false',
 '          fetch-depth: 1',
 '          filter: blob:none',
 '          sparse-checkout-cone-mode: false',
 '          sparse-checkout: |',
 ...tensorPaths.map(p=>"            "+p),""].join("\n");
 const stageNames=[
 "Admit repaired Exp3908 bodies, complete actual SOURCE reports,64 units and unchanged Owner",
 "Bind complete actual historical linker evidence and admit current streamed source",
 "Rebuild the original compiler and complete fixed toolchain once",
 "Cold-build qualified streamed linker A with all four original children",
 "Independently cold-build qualified streamed linker B with all four original children",
 "Require both fresh tools to equal the actual qualified image and every whole product",
 "Compile and link two complete64-object3908 images and audit every relocation and stack path"];
 const parents=stageNames.map(n=>find(n).replace("        run: |\n","        working-directory: .cumsum\n        run: |\n"));
 const N="tools/current_runtime/main3908_cumsum_autograd_f32_v1";
 const P="tests/main3908_cumsum_autograd_f32_v1/public";
 const F="tests/main3908_cumsum_autograd_f32_v1/forward224";
 const nsha=input.native_contract.sha256,psha=input.public_contract.sha256,fsha=input.forward_contract.sha256;
 need([nsha,psha,fsha].every(s=>/^[0-9a-f]{64}$/.test(s)),"complete exact contract hashes");
 const root='"$RUNNER_TEMP/hia-main3912-cumsum-native"',B='"$GITHUB_WORKSPACE/.toolchain/object-stream-baseline"',H='"$GITHUB_WORKSPACE/.toolchain/hepta"';
 const step=(name,commands,extra=[])=>["      - name: "+name,...extra,"        working-directory: .cumsum","        run: |","          set -euo pipefail",...commands.map(x=>"          "+x),""].join("\n");
 const sourceCommands=[
 'python3.12 -I -S -B '+N+'/source.py --base '+B+' --output "$RUNNER_TEMP/hia-main3912-cumsum-source-controls/native" --contract-sha256 '+nsha,
 'python3.12 -I -S -B '+P+'/source_preflight.py --repository "$GITHUB_WORKSPACE/.cumsum" --output "$RUNNER_TEMP/hia-main3912-cumsum-source-controls/public" --contract-sha256 '+psha];
 const sourceSteps=checkout+base+step("Execute the complete main and joint probe SOURCE and real public NON_NATIVE interfaces",sourceCommands)+[
 '      - name: Preserve complete standalone SOURCE output including failures',
 '        if: always()',
 '        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
 '        with:',
 '          name: hia-main3912-cumsum-source-${{ github.run_id }}-${{ github.run_attempt }}',
 '          path: ${{ runner.temp }}/hia-main3912-cumsum-source-controls',
 '          include-hidden-files: true',
 '          if-no-files-found: error',
 '          retention-days: 14',
 '          compression-level: 6',""].join("\n");
 const nativeOwn=[
 step("Repeat complete public SOURCE in the native workspace before all candidate execution",[
 'python3.12 -I -S -B '+P+'/source_preflight.py --repository "$GITHUB_WORKSPACE/.cumsum" --output "$RUNNER_TEMP/hia-main3912-cumsum-native-source" --contract-sha256 '+psha]),
 step("Bind the actual job context without changing original controller context",[
 'python3.12 -I -S -B - <<\'PY\'',
 'import json, os',
 'from pathlib import Path',
 'keys=("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_REF","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF")',
 'value={key:os.environ[key] for key in keys}',
 'assert value["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch" and value["GITHUB_JOB"]=="native"',
 'path=Path(os.environ["RUNNER_TEMP"])/"hia-main3912-cumsum-context.json"',
 'raw=(json.dumps(value,sort_keys=True,indent=2)+"\\n").encode()',
 'with path.open("xb") as stream:stream.write(raw)',
 'assert path.read_bytes()==raw',
 'PY']),
 step("Build both independent3912 main images and both64-object probe images with original caps",[
 'python3.12 -I -S -B '+N+'/cold.py --base '+B+' --upstream '+H+' --parent-gate "$RUNNER_TEMP/hia-main3908-exp" --output '+root+' --context "$RUNNER_TEMP/hia-main3912-cumsum-context.json" --contract-sha256 '+nsha]),
 step("Prepare the unchanged independent fixed Torch with all six original process receipts",[
 'python3.12 -I -S -B '+P+'/prepare_reference.py --repository "$GITHUB_WORKSPACE/.cumsum" --output "$RUNNER_TEMP/hia-main3912-cumsum-reference" --private-environment "$RUNNER_TEMP/hia-main3912-cumsum-private-Torch" --contract-sha256 '+psha]),
 step("Require all224 original forward cases and complete fresh Torch on both candidate images",[
 'python3.12 -I -S -B '+F+'/run.py --producer-root "$GITHUB_WORKSPACE/.cumsum" --gate-root '+root+' --base '+B+' --upstream '+H+' --reference-preparation "$RUNNER_TEMP/hia-main3912-cumsum-reference/reference-preparation.json" --output "$RUNNER_TEMP/hia-main3912-cumsum224" --contract-sha256 '+fsha]),
 step("Install original Tensor15 after full dtype qualification and add only two candidate files",[
 'python3.12 -I -S -B '+P+'/install.py --repository "$GITHUB_WORKSPACE/.cumsum" --parent-tensor "$GITHUB_WORKSPACE/.tensor-parent" --legacy-root "$GITHUB_WORKSPACE" --dtype-frontend "$GITHUB_WORKSPACE/.frontend" --dtype-installation "$RUNNER_TEMP/hia-public-dtype-frontend/installation/installation.json" --dtype-qualification "$RUNNER_TEMP/hia-public-dtype-frontend/qualification.json" --build '+root+' --base '+B+' --upstream '+H+' --output "$RUNNER_TEMP/hia-main3912-cumsum-installation" --contract-sha256 '+psha]),
 step("Run the normal public F32 cumsum AD API with fresh Torch two Owners and independent complete readback",[
 'python3.12 -I -S -B '+P+'/run.py --repository "$GITHUB_WORKSPACE/.cumsum" --build '+root+' --base '+B+' --upstream '+H+' --installation "$RUNNER_TEMP/hia-main3912-cumsum-installation/installation.json" --reference-preparation "$RUNNER_TEMP/hia-main3912-cumsum-reference/reference-preparation.json" --forward224-records "$RUNNER_TEMP/hia-main3912-cumsum224" --output "$RUNNER_TEMP/hia-main3912-cumsum-public" --contract-sha256 '+psha]),
 find("Preserve every original attempted tool input without changing failures").replace("        run: |\n","        working-directory: .cumsum\n        run: |\n")
 ];
 const upload=[
 '      - name: Preserve complete candidate build ELF stack Torch public records and every failure',
 '        id: cumsum_evidence',
 '        if: always()',
 '        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
 '        with:',
 '          name: hia-main3912-cumsum-native-${{ github.run_id }}-${{ github.run_attempt }}',
 '          path: |',
 '            ${{ runner.temp }}/hia-main3912-cumsum-native-source/',
 '            ${{ runner.temp }}/hia-main3908-exp/',
 '            ${{ runner.temp }}/hia-main3912-cumsum-context.json',
 '            ${{ runner.temp }}/hia-main3912-cumsum-native/',
 '            ${{ runner.temp }}/hia-main3912-cumsum-reference/',
 '            ${{ runner.temp }}/hia-main3912-cumsum224/',
 '            ${{ runner.temp }}/hia-main3912-cumsum-installation/',
 '            ${{ runner.temp }}/hia-main3912-cumsum-public/',
 '            ${{ github.workspace }}/.cumsum/build/pytorch-install.json',
 '            ${{ github.workspace }}/.cumsum/build/pytorch-reference-support-install.json',
 '            ${{ github.workspace }}/.cumsum/build/pytorch-installed-before.json',
 '          include-hidden-files: true',
 '          if-no-files-found: error',
 '          retention-days: 14',
 '          compression-level: 6',
 '      - name: Require this complete artifact without upgrading any earlier failure',
 '        if: always()',
 '        env:',
 '          EVIDENCE_OUTCOME: ${{ steps.cumsum_evidence.outcome }}',
 '          EVIDENCE_ID: ${{ steps.cumsum_evidence.outputs.artifact-id }}',
 '          EVIDENCE_DIGEST: ${{ steps.cumsum_evidence.outputs.artifact-digest }}',
 '        run: |',
 '          set -euo pipefail',
 '          test "$EVIDENCE_OUTCOME" = success',
 '          [[ "$EVIDENCE_ID" =~ ^[1-9][0-9]*$ ]]',
 '          [[ "$EVIDENCE_DIGEST" =~ ^[0-9a-f]{64}$ ]]',
 '          printf \'Complete cumsum3912 evidence artifact %s SHA256 %s. SOURCE success and artifact transport do not qualify numerical execution.\\n\' "$EVIDENCE_ID" "$EVIDENCE_DIGEST" >> "$GITHUB_STEP_SUMMARY"',
 ""].join("\n");
 const header=[
 'name: Current3912 public F32 cumsum autograd and complete original224',
 'on:',
 '  workflow_dispatch: {}',
 '  push:',
 '    branches: [main, hia/continuation-20261215]',
 '    paths:',
 '      - .github/workflows/hia-main3912-cumsum-autograd-native.yml',
 '      - tools/current_runtime/main3908_cumsum_autograd_f32_v1/**',
 '      - tests/main3908_cumsum_autograd_f32_v1/**',
 'permissions:',
 '  contents: read',
 'jobs:',
 '  source_controls:',
 '    runs-on: ubuntu-24.04',
 '    timeout-minutes: 60',
 '    steps:',""].join("\n");
 const nativeHeader=[
 '  native:',
 '    needs: source_controls',
 "    if: ${{ needs.source_controls.result == 'success' }}",
 '    runs-on: ubuntu-24.04',
 '    timeout-minutes: 360',
 '    env:',
 '      PYTHONDONTWRITEBYTECODE: "1"',
 '      ATEN_CPU_CAPABILITY: avx2',
 '      OMP_NUM_THREADS: "1"',
 '      MKL_NUM_THREADS: "1"',
 '      OPENBLAS_NUM_THREADS: "1"',
 '    defaults:',
 '      run:',
 '        shell: bash',
 '    steps:',""].join("\n");
 const output=header+sourceSteps+nativeHeader+original32.slice(0,28).join("")+checkout+base+upstream+tensorCheckout+parents.join("")+nativeOwn.join("")+original32.slice(28).join("")+upload;
 const ns=output.slice(output.indexOf("\n  native:\n")),allNew=split(ns);
 for(const raw of original32)need(output.split(raw).length-1===1,"each entire original dtype step exactly once");
 const sourceEnd=output.indexOf("\n  native:\n");
 need(split(output.slice(0,sourceEnd)).length===4,"four source steps");
 need(!output.includes("    if: false")&&output.includes("    if: ${{ needs.source_controls.result == 'success' }}"),"mandatory automatic SOURCE gate");
 need(output.includes('--contract-sha256 '+nsha)&&output.includes('--contract-sha256 '+psha)&&output.includes('--contract-sha256 '+fsha),"all three exact current contracts");
 const reuse=preserved.map((s,i)=>({ordinal:i+1,original_native_ordinal:i<28?i+1:i+9,original_character_offset:dtype.indexOf("\n  native:\n")+s.offset,bytes:U.identity(s.raw).bytes,sha256:U.identity(s.raw).sha256,current_character_offset:output.indexOf(s.raw),complete_original_step:s.raw}));
 return {schema:"heptatorch.cumsum3912.complete-independent-workflow-generation.v1",status:"PASS_SOURCE_WORKFLOW_GENERATED_ONLY",
   workflow:output,workflow_identity:id(output),complete_original_dtype_steps:reuse,
   original_dtype_step_count:32,source_job_steps:4,native_job_steps:allNew.length,
   parent_source_identity:input.exp_workflow.pin,original_dtype_source_identity:input.dtype_workflow.pin,
   parent_stages:stageNames,original_parent_stage_count:7,current_contracts:{native:input.native_contract,forward224:input.forward_contract,public:input.public_contract},
   complete_parent_tensor_sources:tensorPaths,old_Exp_workflow_modified:false,old_3924_workflow_modified:false,
   compiler_executed:false,native_executed:false,Torch_executed:false,qualification_transferred:false};
}
