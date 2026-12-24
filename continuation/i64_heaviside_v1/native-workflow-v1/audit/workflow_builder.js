function buildHeavisideWorkflow(W, inputPin) {
  const P="continuation/i64_heaviside_v1/native-workflow-v1/";
  const workflow=".github/workflows/hia-i64-heaviside-native.yml";
  const paths=[P+"apply_joint_heaviside.py",P+"joint-source-input.json",P+"source70/manifest.json",P+"qualify_two_cold.py",P+"cold-input.json",P+"workflow_support.py",P+"run_phase.py",P+"run_workflow.py",P+"emit_outputs.py",P+"workflow-input.json",workflow];
  const current=[...W.files.map(p=>p.path),P+"workflow-input.json",workflow].sort();
  if(new Set(current).size!==current.length)throw Error("duplicate checkout");
  const out=["name: HIA I64 Heaviside complete original183 and new52","","on:","  push:","    branches: [hia/continuation-20261215]","    paths:",...paths.map(p=>"      - '"+p+"'"),"  workflow_dispatch:","","permissions:","  contents: read","","jobs:"];
  for(const mode of ["source","native"]){
    const x=W.execution[mode],root='$GITHUB_WORKSPACE/'+x.current_checkout;
    out.push("  "+x.job+":","    name: "+(mode==="source"?"Complete joint SOURCE and original finite gate controls":"Same-job joint source two cold builds fixed reference and native235"),"    runs-on: "+x.runner,"    timeout-minutes: "+x.job_minutes,"    steps:",
      "      - name: Check out complete fixed current dependencies","        id: current","        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:","          ref: ${{ github.sha }}","          path: "+x.current_checkout,"          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false","          sparse-checkout: |",...current.map(p=>"            /"+p),
      "      - name: Check out the fixed original source70 and toolchain carrier","        id: retained","        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:","          ref: "+W.retained_commit,"          path: "+x.retained_checkout,"          fetch-depth: 1","          persist-credentials: false","          sparse-checkout-cone-mode: false","          sparse-checkout: |",...W.retained_files.map(p=>"            /"+p.path),
      "      - name: Allocate fresh same-job evidence scope","        id: scope","        shell: bash","        run: |","          set -euo pipefail",'          heaviside_scope="$RUNNER_TEMP/'+x.scope_basename+'-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"','          test ! -e "$heaviside_scope"','          mkdir -m 700 "$heaviside_scope"','          printf \'HEAVISIDE_SCOPE=%s\\n\' "$heaviside_scope" >>"$GITHUB_ENV"',
      "      - name: Execute the complete fixed "+mode+" chain","        id: execution","        timeout-minutes: "+x.execution_step_minutes,"        shell: bash","        working-directory: "+x.current_checkout,"        run: |","          set -euo pipefail","          set +e",
      '          /usr/bin/python3.12 -I -S -B "'+root+'/'+P+'run_workflow.py" '+mode+' \\',
      '            --repository "'+root+'" \\','            --input "'+root+'/'+P+'workflow-input.json" \\','            --input-sha256 '+inputPin.sha256+' \\','            --retained-root "$GITHUB_WORKSPACE/'+x.retained_checkout+'" \\','            --scope "$HEAVISIDE_SCOPE" \\','            >"$HEAVISIDE_SCOPE/workflow.stdout" 2>"$HEAVISIDE_SCOPE/workflow.stderr"',
      '          heaviside_code=$?','          set -e','          printf \'%s\\n\' "$heaviside_code" >"$HEAVISIDE_SCOPE/workflow.exit"','          exit "$heaviside_code"',
      "      - name: Emit once within the original shared 2MiB console budget","        if: ${{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}","        timeout-minutes: 5","        shell: bash","        working-directory: "+x.current_checkout,"        run: |","          set -euo pipefail",
      '          /usr/bin/python3.12 -I -S -B "'+root+'/'+P+'emit_outputs.py" \\','            --repository "'+root+'" \\','            --input "'+root+'/'+P+'workflow-input.json" \\','            --input-sha256 '+inputPin.sha256+' \\','            --mode '+mode+' --scope "$HEAVISIDE_SCOPE"',
      "      - name: Preserve all complete inputs outputs streams and stopped failures","        if: ${{ always() && steps.scope.outcome == 'success' }}","        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","        with:","          name: i64-heaviside-"+mode+"-${{ github.run_id }}-${{ github.run_attempt }}","          path: |","            ${{ env.HEAVISIDE_SCOPE }}","            "+x.current_checkout+"/build","          include-hidden-files: true","          if-no-files-found: error","          compression-level: 0","          retention-days: 30");
  }
  return out.join("\n")+"\n";
}

