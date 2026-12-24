function buildClassifierWorkflow(W) {
  const P="continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/";
  const paths=[...W.files.map(p=>p.path),P+"workflow-input.json",W.workflow_path].sort();
  if (paths.length!==24 || new Set(paths).size!==24) throw new Error("exact24 checkout paths");
  const yaml=String.raw`name: Classifier lazy parsing complete SOURCE

on:
  push:
    branches:
      - hia/continuation-20261215
    paths:
      - '.github/workflows/hia-classifier-lazy-parse-source.yml'
      - 'continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/**'
      - 'continuation/joint_classifier_lazy_parse_v1/compare_classifier.py'
      - 'continuation/joint_classifier_lazy_parse_v1/input.json'
      - 'continuation/joint_classifier_lazy_parse_v1/candidate/source_controls.py'
      - 'continuation/joint_classifier_lazy_parse_v1/complete-derivation.json'
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: classifier-lazy-source-@@{{ github.ref }}
  cancel-in-progress: false

jobs:
  classifier-lazy-source:
    runs-on: ubuntu-24.04-arm
    timeout-minutes: 50
    steps:
      - name: Check out all fixed original and candidate SOURCE files
        id: current
        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
        with:
          ref: @@{{ github.sha }}
          fetch-depth: 1
          persist-credentials: false
          sparse-checkout-cone-mode: false
          sparse-checkout: |
@SPARSE@
      - name: Allocate a fresh external classifier evidence scope
        id: scope
        shell: bash
        run: |
          set -euo pipefail
          classifier_scope="$RUNNER_TEMP/heptatorch-joint-classifier-lazy-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
          test ! -e "$classifier_scope"
          test ! -L "$classifier_scope"
          mkdir -m 700 "$classifier_scope"
          printf 'CLASSIFIER_LAZY_SCOPE=%s\n' "$classifier_scope" >>"$GITHUB_ENV"
      - name: Compare all original and candidate cases then independently read stopped outputs
        id: comparison
        timeout-minutes: 47
        shell: bash
        run: |
          set -euo pipefail
          cd "$GITHUB_WORKSPACE"
          set +e
          sha256sum --check >"$CLASSIFIER_LAZY_SCOPE/workflow-pins.stdout" 2>"$CLASSIFIER_LAZY_SCOPE/workflow-pins.stderr" <<'PINS'
          @WORKFLOW_INPUT_SHA256@  continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/workflow-input.json
          @RUNNER_SHA256@  continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/run_source.py
          PINS
          pin_code=$?
          printf '%s\n' "$pin_code" >"$CLASSIFIER_LAZY_SCOPE/workflow-pins.exit"
          if test "$pin_code" -eq 0; then
            /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/run_source.py" \
              --repository "$GITHUB_WORKSPACE" \
              --input "$GITHUB_WORKSPACE/continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/workflow-input.json" \
              --input-sha256 @WORKFLOW_INPUT_SHA256@ --scope "$CLASSIFIER_LAZY_SCOPE" \
              >"$CLASSIFIER_LAZY_SCOPE/parent.stdout" 2>"$CLASSIFIER_LAZY_SCOPE/parent.stderr"
            parent_code=$?
          else
            parent_code=$pin_code
          fi
          printf '%s\n' "$parent_code" >"$CLASSIFIER_LAZY_SCOPE/parent.exit"
          set -e
          exit "$parent_code"
      - name: Emit one bounded complete transcript after both children stopped
        if: @@{{ always() && steps.current.outcome == 'success' && steps.scope.outcome == 'success' }}
        timeout-minutes: 3
        shell: bash
        run: |
          set -euo pipefail
          cd "$GITHUB_WORKSPACE"
          /usr/bin/python3.12 -I -S -B "$GITHUB_WORKSPACE/continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/emit_outputs.py" \
            --repository "$GITHUB_WORKSPACE" \
            --input "$GITHUB_WORKSPACE/continuation/joint_classifier_lazy_parse_v1/source-workflow-v1/workflow-input.json" \
            --input-sha256 @WORKFLOW_INPUT_SHA256@ --scope "$CLASSIFIER_LAZY_SCOPE"
      - name: Preserve complete inputs to readback and all failures
        if: @@{{ always() && steps.scope.outcome == 'success' }}
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: classifier-lazy-source-@@{{ github.run_id }}-@@{{ github.run_attempt }}
          path: @@{{ env.CLASSIFIER_LAZY_SCOPE }}
          include-hidden-files: true
          if-no-files-found: error
          compression-level: 0
          retention-days: 30
`;
  return yaml.replaceAll("@@{{","$"+"{{").replace("@SPARSE@",paths.map(p=>"            /"+p).join("\n"))
    .replace("@RUNNER_SHA256@",W.programs.runner.sha256);
}
