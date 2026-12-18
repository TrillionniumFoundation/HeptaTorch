#!/usr/bin/env python3
"""Source-only3478: join fixed3476 and fixed2962 through complete fixed2960.
The byte-weaving implementation is the unmodified published join3470 module.
No compiler, ELF, Torch, native case, or qualification transfer is invoked.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback

PINS = {
    'left3476': (11516068, '96a9b61753b5e4be6d129b6ae869d6695efb210eb3d8971c935ed5b15e372025', 3476),
    'right2962': (9805106, '6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24', 2962),
    'base2960': (9798409, '2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6', 2960),
    'training3392': (11107213, 'e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e', 3392),
}
SUPPORT = {
    'basis': (20757, '40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3'),
    'checker': (9493, '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),
    'parser': (18770, '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'),
}
INITIAL_CHANGED = {'typed_autograd217_backward'}
TYPED_CHANGED = {
    'leaflayout2849_geometry', 'leaflayout2849_dense', 'leaflayout2849_admit',
    'leaflayout2849_plan', 'leaflayout2849_decode', 'leaflayout2849_scatter',
    'typed_autograd217_backward', 'typedclone2711_backward',
    'u1542_rankn_adview_public_state_valid',
}
OVERLAP_FIVE = {
    'leaflayout2849_geometry', 'leaflayout2849_dense', 'leaflayout2849_admit',
    'leaflayout2849_plan', 'leaflayout2849_scatter',
}
SHARED_TRAINING = {
    'dtype_original_graph_node_release', 'f64ad_node_valid', 'tensor_row_release',
    'typed_descriptor', 'typedclone2711_previous_tensor_row_release',
}
EXTERNALS = {'cg_putw', 'rng_next', 'rng_next64', 'rng_restore', 'rng_seed',
             'rng_unit32', 'rng_unit64', 'round_bf16', 'round_f16'}


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def identity(value):
    return {key: getattr(value, key) for key in
            ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns', 'st_nlink')}


def read(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical input')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         'one ordinary complete input: ' + str(path))
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size,
         'whole unchanged physical read: ' + str(path))
    return raw, identity(before)


def load(path, raw, name):
    import types
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def compose(paths):
    snapshots, physical = {}, {}
    for name, path in paths.items():
        snapshots[name], physical[name] = read(path)
    for name, (size, digest, _count) in PINS.items():
        need(pin(snapshots[name]) == dict(bytes=size, sha256=digest), 'fixed whole source: ' + name)
    for name, (size, digest) in SUPPORT.items():
        need(pin(snapshots[name]) == dict(bytes=size, sha256=digest), 'fixed whole support: ' + name)

    basis = load(paths['basis'], snapshots['basis'], 'complete_unchanged_basis_join3470')
    need(basis.TYPED_CHANGED == TYPED_CHANGED and basis.OVERLAP_FIVE == OVERLAP_FIVE
         and basis.EXTERNALS == EXTERNALS, 'whole pinned basis domain identities')
    maps = {name: basis.functions(snapshots[name], count)
            for name, (_size, _digest, count) in PINS.items()}
    left, right, base, training = (maps[name] for name in
                                  ('left3476', 'right2962', 'base2960', 'training3392'))
    lineage = {
        'left3476_to2960': basis.complete_inverse(snapshots['left3476'], snapshots['base2960'],
                                                 'whole3476 -> common2960'),
        'right2962_to2960': basis.complete_inverse(snapshots['right2962'], snapshots['base2960'],
                                                  'whole2962 -> common2960'),
        'left3476_to3392': basis.complete_inverse(snapshots['left3476'], snapshots['training3392'],
                                                 'whole3476 -> original training3392'),
    }
    left_changes = set(lineage['left3476_to2960']['changed'])
    left_additions = set(lineage['left3476_to2960']['added'])
    right_changes = set(lineage['right2962_to2960']['changed'])
    right_additions = set(lineage['right2962_to2960']['added'])
    need((len(left_changes), len(left_additions)) == (40, 516),
         'all original training changes and additions relative to common2960')
    need(right_changes == INITIAL_CHANGED and len(right_additions) == 2
         and 'leafempty2962_initial' in right_additions,
         'exact initial-version change, helper and complete old-body alias')
    need(not left_changes & right_changes and not left_additions & right_additions,
         'both complete changed-name and added-name sets are disjoint')
    need(set(left) & set(right) == set(base), 'no hidden newly shared name')
    need(set(lineage['left3476_to3392']['changed']) == TYPED_CHANGED
         and len(lineage['left3476_to3392']['added']) == 84, 'entire original3476 typed domain')

    source, join = basis.join_sources(snapshots['left3476'], snapshots['right2962'],
                                      snapshots['base2960'])
    after = basis.functions(source, 3478)
    need(set(join['left_changed']) == left_changes and set(join['left_added']) == left_additions
         and set(join['right_changed']) == right_changes and set(join['right_added']) == right_additions,
         'unchanged original join visits the exact whole two-parent delta')
    need(all(after[name] == body for name, body in left.items() if name not in right_changes),
         'all3475 other3476 bodies remain byte exact')
    need(all(after[name] == body for name, body in right.items() if name not in left_changes),
         'all2922 other2962 bodies remain byte exact')
    need(all(after[name] == left[name] for name in left_changes | left_additions),
         'all40 training changes and516 additions remain the exact original bodies')
    need(all(after[name] == right[name] for name in right_changes | right_additions),
         'the initial-version change and two additions remain the exact2962 bodies')

    inverse3392 = basis.complete_inverse(source, snapshots['training3392'], 'whole3478 -> original3392')
    typed_additions = set(inverse3392['added'])
    need(set(inverse3392['changed']) == TYPED_CHANGED and len(typed_additions) == 86,
         'whole3392 inverse has only nine changed bodies and86 additions')
    need(all(after[name] == body for name, body in training.items() if name not in TYPED_CHANGED),
         'all3383 other3392 bodies remain byte exact')
    retained3476, retained3392 = {}, {}
    for names, parent, target in ((INITIAL_CHANGED, left, retained3476),
                                  (TYPED_CHANGED, training, retained3392)):
        for name in sorted(names):
            witnesses = [other for other, body in after.items()
                         if other != name and basis.rename_only(body) == basis.rename_only(parent[name])]
            need(witnesses, 'entire former body remains under an explicit alias: ' + name)
            target[name] = dict(original_body=pin(parent[name]), aliases=witnesses)
    lineage['joint3478_to3392'] = inverse3392

    parser = load(paths['parser'], snapshots['parser'], 'source3478_fixed_complete_original_parser')
    parsed = parser.parse_source(source)
    need(parsed['functions'] == 3478 and set(parsed['definitions']) == set(after),
         'the entire unchanged original parser consumes all3478 definitions')
    checker = load(paths['checker'], snapshots['checker'], 'source3478_fixed_complete_original_ssa')
    for name, body in after.items():
        checker.check_function(name, body)
    calls, externals, call_count, arities = basis.calls_and_arity(after)
    parent_externals = {}
    for label, mapping in maps.items():
        _calls, external, _count, _arity = basis.calls_and_arity(mapping)
        need(external == EXTERNALS, 'complete original external ABI: ' + label)
        parent_externals[label] = sorted(external)
    need(externals == EXTERNALS, 'all nine output external ABI dependencies unchanged')

    entry_closure = basis.closure(OVERLAP_FIVE, calls)
    delta_closure = basis.closure(right_changes | right_additions, calls)
    typed_closure = basis.closure(TYPED_CHANGED | typed_additions, calls)
    need(not entry_closure & left_changes,
         'the five complete leaf entry closures do not reach training-changed bodies')
    need((delta_closure & left_changes) <= SHARED_TRAINING,
         'complete2962 backward delta reaches only explicitly retained shared training bodies')
    shared = typed_closure & left_changes
    need(shared == SHARED_TRAINING, 'the complete typed closure retains exactly the five shared training domains')
    need(all(after[name] == training[name] for name in shared),
         'each shared training body is unchanged from complete original3392')
    shared_bodies = {name: after[name] for name in sorted(shared)}
    parent_dependencies = {
        name: [dict(name=target, arity=arities[target], original3392_body=pin(training[target]),
                    actual_body=pin(after[target]), body_byte_equal=training[target] == after[target])
               for target in calls[name] if target in training and target not in TYPED_CHANGED]
        for name in sorted(TYPED_CHANGED | typed_additions)
    }
    for name, path in paths.items():
        raw, current = read(path)
        need(raw == snapshots[name] and current == physical[name],
             'all whole inputs and their physical identities remain unchanged: ' + name)

    report = dict(
        schema='heptatorch.typed-overlap-training3476.source3478.v1',
        status='PASS_COMPLETE_3476_AND_2962_AND_3392_BYTE_INVERSES_ALL3478_SOURCE_ONLY',
        source=pin(source), functions=3478,
        left3476=pin(snapshots['left3476']), right2962=pin(snapshots['right2962']),
        common2960=pin(snapshots['base2960']), original3392=pin(snapshots['training3392']),
        unchanged_join3470_source=pin(snapshots['basis']),
        complete3476_byte_inverse=True, complete2962_byte_inverse=True, complete3392_byte_inverse=True,
        preserves_both_complete_parent_function_orders=True,
        preserves_both_complete_parent_top_level_bytes=True,
        whole_existing3476_unchanged_bodies=3475, whole_existing2962_unchanged_bodies=2922,
        whole_existing3392_unchanged_bodies=3383,
        whole_training_changed_bodies_preserved=40, whole_training_added_bodies_preserved=516,
        join=join, parent_lineage=lineage,
        original3476_changed_body_aliases=retained3476,
        original3392_changed_body_aliases=retained3392,
        all_functions_ssa_checked=3478, complete_call_arity_checks=call_count,
        complete_call_graph_acyclic=True, unchanged_external_native_dependencies=sorted(externals),
        complete_parent_external_dependencies=parent_externals,
        overlap_five_closure_functions=sorted(entry_closure),
        overlap_five_closure_training_changed=sorted(entry_closure & left_changes),
        entire2962_delta_closure_functions=sorted(delta_closure),
        entire2962_delta_closure_training_changed=sorted(delta_closure & left_changes),
        all_typed_added_and_changed_closure_training_changed=sorted(shared),
        shared_training_bodies={name: dict(**pin(body), arity=arities[name], calls=calls[name])
                                for name, body in shared_bodies.items()},
        direct_existing_parent_dependencies=parent_dependencies,
        function_population={name: dict(**pin(body), arity=arities[name], calls=calls[name])
                             for name, body in after.items()},
        source_inputs={str(paths[name]): dict(**pin(raw), mode=physical[name]['st_mode'] & 0o7777,
                                              physical_identity=physical[name])
                       for name, raw in snapshots.items()},
        native_executed=False, Torch_executed=False, build_executed=False,
        runtime_qualified=False, parent_numerical_qualification_transferred=False,
        all_old_runtime_success_paths_claimed=False, full_pytorch_rewrite_complete=False,
        default_profile_changed=False)
    return source, report, shared_bodies


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in [*PINS, *SUPPORT]:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized source-only producer')
    paths = {name: getattr(args, name).absolute() for name in [*PINS, *SUPPORT]}
    paths['producer'] = Path(__file__).absolute()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), 'fresh canonical independent output')
    output.mkdir(parents=True, exist_ok=False)
    try:
        source, report, bodies = compose(paths)
        (output / 'aggregate.hepta').write_bytes(source)
        shared = output / 'shared-training-bodies'
        shared.mkdir()
        for name, body in bodies.items():
            (shared / (name + '.hepta')).write_bytes(body)
        encoded = json.dumps(report, sort_keys=True, indent=2, allow_nan=False).encode() + b'\n'
        (output / 'source-admission.json').write_bytes(encoded)
        (output / 'report.json').write_bytes(encoded)
        print(json.dumps({key: report[key] for key in ('status', 'source', 'functions',
              'complete3476_byte_inverse', 'complete2962_byte_inverse', 'complete3392_byte_inverse',
              'overlap_five_closure_training_changed', 'entire2962_delta_closure_training_changed',
              'all_typed_added_and_changed_closure_training_changed')}, sort_keys=True), flush=True)
    except BaseException as exc:
        (output / 'failure.json').write_text(json.dumps(dict(status='FAIL_SOURCE_ONLY',
            error=repr(exc), traceback=traceback.format_exc(), native_executed=False,
            Torch_executed=False), sort_keys=True, indent=2) + '\n')
        raise


if __name__ == '__main__':
    main()
