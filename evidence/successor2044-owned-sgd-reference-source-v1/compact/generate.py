from pathlib import Path
import ast
import hashlib
import json
import subprocess
import yaml

ROOT=Path('/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd2044_v1')
OUT=Path(__file__).resolve().parent
PATH='.github/workflows/successor2044-owned-sgd-reference.yml'

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

before=(ROOT/'repository'/PATH).read_text()
assert pin(before.encode())==dict(bytes=11889,sha256='46304ccc249e1eb3cd01aace272625204da76ed0ac40f174840d263bb13c17b1',git_blob_sha1='07d2f874c7873104cbb378f3617edb8086506c39')
addition='''      - name: Preserve an independent complete original-record subset
        if: always()
        shell: bash
        run: |
          set -euo pipefail
          python3.12 -I -S -B tools/archive_evidence.py \\
            --output "$RUNNER_TEMP/successor2044-owned-sgd-reference-records" \\
            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\
            --include runner-temp/successor2044-owned-sgd-reference-ci/before.json \\
            --include runner-temp/successor2044-owned-sgd-reference-ci/after.json \\
            --include runner-temp/successor2044-owned-sgd-reference-ci/reference \\
            --include runner-temp/successor2044-owned-sgd-reference-ci/capture-controls \\
            --include runner-temp/combined-ci/stage-processes \\
            --include workspace/tests/successor2044_owned_sgd_reference_v1 \\
            --include workspace/tools/ci/successor2044_owned_sgd_reference_v1 \\
            --include workspace/.github/workflows/successor2044-owned-sgd-reference.yml \\
            --include workspace/compatibility/pytorch-official-wheel-members.json \\
            --include workspace/compatibility/pytorch-oracle-lock.json \\
            --include workspace/compatibility/pytorch-reference-requirements.txt \\
            --include workspace/compatibility/upstream-lock.json \\
            --include workspace/tests/check_stage_capture.py \\
            --include workspace/tests/current_runtime_process.py \\
            --include workspace/tests/pinned_reference_custody.py \\
            --include workspace/tests/prepare_independent_reference_wheel.py \\
            --include workspace/tests/pytorch_oracle.py \\
            --include workspace/tools/archive_evidence.py \\
            --include workspace/tools/strict_private_reference_v1/capture.py \\
            --include workspace/build/pytorch-install.json \\
            --include workspace/build/pytorch-reference-support-install.json
      - name: Upload original observations and complete custody records separately
        id: compact-records
        if: always()
        continue-on-error: true
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: successor2044-owned-sgd-reference-records-${{ github.run_id }}-${{ github.run_attempt }}
          path: |
            ${{ runner.temp }}/successor2044-owned-sgd-reference-records/native-evidence.tar
            ${{ runner.temp }}/successor2044-owned-sgd-reference-records/manifest.json
            ${{ runner.temp }}/successor2044-owned-sgd-reference-records/SHA256SUMS
          if-no-files-found: error
          compression-level: 6
          retention-days: 14
      - name: Require a finalized independent original-record artifact
        if: always()
        shell: bash
        env:
          RECORD_OUTCOME: ${{ steps.compact-records.outcome }}
          RECORD_ARTIFACT_ID: ${{ steps.compact-records.outputs.artifact-id }}
          RECORD_ARTIFACT_DIGEST: ${{ steps.compact-records.outputs.artifact-digest }}
        run: |
          set -euo pipefail
          test "$RECORD_OUTCOME" = success
          [[ "$RECORD_ARTIFACT_ID" =~ ^[1-9][0-9]*$ ]]
          [[ "$RECORD_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$ ]]
          printf 'Independent original-record artifact %s, SHA-256 %s. Complete original24, all five schedules, raw process and custody records, before/after member lists, copied interpreter entities and bound sources; no wheel or installed directory in this additional subset.\\n' \\
            "$RECORD_ARTIFACT_ID" "$RECORD_ARTIFACT_DIGEST" >> "$GITHUB_STEP_SUMMARY"
          printf 'The unchanged complete evidence artifact remains required. This transport adds no observed or native PASS and preserves all original failed and partial records.\\n' >> "$GITHUB_STEP_SUMMARY"
'''
after=before+addition
old=yaml.load(before,Loader=yaml.BaseLoader);new=yaml.load(after,Loader=yaml.BaseLoader)
old_steps=old['jobs']['official_reference']['steps'];new_steps=new['jobs']['official_reference']['steps']
assert len(old_steps)==11 and len(new_steps)==14 and old_steps==new_steps[:11]
new_check=json.loads(json.dumps(new));new_check['jobs']['official_reference']['steps']=new_steps[:11]
assert new_check==old and after[:-len(addition)]==before
assert all(x.get('if')=='always()'for x in new_steps[11:])
records_script=new_steps[11]['run']
assert any(line.strip().rstrip('\\').rstrip()=='--include runner-temp/successor2044-owned-sgd-reference-ci/reference'
           for line in records_script.splitlines())
assert '--include workspace/build/pytorch-reference-wheel.whl' not in records_script
assert '--include workspace/build/pytorch-reference-installed' not in records_script
assert '--include runner-temp/successor2044-owned-sgd-reference-ci/oracle' not in records_script
scripts=[]
for i,step in enumerate(new_steps):
    if 'run'not in step:continue
    script=OUT/('step-'+str(i+1)+'.sh');script.write_text(step['run'])
    call=subprocess.run(['/bin/bash','-n',str(script)],capture_output=True)
    scripts.append(dict(step=i+1,exit_code=call.returncode,stdout=call.stdout.decode(),stderr=call.stderr.decode()))
    assert call.returncode==0
workflow=OUT/'successor2044-owned-sgd-reference.yml';workflow.write_text(after)
review=dict(schema='heptatorch.owned-sgd.reference-compact-records-workflow-delta.v1',status='STATIC_ONLY_UNEXECUTED',
    original_reference19_master=dict(git_blob_sha1='0e0aaec539150dbe62aa4a05c1516ee840ad835d',bytes=6557,sha256='a07faad55807f049c9e9860555ae4a55454f93d35ad43f47b2e576b08b46137f'),
    path=PATH,before=dict(pin(before.encode()),text=before),after=dict(pin(after.encode()),text=after),
    edits=[dict(operation='append',after_complete_text=addition,whole_prefix_unchanged=True)],
    exact_unchanged_steps=11,appended_steps=3,other18_source_bodies_unchanged=True,
    kept_records=['reference/original24/observations.json','reference/schedule5/observations.json','reference/original24-execution/*','reference/schedule5-execution/*','reference/*/reference-custody/*','reference/reference-results.json','reference/records.json','before.json','after.json','capture-controls/*','stage-processes/*','all original reference19 sources and11 dependencies','original private install reports'],
    exclusions_only_from_additional_subset=['private oracle installed directory','build/pytorch-reference-wheel.whl','build/pytorch-reference-installed'],
    original_large_evidence_archive_and_terminal_gate_unchanged=True,
    all_original_copied_python_binary_records_retained=True,
    archive_helper=dict(git_blob_sha1='4419019b27ec187040e0252e89b864539e2b5a37',bytes=10190,sha256='5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796'),
    validation=dict(full_YAML_old_steps_and_nonsteps_equal=True,whole_append_inverse=True,all_run_shells=scripts,
                    AST_or_product_or_workflow_execution=False),
    actual_reference_H_or_CI_or_native=None)
(OUT/'review.json').write_text(json.dumps(review,indent=2,sort_keys=True)+'\n')
result=dict(status='PASS_STATIC_APPEND_ONLY',workflow=pin(after.encode()),review=pin((OUT/'review.json').read_bytes()),
            original_steps=len(old_steps),new_steps=len(new_steps),bash_n_scripts=len(scripts),executed_workflow=False)
(OUT/'static-result.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True))
