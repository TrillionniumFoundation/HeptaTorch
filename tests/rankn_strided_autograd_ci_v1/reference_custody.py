#!/usr/bin/env python3
"""Whole-source derivation of the established complete private reference custody."""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/'tests/triangle_owned_training_v1/reference_custody.py'
ORIGINAL_SHA='e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04'
EDITS=HERE/'custody-edits.json'


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original,specification=ORIGINAL.read_bytes(),EDITS.read_bytes()
    spec=json.loads(specification)
    if identity(original)!=dict(bytes=spec['original']['bytes'],sha256=ORIGINAL_SHA) \
            or spec['original']['sha256']!=ORIGINAL_SHA:
        raise ValueError('whole fixed original reference custody producer')
    source=original
    for edit in spec['edits']:
        before,after=edit['before'].encode(),edit['after'].encode()
        if not before or not after or source.count(before)!=edit['count'] or after in source:
            raise ValueError('exact counted custody derivation: '+edit['name'])
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(spec['edits']):
        before,after=edit['before'].encode(),edit['after'].encode()
        if inverse.count(after)!=edit['count']:
            raise ValueError('exact complete custody inverse: '+edit['name'])
        inverse=inverse.replace(after,before)
    if inverse!=original or identity(source)!=spec['derived']:
        raise ValueError('complete original custody recovered byte for byte')
    def functions(raw):
        text=raw.decode()
        return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
                if isinstance(node,ast.FunctionDef)}
    old,new=functions(original),functions(source)
    if any(old[name]!=new[name] for name in spec['unchanged_complete_helpers']):
        raise ValueError('whole original import helper unchanged')
    paths=(ORIGINAL,EDITS,Path(__file__).resolve())
    inputs={str(path):identity(path.read_bytes()) for path in paths}
    if ORIGINAL.read_bytes()!=original or EDITS.read_bytes()!=specification:
        raise ValueError('complete custody inputs remain unchanged')
    return source,dict(status='PASS_COMPLETE_PRIVATE_CUSTODY_SOURCE_INVERSE',
        original=identity(original),derived=identity(source),edits=len(spec['edits']),
        complete_original_inverse=True,inputs=inputs)


_source,_proof=derive()
_namespace=dict(__name__='strided2088_original_private_custody',__file__=str(Path(__file__).resolve()),
    STRIDED_CUSTODY_DERIVATION=_proof)
exec(compile(_source,str(HERE/'derived-reference-custody.py'),'exec'),_namespace)
main=_namespace['main']

if __name__=='__main__':main()
