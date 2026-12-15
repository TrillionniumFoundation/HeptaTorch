#!/usr/bin/env python3
"""Append a separately named compact artifact without changing any existing step."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT/'integration-v2/files'
OUT = ROOT/'integration-compact-v1'
WORKFLOW = '.github/workflows/typed-chain2073-native-baseline.yml'
PACKAGE = 'tools/ci/typed_view_chain218_v1'
CI = 'tools/ci/typed_chain2073_native_ci_v1'
NS = 'typed-chain2073-native-baseline-ci'

def need(ok, rule):
    if not ok: raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f: f.write(raw)

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def main():
    original = (OLD/WORKFLOW).read_bytes()
    need(pin(original) == dict(bytes=21967,sha256='11e1a5d6fb02c774a27eb79bc35dc9f7d9517f208674a09235bfebe691132892',
        git_blob_sha1='009ca1a86d598ca3014ee8b2aae9e9278f44a870'), 'exact complete previously delivered workflow')
    lock = json.loads((OLD/CI/'source-lock.json').read_bytes())
    reference_names = ['report.json','installation-before.json','installation-after.json']
    reference_names += ['producer/'+name for name in ('collect.py','fixed-inputs.json','reference-observer.py','reference.py','reference_support.py')]
    reference_names += ['processes/'+stage+'/'+name for stage in
        ('installation-before','private-interpreter','fixed30-view-chain218','installation-after')
        for name in ('runner.json','runner.stdout','runner.stderr')]
    reference_names += ['reference/'+name for name in ('report.json','observer-report.json','observations.jsonl')]
    need(len(reference_names) == len(set(reference_names)) == 23, 'exact original reference23 census')
    mandatory_runtime = ['ci-before.json','private-copy-manifest.json','private-preparation.json',
        'private-preparation.process.json','private-preparation.stdout','private-preparation.stderr',
        'support-install.json','torch-install.json','private-reference/strict-oracle.lock']
    optional_runtime = ['binding/pair.json','binding/source-recheck.json','binding/reference-recheck.json',
        'binding/execution-binding.json','binding/report.json','after/pair.json','after/report.json',
        'native/failure.json','native/report.json','replay/report.json',
        'ci-before-failure.json','ci-bind-failure.json','ci-after-failure.json']
    source_names = sorted([name for name in lock['files'] if name.startswith(PACKAGE+'/')]
        +[CI+'/ci.py',CI+'/README.md',CI+'/source-lock.json',WORKFLOW,
          'compatibility/pytorch-official-wheel-members.json','compatibility/pytorch-oracle-lock.json',
          'compatibility/pytorch-reference-requirements.txt','tests/current_runtime_process.py',
          'tests/pinned_reference_custody.py','tests/rankn_float_copysign_v1/reference_environment.py',
          'tools/strict_private_reference_v1/prepare.py','tools/strict_private_reference_v1/capture.py',
          'tools/strict_private_reference_v1/private-site-packages.pth','tools/archive_evidence.py'])
    need(len(source_names) == len(set(source_names)) == 40, '26 frozen gate sources plus14 explicit custody/CI sources')
    runtime_prefix = 'runner-temp/'+NS+'/'
    reference = [runtime_prefix+'chain-reference/'+name for name in reference_names]
    mandatory = [runtime_prefix+name for name in mandatory_runtime]
    optional = [runtime_prefix+name for name in optional_runtime]
    sources = ['workspace/'+name for name in source_names]
    process_directory = 'runner-temp/combined-ci/stage-processes'
    includes = reference+mandatory+optional+[process_directory]+sources
    need(len(includes) == len(set(includes)) == 86, 'fixed86 disjoint compact selections')
    required_on_reference_success = reference+mandatory+sources
    # The existing complete archive and upload tail remains a byte-for-byte prefix.
    check_source = '''import hashlib, json, os
from pathlib import Path
root = Path(os.environ['RUNNER_TEMP'])/'typed-chain2073-reference-compact-evidence'
manifest_raw = (root/'manifest.json').read_bytes()
m = json.loads(manifest_raw)
expected = '''+repr(includes)+'''
required = '''+repr(required_on_reference_success)+'''
assert m['schema'] == 'heptatorch-evidence-archive-v1'
assert m['qualification'] == 'transport-only' and m['requested_inputs'] == expected
assert len(expected) == len(set(expected)) == 86
rows = m['members']; names = [row['path'] for row in rows]
assert len(names) == len(set(names))
files = {row['path']: row for row in rows if row['kind'] == 'file'}
assert all(row['kind'] in ('file','directory') for row in rows)
assert not any(row.get('hardlink_to') for row in rows)
for name in names:
    assert name in expected or name.startswith('runner-temp/combined-ci/stage-processes/')
    assert '/installed-reference/' not in name and '/wheels/' not in name
    assert '/private-reference/' not in name or name.endswith('/private-reference/strict-oracle.lock')
    assert not name.endswith(('.whl','.o','.hepta'))
missing = set(m['missing_inputs'])
assert missing <= set(expected) and set(files) | missing >= set(expected)-{'runner-temp/combined-ci/stage-processes'}
complete = os.environ['REFERENCE_OUTCOME'] == 'success'
if complete:
    assert set(required) <= set(files) and not (set(required) & missing)
    assert {name for name in files if '/chain-reference/' in name} == set('''+repr(reference)+''')
archive = root/'native-evidence.tar'
actual_bytes = 0; digest = hashlib.sha256()
with archive.open('rb') as stream:
    while True:
        chunk = stream.read(1048576)
        if not chunk: break
        actual_bytes += len(chunk)
        assert actual_bytes <= 128*1024*1024, 'compact transport exceeds declared128MiB ceiling'
        digest.update(chunk)
assert actual_bytes == m['archive']['size'] and digest.hexdigest() == m['archive']['sha256']
report = dict(schema='heptatorch.reference30.compact-transport.v1',
    status='COMPLETE_REFERENCE23_TRANSPORT' if complete else 'PARTIAL_REFERENCE_TRANSPORT',
    original_reference_outcome=os.environ['REFERENCE_OUTCOME'],
    reference23_complete=complete, original_snapshots_not_rewritten=True,
    original_full_archive_and_upload_unchanged=True,
    source_selections='''+repr(sources)+''', required_on_reference_success=required,
    selections=expected, missing_inputs=m['missing_inputs'],
    archive_bytes=actual_bytes, archive_sha256=digest.hexdigest(),
    manifest_bytes=len(manifest_raw),manifest_sha256=hashlib.sha256(manifest_raw).hexdigest(),
    whole_payload_file_count=len(files),whole_payload_bytes=sum(row['size']for row in files.values()),
    original_reference_rows=30, original_fields_per_snapshot=17,
    snapshots_and_case_values='complete original observations.jsonl; no reconstruction or normalization',
    bulky_bodies_excluded_only_from_extra_artifact=['official wheel','public and private installed file bodies'],
    numerical_qualification=False, installed_bodies_reverified_by_this_transport=False,
    original_full_artifact_retains_installed_bodies=True, no_reference_or_native_execution=True)
raw = (json.dumps(report,sort_keys=True,indent=2)+'\\n').encode()
fd = os.open(root/'compact-selection.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,'wb') as output: output.write(raw)
assert (root/'compact-selection.json').read_bytes() == raw
print(json.dumps({key:report[key]for key in ('status','archive_bytes','archive_sha256','manifest_bytes','manifest_sha256','whole_payload_file_count','whole_payload_bytes','missing_inputs')},sort_keys=True))
'''
    ast.parse(check_source); compile(check_source,'compact-reference-transport-check','exec')
    append = '''      - name: Archive an additional compact complete reference record set
        id: compact_reference_archive
        if: always()
        shell: bash
        env:
          REFERENCE_OUTCOME: ${{ steps.original_reference.outcome }}
        run: |
          set -euo pipefail
          python3.12 -I -S -B tools/archive_evidence.py \\
            --output "$RUNNER_TEMP/typed-chain2073-reference-compact-evidence" \\
            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\
'''+''.join('            --include '+name+' \\\n' for name in includes)
    append = append[:-3]+'\n'+'''          python3.12 -I -S -B - <<'PY'
'''+''.join('          '+line+'\n' for line in check_source.splitlines())+'''          PY
      - name: Upload compact reference observations custody and source bindings
        id: compact_reference_upload
        if: always()
        continue-on-error: true
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: typed-chain2073-reference-compact-${{ github.run_id }}-${{ github.run_attempt }}
          path: |
            ${{ runner.temp }}/typed-chain2073-reference-compact-evidence/native-evidence.tar
            ${{ runner.temp }}/typed-chain2073-reference-compact-evidence/manifest.json
            ${{ runner.temp }}/typed-chain2073-reference-compact-evidence/SHA256SUMS
            ${{ runner.temp }}/typed-chain2073-reference-compact-evidence/compact-selection.json
          if-no-files-found: error
          compression-level: 6
          retention-days: 14
      - name: Require the separately finalized compact artifact
        if: always()
        shell: bash
        env:
          COMPACT_ARCHIVE_OUTCOME: ${{ steps.compact_reference_archive.outcome }}
          COMPACT_UPLOAD_OUTCOME: ${{ steps.compact_reference_upload.outcome }}
          COMPACT_ARTIFACT_ID: ${{ steps.compact_reference_upload.outputs.artifact-id }}
          COMPACT_ARTIFACT_DIGEST: ${{ steps.compact_reference_upload.outputs.artifact-digest }}
        run: |
          set -euo pipefail
          test "$COMPACT_ARCHIVE_OUTCOME" = success
          test "$COMPACT_UPLOAD_OUTCOME" = success
          [[ "$COMPACT_ARTIFACT_ID" =~ ^[1-9][0-9]*$ ]]
          [[ "$COMPACT_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$ ]]
          printf 'Additional reference30 compact artifact %s SHA-256 %s retains complete raw observations, four supervised processes, private before/after reports, copy inventory and source bindings. It excludes wheel/installed file bodies only from this extra archive; the original full artifact remains required. Original native/reference failures are not changed.\\n' \\
            "$COMPACT_ARTIFACT_ID" "$COMPACT_ARTIFACT_DIGEST" >> "$GITHUB_STEP_SUMMARY"
'''
    after = original + append.encode()
    need(after[:len(original)] == original and after[len(original):] == append.encode(), 'one insertion whole inverse')
    publication = []
    for name in sorted([p.relative_to(OLD).as_posix() for p in (OLD/PACKAGE).rglob('*') if p.is_file()]
                       +[WORKFLOW,CI+'/ci.py',CI+'/source-lock.json',CI+'/README.md']):
        raw = after if name == WORKFLOW else (OLD/name).read_bytes()
        publication.append(dict(path=name,mode='100644',**pin(raw)))
    need(len(publication) == 30, 'same30 publication paths')
    result = dict(schema='heptatorch.reference30.compact-artifact-delta.v1',
        original_baseline_master=dict(bytes=15957,sha256='039fb52580bbc6078506a4508beb3d7df584e57ca47df91fdbaaa2ea24636306',git_blob_sha1='a53c694311e771218aa7716bc4f2ea9447445b80'),
        whole_edit=dict(before_text=original.decode(),after_text=after.decode(),insertion=append,
                        offset_bytes=len(original),before=pin(original),after=pin(after)),
        whole_inverse=True,unchanged_publication_files=29,publication_files=publication,
        reference_members=reference_names,selected_sources=source_names,compact_includes=includes,
        required_on_reference_success=required_on_reference_success,
        optional_failure_or_actual_binding_paths=optional,complete_inline_checker=check_source,
        raw_size_estimate=dict(range_MiB=[10,40],status='estimate, not actual run evidence',
            reasoning='private copy manifest dominates; exact23 records and40 selected source files exclude both installation trees and the wheel; all actual sizes are emitted',
            hard_archive_max_bytes=128*1024*1024,compression_estimate_MiB=[2,10]),
        source_lock_changed=False,original_66_inputs_unchanged_except_workflow=True,
        native_and_reference_and_comparator_changed=False,original_archive_and_upload_entire_prefix_unchanged=True,
        current_actual_ci=None,full_reference_body_not_yet_collected=True)
    put(OUT/'files'/WORKFLOW,after)
    put(OUT/'compact-delta-review.json',encoded(result))
    put(OUT/'compact-inline-check.py',check_source.encode())
    put(OUT/'publication-manifest.json',encoded(publication))
    put(OUT/'plain-tree.json',encoded([dict(path=r['path'],mode=r['mode'],type='blob',sha=r['git_blob_sha1'])for r in publication]))
    print(json.dumps(dict(status='COMPACT_WORKFLOW_APPEND_ONLY',workflow=pin(after),selections=len(includes),reference_files=len(reference_names),source_files=len(source_names),publication_files=30),sort_keys=True))

if __name__ == '__main__': main()
