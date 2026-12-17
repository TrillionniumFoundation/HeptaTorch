"""Whole literal seven-edit inverse of the preserved final006 v6 stage."""
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(original):
    if pin(original)!=dict(bytes=20326,sha256='c13df68b680c5483a9ab1634b392006b64fffc11b5876eed0b16f3a952d2f1c4'):
        raise AssertionError('entire original v6 final-range source')
    edits=json.loads((HERE/'edits.json').read_bytes())
    value=original;rows=[]
    for i,edit in enumerate(edits):
        before,after=edit['before'].encode(),edit['after'].encode()
        if value.count(before)!=1:raise AssertionError('exact one complete literal predecessor')
        rows.append(dict(index=i,offset_in_current=value.index(before),before=pin(before),after=pin(after)))
        value=value.replace(before,after)
    inverse=value
    for edit in reversed(edits):
        before,after=edit['before'].encode(),edit['after'].encode()
        if inverse.count(after)!=1:raise AssertionError('exact one complete literal successor')
        inverse=inverse.replace(after,before)
    if inverse!=original:raise AssertionError('whole exact v6 source recovered')
    return value,dict(schema='heptatorch.fixed215.final006.whole-seven-edit-inverse.v7',
        basis=pin(original),derived=pin(value),edits=rows,whole_reverse_equals_original=True,
        original_v4_restore_and_all_original11_source_changed=False)
