function addSourceReceiptWorkflow(beforeRaw,beforePin,configuration,U,G){
  const checks=[];
  function need(ok,label){if(!ok)throw new Error("source receipt workflow: "+label);checks.push({label,passed:true});}
  function pin(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
  const kinds={
    module3919:{workflow:".github/workflows/hia-main3908-module-state-source.yml",artifact:"module-state-complete-source"},
    optimizer3924:{workflow:".github/workflows/hia-main3908-optimizer-state-source.yml",artifact:"optimizer3924-complete-source"},
    optimizer3924joint:{workflow:".github/workflows/hia-public-optimizer3924-native.yml",artifact:"hia-optimizer3924-source"},
    optimizer3924typedjoint:{workflow:".github/workflows/hia-public-optimizer3924-typed-native.yml",artifact:"hia-optimizer3924-typed-source"},
    training3963joint:{workflow:".github/workflows/hia-public-training3963-native.yml",artifact:"hia-training3963-source"}
  };
  const k=kinds[configuration.kind];need(!!k,"exact known source kind");
  need(typeof beforeRaw==="string"&&beforeRaw.endsWith("\n")&&!beforeRaw.includes("\r"),"complete LF workflow");
  const actual=pin(beforeRaw);need(["blob_sha","bytes","sha256"].every(key=>actual[key]===beforePin[key]),"whole before workflow identity");
  if(beforePin.path!==undefined)need(beforePin.path===k.workflow,"exact before workflow path");
  for(const [role,path] of [["exporter","tools/public_tensor_training_f64_cumsum_main3908_v1/receipts/export.py"],["controls","tools/public_tensor_training_f64_cumsum_main3908_v1/receipts/controls.py"]]){
    const p=configuration[role];
    need(p&&p.path===path&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=675000,"complete bounded "+role+" source pin");
  }
  const checkout="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803";
  const upload="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02";
  const download="actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093";
  need(beforeRaw.split("jobs:\n").length===2,"one top level jobs mapping");
  const prefix=beforeRaw.slice(0,beforeRaw.indexOf("jobs:\n"));
  const allJobs=beforeRaw.slice(beforeRaw.indexOf("jobs:\n")+6);
  const joint=["optimizer3924joint","optimizer3924typedjoint","training3963joint"].includes(configuration.kind);
  const names=[...allJobs.matchAll(/^  ([A-Za-z_][A-Za-z_0-9-]*):$/gm)].map(m=>m[1]);
  need(JSON.stringify(names)===JSON.stringify(joint?["source","native"]:["source"]),"exact fixed source and optional own3924 native jobs");
  const boundary=joint?allJobs.indexOf("\n  native:"):allJobs.length;
  need(boundary>0,"complete original source job boundary");
  let source=allJobs.slice(0,boundary);
  const originalNative=joint?allJobs.slice(boundary):"";
  const artifactStep=joint?"source_artifact":"source_receipt_artifact";
  need(source.startsWith("  source:\n")&&source.includes("    timeout-minutes: 15\n"),"exact source job and fifteen minute limit");
  need(prefix.includes("\npermissions:\n  contents: read\n"),"original global contents read permission");
  const stepStarts=[...source.matchAll(/^      - /gm)].map(m=>m.index);
  need(stepStarts.length===3,"three original source steps");
  const runs=[...source.matchAll(/^        run: \|\n((?:          [^\n]*\n|\n)*)/gm)].map(m=>m[0]);
  need(runs.length===1,"one whole original source run body");
  need(source.split("uses: "+checkout).length===2&&source.split("uses: "+upload).length===2,"fixed original checkout and upload actions");
  need(source.includes("          persist-credentials: false\n"),"original checkout does not retain credentials");
  need(source.includes("          name: "+k.artifact+"-${{ github.run_id }}-${{ github.run_attempt }}\n"),"exact original artifact name");
  need(!source.includes("    outputs:\n")&&!source.includes("        id: source_receipt_artifact\n")&&!beforeRaw.includes("GH_RECEIPT_TOKEN"),"source has no preexisting receipt mutation");
  let after=beforeRaw;const edits=[];
  function insert(offset,text,label){
    edits.push({ordinal:edits.length,label,offset,before:"",after:text,
      left_context:after.slice(Math.max(0,offset-96),offset),right_context:after.slice(offset,offset+96)});
    after=after.slice(0,offset)+text+after.slice(offset);
  }
  const gh=value=>"$"+"{{ "+value+" }}";
  const outputs=[
    "    outputs:",
    "      artifact_id: "+gh("steps."+artifactStep+".outputs.artifact-id"),
    "      artifact_digest: "+gh("steps."+artifactStep+".outputs.artifact-digest"),
    "      artifact_url: "+gh("steps."+artifactStep+".outputs.artifact-url"),
    ""
  ].join("\n");
  insert(after.indexOf("  source:\n")+"  source:\n".length,outputs,"source exact artifact job outputs");
  const useAt=after.indexOf("        uses: "+upload+"\n");
  const header=after.lastIndexOf("\n      - ",useAt)+1;
  need(header>0&&useAt>header,"exact original artifact step");
  if(joint)need(source.split("        id: source_artifact\n").length===2,"exact original joint artifact step id retained");
  else insert(after.indexOf("\n",header)+1,"        id: source_receipt_artifact\n","original artifact step id");
  const receipt=[
    "",
    "  source_receipts:",
    "    name: Preserve complete SOURCE reports as immutable blobs",
    "    needs: source",
    "    if: "+gh("always() && needs.source.outputs.artifact_id != ''"),
    "    runs-on: ubuntu-24.04",
    "    timeout-minutes: 30",
    "    permissions:",
    "      contents: write",
    "      actions: read",
    "    steps:",
    "      - name: Checkout the exact source publication for the transport program",
    "        uses: "+checkout,
    "        with:",
    "          persist-credentials: false",
    "      - name: Execute offline export controls without a Git credential",
    "        shell: bash",
    "        run: |",
    "          set -euo pipefail",
    "          printf '%s  %s\\n' \\",
    "            '"+configuration.exporter.sha256+"' '"+configuration.exporter.path+"' \\",
    "            '"+configuration.controls.sha256+"' '"+configuration.controls.path+"' \\",
    "            | sha256sum -c -",
    "          python3.12 -I -S -B tools/public_tensor_training_f64_cumsum_main3908_v1/receipts/controls.py \\",
    "            --exporter-sha256 '"+configuration.exporter.sha256+"' \\",
    "            --output \"$RUNNER_TEMP/hepta-source-receipt-controls\"",
    "      - name: Download the one exact source artifact from this repository and run",
    "        uses: "+download,
    "        with:",
    "          artifact-ids: "+gh("needs.source.outputs.artifact_id"),
    "          path: "+gh("runner.temp")+"/hepta-source-receipt-input",
    "          merge-multiple: true",
    "      - name: Export every bounded source byte without qualifying or writing refs",
    "        shell: bash",
    "        env:",
    "          GH_RECEIPT_TOKEN: "+gh("github.token"),
    "          HEPTA_SOURCE_ARTIFACT_ID: "+gh("needs.source.outputs.artifact_id"),
    "          HEPTA_SOURCE_ARTIFACT_DIGEST: "+gh("needs.source.outputs.artifact_digest"),
    "          HEPTA_SOURCE_ARTIFACT_URL: "+gh("needs.source.outputs.artifact_url"),
    "          HEPTA_SOURCE_JOB_RESULT: "+gh("needs.source.result"),
    "        run: |",
    "          set -euo pipefail",
    "          printf '%s  %s\\n' '"+configuration.exporter.sha256+"' '"+configuration.exporter.path+"' | sha256sum -c -",
    "          python3.12 -I -S -B tools/public_tensor_training_f64_cumsum_main3908_v1/receipts/export.py \\",
    "            --kind '"+configuration.kind+"' \\",
    "            --input \"$RUNNER_TEMP/hepta-source-receipt-input\" \\",
    "            --output \"$RUNNER_TEMP/hepta-source-receipt-output\"",
    "      - name: Preserve all offline controls and complete exporter IO and terminal evidence",
    "        if: always()",
    "        uses: "+upload,
    "        with:",
    "          name: "+configuration.kind+"-source-receipt-${{ github.run_id }}-${{ github.run_attempt }}",
    "          path: |",
    "            "+gh("runner.temp")+"/hepta-source-receipt-controls",
    "            "+gh("runner.temp")+"/hepta-source-receipt-output",
    "          if-no-files-found: error",
    "          include-hidden-files: true",
    "          retention-days: 30",
    ""
  ].join("\n");
  insert(after.length,receipt,"separate immutable receipt job");
  let inverse=after;
  for(const edit of edits.slice().reverse()){
    need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact inverse "+edit.label);
    inverse=inverse.slice(0,edit.offset)+inverse.slice(edit.offset+edit.after.length);
  }
  need(inverse===beforeRaw,"whole original workflow exact inverse");
  const sourceAfter=after.slice(after.indexOf("jobs:\n")+6,after.indexOf(joint?"\n  native:":"\n  source_receipts:\n"));
  if(joint)need(after.slice(after.indexOf("\n  native:"),after.indexOf("\n  source_receipts:\n")).trimEnd()===originalNative.trimEnd(),"whole original42-step native job unchanged by receipt transport");
  const sourceRuns=[...sourceAfter.matchAll(/^        run: \|\n((?:          [^\n]*\n|\n)*)/gm)].map(m=>m[0]);
  need(JSON.stringify(runs)===JSON.stringify(sourceRuns),"every original source run-body byte unchanged");
  need([...sourceAfter.matchAll(/^      - /gm)].length===3&&sourceAfter.includes("    timeout-minutes: 15\n"),"original source three steps and time limit unchanged");
  need(after.slice(0,after.indexOf("jobs:\n"))===prefix,"all original triggers/concurrency/global permissions unchanged");
  need((after.match(/GH_RECEIPT_TOKEN:/g)||[]).length===1&&receipt.indexOf("GH_RECEIPT_TOKEN:")>receipt.indexOf("Execute offline export controls"),"Git credential only in final export step");
  need(!runs[0].includes("source_receipts_v3"),"SOURCE gate retains its exact original execution");
  return {schema:"heptatorch.ci.source-receipt-workflow-derivation.v1",
    kind:configuration.kind,path:k.workflow,before:{...actual,text:beforeRaw},
    after:{...pin(after),text:after},configuration,complete_edits:edits,
    original_complete_source_run_bodies:runs,complete_checks:checks,
    original_source_steps:3,original_source_timeout_minutes:15,
    new_receipt_steps:5,source_qualification_changed:false,native_qualification_changed:false,
    actual_CPython_controls_executed_here:false,actual_export_executed_here:false,refs_written:false};
}
