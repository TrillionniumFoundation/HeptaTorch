function buildWorkflow(W) {
  const q = s => "'" + s.replace(/'/g, "''") + "'";
  const trigger = Object.values(W.programs).filter(p => p.path.startsWith(W.self_path.slice(0, W.self_path.lastIndexOf("/") + 1))).map(p=>p.path);
  trigger.push(W.self_path, W.workflow_path);
  if(new Set(trigger).size !== trigger.length) throw Error("unique workflow entry triggers");
  const current = [...W.files.map(p=>p.path), W.self_path, W.workflow_path];
  const retained = W.retained_files.map(p=>p.path);
  const lines = ["name: "+W.workflow_name, "", "on:", "  push:", "    branches:", "      - hia/continuation-20261215", "    paths:",
    ...trigger.map(p=>"      - "+q(p)), "", "permissions:", "  contents: read", "", "jobs:"];
  for (const mode of ["source","native"]) {
    lines.push("  "+mode+":", "    runs-on: "+(mode==="source"?"ubuntu-24.04-arm":"ubuntu-24.04"),
      "    timeout-minutes: "+(mode==="source"?"90":"300"), "    steps:",
      "      - name: Checkout exact current fixed sources",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
      "        with:", "          ref: ${{ github.sha }}", "          path: .truth-owner",
      "          persist-credentials: false", "          fetch-depth: 1", "          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |", ...current.map(p=>"            /"+p),
      "      - name: Checkout fixed original retained Git source carrier",
      "        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803",
      "        with:", "          ref: "+q(W.retained_commit), "          path: .r46",
      "          persist-credentials: false", "          fetch-depth: 1", "          sparse-checkout-cone-mode: false",
      "          sparse-checkout: |", ...retained.map(p=>"            /"+p),
      "      - name: Create fresh "+mode+" scope", "        shell: bash", "        run: |",
      "          set -euo pipefail", "          test -x /usr/bin/python3.12",
      '          truth_owner_scope="$RUNNER_TEMP/heptatorch-truth-owner-$GITHUB_JOB-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
      '          test ! -e "$truth_owner_scope"', '          mkdir -m 700 "$truth_owner_scope"',
      '          printf \'TRUTH_OWNER_SCOPE=%s\\n\' "$truth_owner_scope" >> "$GITHUB_ENV"',
      "      - name: "+(mode==="source"?"Execute complete original truth79/parser32 and Owner400 SOURCE":"Execute same-job SOURCE, two cold53 builds and original native79/158"),
      "        shell: bash", "        working-directory: ${{ github.workspace }}/.truth-owner", "        run: |",
      "          set -euo pipefail",
      "          printf '%s  %s\\n' '"+W.programs.controller.sha256+"' '"+W.programs.controller.path+"' | sha256sum --check",
      "          printf '%s  %s\\n' '@TRUTH_OWNER_INPUT_SHA256@' '"+W.self_path+"' | sha256sum --check",
      "          set +e",
      '          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/.truth-owner/'+W.programs.controller.path+'" '+mode+' \\',
      '            --repository "$GITHUB_WORKSPACE/.truth-owner" --retained-root "$GITHUB_WORKSPACE/.r46" \\',
      '            --input "$GITHUB_WORKSPACE/.truth-owner/'+W.self_path+'" \\',
      "            --input-sha256 '@TRUTH_OWNER_INPUT_SHA256@' --output \"$TRUTH_OWNER_SCOPE/run\" \\",
      '            > "$TRUTH_OWNER_SCOPE/controller.stdout" 2> "$TRUTH_OWNER_SCOPE/controller.stderr"',
      "          truth_owner_exit=$?", "          set -e",
      '          printf \'%s\\n\' "$truth_owner_exit" > "$TRUTH_OWNER_SCOPE/controller.exit"',
      '          exit "$truth_owner_exit"',
      "      - name: Emit complete stopped originals within the original 2 MiB console bound",
      "        if: ${{ always() && env.TRUTH_OWNER_SCOPE != '' }}", "        timeout-minutes: 15",
      "        shell: bash", "        working-directory: ${{ github.workspace }}/.truth-owner", "        run: |",
      "          set -euo pipefail",
      "          printf '%s  %s\\n' '"+W.programs.emitter.sha256+"' '"+W.programs.emitter.path+"' | sha256sum --check",
      '          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/.truth-owner/'+W.programs.emitter.path+'" --directory "$TRUTH_OWNER_SCOPE"',
      "      - name: Preserve all complete sources, process streams, cold products, traces, Owners and failures",
      "        if: ${{ always() && env.TRUTH_OWNER_SCOPE != '' }}",
      "        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
      "        with:", "          name: truth-readonly-owner-"+mode+"-${{ github.run_id }}-${{ github.run_attempt }}",
      "          path: ${{ env.TRUTH_OWNER_SCOPE }}", "          include-hidden-files: true",
      "          if-no-files-found: error", "          retention-days: 7", "          compression-level: 6");
  }
  return lines.join("\n")+"\n";
}
