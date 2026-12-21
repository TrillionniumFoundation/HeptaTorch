function deriveOptimizer3924AutomaticWorkflow(beforeRaw,beforePin,configuration,U,G,transport){
  const checks=[],edits=[];
  function need(ok,label){if(!ok)throw new Error("own3924 automatic workflow: "+label);checks.push({label,passed:true});}
  const identify=text=>({blob_sha:G(text,U),...U.identity(text)});
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const path=".github/workflows/hia-public-optimizer3924-native.yml";
  const root="tools/current_runtime/main3908_optimizer_activation_v1";
  const gh=text=>"$"+"{{ "+text+" }}";
  need(beforePin.path===path&&["blob_sha","bytes","sha256"].every(k=>identify(beforeRaw)[k]===beforePin[k]),"full exact repaired42-step beforeimage");
  for(const [role,name]of [["common","common.py"],["reports","reports.py"],["entry","activate.py"],["controls","controls.py"],["contract","contract.json"]]){
    const p=configuration[role];
    need(p&&p.path===root+"/"+name&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=675000,"complete activation "+role+" identity");
  }
  const intermediate=transport(beforeRaw,beforePin,{
    kind:"optimizer3924joint",exporter:configuration.exporter,controls:configuration.exporter_controls},U,G);
  let after=intermediate.after.text;
  function replace(oldText,newText,label){
    const at=after.indexOf(oldText);
    need(at>=0&&after.indexOf(oldText,at+1)<0,"one coordinate "+label);
    edits.push({ordinal:edits.length,label,offset:at,before:oldText,after:newText});
    after=after.slice(0,at)+newText+after.slice(at+oldText.length);
  }
  function insert(at,text,label){need(at>=0,"insert coordinate "+label);edits.push({ordinal:edits.length,label,offset:at,before:"",after:text});after=after.slice(0,at)+text+after.slice(at);}
  replace("    paths:\n","    paths:\n      - tools/current_runtime/main3908_optimizer_activation_v1/**\n      - tools/ci/source_receipts_v2/**\n","additional exact activation and transport triggers");
  replace("    if: "+gh("always() && needs.source.outputs.artifact_id != ''")+"\n",
    "    if: "+gh("always() && github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215' && needs.source.outputs.artifact_id != ''")+"\n",
    "transport fixed repository and branch");
  replace("  source_receipts:\n","  source_receipts:\n    outputs:\n      receipt_blob: "+gh("steps.export.outputs.receipt_blob")+"\n      receipt_bytes: "+gh("steps.export.outputs.receipt_bytes")+"\n      receipt_sha256: "+gh("steps.export.outputs.receipt_sha256")+"\n","complete transport index outputs");
  replace("      - name: Export every bounded source byte without qualifying or writing refs\n",
    "      - name: Export every bounded source byte without qualifying or writing refs\n        id: export\n","one final exporter output step");
  replace('            --output "$RUNNER_TEMP/hepta-source-receipt-output"\n',
    '            --output "$RUNNER_TEMP/hepta-source-receipt-output"\n'+
    "          env -u GH_RECEIPT_TOKEN python3.12 -I -S -B "+root+"/activate.py \\\n"+
    "            --phase receipt-output --contract-sha256 '"+configuration.contract.sha256+"' \\\n"+
    '            --receipt "$RUNNER_TEMP/hepta-source-receipt-output" \\\n'+
    '            --output "$RUNNER_TEMP/hepta-source-receipt-handoff"\n',"complete transport handoff after successful exporter without credential");
  replace("            "+gh("runner.temp")+"/hepta-source-receipt-output\n",
    "            "+gh("runner.temp")+"/hepta-source-receipt-output\n            "+gh("runner.temp")+"/hepta-source-receipt-handoff\n","whole receipt handoff preserved even on failure");

  replace("  native:\n    needs: source\n    if: false\n",
    "  native:\n    needs: [source, source_receipts, source_admission]\n"+
    "    if: "+gh("github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215' && needs.source.result == 'success' && needs.source_receipts.result == 'success' && needs.source_admission.result == 'success' && needs.source_admission.outputs.qualification_blob != ''")+"\n",
    "automatic native schedule only after this complete source admission");
  const context=[
    "          HEPTA_SOURCE_ARTIFACT_ID: "+gh("needs.source.outputs.artifact_id"),
    "          HEPTA_SOURCE_ARTIFACT_DIGEST: "+gh("needs.source.outputs.artifact_digest"),
    "          HEPTA_SOURCE_ARTIFACT_URL: "+gh("needs.source.outputs.artifact_url"),
    "          HEPTA_SOURCE_JOB_RESULT: "+gh("needs.source.result"),
    "          HEPTA_RECEIPT_JOB_RESULT: "+gh("needs.source_receipts.result"),
    "          HEPTA_RECEIPT_BLOB: "+gh("needs.source_receipts.outputs.receipt_blob"),
    "          HEPTA_RECEIPT_BYTES: "+gh("needs.source_receipts.outputs.receipt_bytes"),
    "          HEPTA_RECEIPT_SHA256: "+gh("needs.source_receipts.outputs.receipt_sha256"),
  ];
  const nativeName="      - name: Reapply complete SOURCE before any new compiler or image process\n";
  replace(nativeName,nativeName+"        env:\n"+
    "          GH_ACTIVATION_TOKEN: "+gh("github.token")+"\n"+context.join("\n")+"\n"+
    "          HEPTA_ADMISSION_JOB_RESULT: "+gh("needs.source_admission.result")+"\n"+
    "          HEPTA_QUALIFICATION_BLOB: "+gh("needs.source_admission.outputs.qualification_blob")+"\n"+
    "          HEPTA_QUALIFICATION_BYTES: "+gh("needs.source_admission.outputs.qualification_bytes")+"\n"+
    "          HEPTA_QUALIFICATION_SHA256: "+gh("needs.source_admission.outputs.qualification_sha256")+"\n",
    "read-only exact same-run qualification context at original source gate");
  const nativeAt=after.indexOf(nativeName), runAt=after.indexOf("        run: |\n",nativeAt);
  const first=after.indexOf("          set -euo pipefail\n",runAt)+"          set -euo pipefail\n".length;
  insert(first,'          hepta_optimizer3924_activation_read_token="$GH_ACTIVATION_TOKEN"\n          export -n hepta_optimizer3924_activation_read_token\n          unset GH_ACTIVATION_TOKEN\n',"remove credential before the two unchanged source commands");
  const next=after.indexOf("\n      - name:",first);
  need(next>first,"complete original source gate end");
  insert(next+1,
    "          GH_ACTIVATION_TOKEN=\"$hepta_optimizer3924_activation_read_token\" python3.12 -I -S -B .optimizer/"+root+"/activate.py \\\n"+
    "            --phase consume --contract-sha256 '"+configuration.contract.sha256+"' \\\n"+
    '            --source "$RUNNER_TEMP/hia-optimizer3924/source" \\\n'+
    '            --public-source "$RUNNER_TEMP/hia-optimizer3924/source-interface" \\\n'+
    '            --output "$RUNNER_TEMP/hia-optimizer3924/activation"\n'+
    "          unset hepta_optimizer3924_activation_read_token\n",
    "consume exact qualification before fresh own3924 compiler and image");
  const checkout="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803";
  const upload="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02";
  const download="actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093";
  const admission=[
    "",
    "  source_admission:",
    "    name: Admit complete own3924 SOURCE from this run",
    "    needs: [source, source_receipts]",
    "    if: "+gh("github.repository == 'TrillionniumFoundation/HeptaTorch' && github.ref == 'refs/heads/hia/continuation-20261215' && needs.source.result == 'success' && needs.source_receipts.result == 'success' && needs.source_receipts.outputs.receipt_blob != ''"),
    "    runs-on: ubuntu-24.04",
    "    timeout-minutes: 30",
    "    permissions:",
    "      contents: write",
    "      actions: read",
    "    outputs:",
    "      qualification_blob: "+gh("steps.admit.outputs.qualification_blob"),
    "      qualification_bytes: "+gh("steps.admit.outputs.qualification_bytes"),
    "      qualification_sha256: "+gh("steps.admit.outputs.qualification_sha256"),
    "    steps:",
    "      - name: Checkout the exact activation and complete original SOURCE",
    "        uses: "+checkout,
    "        with:",
    "          ref: "+gh("github.sha"),
    "          fetch-depth: 1",
    "          persist-credentials: false",
    "      - name: Execute explicit NON_NATIVE activation and reference-census controls without a credential",
    "        shell: bash",
    "        run: |",
    "          set -euo pipefail",
    "          printf '%s  %s\\n' \\",
    "            '"+configuration.common.sha256+"' '"+configuration.common.path+"' \\",
    "            '"+configuration.reports.sha256+"' '"+configuration.reports.path+"' \\",
    "            '"+configuration.entry.sha256+"' '"+configuration.entry.path+"' \\",
    "            '"+configuration.controls.sha256+"' '"+configuration.controls.path+"' \\",
    "            '"+configuration.contract.sha256+"' '"+configuration.contract.path+"' \\",
    "            | sha256sum -c -",
    "          python3.12 -I -S -B "+root+"/controls.py \\",
    "            --contract-sha256 '"+configuration.contract.sha256+"' \\",
    "            --output \"$RUNNER_TEMP/optimizer3924-activation-controls\"",
    "      - name: Download the one SOURCE artifact admitted by exact original output",
    "        uses: "+download,
    "        with:",
    "          artifact-ids: "+gh("needs.source.outputs.artifact_id"),
    "          path: "+gh("runner.temp")+"/optimizer3924-activation-input",
    "          merge-multiple: true",

    "      - name: Bind complete same-run SOURCE reports and publish immutable qualification",
    "        id: admit",
    "        shell: bash",
    "        env:",
    "          GH_ACTIVATION_TOKEN: "+gh("github.token"),
    ...context,
    "        run: |",
    "          set -euo pipefail",
    "          python3.12 -I -S -B "+root+"/activate.py \\",
    "            --phase admit --contract-sha256 '"+configuration.contract.sha256+"' \\",
    "            --input \"$RUNNER_TEMP/optimizer3924-activation-input\" \\",
    "            --output \"$RUNNER_TEMP/optimizer3924-source-admission\"",
    "      - name: Preserve complete activation controls metadata and SOURCE admission including failures",
    "        if: always()",
    "        uses: "+upload,
    "        with:",
    "          name: optimizer3924-source-admission-"+gh("github.run_id")+"-"+gh("github.run_attempt"),
    "          path: |",
    "            "+gh("runner.temp")+"/optimizer3924-activation-controls",
    "            "+gh("runner.temp")+"/optimizer3924-source-admission",
    "          if-no-files-found: error",
    "          include-hidden-files: true",
    "          retention-days: 30",
    ""
  ].join("\n");
  insert(after.length,admission,"independent same-run actual SOURCE admission job");
  let inverse=after;
  for(const edit of edits.slice().reverse()){
    need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"whole activation inverse coordinate "+edit.ordinal);
    inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
  }
  need(inverse===intermediate.after.text,"entire automatic activation inverse to exact transport-only image");
  for(const edit of intermediate.complete_edits.slice().reverse()){
    need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"whole transport inverse coordinate "+edit.ordinal);
    inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);
  }
  need(inverse===beforeRaw,"entire original SOURCE+native workflow restored");
  function job(raw,name){
    const start=raw.indexOf("\n  "+name+":\n");
    need(start>=0,"one full job "+name);
    const rest=raw.slice(start+1),next=rest.slice(3).search(/\n  [a-zA-Z_][a-zA-Z_0-9-]*:\n/);
    return (next<0?rest:rest.slice(0,next+3)).trimEnd()+"\n";
  }
  const sourceBefore=job(beforeRaw,"source"),sourceAfter=job(after,"source");
  const runs=raw=>[...raw.matchAll(/^        run: \|\n((?:          [^\n]*\n|\n)*)/gm)].map(m=>m[0]);
  need(equal(runs(sourceBefore),runs(sourceAfter)),"original repaired SOURCE command bodies exactly unchanged");
  need((sourceAfter.match(/^      - name:/gm)||[]).length===3&&sourceAfter.includes("    timeout-minutes: 15\n"),"original3 SOURCE steps/15 minutes");
  function steps(raw){const starts=[...raw.matchAll(/^      - name: (.+)\n/gm)];return starts.map((m,i)=>({name:m[1],text:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length).trimEnd()+"\n"}));}
  const oldNative=job(beforeRaw,"native"),newNative=job(after,"native"),oldSteps=steps(oldNative),newSteps=steps(newNative);
  need(oldSteps.length===42&&newSteps.length===42&&equal(oldSteps.map(r=>r.name),newSteps.map(r=>r.name)),"all42 native steps retain exact names and order");
  for(let i=0;i<42;i++)if(i!==29)need(oldSteps[i].text===newSteps[i].text,"whole native step unchanged "+(i+1));
  need(newNative.includes("    timeout-minutes: 360\n")&&!newNative.includes("    if: false\n"),"native360-minute gate automatic");
  need(newNative.indexOf("--phase consume")<newNative.indexOf("      - name: Build the complete original fixed compiler chain afresh"),"same-run consume before every new own3924 compiler");
  let projected=newSteps[29].text;
  const envStart=projected.indexOf("        env:\n"),envEnd=projected.indexOf("        run: |\n",envStart);
  projected=projected.slice(0,envStart)+projected.slice(envEnd);
  for(const label of ["remove credential before the two unchanged source commands","consume exact qualification before fresh own3924 compiler and image"]){
    const text=edits.find(e=>e.label===label).after;
    need(projected.split(text).length===2,"one new native bridge "+label);projected=projected.replace(text,"");
  }
  need(projected===oldSteps[29].text,"complete source-gate body inverse after context and consume removal");
  need((job(after,"source_receipts").match(/^      - name:/gm)||[]).length===5,"five independent receipt steps");
  need((job(after,"source_admission").match(/^      - name:/gm)||[]).length===5,"five independent admission steps");
  const jobNames=[...after.slice(after.indexOf("jobs:\n")+6).matchAll(/^  ([a-zA-Z_][a-zA-Z_0-9-]*):$/gm)].map(m=>m[1]);
  need(equal(jobNames,["source","native","source_receipts","source_admission"]),"fixed exact four job graph");
  need(configuration.interface_contract.sha256===beforeRaw.match(/OPTIMIZER_INTERFACE_CONTRACT_SHA256: "([0-9a-f]{64})"/)[1],"repaired public contract is used by the original runner");
  return {schema:"heptatorch.optimizer3924.automatic-workflow-derivation.v1",
    path,before:{...identify(beforeRaw),text:beforeRaw},after:{...identify(after),text:after},
    transport_derivation:intermediate,complete_activation_edits:edits,configuration,
    complete_checks:checks,original_source_steps:3,original_source_minutes:15,
    original_native_steps:42,original_native_minutes:360,receipt_steps:5,admission_steps:5,
    original_dtype_steps:[...Array.from({length:28},(_,i)=>i+1),37,38,39,40],
    actual_CPython:false,actual_native:false,refs_written:false};
}
