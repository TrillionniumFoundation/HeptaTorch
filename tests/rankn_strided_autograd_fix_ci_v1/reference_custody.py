#!/usr/bin/env python3
"""Preserve every original private custody predicate for all three frozen populations."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/triangle_owned_training_v1/reference_custody.py'
ORIGINAL_SHA = 'e00c198bc1200dc083f1e6a1dab25388e127e0b88fc8cb11e99e4ad96d075a04'
EDITS = HERE / 'custody-edits.json'
POPULATIONS = ('original2088', 'layout112', 'version60')


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive(population):
    original, specification = ORIGINAL.read_bytes(), EDITS.read_bytes()
    table = json.loads(specification)
    if population not in POPULATIONS or set(table['populations']) != set(POPULATIONS):
        raise ValueError('all and only the three fixed original populations')
    spec = table['populations'][population]
    if identity(original) != dict(bytes=table['original']['bytes'], sha256=ORIGINAL_SHA) \
            or table['original']['sha256'] != ORIGINAL_SHA:
        raise ValueError('complete frozen original reference custody producer')
    source = original
    for edit in spec['edits']:
        before, after = edit['before'].encode(), edit['after'].encode()
        if not before or not after or source.count(before) != edit['count'] or after in source:
            raise ValueError('exact counted custody derivation: ' + edit['name'])
        source = source.replace(before, after)
    inverse = source
    for edit in reversed(spec['edits']):
        before, after = edit['before'].encode(), edit['after'].encode()
        if inverse.count(after) != edit['count']:
            raise ValueError('exact complete custody inverse: ' + edit['name'])
        inverse = inverse.replace(after, before)
    if inverse != original or identity(source) != spec['derived']:
        raise ValueError('entire original custody recovered byte for byte')
    def functions(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
                if isinstance(node, ast.FunctionDef)}
    old, new = functions(original), functions(source)
    if any(old[name] != new[name] for name in table['unchanged_complete_helpers']):
        raise ValueError('whole original import helper unchanged')
    start = b'    before = read(evidence / "private-environment-before.json")\n'
    end = b'    bind(HERE / "reference_custody.py", identity(HERE / "reference_custody.py"))\n'
    if original.split(start, 1)[1].split(end, 1)[0] != source.split(start, 1)[1].split(end, 1)[0]:
        raise ValueError('all entire private interpreter, dependency, manifest and actual executable predicates unchanged')
    inputs = {str(path): identity(path.read_bytes()) for path in (ORIGINAL, EDITS, Path(__file__).resolve())}
    if ORIGINAL.read_bytes() != original or EDITS.read_bytes() != specification:
        raise ValueError('all complete derivation inputs unchanged')
    return source, dict(status='PASS_COMPLETE_PRIVATE_CUSTODY_SOURCE_INVERSE', population=population,
        original=identity(original), derived=identity(source), edits=len(spec['edits']),
        complete_original_inverse=True, complete_private_custody_block_unchanged=True, inputs=inputs)


def main():
    selector = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    selector.add_argument('--population', choices=POPULATIONS, required=True)
    options, rest = selector.parse_known_args()
    source, proof = derive(options.population)
    namespace = dict(__name__='strided2398_original_private_custody', __file__=str(Path(__file__).resolve()),
                     STRIDED_CUSTODY_DERIVATION=proof)
    exec(compile(source, str(HERE / 'derived-reference-custody.py'), 'exec'), namespace)
    original_argv = sys.argv
    try:
        sys.argv = [original_argv[0], *rest]
        namespace['main']()
    finally:
        sys.argv = original_argv


if __name__ == '__main__':
    main()
