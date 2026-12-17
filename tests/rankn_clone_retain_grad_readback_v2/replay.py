#!/usr/bin/env python3
"""Replay the complete original clone720 corpus with one inherited byte counter."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

PINS = {
    '/data/heptatorch-26f138-clone720-gates-draft03/source/tests/rankn_clone_retain_grad_native_v1/replay.py':
        'f00c79be27075dfa0709882f139bc8c40510edd3240624a62a25abba1645331e',
    '/data/heptatorch-26f138-clone720-gates-draft04/source/tests/rankn_clone_retain_grad_native_v1/replay.py':
        '293edebe30a9da9e49f4567aa186986361558142af9cf0c9a37d79dbc18a95a3',
}
TRANSPORT = Path('/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/rankn_triangle_autograd_v1/replay.py')
TRANSPORT_SHA = '8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945'
BEFORE = '''        def owner(self, label):
            value = super().owner(label)
            self.logical_owner_bytes += len(value['bytes'])
            return value
'''
AFTER = '        # Inherit the original whole-Owner reader and its byte counter exactly once.\n'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def read(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'ordinary complete immutable source')
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in
             ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))
         and len(raw) == before.st_size, 'complete stable source read')
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def derive(original):
    original = original.resolve(strict=True)
    raw = read(original)
    need(str(original) in PINS and identity(raw)['sha256'] == PINS[str(original)],
         'exact complete frozen original clone720 pure reader')
    transport = read(TRANSPORT)
    need(identity(transport)['sha256'] == TRANSPORT_SHA, 'exact complete original shared transport')
    tree = ast.parse(transport.decode())
    replay = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Replay')
    owner = next(node for node in replay.body if isinstance(node, ast.FunctionDef) and node.name == 'owner')
    owner_source = ast.get_source_segment(transport.decode(), owner)
    need(owner_source.count('self.logical_owner_bytes += len(raw)') == 1,
         'original full Owner reader already counts every complete observation exactly once')
    source = raw.decode()
    need(source.count(BEFORE) == 1 and AFTER not in source, 'exact single redundant counter override')
    derived = source.replace(BEFORE, AFTER)
    need(derived.count(AFTER) == 1 and derived.replace(AFTER, BEFORE).encode() == raw,
         'every original reader byte recovered by the full inverse')
    original_tree, derived_tree = ast.parse(source), ast.parse(derived)
    original_class = next(node for node in ast.walk(original_tree)
                          if isinstance(node, ast.ClassDef) and node.name == 'Replay')
    derived_class = next(node for node in ast.walk(derived_tree)
                         if isinstance(node, ast.ClassDef) and node.name == 'Replay')
    old_methods = {node.name: ast.get_source_segment(source, node) for node in original_class.body
                   if isinstance(node, ast.FunctionDef)}
    new_methods = {node.name: ast.get_source_segment(derived, node) for node in derived_class.body
                   if isinstance(node, ast.FunctionDef)}
    need(set(old_methods) == {'__init__', 'owner', 'memory'}
         and new_methods == {name: value for name, value in old_methods.items() if name != 'owner'},
         'only the duplicate accounting override is removed; all other methods remain exact')
    need(read(original) == raw and read(TRANSPORT) == transport, 'whole frozen originals unchanged')
    proof = dict(schema='heptatorch.clone720.full-reader-counter-inverse.v2',
        status='PASS_COMPLETE_READER_SINGLE_COUNTER_INVERSE', original_path=str(original),
        original=identity(raw), derived=identity(derived.encode()),
        original_shared_transport=dict(path=str(TRANSPORT), **identity(transport)),
        original_owner_definition=identity(owner_source.encode()),
        edits=[dict(before=BEFORE, after=AFTER, count=1)], complete_original_inverse=True,
        original_transport_and_owner_predicates_unchanged=True,
        original_native_report_and_corpus_unchanged=True, original_producer_census_unchanged=True,
        original_population_and_reference_unchanged=True, numerical_comparators_changed=False,
        original_counters_and_finish_comparison_unchanged=True,
        reason='The inherited original Replay.owner already increments logical_owner_bytes. '
               'The child override incremented the same counter twice; only that duplicate override is removed.',
        old_failed_pure_evidence_preserved=True, native_executed=False, actual_torch_executed=False)
    return original, raw, transport, derived, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--original-replay', type=Path, required=True)
    parser.add_argument('--native', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--proof', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized complete pure replay')
    own = Path(__file__).resolve(strict=True)
    own_raw = read(own)
    original, raw, transport, source, proof = derive(args.original_replay)
    proof['new_reader'] = dict(path=str(own), **identity(own_raw))
    save(args.proof, proof)
    scope = dict(__name__='clone720_original_reader_single_counter', __file__=str(original))
    exec(compile(source, str(own.with_name('derived-whole-original-replay.py')), 'exec'), scope)
    sys.argv = [str(original), '--native', str(args.native), '--output', str(args.output)]
    scope['main']()
    need(read(original) == raw and read(TRANSPORT) == transport and read(own) == own_raw,
         'all complete original and new reader sources unchanged after full replay')
    report = json.loads(read(args.output / 'report.json'))
    need(report['status'] == 'PASS_COMPLETE_CLONE720_RAW_READBACK'
         and report['counts']['cases_attempted'] == report['counts']['cases_completed'] == 720,
         'complete original720 pure outcome')
    save(args.output / 'single-counter-reader-proof.json', dict(proof=proof,
        pure_report=identity(read(args.output / 'report.json')), whole_reader_sources_unchanged=True))


if __name__ == '__main__':
    main()
