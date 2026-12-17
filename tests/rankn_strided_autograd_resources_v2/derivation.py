"""Verify every complete resource-harness edit and its exact inverse."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def verify():
    plan=json.loads((HERE/'edits.json').read_bytes())
    results=[]
    for item in plan['files']:
        original=(HERE/item['original']).read_bytes()
        if identity(original)!=item['original_identity']:
            raise ValueError('entire original resource harness changed')
        derived=original.decode()
        for edit in item['edits']:
            if derived.count(edit['old'])!=edit['count']:
                raise ValueError('exact original edit population')
            derived=derived.replace(edit['old'],edit['new'])
        raw=(HERE/item['derived']).read_bytes()
        if raw!=derived.encode() or identity(raw)!=item['derived_identity']:
            raise ValueError('whole live derived resource harness')
        inverse=derived
        for edit in reversed(item['edits']):
            if inverse.count(edit['new'])!=edit['count']:
                raise ValueError('exact reverse edit population')
            inverse=inverse.replace(edit['new'],edit['old'])
        if inverse.encode()!=original:
            raise ValueError('whole original source restored by the inverse')
        results.append(dict(original=item['original'],derived=item['derived'],
            original_identity=item['original_identity'],derived_identity=item['derived_identity'],
            edits=len(item['edits']),whole_original_inverse=True))
    return dict(schema='heptatorch.strided-autograd.resources.v2.derivation',
        status='PASS_COMPLETE_RESOURCE_HARNESS_INVERSE',files=results,
        reason='Native Owner tables grow dynamically; a live soft RLIMIT_AS bounds their actual allocation.',
        native_runtime_modified=False,original_reference_modified=False)
