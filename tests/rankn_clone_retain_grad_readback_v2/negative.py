#!/usr/bin/env python3
"""Use the complete original full-corpus negative with the versioned pure reader."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    own = Path(__file__).resolve()
    basis, edits = HERE / 'basis-negative.py', HERE / 'negative-edits.json'
    own_raw, raw, specification = own.read_bytes(), basis.read_bytes(), edits.read_bytes()
    proof = json.loads(specification)
    if hashlib.sha256(raw).hexdigest() != proof['original_sha256']:
        raise ValueError('entire frozen original negative reader')
    source = raw.decode()
    for item in proof['edits']:
        if source.count(item['before']) != item['count'] or item['after'] in source:
            raise ValueError('full counted reader input adaptation')
        source = source.replace(item['before'], item['after'])
    inverse = source
    for item in reversed(proof['edits']):
        if inverse.count(item['after']) != item['count']:
            raise ValueError('full counted inverse cardinality')
        inverse = inverse.replace(item['after'], item['before'])
    if inverse.encode() != raw:
        raise ValueError('every complete original negative byte recovered')
    ast.parse(source)
    def identity(data):
        return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    complete = dict(status='PASS_COMPLETE_NEGATIVE_READER_INPUT_INVERSE',
        original=identity(raw), derived=identity(source.encode()), specification=proof,
        producer_sources={str(own): identity(own_raw), str(basis): identity(raw),
                          str(edits): identity(specification)},
        complete_original_inverse=True, original_evidence_rejection_predicates_unchanged=True,
        original_full_private_copy_checks_unchanged=True, original_corpus_never_modified=True,
        numerical_population_changed=False, runtime_internal_corruption_coverage=False)
    scope = dict(__name__='complete_clone720_original_negative_v2', __file__=str(basis),
        SINGLE_COUNTER_READER=proof['new_pure_reader'], NEGATIVE_DERIVATION=complete)
    exec(compile(source, str(HERE / 'derived-whole-original-negative.py'), 'exec'), scope)
    scope['main']()
    if own.read_bytes() != own_raw or basis.read_bytes() != raw or edits.read_bytes() != specification:
        raise ValueError('all complete negative producers unchanged after full rejection')


if __name__ == '__main__':
    main()
