#!/usr/bin/env python3
"""Generate frozen manifests/provenance for the inactive strict-leaf gate only."""
import ast
import difflib
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('/dev/shm/scope_leaf1524_fixed4_v173')
OUT = Path('/dev/shm/scope_leaf1524_fixed4_v173_review')
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def put(path, value):
    raw=(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    return raw

def main():
    OUT.mkdir(exist_ok=True)
    modules={}
    for name in ('cases.py','qualify.py','source_controls.py','admit.py'):
        before_file='history/parent247-'+name
        before=(ROOT/before_file).read_bytes()
        after=(ROOT/name).read_bytes()
        delta=''.join(difflib.ndiff(before.decode().splitlines(True),after.decode().splitlines(True)))
        assert ''.join(difflib.restore(delta.splitlines(True),1)).encode()==before
        assert ''.join(difflib.restore(delta.splitlines(True),2)).encode()==after
        modules[name]=dict(before_file=before_file, before_sha256=pin(before)['sha256'],
            after_sha256=pin(after)['sha256'], before_identity=pin(before), after_identity=pin(after),
            whole_ndiff=delta, interpretation='Complete new module with full predecessor provenance; no inherited numerical qualification.')
    put(ROOT/'module-provenance.json',dict(schema='strict-leaf1524-complete-new-module-provenance-v1',files=modules))
    files={}
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        name=str(path.relative_to(ROOT))
        assert name not in ('static-source-manifest.json','source-contract.template.json')
        files[name]=pin(path.read_bytes())
    put(ROOT/'static-source-manifest.json',dict(schema='strict-leaf1524-complete-static-inputs-v1',
        files=files, complete_files=len(files), unbound_actuals=True,
        manifest_excludes_only_itself_and_the_separate_inactive_contract_template=True))
    import admit
    import cases
    template_files=dict(files)
    template_files['static-source-manifest.json']=pin((ROOT/'static-source-manifest.json').read_bytes())
    put(ROOT/'source-contract.template.json',dict(schema='strict-leaf1524-fixed4-source-contract-template-v1',
        runtime_admission_bound=False,candidate=admit.CANDIDATE,original_indices=list(cases.INDICES),
        plan=cases.plan(ROOT),files=template_files,actual=admit.ACTUAL,
        actual_producer_contract=None,actual_SOURCE=None,actual_cold=None,
        actual_numerical_qualification=None,exact_H_request=None,
        intended_budget=dict(timeout_seconds=7200,cpu_percent=100,memory_bytes=8589934592,session_timeout_seconds=120),
        boundary='This unexecuted template is not an actual installed producer contract or execution authority. Final binding is an explicit reviewed revision.'))
    print(json.dumps(dict(frozen_manifest_files=len(files), template_files=len(template_files),
        plan=cases.plan(ROOT), remote_execution=False),sort_keys=True,allow_nan=False))

if __name__=='__main__':
    main()
