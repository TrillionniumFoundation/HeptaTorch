function buildWorkflow(W,inputPin) {
  const workflowPath=".github/workflows/hia-source33-r45-geometry-cold.yml";
  const current=[...W.files.map(p=>p.path),inputPin.path,workflowPath];
  if(new Set(current).size!==current.length)throw Error("unique current sparse files");
  const retained=W.retained_files.map(p=>p.path);
  if(current.length!==W.file_count+2||retained.length!==68)throw Error("closed checkout populations");
  const lines=[
    "name: HIA source33 geometry SOURCE and two cold builds","","on:","  push:",
    "    branches: [hia/continuation-20261215]","    paths:",
    ...[W.programs.runner.path,W.repair_programs.regression.path,W.programs.emit.path,inputPin.path,workflowPath].map(p=>"      - '"+p+"'"),
    "  workflow_dispatch:","","permissions:","  contents: read","","jobs:"
  ];
  for(const mode of ["source","native"]){
    const M=W.execution_modes[mode],native=mode==="native";
    lines.push(
      "  "+M.job+":",
      "    name: "+(native?"Same-job SOURCE and two independent HIA cold builds":"Actual original GuardVM geometry SOURCE on ARM"),
      "    runs-on: "+M.runner,"    timeout-minutes: "+(native?120:70),"    steps:",
      "      - name: Check out exact current geometry and recovery inputs","        id: current",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
      "          ref: ${{ github.sha }}","          path: "+M.current_checkout,
      "          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false","          sparse-checkout: |",
      ...current.map(p=>"            /"+p),
      "      - name: Check out fixed versioned original source carrier","        id: retained",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
      "          ref: "+W.retained_commit,"          path: "+M.retained_checkout,
      "          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false","          sparse-checkout: |",
      ...retained.map(p=>"            /"+p),
      "      - name: Allocate fresh "+mode+" execution and evidence scope","        id: scope","        shell: bash","        run: |",
      "          set -euo pipefail",
      '          scope="$RUNNER_TEMP/'+M.scope_basename+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"',
      '          test ! -e "$scope"','          mkdir -m 700 "$scope"',
      '          printf \'GEOMETRY_SCOPE=%s\\n\' "$scope" >>"$GITHUB_ENV"',
      "      - name: "+(native?"Recover apply original GuardVM proof and compile twice":"Recover apply original GuardVM proof and fully reread SOURCE"),
      "        id: execution","        timeout-minutes: "+(native?90:50),"        shell: bash",
      "        working-directory: "+M.current_checkout,"        run: |","          set -euo pipefail","          set +e",
      "          python3.12 -I -S -B "+W.programs.runner.path+" \\",
      "            --mode "+mode+" \\",
      '            --repository "$GITHUB_WORKSPACE/'+M.current_checkout+'" \\',
      '            --input "$GITHUB_WORKSPACE/'+M.current_checkout+"/"+inputPin.path+'" \\',
      "            --input-sha256 "+inputPin.sha256+" \\",
      '            --retained-root "$GITHUB_WORKSPACE/'+M.retained_checkout+'" \\',
      '            --scope "$GEOMETRY_SCOPE" \\',
      '            >"$GEOMETRY_SCOPE/workflow.stdout" 2>"$GEOMETRY_SCOPE/workflow.stderr"',
      "          code=$?","          set -e",
      '          printf \'%s\\n\' "$code" >"$GEOMETRY_SCOPE/workflow.exit"','          exit "$code"',
      "      - name: Retain complete original reports and one bounded framed console",
      "        if: ${{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}",
      "        timeout-minutes: 5","        shell: bash","        working-directory: "+M.current_checkout,
      "        run: |","          set -euo pipefail",
      "          python3.12 -I -S -B "+W.programs.emit.path+" \\",
      "            --mode "+mode+" \\",
      '            --repository "$GITHUB_WORKSPACE/'+M.current_checkout+'" \\',
      '            --input "$GITHUB_WORKSPACE/'+M.current_checkout+"/"+inputPin.path+'" \\',
      "            --input-sha256 "+inputPin.sha256+" \\",
      '            --scope "$GEOMETRY_SCOPE"',
      "      - name: Retain all source build products and complete failure streams",
      "        if: ${{ always() && steps.scope.outcome == 'success' }}",
      "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","        with:",
      "          name: source33-r45-geometry-"+mode+"-${{ github.run_id }}-${{ github.run_attempt }}",
      "          path: ${{ env.GEOMETRY_SCOPE }}","          include-hidden-files: true",
      "          if-no-files-found: error","          compression-level: 0","          retention-days: 30"
    );
  }
  return lines.join("\n")+"\n";
}
