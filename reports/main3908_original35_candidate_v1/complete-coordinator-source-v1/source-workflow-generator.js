function generateMain3908CompleteSourceWorkflow(input,U){
 const need=(v,m)=>{if(!v)throw Error("complete35 workflow: "+m);};
 const identity=raw=>U.identity(raw);
 const expected={bytes:5679,sha256:"46e7aa128b788855cca0c9b9fcbdac6257a0320418bdab779f5fdd6d11efc0ff"};
 need(JSON.stringify(identity(input.complete_original_workflow))===JSON.stringify(expected),"whole original four-step workflow");
 const spec=JSON.parse(input.complete_contract),contract=identity(input.complete_contract);
 need(spec.schema==="heptatorch.main3908.original35.complete-coordinator-source-contract.v1"&&
      spec.current_source_file_count===117&&spec.original_source_file_count===285&&
      spec.complete_source_file_count===402,"complete fixed contract");
 const checkerPath="tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py";
 const contractPath="tests/main3908_original35_candidate_v1/coordinator-contract.json";
 const workflowPath=".github/workflows/hia-main3908-original35-complete-source-preflight.yml";
 const checker=spec.package_files[checkerPath];
 need(checker&&identity(input.complete_checker).bytes===checker.bytes&&identity(input.complete_checker).sha256===checker.sha256,"whole source checker");
 const currentPaths=[...Object.keys(spec.package_files),...Object.keys(spec.original_files),contractPath].sort();
 need(currentPaths.length===403&&new Set(currentPaths).size===403&&
      currentPaths.every(x=>/^[A-Za-z0-9_./-]+$/.test(x)&&!x.startsWith("/")&&!x.split("/").includes("..")),
      "all complete source paths in one literal sparse checkout");
 const original=input.complete_original_workflow;
 const at=[...original.matchAll(/^      - name: /gm)].map(x=>x.index);
 need(at.length===4,"exactly four original steps");
 const steps=at.map((x,i)=>original.slice(x,at[i+1]??original.length));
 const changes=[];
 let raw=original;
 function replace(label,before,after){
  need(before!==after&&raw.split(before).length-1===1,"one complete source edit "+label);
  const prior=raw,position=raw.indexOf(before);
  raw=raw.slice(0,position)+after+raw.slice(position+before.length);
  need(raw.slice(position,position+after.length)===after&&raw.slice(0,position)+before+raw.slice(position+after.length)===prior,
       "whole coordinate inverse "+label);
  need(raw.split(after).length-1===1&&raw.replace(after,before)===prior,"whole unique inverse "+label);
  changes.push({ordinal:changes.length,label,before,after,character_offset:position,
    complete_input:identity(prior),complete_output:identity(raw),coordinate_inverse:true,unique_inverse:true});
 }
 replace("explicit complete source gate name",
  'name: "Main3908 original35 adapter source preflight"',
  'name: "Main3908 complete original35 coordinator source preflight"');
 const oldFilter=original.slice(original.indexOf("    paths:\n"),original.indexOf("permissions:\n"));
 const filter=[
  "    paths:",
  '      - "tools/current_runtime/main3908_original35_qualification_v1/**"',
  '      - "tests/main3908_original35_candidate_v1/**"',
  '      - "tools/current_runtime/main3908_generator131_v1/**"',
  '      - "'+workflowPath+'"',
  ""].join("\n");
 replace("complete coordinator and original Generator source filter",oldFilter,filter);
 const checkout="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803";
 const first=[
  '      - name: "Read all complete current and original source dependencies"',
  '        uses: "'+checkout+'"',
  "        with:",
  '          ref: "${{ github.sha }}"',
  '          path: "current35"',
  "          persist-credentials: false",
  "          fetch-depth: 1",
  '          filter: "blob:none"',
  "          sparse-checkout-cone-mode: false",
  "          sparse-checkout: |",
  ...currentPaths.map(x=>"            /"+x),
  ""].join("\n");
 const canonicalPaths=["tests/qualify_current_runtime.py","tools/current_runtime/qualification.py","validation/current-runtime800/qualification-plan.json"];
 const second=[
  '      - name: "Read all three unchanged canonical beforeimages"',
  '        uses: "'+checkout+'"',
  "        with:",
  '          ref: "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"',
  '          path: ".original35-parent"',
  "          persist-credentials: false",
  "          fetch-depth: 1",
  '          filter: "blob:none"',
  "          sparse-checkout-cone-mode: false",
  "          sparse-checkout: |",
  ...canonicalPaths.map(x=>"            /"+x),
  ""].join("\n");
 const third=[
  '      - name: "Complete CPython source, all35 routing and exact boundary controls"',
  "        shell: bash",
  "        run: |",
  "          set -euo pipefail",
  "          printf '%s  %s\\n' \""+checker.sha256+'" "current35/'+checkerPath+'" | sha256sum --check --strict',
  "          printf '%s  %s\\n' \""+contract.sha256+'" "current35/'+contractPath+'" | sha256sum --check --strict',
  '          /usr/bin/python3 -I -S -B "current35/'+checkerPath+
   '" --repository "$GITHUB_WORKSPACE/current35" --canonical-parent "$GITHUB_WORKSPACE/.original35-parent" --contract-sha256 "'+
   contract.sha256+'" --output "$RUNNER_TEMP/main3908-original35-complete-source"',
  ""].join("\n");
 const fourth=[
  '      - name: "Preserve the complete source outcome including failures"',
  "        if: always()",
  '        uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"',
  "        with:",
  '          name: "hia-main3908-original35-complete-source-${{ github.run_id }}-${{ github.run_attempt }}"',
  '          path: "${{ runner.temp }}/main3908-original35-complete-source"',
  "          if-no-files-found: warn",
  "          retention-days: 14",
  ""].join("\n");
 [first,second,third,fourth].forEach((after,i)=>replace("complete original step "+i,steps[i],after));
 need(changes.length===6&&(raw.match(/^      - name: /gm)||[]).length===4,"six reversible edits and four steps");
 need(raw.includes("timeout-minutes: 15")&&raw.includes("permissions:\n  contents: read\n"),"original timeout and read permissions");
 let reverse=raw;
 for(const edit of [...changes].reverse()){
  need(reverse.slice(edit.character_offset,edit.character_offset+edit.after.length)===edit.after,"entire reverse input");
  reverse=reverse.slice(0,edit.character_offset)+edit.before+reverse.slice(edit.character_offset+edit.after.length);
  need(JSON.stringify(identity(reverse))===JSON.stringify(edit.complete_input),"entire reverse identity");
 }
 need(reverse===original,"entire original workflow restored");
 return {path:workflowPath,raw,identity:identity(raw),derivation:{
  schema:"heptatorch.main3908.original35.complete-source-workflow-derivation.v1",
  complete_before:original,complete_after:raw,original:expected,current:identity(raw),
  complete_edits:changes,whole_forward_and_two_inverses:true,
  current_checkout_paths:currentPaths,canonical_checkout_paths:canonicalPaths,
  complete_contract:contract,complete_checker:{bytes:checker.bytes,sha256:checker.sha256},
  source_step_count:4,all_source_inputs:402,contract_independently_bound:true,
  canonical800_changed:false,old_partial32_workflow_changed:false,
  child_runtime_enabled:false,Torch_enabled:false,workflow_executed:false}};
}
