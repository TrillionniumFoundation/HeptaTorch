#!/usr/bin/env python3
"""Execute the source-only tag relation and direct semantic rejection controls."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

ROOT=Path(__file__).absolute().parent
PATH=ROOT/'v5-addons/tools/current_runtime/successor_image16_v1/owner_tag_domain.py'
spec=importlib.util.spec_from_file_location('owner_tag_under_test',PATH)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
ACTUAL=Path('/dev/shm/heptatorch-source33-2831-c10d-v2/complete-build-prerequisites-v1/cold-a/native/runtime.hepta')
CANONICAL=ROOT/'execution-v3/candidate/tools/current_runtime/source/runtime.hepta'

def bind(path,expected=None):
    raw=Path(path).read_bytes()
    if expected is not None:assert hashlib.sha256(raw).hexdigest()==expected
    return raw

def main():
    out=ROOT/'owner-tag-source-controls-v2';out.mkdir(exist_ok=False)
    actual_raw,canonical_raw=bind(ACTUAL,module.ACTUAL),bind(CANONICAL,module.CANONICAL)
    actual,canonical=module.parse(actual_raw,2831),module.parse(canonical_raw,800)
    proof=module.prove(actual,actual_raw,canonical_raw,bind)
    (out/'complete-source-proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    controls=[]
    def rejects(label,action):
        try:action()
        except (ValueError,KeyError,AssertionError) as error:
            controls.append(dict(name=label,rejected=True,error_type=type(error).__name__,error=str(error)))
        else:raise AssertionError('accepted invalid control '+label)
    rejects('actual-whole-source',lambda:module.prove(actual,actual_raw+b'\n',canonical_raw,bind))
    rejects('canonical-whole-source',lambda:module.prove(actual,actual_raw,canonical_raw+b'\n',bind))
    altered=dict(actual);altered['init_state']=altered['init_state'].replace(b'"value":1',b'"value":2',1)
    rejects('observed-bodies-not-complete-bound-source',lambda:module.prove(altered,actual_raw,canonical_raw,bind))
    original_wrapper=module.WRAPPER
    changes=[
      ('nonzero-original-error-erased',b'block previous(v4:u64)\n  ret(v4)',b'block previous(v4:u64)\n  v25:u64 = const() {"value":0}\n  ret(v25)'),
      ('original-check-skipped',b'  v1:u64 = call(v0) {"function":"ua2019_state_header"}',b'  v1:u64 = const() {"value":0}'),
      ('different-original-checker',b'"function":"ua2019_state_header"',b'"function":"so_state_header"'),
      ('original-error-branch-reversed',b'branch v3 size(v0) previous(v1)',b'branch v3 previous(v1) size(v0)'),
      ('empty-buffer-wrong-result',b'block empty()\n  v10:u64 = const() {"value":0}',b'block empty()\n  v10:u64 = const() {"value":7}'),
      ('family-address-changed',b'"value":4088',b'"value":4096'),
      ('family217-changed',b'"value":217',b'"value":218'),
      ('family220-changed',b'"value":220',b'"value":219'),
      ('invalid-family-silently-accepted',b'v23:u64 = const() {"value":7}',b'v23:u64 = const() {"value":0}'),
      ('family-return-select-inverted',b'select(v21,v22,v23)',b'select(v21,v23,v22)'),
      ('extra-family-read',b'  ret(v24)\nend',b'  v25:u64 = call(v11,v12) {"function":"getw"}\n  ret(v24)\nend'),
      ('additional-write',b'  ret(v24)\nend',b'  v25:u64 = call(v11,v12,v22) {"function":"putw"}\n  ret(v24)\nend'),
    ]
    for name,before,after in changes:
        assert original_wrapper.count(before)==1,name
        bad=original_wrapper.replace(before,after,1)
        # Bypass the outer admitted-wrapper equality deliberately: these controls
        # must fail in the original branch interpreter/effect/return obligations.
        module.WRAPPER=bad
        bodies=dict(actual);bodies['state_header']=bad
        rejects(name,lambda b=bodies:module.wrapper_relation(b,module.guard(bind)))
    module.WRAPPER=original_wrapper
    for name in ('getw','object_address','so_data_base','so_uget'):
        a,c=dict(actual),dict(canonical)
        # Bypass same-body identity to challenge the complete operation census.
        bad=a[name].replace(b' = const()',b' = buffer.store()',1)
        assert bad!=a[name]
        a[name]=c[name]=bad
        rejects('read-closure-write-'+name,lambda a=a,c=c:module.readonly_family_word(a,c))
    original_source_pin=module.ACTUAL
    for name,before,after in (
        ('ua2019_state_header',b'{"value":3616483195992888392}',b'{"value":3616483195992888393}'),
        ('init_state',b'{"value":3616483195992888392}',b'{"value":3616483195992888393}')):
        assert actual[name].count(before)==1
        body=actual[name].replace(before,after,1)
        raw=actual_raw.replace(actual[name],body,1)
        module.ACTUAL=hashlib.sha256(raw).hexdigest()
        rejects('complete-body-inverse-'+name,lambda raw=raw:module.prove(module.parse(raw,2831),raw,canonical_raw,bind))
    module.ACTUAL=original_source_pin
    again=module.prove(actual,actual_raw,canonical_raw,bind)
    assert again==proof and len(controls)==21 and len(proof['actual_wrapper_relation']['complete_symbolic_leaves'])==8
    report=dict(schema='heptatorch.original35.owner-tag-source-controls.v1',status='PASS_SOURCE_AND_SEMANTIC_CONTROLS_ONLY',
      checker=dict(bytes=PATH.stat().st_size,sha256=hashlib.sha256(PATH.read_bytes()).hexdigest()),
      whole_source_proof_sha256=hashlib.sha256((out/'complete-source-proof.json').read_bytes()).hexdigest(),
      exhaustive_symbolic_source_leaves=8,rejected_controls=controls,rejected_controls_count=len(controls),
      semantic_controls_bypass_outer_identity=18,positive_proof_repeated_identically=True,
      native_executed=False,numerical_qualification_transferred=False,original35_qualified=False)
    (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='rejected_controls'},sort_keys=True))

if __name__=='__main__':main()
