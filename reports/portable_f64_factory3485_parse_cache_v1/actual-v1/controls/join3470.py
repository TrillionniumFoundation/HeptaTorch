#!/usr/bin/env python3
"""Join exact source branches; preserve both complete ordered parent byte streams.
No native execution, compilation, Torch import, or qualification transfer.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import stat
import sys
import traceback
from pathlib import Path

FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', re.M)
PINS = {
    'typed2939': (9720581, '74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44', 2939),
    'typed2954': (9773569, '9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e', 2954),
    'common3324': (10890086, 'bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548', 3324),
    'private3335': (10930800, '07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad', 3335),
    'training3368': (11037028, '5652f9c16954f41c17ab67f0b2a9aad674cdfcb8208a502ba92c596c87a7169c', 3368),
    'f323348': (10960271, 'd5e8ba41495f1f20fa1ed47c3f370a1b7221429bd8906a7a9442556a8290bc8a', 3348),
}
SOURCE3392 = dict(bytes=11107213, sha256='e95664e298554e1daf29d94820b60e07ff629659607311f7cca041dd9f31d22e')
SOURCE2876 = dict(bytes=9389554, sha256='66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95')
SUPPORT = {
    'checker': (9493, '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),
    'parser': (18770, '6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'),
}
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
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical input path')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         'one ordinary input file: ' + str(path))
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size,
         'whole stable read: ' + str(path))
    return raw, identity(before)


def functions(raw, count=None):
    matches = _explicit_full_bytes_parse_cache.matches(
        "join3470.functions:40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3", raw,
        lambda: ((match[0], match[1]) for match in FUNCTION.finditer(raw)))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)),
         'complete unique function population')
    if count is not None:
        need(len(result) == count, 'exact function count')
    return result


def rename_only(body):
    return re.sub(rb'^fn \w+\(', b'fn COMPLETE_ORIGINAL(', body, count=1)


def rewrite_whole(raw, removed=(), replaced=None):
    """Delete/replace complete functions, retaining every top-level byte."""
    removed = set(removed)
    replaced = {} if replaced is None else replaced
    need(not removed & set(replaced), 'disjoint complete inverse edits')
    before = functions(raw)
    need(removed | set(replaced) <= set(before), 'all inverse subjects present')
    seen = set()

    def replace(match):
        name = match[1].decode()
        need(name not in seen, 'one inverse subject')
        seen.add(name)
        if name in removed:
            return b''
        if name in replaced:
            need(re.match(rb'^fn (\w+)\(', replaced[name])[1].decode() == name,
                 'inverse retains the exact original function name')
            return replaced[name]
        return match[0]

    result = FUNCTION.sub(replace, raw)
    need(seen == set(before), 'entire source visited during byte inverse')
    return result


def complete_inverse(child_raw, parent_raw, label):
    child, parent = functions(child_raw), functions(parent_raw)
    need(set(parent) <= set(child), label + ': all parent names retained')
    added = set(child) - set(parent)
    changed = {name for name in parent if parent[name] != child[name]}
    inverse = rewrite_whole(child_raw, added, {name: parent[name] for name in changed})
    need(inverse == parent_raw, label + ': complete ordered top-level bytes and all bodies')
    return dict(parent=pin(parent_raw), child=pin(child_raw), added=sorted(added),
                changed=sorted(changed), complete_byte_inverse=True,
                original_function_order_preserved=True, original_top_level_bytes_preserved=True)


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module


def gaps(raw, common_order):
    """Split at common functions without interpreting any free top-level bytes."""
    common, cursor, result, order = set(common_order), 0, [], []
    for match in FUNCTION.finditer(raw):
        name = match[1].decode()
        if name in common:
            result.append(raw[cursor:match.start()])
            order.append(name)
            cursor = match.end()
    result.append(raw[cursor:])
    need(order == list(common_order), 'both parents preserve complete common-function order')
    return result


def gap_events(raw):
    """Locate each added function at its exact offset in non-function bytes."""
    cursor, literal_offset, literals, events = 0, 0, [], {}
    for match in FUNCTION.finditer(raw):
        literal = raw[cursor:match.start()]
        literals.append(literal)
        literal_offset += len(literal)
        events.setdefault(literal_offset, []).append((match[1].decode(), match[0]))
        cursor = match.end()
    literals.append(raw[cursor:])
    return b''.join(literals), events


def weave_gap(left, right):
    left_literal, left_events = gap_events(left)
    right_literal, right_events = gap_events(right)
    need(left_literal == right_literal, 'identical complete non-function top-level bytes')
    left_names = {n for rows in left_events.values() for n, _ in rows}
    right_names = {n for rows in right_events.values() for n, _ in rows}
    need(not left_names & right_names, 'new function names cannot collide')
    output, cursor = [], 0
    for offset in sorted(set(left_events) | set(right_events)):
        output.append(left_literal[cursor:offset])
        output.extend(body for _, body in left_events.get(offset, ()))
        output.extend(body for _, body in right_events.get(offset, ()))
        cursor = offset
    output.append(left_literal[cursor:])
    result = b''.join(output)
    need(rewrite_whole(result, right_names) == left and rewrite_whole(result, left_names) == right,
         'each gap independently preserves both whole parents')
    return result


def join_sources(left_raw, right_raw, base_raw):
    """Weave disjoint whole-function changes, preserving both parent orders."""
    left, right, base = functions(left_raw), functions(right_raw), functions(base_raw)
    common = set(base)
    need(set(left) & set(right) == common, 'exact common population; no added-name collision')
    left_added, right_added = set(left) - common, set(right) - common
    left_changed = {n for n in base if left[n] != base[n]}
    right_changed = {n for n in base if right[n] != base[n]}
    need(not left_changed & right_changed, 'shared body conflicts require explicit resolution')
    left_gaps, right_gaps = gaps(left_raw, base), gaps(right_raw, base)
    output = []
    for index, name in enumerate(base):
        output.append(weave_gap(left_gaps[index], right_gaps[index]))
        output.append(right[name] if name in right_changed else left[name])
    output.append(weave_gap(left_gaps[-1], right_gaps[-1]))
    result = b''.join(output)
    left_inverse = complete_inverse(result, left_raw, 'whole left parent')
    right_inverse = complete_inverse(result, right_raw, 'whole right parent')
    need(set(left_inverse['added']) == right_added and set(left_inverse['changed']) == right_changed,
         'entire left inverse edit census')
    need(set(right_inverse['added']) == left_added and set(right_inverse['changed']) == left_changed,
         'entire right inverse edit census')
    return result, dict(left_added=sorted(left_added), right_added=sorted(right_added),
                        left_changed=sorted(left_changed), right_changed=sorted(right_changed),
                        changed_intersection=[], added_intersection=[],
                        left_inverse=left_inverse, right_inverse=right_inverse)


def calls_and_arity(mapping):
    arities = {}
    for name, body in mapping.items():
        arguments = re.match(rb'^fn \w+\((.*?)\)', body)[1]
        arities[name] = len(arguments.split(b',')) if arguments else 0
    calls, external, total = {}, set(), 0
    for name, body in mapping.items():
        rows = re.findall(rb' = call\((.*?)\)\s+(\{[^\n]*\})', body)
        need(len(rows) == len(re.findall(rb' = call\(', body)), 'every call parsed: ' + name)
        dependencies = set()
        for arguments, raw_attributes in rows:
            attributes = json.loads(raw_attributes)
            target = attributes['function']
            need(type(target) is str, 'literal function target')
            dependencies.add(target)
            if target in arities:
                need((len(arguments.split(b',')) if arguments else 0) == arities[target],
                     'complete call arity: ' + name + ' -> ' + target)
            else:
                external.add(target)
            total += 1
        calls[name] = sorted(dependencies)
    visited, active = set(), set()

    def visit(name):
        need(name not in active, 'acyclic full-source call graph: ' + name)
        if name in visited:
            return
        active.add(name)
        for child in calls[name]:
            if child in mapping:
                visit(child)
        active.remove(name)
        visited.add(name)

    for name in mapping:
        visit(name)
    need(visited == set(mapping), 'entire function graph checked')
    return calls, external, total, arities


def closure(names, calls):
    seen, todo = set(), list(names)
    while todo:
        name = todo.pop()
        if name in seen or name not in calls:
            continue
        seen.add(name)
        todo.extend(calls[name])
    return seen


def compose(paths):
    snapshots, physical = {}, {}
    for name, path in paths.items():
        snapshots[name], physical[name] = read(path)
    maps = {}
    for name, (size, digest, count) in PINS.items():
        need(pin(snapshots[name]) == dict(bytes=size, sha256=digest), 'entire fixed input: ' + name)
        maps[name] = functions(snapshots[name], count)
    for name, (size, digest) in SUPPORT.items():
        need(pin(snapshots[name]) == dict(bytes=size, sha256=digest), 'entire original support: ' + name)

    base3324, private3335, training3368, f323348 = (
        maps[n] for n in ('common3324', 'private3335', 'training3368', 'f323348'))
    lineage = {
        'private3335_to3324': complete_inverse(snapshots['private3335'], snapshots['common3324'], '3335 -> 3324'),
        'f323348_to3335': complete_inverse(snapshots['f323348'], snapshots['private3335'], '3348 -> 3335'),
        'training3368_to3324': complete_inverse(snapshots['training3368'], snapshots['common3324'], '3368 -> 3324'),
    }
    low_changed = {n for n in base3324 if base3324[n] != training3368[n]}
    low_added = [n for n in training3368 if n not in base3324]
    high_changed = {n for n in base3324 if base3324[n] != f323348[n]}
    high_added = set(f323348) - set(base3324)
    need((len(low_changed), len(low_added), len(high_changed), len(high_added)) == (11, 44, 13, 24),
         'original complete 3392 join population')
    need(not low_changed & high_changed and not set(low_added) & high_added,
         'original training/F32 changes and additions are disjoint')
    source3392 = rewrite_whole(snapshots['f323348'], replaced={n: training3368[n] for n in low_changed})
    source3392 += b''.join(training3368[n] for n in low_added)
    need(pin(source3392) == SOURCE3392, 'entire independently reconstructed source-only3392')
    joined3392 = functions(source3392, 3392)
    lineage['join3392_to3348'] = complete_inverse(source3392, snapshots['f323348'], '3392 -> 3348')
    lineage['join3392_to3368'] = complete_inverse(source3392, snapshots['training3368'], '3392 -> 3368')

    typed2939, typed2954 = maps['typed2939'], maps['typed2954']
    lineage['typed2954_to2939'] = complete_inverse(snapshots['typed2954'], snapshots['typed2939'], '2954 -> 2939')
    need(set(lineage['typed2954_to2939']['changed']) == OVERLAP_FIVE and
         len(lineage['typed2954_to2939']['added']) == 15, 'exact original2954 modification population')
    shared = set(typed2939) & set(joined3392)
    missing = set(typed2939) - set(joined3392)
    need(len(shared) == 2876 and len(missing) == 63, 'entire common2876 names')
    typed_normal, training_normal = {}, {}
    for name, body in typed2939.items():
        typed_normal.setdefault(rename_only(body), []).append(name)
    for name, body in joined3392.items():
        training_normal.setdefault(rename_only(body), []).append(name)
    restore, common_aliases = {}, {}
    for name in typed2939:
        if name not in shared or typed2939[name] == joined3392[name]:
            continue
        left = typed_normal.get(rename_only(joined3392[name]), [])
        right = training_normal.get(rename_only(typed2939[name]), [])
        if left and not right:
            restore[name] = joined3392[name]
            common_aliases[name] = left
    source2876 = rewrite_whole(snapshots['typed2939'], missing, restore)
    need(pin(source2876) == SOURCE2876, 'entire historical2876 byte identity, not only a function set')
    base2876 = functions(source2876, 2876)
    lineage['typed2939_to2876'] = complete_inverse(snapshots['typed2939'], source2876, '2939 -> 2876')
    lineage['training3392_to2876'] = complete_inverse(source3392, source2876, '3392 -> 2876')

    source, join = join_sources(source3392, snapshots['typed2954'], source2876)
    after = functions(source, 3470)
    need(len(join['left_added']) == 516 and len(join['right_added']) == 78 and
         len(join['left_changed']) == 40 and set(join['right_changed']) == TYPED_CHANGED,
         '40 training changes plus 9 typed changes, 516 plus 78 disjoint additions')
    need(all(after[n] == body for n, body in joined3392.items() if n not in TYPED_CHANGED),
         'all 3383 other existing3392 bodies remain byte exact')
    need(all(after[n] == body for n, body in typed2954.items() if n not in set(join['left_changed'])),
         'all 2914 other existing2954 bodies remain byte exact')
    old_aliases = {}
    for name in TYPED_CHANGED:
        witnesses = [n for n, body in after.items()
                     if n != name and rename_only(body) == rename_only(joined3392[name])]
        need(witnesses, 'entire original3392 changed body retained under explicit alias: ' + name)
        old_aliases[name] = witnesses

    parser = load(paths['parser'], snapshots['parser'], 'join3470_original_complete_parser')
    parsed = parser.parse_source(source)
    need(parsed['functions'] == 3470 and set(parsed['definitions']) == set(after), 'entire original parser population')
    checker = load(paths['checker'], snapshots['checker'], 'join3470_original_ssa_checker')
    for name, body in after.items():
        checker.check_function(name, body)
    calls, external, call_count, arities = calls_and_arity(after)
    _, left_external, _, _ = calls_and_arity(joined3392)
    _, right_external, _, _ = calls_and_arity(typed2954)
    need(external == left_external == right_external == EXTERNALS, 'all nine original external ABI dependencies')
    new_closure = closure(TYPED_CHANGED | set(join['right_added']), calls)
    leaf_closure = closure(OVERLAP_FIVE, calls)
    training_changed = set(join['left_changed'])
    changed_shared_dependencies = sorted(new_closure & training_changed)
    direct_parent_calls = {
        n: [dict(name=callee, parent_body=pin(joined3392[callee]), arity=arities[callee])
            for callee in calls[n] if callee in joined3392 and callee not in TYPED_CHANGED]
        for n in sorted(TYPED_CHANGED | set(join['right_added']))
    }
    for name, path in paths.items():
        raw, current = read(path)
        need(raw == snapshots[name] and current == physical[name], 'whole input/physical identity unchanged: ' + name)
    report = dict(
        schema='heptatorch.typed-overlap-training3392.source3470.v1',
        status='PASS_COMPLETE_3392_AND_2954_BYTE_INVERSES_ALL3470_SOURCE_ONLY',
        source=pin(source), functions=3470,
        reconstructed_source3392=pin(source3392), reconstructed_common2876=pin(source2876),
        parent2954=pin(snapshots['typed2954']),
        complete3392_byte_inverse=True, complete2954_byte_inverse=True,
        preserves_both_complete_parent_function_orders=True,
        preserves_both_complete_parent_top_level_bytes=True,
        whole_existing3392_unchanged_bodies=3383, whole_existing2954_unchanged_bodies=2914,
        join=join, parent_lineage=lineage, original3392_whole_body_aliases=old_aliases,
        whole_common2876_alias_witnesses=common_aliases,
        all_functions_ssa_checked=3470, complete_call_arity_checks=call_count,
        complete_call_graph_acyclic=True, unchanged_external_native_dependencies=sorted(external),
        overlap_five_closure_functions=sorted(leaf_closure),
        overlap_five_closure_training_changed=sorted(leaf_closure & training_changed),
        all_typed_added_and_changed_closure_training_changed=changed_shared_dependencies,
        direct_existing_parent_dependencies=direct_parent_calls,
        function_population={n: dict(**pin(b), arity=arities[n], calls=calls[n]) for n, b in after.items()},
        source_inputs={str(paths[n]): dict(**pin(raw), mode=physical[n]['st_mode'] & 0o7777,
                                         physical_identity=physical[n]) for n, raw in snapshots.items()},
        native_executed=False, Torch_executed=False, build_executed=False,
        runtime_qualified=False, parent_numerical_qualification_transferred=False,
        all_old_runtime_success_paths_claimed=False, full_pytorch_rewrite_complete=False)
    return source, report, source3392, source2876


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in PINS:
        parser.add_argument('--' + name, type=Path, required=True)
    for name in SUPPORT:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized source-only producer')
    paths = {name: getattr(args, name).resolve(strict=True) for name in [*PINS, *SUPPORT]}
    paths['producer'] = Path(__file__).resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    try:
        source, report, source3392, source2876 = compose(paths)
        (output / 'aggregate.hepta').write_bytes(source)
        (output / 'reconstructed-source3392.hepta').write_bytes(source3392)
        (output / 'reconstructed-common2876.hepta').write_bytes(source2876)
        encoded = json.dumps(report, sort_keys=True, indent=2, allow_nan=False).encode() + b'\n'
        for name in ('report.json', 'source-admission.json'):
            (output / name).write_bytes(encoded)
        print(json.dumps({k: report[k] for k in ('status', 'source', 'functions',
              'complete3392_byte_inverse', 'complete2954_byte_inverse',
              'overlap_five_closure_training_changed',
              'all_typed_added_and_changed_closure_training_changed')}, sort_keys=True), flush=True)
    except BaseException as exc:
        (output / 'failure.json').write_text(json.dumps(dict(status='FAIL_SOURCE_ONLY',
            error=repr(exc), traceback=traceback.format_exc(), native_executed=False,
            Torch_executed=False), sort_keys=True, indent=2) + '\n')
        raise


if __name__ == '__main__':
    main()
