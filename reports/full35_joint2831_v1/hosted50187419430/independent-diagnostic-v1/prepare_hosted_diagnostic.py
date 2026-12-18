#!/usr/bin/env python3
"""Prepare, but do not launch, a read-only old-artifact extraction workflow."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('/dev/shm/heptatorch-joint50187419430-inputs-c10d-v1')
OUT = ROOT / 'hosted-extractor-candidate-v1'
ORIGINAL = '8a8cc648a55f3d992ccd03a11f9583c8e9766fde1d743a7c21019adc31f6b79d'

def sha(b):
    return hashlib.sha256(b).hexdigest()

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == raw, path
    else:
        path.write_bytes(raw)
    return {'bytes': len(raw), 'sha256': sha(raw)}

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def main():
    basis = (ROOT / 'download_and_extract.py').read_bytes()
    assert len(basis) == 12259 and sha(basis) == ORIGINAL
    edits = [
        ('independent hosted output directory',
         'ROOT = Path("/tmp/heptatorch-joint50187419430-failure-readback-c10d-v1")',
         'ROOT = Path(os.environ["DIAGNOSTIC_OUTPUT"]).absolute()'),
        ('independent diagnostic execution metadata',
         'credential_values_read=False, archive_uri_or_credentials_logged=False)',
         'credential_values_read=False, archive_uri_or_credentials_logged=False,\n'
         '        diagnostic_execution_run_id=os.environ.get("GITHUB_RUN_ID"),\n'
         '        diagnostic_execution_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),\n'
         '        diagnostic_execution_commit=os.environ.get("GITHUB_SHA"))'),
    ]
    current = basis.decode()
    applied = []
    for label, before, after in edits:
        assert current.count(before) == 1 and after not in current
        current = current.replace(before, after, 1)
        applied.append({'label': label, 'before': before, 'after': after, 'count': 1})
    raw = current.encode()
    inverse = current
    for row in reversed(applied):
        assert inverse.count(row['after']) == 1
        inverse = inverse.replace(row['after'], row['before'], 1)
    assert inverse.encode() == basis
    ast.parse(raw)
    old = {n.name: ast.get_source_segment(basis.decode(), n) for n in ast.parse(basis).body
           if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new = {n.name: ast.get_source_segment(current, n) for n in ast.parse(raw).body
           if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert set(old) == set(new)
    unchanged = sorted(n for n in old if old[n] == new[n])
    assert sorted(set(old) - set(unchanged)) == ['main']
    runner_path = 'tools/ci/joint50187419430_diagnostic_v1/run.py'
    workflow_path = '.github/workflows/hia-joint50187419430-artifact-diagnostic.yml'
    workflow = {
        'name': 'Read complete original joint50187419430 failure artifact',
        'on': {'push': {'branches': ['evidence/joint50187419430-artifact-diagnostic-v1'],
                        'paths': [runner_path, workflow_path]}},
        'permissions': {'contents': 'read', 'actions': 'read'},
        'concurrency': {'group': 'joint50187419430-original-artifact-diagnostic-v1',
                        'cancel-in-progress': False},
        'jobs': {'read_original': {
            'runs-on': 'ubuntu-24.04', 'timeout-minutes': 30,
            'env': {'DIAGNOSTIC_OUTPUT': '${{ runner.temp }}/joint50187419430-original-artifact-diagnostic-v1'},
            'steps': [
                {'name': 'Checkout only the diagnostic reader',
                 'uses': 'actions/checkout@11d5960a326750d5838078e36cf38b85af677262',
                 'with': {'fetch-depth': 1, 'persist-credentials': False, 'path': 'diagnostic-driver',
                          'sparse-checkout-cone-mode': False, 'sparse-checkout': runner_path}},
                {'name': 'Download and fully read the fixed existing artifact',
                 'env': {'GH_TOKEN': '${{ github.token }}'},
                 'run': 'python3 -I -S -B diagnostic-driver/' + runner_path},
                {'name': 'Preserve complete selected originals and diagnostic receipts',
                 'if': 'always()',
                 'uses': 'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
                 'with': {'name': 'joint50187419430-original-failure-diagnostic-${{ github.run_id }}-${{ github.run_attempt }}',
                          'if-no-files-found': 'error', 'include-hidden-files': True,
                          'retention-days': 30, 'compression-level': 9, 'overwrite': False,
                          'path': '\n'.join([
                              '${{ env.DIAGNOSTIC_OUTPUT }}/Selected_Joint50187419430_Failure_Originals.zip',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/report.json',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/download.request.json',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/download.receipt.json',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/download.stderr',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/zip-members-full-readback.json',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/original-controller-manifest.jsonl',
                              '${{ env.DIAGNOSTIC_OUTPUT }}/selected-files-manifest.json',
                              'diagnostic-driver/' + runner_path])}},
            ]}},
    }
    workflow_raw = enc(workflow)
    assert json.loads(workflow_raw) == workflow
    assert list(workflow['on']) == ['push']
    assert len(workflow['jobs']['read_original']['steps']) == 3
    assert 'schedule' not in workflow['on'] and 'workflow_dispatch' not in workflow['on']
    proof = {
        'schema': 'heptatorch.joint50187419430.hosted-diagnostic-source-inverse.v1',
        'status': 'PASS_READ_ONLY_DIAGNOSTIC_SOURCE_INVERSE_ONLY',
        'original': {'bytes': len(basis), 'sha256': sha(basis)},
        'derived': write(OUT / 'run.py', raw),
        'workflow': write(OUT / 'workflow.yml', workflow_raw),
        'target_paths': {'run.py': runner_path, 'workflow.yml': workflow_path},
        'explicit_edits': applied, 'unchanged_definitions': unchanged,
        'whole_original_inverse': True, 'AST_parse': True,
        'artifact_id': 17179259591, 'original_run_id': 50187419430,
        'whole_zip_bytes': 2243901268,
        'whole_zip_sha256': '541ce5d5625f09682993287bdc2d125a863c202081ef2cdd37adcb820761b167',
        'whole_ZIP_and_TAR_readback_unchanged': True,
        'original_download_timeout_seconds': 900, 'original_free_floor_bytes': 20 * 1024**3,
        'hosted_diagnostic_executed': False, 'original_native_or_Torch_reexecution': False,
        'original_preparer_executed': False, 'original_failure_traceback_observed': False,
        'production_source_or_workflow_marker_modified': False,
    }
    write(OUT / 'source-inverse.json', enc(proof))
    print(json.dumps(proof, sort_keys=True))

if __name__ == '__main__':
    main()
