function buildWorkflow(W,inputPin) {
  const path=".github/workflows/hia-i64-incremental-native.yml";
  const current=[...W.files.map(p=>p.path),inputPin.path,path];
  const retained=W.retained_files.map(p=>p.path);
  if(new Set(current).size!==current.length || current.length!==W.file_count+2
     || retained.length!==68)throw Error("complete exact checkout lists");
  const triggers=[W.programs.runner.path,W.programs.native_bridge.path,W.programs.read_outputs.path,
    W.programs.emit.path,W.programs.prepare_reference.path,W.repair_input.path,W.reference_input.path,inputPin.path,path];
  const out=["name: HIA I64 composition SOURCE and finite native","",
    "on:","  push:","    branches: [hia/continuation-20261215]","    paths:",
    ...triggers.map(s=>"      - '"+s+"'"),"  workflow_dispatch:","",
    "permissions:","  contents: read","","jobs:"];
  for(const mode of ["source","native"]) {
    const M=W.execution_modes[mode],native=mode==="native";
    out.push("  "+M.job+":",
      "    name: "+(native?"Same-job SOURCE two HIA colds fixed Torch and finite public I64":"Actual composed HIA and public-route SOURCE on ARM"),
      "    runs-on: "+M.runner,"    timeout-minutes: "+(native?330:70),"    steps:",
      "      - name: Check out every fixed current I64 input","        id: current",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
      "          ref: ${{ github.sha }}","          path: "+M.current_checkout,
      "          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |",...current.map(s=>"            /"+s),
      "      - name: Check out fixed versioned source70 and toolchain carrier","        id: retained",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
      "          ref: "+W.retained_commit,"          path: "+M.retained_checkout,
      "          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |",...retained.map(s=>"            /"+s),
      "      - name: Allocate fresh same-job evidence scope","        id: scope","        shell: bash","        run: |",
      "          set -euo pipefail",
      '          scope="$RUNNER_TEMP/'+M.scope_basename+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"',
      '          test ! -e "$scope"','          mkdir -m 700 "$scope"',
      '          printf \'I64_SCOPE=%s\\n\' "$scope" >>"$GITHUB_ENV"',
      "      - name: "+(native?"Run complete same-job SOURCE cold reference and native evidence":"Run original recovery and actual composed SOURCE controls"),
      "        id: execution","        timeout-minutes: "+(native?310:60),"        shell: bash",
      "        working-directory: "+M.current_checkout,"        run: |",
      "          set -euo pipefail","          set +e",
      "          /usr/bin/python3.12 -I -S -B "+W.programs.runner.path+" \\",
      "            --mode "+mode+" \\",
      '            --repository "$GITHUB_WORKSPACE/'+M.current_checkout+'" \\',
      '            --input "$GITHUB_WORKSPACE/'+M.current_checkout+"/"+inputPin.path+'" \\',
      "            --input-sha256 "+inputPin.sha256+" \\",
      '            --retained-root "$GITHUB_WORKSPACE/'+M.retained_checkout+'" \\',
      '            --scope "$I64_SCOPE" \\',
      '            >"$I64_SCOPE/workflow.stdout" 2>"$I64_SCOPE/workflow.stderr"',
      "          code=$?","          set -e",
      '          printf \'%s\\n\' "$code" >"$I64_SCOPE/workflow.exit"','          exit "$code"',
      "      - name: Emit one bounded console with every original full file retained",
      "        if: ${{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}",
      "        timeout-minutes: 5","        shell: bash","        working-directory: "+M.current_checkout,
      "        run: |","          set -euo pipefail",
      "          /usr/bin/python3.12 -I -S -B "+W.programs.emit.path+" \\",
      "            --mode "+mode+" \\",
      '            --repository "$GITHUB_WORKSPACE/'+M.current_checkout+'" \\',
      '            --input "$GITHUB_WORKSPACE/'+M.current_checkout+"/"+inputPin.path+'" \\',
      "            --input-sha256 "+inputPin.sha256+" \\",
      '            --scope "$I64_SCOPE"',
      "      - name: Preserve every complete input output and stopped failure",
      "        if: ${{ always() && steps.scope.outcome == 'success' }}",
      "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","        with:",
      "          name: i64-incremental-"+mode+"-${{ github.run_id }}-${{ github.run_attempt }}",
      "          path: |","            ${{ env.I64_SCOPE }}");
    if(native)out.push("            "+M.current_checkout+"/build");
    out.push("          include-hidden-files: true","          if-no-files-found: error",
             "          compression-level: 0","          retention-days: 30");
  }
  return out.join("\n")+"\n";
}
