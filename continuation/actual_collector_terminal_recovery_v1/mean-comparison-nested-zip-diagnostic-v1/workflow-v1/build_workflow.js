function buildMeanNestedWorkflow(W,inputPin) {
  const Q = "continuation/actual_collector_terminal_recovery_v1/mean-comparison-nested-zip-diagnostic-v1/workflow-v1/";
  const wf = ".github/workflows/hia-mean-nested-failure-diagnostic.yml";
  const paths = [...Object.values(W.sources).map(p=>p.path), inputPin.path, wf];
  if(new Set(paths).size !== paths.length) throw Error("checkout duplicate");
  const p = W.sources.package_input, diagnostic = W.sources.offline, controls = W.sources.diagnostic_controls;
  const root = "$GITHUB_WORKSPACE", scope = "$HEPTA_MEAN_NESTED_SCOPE";
  const sourceCommand = `/usr/bin/python3.12 -I -S -B "${root}/${Q}download_once.py" source \\\n  --repository "${root}" --input "${root}/${inputPin.path}" \\\n  --input-sha256 "${inputPin.sha256}" --output "${scope}/download-source"`;
  const controlCommand = `/usr/bin/python3.12 -I -S -B "${root}/${controls.path}" \\\n  --repository "${root}" --input "${root}/${p.path}" \\\n  --input-sha256 "${p.sha256}" --output "${scope}/diagnostic-source"`;
  const captureCommand = `/usr/bin/python3.12 -I -S -B "${root}/${Q}download_once.py" capture \\\n  --repository "${root}" --input "${root}/${inputPin.path}" \\\n  --input-sha256 "${inputPin.sha256}" \\\n  --source-output "${scope}/download-source" --output "${scope}/capture"`;
  const offlineCommand = `/usr/bin/python3.12 -I -S -B "${root}/${diagnostic.path}" \\\n  --repository "${root}" --input "${root}/${p.path}" \\\n  --input-sha256 "${p.sha256}" \\\n  --outer-archive "${scope}/capture/archive-download.zip" --output "${scope}/diagnostic"`;
  function runBlock(command, role, seconds) {
    return [
      "set -euo pipefail", 'cd "$GITHUB_WORKSPACE"', "code=0",
      `timeout --signal=TERM --kill-after=30s ${seconds}s ${command} \\`,
      `  > "${scope}/${role}.stdout" 2> "${scope}/${role}.stderr" || code=$?`,
      `printf '%s\\n' "$code" > "${scope}/${role}.exit"`,
      'exit "$code"'
    ].join("\n");
  }
  const lines=[
    "name: Recover mean reader nested ZIP diagnostics","on:","  push:",
    "    branches: [hia/continuation-20261215]","    paths:",
    "      - '"+inputPin.path+"'","      - '"+wf+"'",
    "permissions:","  actions: read","  contents: read",
    "concurrency:","  group: mean-failed-reader515297-artifact17746913177-nested-offline-v1",
    "  cancel-in-progress: false","jobs:","  mean_nested_diagnostic:",
    "    if: github.repository == 'TrillionniumFoundation/HeptaTorch' && github.run_attempt == 1",
    "    runs-on: ubuntu-24.04-arm","    timeout-minutes: 45","    steps:",
    "      - name: Check out the complete fixed diagnostic source closure",
    "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","        with:",
    "          ref: ${{ github.sha }}","          fetch-depth: 1","          persist-credentials: false",
    "          filter: blob:none","          sparse-checkout-cone-mode: false","          sparse-checkout: |",
    ...paths.map(p=>"            /"+p),
    "      - name: Create a fresh diagnostic scope in the actual runner temporary directory",
    "        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE"',
    '          test "$(git rev-parse HEAD)" = "$GITHUB_SHA"',
    '          scope="$RUNNER_TEMP/mean-nested-diagnostic-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
    '          test ! -e "$scope"','          mkdir "$scope"',
    '          printf \'HEPTA_MEAN_NESTED_SCOPE=%s\\n\' "$scope" >> "$GITHUB_ENV"'
  ];
  for(const step of [
    {name:"Execute fourteen actual download-boundary SOURCE controls without a token",id:"download_source",minutes:4,command:sourceCommand,role:"download-source",seconds:180},
    {name:"Execute all original controls and the local nested diagnostic controls",id:"diagnostic_source",minutes:7,command:controlCommand,role:"diagnostic-source",seconds:360},
    {name:"Download the one new failed-reader artifact once with one token-free redirect",id:"capture",minutes:18,command:captureCommand,role:"capture",seconds:960,token:true},
    {name:"Diagnose the saved nested ZIP locally without any network capability",id:"diagnostic",minutes:5,command:offlineCommand,role:"diagnostic",seconds:240}
  ]) {
    lines.push("      - name: "+step.name,"        id: "+step.id,"        timeout-minutes: "+step.minutes,"        shell: bash");
    if(step.token)lines.push("        env:","          HEPTA_NESTED_ARTIFACT_TOKEN: ${{ github.token }}");
    lines.push("        run: |",...runBlock(step.command,step.role,step.seconds).split("\n").map(x=>"          "+x));
  }
  lines.push(
    "      - name: Emit complete diagnostic reports or complete indices within one two-MiB budget",
    "        if: always()","        timeout-minutes: 4","        shell: bash","        run: |",
    "          set -euo pipefail",'          cd "$GITHUB_WORKSPACE"',
    '          scope="$RUNNER_TEMP/mean-nested-diagnostic-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
    '          if [ ! -d "$scope" ]; then mkdir "$scope"; fi',
    `          /usr/bin/python3.12 -I -S -B "${root}/${Q}emit_complete_diagnostic.py" \\`,
    `            --repository "${root}" --input "${root}/${inputPin.path}" \\`,
    `            --input-sha256 "${inputPin.sha256}" --scope "$scope"`,
    "      - name: Retain the complete new ZIP local nested diagnostics and all failure evidence",
    "        if: always()","        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
    "        with:","          name: mean-nested-failure-diagnostic-${{ github.run_id }}-${{ github.run_attempt }}",
    "          path: ${{ runner.temp }}/mean-nested-diagnostic-${{ github.run_id }}-${{ github.run_attempt }}/",
    "          if-no-files-found: error","          retention-days: 14","          compression-level: 0",
    "          include-hidden-files: true","");
  return lines.join("\n");
}
