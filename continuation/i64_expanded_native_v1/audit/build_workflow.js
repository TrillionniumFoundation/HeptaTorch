function buildExpandedWorkflow(W, inputPin) {
  const prefix = "continuation/i64_expanded_native_v1/";
  const workflow = ".github/workflows/hia-i64-expanded-native.yml";
  const current = W.files.map(row => row.path).concat([inputPin.path, workflow]);
  const retained = W.retained_files.map(row => row.path);
  if (new Set(current).size !== current.length || new Set(retained).size !== 68) throw Error("exact sparse closures");
  const lines = [
    "name: HIA expanded I64 client SOURCE and four native gates", "",
    "on:", "  push:", "    branches: [hia/continuation-20261215]", "    paths:",
    ...["run_expanded.py", "native_bridge.py", "read_outputs.py", "emit_outputs.py", "workflow-input.json"].map(name => "      - '" + prefix + name + "'"),
    "      - '" + workflow + "'", "  workflow_dispatch:", "", "permissions:", "  contents: read", "", "jobs:"
  ];
  for (const mode of ["source", "native"]) {
    const M = W.execution_modes[mode], isNative = mode === "native";
    const title = isNative ? "Same-job client1837 two HIA colds and four independent public gates" : "Actual composed HIA and expanded client1837 SOURCE on ARM";
    lines.push("  " + M.job + ":", "    name: " + title, "    runs-on: " + M.runner,
      "    timeout-minutes: " + (isNative ? 360 : 140), "    steps:",
      "      - name: Check out every fixed current expanded I64 input", "        id: current",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
      "        with:", "          ref: ${{ github.sha }}", "          path: " + M.current_checkout,
      "          fetch-depth: 1", "          persist-credentials: false", "          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |", ...current.map(name => "            /" + name),
      "      - name: Check out fixed versioned source70 and toolchain carrier", "        id: retained",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
      "        with:", "          ref: " + W.retained_commit, "          path: " + M.retained_checkout,
      "          fetch-depth: 1", "          persist-credentials: false", "          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |", ...retained.map(name => "            /" + name),
      "      - name: Allocate fresh same-job evidence scope", "        id: scope", "        shell: bash", "        run: |",
      "          set -euo pipefail", '          scope="$RUNNER_TEMP/' + M.scope_basename + '-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"',
      '          test ! -e "$scope"', '          mkdir -m 700 "$scope"',
      '          printf \'EXPANDED_I64_SCOPE=%s\\n\' "$scope" >>"$GITHUB_ENV"',
      "      - name: " + (isNative ? "Run full current SOURCE two colds and four independent reference native readbacks" : "Run original recovery complete HIA SOURCE and actual final client controls"),
      "        id: execution", "        timeout-minutes: " + (isNative ? 350 : 125), "        shell: bash",
      "        working-directory: " + M.current_checkout, "        run: |", "          set -euo pipefail", "          set +e",
      '          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/' + M.current_checkout + '/' + W.programs.runner.path + '" \\',
      "            --mode " + mode + " \\",
      '            --repository "$GITHUB_WORKSPACE/' + M.current_checkout + '" \\',
      '            --input "$GITHUB_WORKSPACE/' + M.current_checkout + '/' + inputPin.path + '" \\',
      "            --input-sha256 " + inputPin.sha256 + " \\",
      '            --retained-root "$GITHUB_WORKSPACE/' + M.retained_checkout + '" \\',
      '            --scope "$EXPANDED_I64_SCOPE" \\',
      '            >"$EXPANDED_I64_SCOPE/workflow.stdout" 2>"$EXPANDED_I64_SCOPE/workflow.stderr"',
      "          code=$?", "          set -e", '          printf \'%s\\n\' "$code" >"$EXPANDED_I64_SCOPE/workflow.exit"', '          exit "$code"',
      "      - name: Emit one bounded console and retain every original whole output",
      "        if: ${{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}",
      "        timeout-minutes: 5", "        shell: bash", "        working-directory: " + M.current_checkout, "        run: |",
      "          set -euo pipefail",
      '          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/' + M.current_checkout + '/' + W.programs.emit.path + '" \\',
      "            --mode " + mode + " \\",
      '            --repository "$GITHUB_WORKSPACE/' + M.current_checkout + '" \\',
      '            --input "$GITHUB_WORKSPACE/' + M.current_checkout + '/' + inputPin.path + '" \\',
      "            --input-sha256 " + inputPin.sha256 + " \\",
      '            --scope "$EXPANDED_I64_SCOPE"',
      "      - name: Preserve complete inputs outputs and stopped failures",
      "        if: ${{ always() && steps.scope.outcome == 'success' }}",
      "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
      "        with:", "          name: i64-expanded-" + mode + "-${{ github.run_id }}-${{ github.run_attempt }}",
      "          path: |", "            ${{ env.EXPANDED_I64_SCOPE }}",
      ...(isNative ? ["            " + M.current_checkout + "/build"] : []),
      "          include-hidden-files: true", "          if-no-files-found: error", "          compression-level: 0", "          retention-days: 30");
  }
  return lines.join("\n") + "\n";
}
