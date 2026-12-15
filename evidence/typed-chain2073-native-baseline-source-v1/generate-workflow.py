#!/usr/bin/env python3
"""Assemble the reviewed original cold and reference stages with explicit new binding."""
import ast, difflib, hashlib, json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parent
STAGE=ROOT/'integration-v2';REPO=STAGE/'files'
P='tools/ci/typed_view_chain218_v1';C='tools/ci/typed_chain2073_cold_v1';N='tools/ci/typed_chain2073_native_ci_v1'
W='.github/workflows/typed-chain2073-native-baseline.yml';NS='typed-chain2073-native-baseline-ci'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def js(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
def need(ok,message):
    if not ok:raise AssertionError(message)
def step(source,name):
    start=source.index('      - name: '+name+'\n')
    end=source.find('      - name:',start+1)
    return source[start:]if end<0 else source[start:end]
cold=(ROOT/'cold2073-workflow.yml').read_text()
ref=(ROOT/'reference30-workflow-exact.yml').read_text()
readme='''# Original 2073 baseline: actual 30-row reference and 44 native children

This entry keeps the frozen 2,073-function candidate and its independently observed
7,974,912-byte ELF `d6d59384428b26864395ffec4bc3fb6c4ceaaf33277b4b76b150b3597580e1eb`.
It runs the original formal SOURCE partition and two independent 38-object builds,
then verifies all 120 artifact bodies, all 78 compiler/linker processes, and the
complete source and tool inventories. The original toolchain, 16-parameter parser
limit, per-process limits, fresh output rules, and byte comparisons are unchanged.

The official installation block is inherited from the original reference-only
workflow with only its runner-temp namespace replaced. The same five frozen
reference sources capture all 30 rows in a newly copied private interpreter. The
original complete custody reader checks both 12,567-member installation inventories,
all four supervised processes, the complete observations and all 17 snapshot fields.
The earlier printed 12-field gradient summary is never substituted for those records.

The external execution binding fills exactly the template's 12 null slots and its
state. All values come from this run's original files and complete readers. Fields
named `source_root`, `cold_root`, and `reference_root` identify independently checked
CI receipts; they are explicitly **not** ROOT's human review signature. There is no
source self-hash cycle and no guessed future artifact identity. The 26-file gate has
one narrow draft reader correction: the inner frame loop now uses `frame_row` so it
cannot overwrite the outer recipe. Its manifest changes only that reader pin. All
original numerical, Owner, lifetime, refusal and rollback predicates are unchanged.

The plan is 26 supported lifetimes, four independent candidate-domain refusals, and
14 native controls. The original qualifier stops on its first failure. Therefore
44 is a planned population until the actual report and whole-record replay prove it.
Known original-2073 differences remain visible: official nonempty direct-leaf fan-in
gradient Versions and layouts, and empty fan-in strides, differ from this baseline.
No assertion, expected value, reference row or HIA body is changed to hide them.

On success, the original full pure reader replays every frame, whole Owner object,
status, snapshot, identity relation, rollback and release. On failure, the failure and
partial records are preserved; no success report is synthesized. The final reader
rechecks the entire original cold pair, every source, and full reference custody,
and returns failure when the native baseline failed. Complete raw artifacts and stage
receipts are archived on either path. An evidence upload retry retries only upload.

The workflow runs only for the exact closure branch and exact input paths. It does
not cancel an in-progress run; GitHub may replace an older pending run in that group.
This finite baseline does not claim general autograd compatibility, historical native
qualification, or qualification of a later corrected candidate.
'''
put(REPO/N/'README.md',readme.encode())
files={str(p.relative_to(REPO)):pin(p.read_bytes())for p in sorted(REPO.rglob('*'))if p.is_file()}
need(len(files)==64,'62 frozen inputs plus2 new source files')
lock=dict(schema='heptatorch.typed-chain2073.native-ci-source-lock.v1',
    source=dict(bytes=6508671,sha256='1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c',git_blob_sha1='09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9'),
    elf=dict(bytes=7974912,sha256='d6d59384428b26864395ffec4bc3fb6c4ceaaf33277b4b76b150b3597580e1eb',git_blob_sha1='fd9d8bc8ca4bba620d2168faebf2836a90a127d9'),
    files=files,lock_excluded_from_own_hash=True,workflow_bound_before_and_after=True)
lock_raw=js(lock);put(REPO/N/'source-lock.json',lock_raw);lp=pin(lock_raw);cp=files[N+'/ci.py']
header='''name: Original2073 baseline30 official reference and44 native children

on:
  push:
    branches: [codex/hia-native-20261210-closure]
    paths:
'''+''.join('      - '+name+'\n'for name in sorted([W,N+'/source-lock.json',*files]))+'''
permissions:
  contents: read

concurrency:
  group: typed-chain2073-native-baseline-${{ github.ref }}
  cancel-in-progress: false

jobs:
  original2073-baseline:
    runs-on: ubuntu-24.04
    timeout-minutes: 180
    defaults:
      run:
        shell: python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}
    env:
      ATEN_CPU_CAPABILITY: avx2
      OMP_NUM_THREADS: "1"
      MKL_NUM_THREADS: "1"
      OPENBLAS_NUM_THREADS: "1"
    steps:
      - name: Check out the exact candidate
        uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
        with:
          persist-credentials: false
          fetch-depth: 1
'''
capture=step(ref,'Check captured runtime discovery and process isolation').replace('typed-view-chain218-reference-ci',NS)
bootstrap='''      - name: Verify whole source lock and all Python syntax
        id: source_lock
        run: |
          python3.12 -I -S -B - <<'PY'
          import hashlib
          from pathlib import Path
          fixed = '''+repr({N+'/ci.py':cp,N+'/source-lock.json':lp})+'''
          for name, wanted in fixed.items():
              raw = Path(name).read_bytes()
              actual = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\\0'+raw).hexdigest())
              assert actual == wanted, name
          PY
          python3.12 -I -S -B "$GITHUB_WORKSPACE/'''+N+'''/ci.py" before \\
            --repository "$GITHUB_WORKSPACE" --root "$RUNNER_TEMP/'''+NS+'''"
'''
names=['Run the complete original parser and independently verify all38 formal SOURCE units',
       'First38 fresh objects and a new link from the complete2073 source',
       'Second38 fresh objects and an independent new link']
# The first exact name is discovered from the complete inherited source, not invented.
source_name=re.search(r'      - name: ([^\n]+)\n(?:        [^\n]+\n)*?        run: \|\n          python3.12 -I -S -B "\$GITHUB_WORKSPACE/tools/ci/typed_chain2073_cold_v1/source.py"',cold)
need(source_name is not None,'original formal SOURCE step located')
names[0]=source_name.group(1)
segments=[];inverse=[]
for name in names:
    old=step(cold,name);new=old.replace('typed-chain2073-source-cold-ci',NS)
    need(new.replace(NS,'typed-chain2073-source-cold-ci')==old,'entire cold stage inverse')
    segments.append(new);inverse.append(dict(role=name,before=old,after=new))
install_before=step(ref,'Install fixed official Torch and copy a complete independent interpreter')
install=install_before.replace('typed-view-chain218-reference-ci',NS)
collect_before=step(ref,'Collect 26 chains and 4 independent domain observations under private custody')
collect=collect_before.replace('typed-view-chain218-reference-ci',NS)
for name,old,new in [('official-installation',install_before,install),('original30-collector',collect_before,collect)]:
    need(new.replace(NS,'typed-view-chain218-reference-ci')==old,'entire original reference stage inverse')
    inverse.append(dict(role=name,before=old,after=new))
binding='''      - name: Rebind all120 cold artifacts and complete official reference custody
        id: binding
        run: |
          python3.12 -I -S -B "$GITHUB_WORKSPACE/'''+N+'''/ci.py" bind \\
            --repository "$GITHUB_WORKSPACE" --root "$RUNNER_TEMP/'''+NS+'''"
      - name: Execute unchanged2073 strict finite30 and14 native controls
        id: native
        run: |
          python3.12 -I -S -B "$GITHUB_WORKSPACE/'''+P+'''/native/qualify.py" \\
            --binding "$RUNNER_TEMP/'''+NS+'''/binding/execution-binding.json" \\
            --build "$RUNNER_TEMP/'''+NS+'''/first" \\
            --reference "$RUNNER_TEMP/'''+NS+'''/chain-reference" \\
            --repository "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/'''+NS+'''/native"
      - name: Replay every original successful native record and17 fields
        id: replay
        if: ${{ !cancelled() && steps.native.outcome == 'success' }}
        run: |
          python3.12 -I -S -B "$GITHUB_WORKSPACE/'''+P+'''/native/replay.py" \\
            --native "$RUNNER_TEMP/'''+NS+'''/native" \\
            --binding "$RUNNER_TEMP/'''+NS+'''/binding/execution-binding.json" \\
            --build "$RUNNER_TEMP/'''+NS+'''/first" \\
            --reference "$RUNNER_TEMP/'''+NS+'''/chain-reference" \\
            --repository "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/'''+NS+'''/replay"
      - name: Recheck all original sources custody and both cold builds after the baseline
        id: after
        if: ${{ !cancelled() && steps.binding.outcome == 'success' }}
        run: |
          python3.12 -I -S -B "$GITHUB_WORKSPACE/'''+N+'''/ci.py" after \\
            --repository "$GITHUB_WORKSPACE" --root "$RUNNER_TEMP/'''+NS+'''"
'''
archive='''      - name: Preserve complete original baseline successes and failures
        if: always()
        shell: bash
        run: |
          set -euo pipefail
          python3.12 -I -S -B tools/archive_evidence.py \\
            --output "$RUNNER_TEMP/typed-chain2073-native-baseline-evidence" \\
            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\
            --include runner-temp/'''+NS+''' \\
            --include runner-temp/combined-ci/stage-processes \\
'''+''.join('            --include workspace/'+name+' \\\n'for name in sorted([W,N+'/source-lock.json',*files]))
archive=archive[:-3]+'\n'
tail=ref[ref.index('      - name: Upload complete raw evidence'):]
tail=tail.replace('typed-view-chain218-reference-evidence','typed-chain2073-native-baseline-evidence').replace('typed-view-chain218-reference-${{','typed-chain2073-native-baseline-${{')
tail=tail.replace("Typed view-chain218 reference-only evidence:","Original2073 finite baseline evidence:")
start=tail.index("          printf 'Scope:")
tail=tail[:start]+"          printf 'Scope: original2073/38 units/120 complete artifacts, a fresh exact30 official reference and unchanged planned44 native children. Original numeric failures remain failures. Complete17 fields, Owner, Versions, strides and release predicates are unchanged; no historical qualification is transferred. See the original native and after reports for actual completion.\\n' >> \"$GITHUB_STEP_SUMMARY\"\n"
workflow=header+capture+bootstrap+''.join(segments)+install+collect+binding+archive+tail
put(REPO/W,workflow.encode())
newfiles={n:pin((REPO/n).read_bytes())for n in (W,N+'/ci.py',N+'/source-lock.json',N+'/README.md',P+'/native/replay.py',P+'/source-manifest.json')}
put(STAGE/'workflow-derivation.json',js(dict(schema='heptatorch.typed-chain2073.native-ci-inherited-stages.v1',
    cold_parent_workflow=cold,reference_parent_workflow=ref,after_workflow=workflow,
    inherited_stage_whole_inverses=inverse,source_lock=lock,new_publication_endpoints=newfiles,
    source_and_toolchain_bodies_unchanged=True,official_installation_body_only_namespace_changed=True,
    original_30_recipes_and_all17_predicates_unchanged=True,actual_next_execution=None)))
print(json.dumps(dict(status='FULL_INTEGRATION_WORKFLOW_GENERATED',source_lock=lp,workflow=pin(workflow.encode()),locked_inputs=len(files),changed_endpoints=newfiles),sort_keys=True))
