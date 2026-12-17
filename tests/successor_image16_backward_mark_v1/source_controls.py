"""Source-semantic mutation and explicit synthetic-domain controls; no native."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def synthetic(m):
    slots, pool, high = 16, 1 << 20, 6
    start = m.BASE + 144 + 552 * slots
    raw = bytearray(start + pool)
    raw[64:72], raw[m.BASE:m.BASE + 8] = b"HTSINT02", b"HTOSIN02"
    put = lambda at, value: struct.pack_into("<Q", raw, at, value)
    put(8, high + 1); put(24, 9); put(4096, m.TAG)
    put(m.BASE + 16, slots); put(m.BASE + 24, pool)
    rows = {i: [0] * 84 for i in range(1, high + 1)}
    for i in rows:
        rows[i][38], rows[i][40] = 1, i
    for i in (1, 2, 4, 5, 6):
        rows[i][0], rows[i][1], rows[i][12], rows[i][16] = 1, 65536, 65536, 1
    rows[1][4] = rows[2][4] = 1
    rows[1][30], rows[1][48], rows[1][49] = 1, 5, 5
    rows[2][5], rows[2][6], rows[2][7], rows[2][9] = 3, 1, 3, 1
    rows[3][1], rows[3][72] = 1, 3
    rows[4][5], rows[4][6], rows[4][16] = 44, 6, 2
    tokens = [(1 << 32) | (1 << 24) | slot for slot in (1, 2, 3)]
    for slot, node, token in zip((1, 2, 3), (1, 2, 4), tokens):
        at = m.BASE + 128 + (slot - 1) * 64
        struct.pack_into("<8Q", raw, at, 1, 1, 0, 0, 0, 0, node, 0)
        rows[node][24] = token
    for i, row in rows.items():
        struct.pack_into("<84Q", raw, start + i * 672, *row)
    raw = bytes(raw)
    snapshot = dict(full_sha256=m.sha(raw), length=len(raw), source_sha256=
        "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963", native_sha256=m.IMAGE,
        header=dict(next=high + 1, slots=slots, pool=pool), nodes={str(k): v for k, v in rows.items()},
        edges={str(k): ([] if row[5] == 0 else [[row[6], row[9]], [row[7], row[10]]]) for k, row in rows.items()})
    arguments = dict(x=tokens[0], y=tokens[1], seed=tokens[2], count=65536)
    fixture, state_raw = (m.ROOT / m.FIXTURE).read_bytes(), (m.ROOT / m.STATE).read_bytes()
    state_derived = state_raw.replace(b"HTVSHP02", b"HTSINT02").replace(b"HTOVSHP2", b"HTOSIN02")
    original_state = m.load_raw("synthetic_backward_original_State", state_derived, m.ROOT / m.STATE).State(raw)
    original_driver = m.load_raw("synthetic_backward_original_geometry", fixture, m.ROOT / m.FIXTURE)
    _, proof = original_driver.geometry(types.SimpleNamespace(state=lambda: original_state),
        arguments["x"], arguments["y"], arguments["seed"], arguments["count"])
    return raw, snapshot, arguments, proof, fixture, state_raw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("checker", "actual", "canonical", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    m = load(args.checker, "backward_source_controls_checker")
    mark, core, guard, partition = m.dependencies()
    actual, canonical = mark.checked_sources(args.actual.read_bytes(), args.canonical.read_bytes(), core)
    obligations = json.loads((m.ROOT / m.OBLIGATIONS).read_bytes())
    before = core.capture_sources(m.source_paths() + [args.actual, args.canonical, Path(__file__)])
    negatives, positives = [], []

    def reject(label, action, semantic=True):
        try:
            action()
        except (ValueError, AssertionError, KeyError, TypeError) as error:
            negatives.append(dict(name=label, rejected=True, error=repr(error), direct_semantic_bypass_of_outer_source_pins=semantic))
        else:
            raise AssertionError("semantic mutation unexpectedly accepted: " + label)

    def mutated(name, before, after):
        changed = dict(actual)
        assert changed[name].count(before) == 1
        changed[name] = changed[name].replace(before, after, 1)
        return changed

    def source_models(changed):
        return m.source_models(changed, canonical, mark, guard)

    reject("scalar op3 is incorrectly classified as a new preserve operation", lambda:
        m.selector_partition(mutated("scalar_previous_incoming_mark_preserve_targets",
            b'v62:u64 = const() {"value":44}', b'v62:u64 = const() {"value":3}'), canonical, core, guard, partition))
    reject("history wrapper wrongly routes direct op3 into softmin", lambda:
        m.history_partition(mutated("history_backward_root", b'v11:u64 = const() {"value":84}',
            b'v11:u64 = const() {"value":3}'), canonical, core, guard))
    reject("successful old marker is incorrectly treated as failure", lambda:
        source_models(mutated("incoming_mark_preserve_targets", b'compare.eq(previous,zero)', b'compare.ne(previous,zero)')))
    reject("new scan repeats an unneeded preserve write", lambda:
        source_models(mutated("native_incoming_mark_merge_preserve_targets",
            b'compare.eq(ordinary_old,one_ordinary)', b'compare.ne(ordinary_old,one_ordinary)')))
    reject("old Scalar64 leaf marker is written to the wrong word", lambda:
        source_models(mutated("layout_previous_incoming_mark_preserve_targets",
            b'v190:u64 = const() {"value":544}', b'v190:u64 = const() {"value":552}')))
    reject("new scan changes errno to its success return", lambda:
        source_models(mutated("native_incoming_mark_merge_preserve_targets",
            b'call(done_s,final_error_offset,done_errno)', b'call(done_s,final_error_offset,done_outcome)')))
    reject("allocation is inserted into marker closure", lambda:
        mark.no_allocation_closure(mutated("native_incoming_mark_merge_preserve_targets",
            b'initial_errno:u64 = call(s,zero_start) {"function":"getw"}',
            b'initial_errno:u64 = call(s,zero_start) {"function":"alloc"}'), canonical, core))
    reject("whole old history alias changed", lambda:
        m.whole_inverses(mutated("softmin_output_previous_backward_root", b'  ret(v30)\n', b'  ret(v29)\n'), canonical, obligations, core))
    reject("original count or native assertions edited", lambda:
        m.fixture_proof((m.ROOT / m.OBLIGATIONS).read_bytes(), (m.ROOT / m.FIXTURE).read_bytes().replace(b'    count=65536\n', b'    count=65535\n')), False)
    reject("one original obligation removed", lambda:
        m.fixture_proof(json.dumps(dict(obligations, functions={k:v for k,v in obligations['functions'].items() if k != 'alloc'})).encode(),
            (m.ROOT / m.FIXTURE).read_bytes()), False)

    raw, snapshot, arguments, proof, fixture, state_bytes = synthetic(m)
    state, whole = m.original_geometry(raw, arguments, proof, fixture, state_bytes)
    assert state.raw == raw and whole['complete_original_returned_proof'] == m.normalized(proof)
    positives.append(dict(name="fixed original geometry executes on explicit synthetic raw fields",
        original_geometry=m.identity(m.definition(fixture, "geometry")), full_geometry=whole,
        synthetic_raw=m.identity(raw), original_complete_Owner_verifier_claimed=False, native_executed=False))
    domain = m.certify_graph_domain(snapshot, proof, raw, arguments, fixture, state_bytes)
    assert domain['complete_reachable_nodes'] == [1, 2]
    positives.append(dict(name="complete isolated synthetic descriptor domain", domain=domain,
        original_complete_Owner_verifier_claimed=False, native_executed=False))

    def original_bad(label, change):
        new = copy.deepcopy(proof); change(new)
        reject(label, lambda: m.original_geometry(raw, arguments, new, fixture, state_bytes))

    original_bad("returned geometry drops one original field", lambda p: p.pop('table_reusable_slots'))
    original_bad("returned complete geometry substitutes a bool for integer one", lambda p: p.__setitem__('leaf_node', True))
    original_bad("returned complete geometry changes one unused seed word", lambda p: p['raw_seed_words'].__setitem__(83, 1))
    original_bad("returned geometry changes exact allocation workspace arithmetic", lambda p: p.__setitem__('workspace_requested', p['workspace_requested'] + 16))
    reject("wrong original count argument", lambda: m.original_geometry(raw, dict(arguments, count=65535), proof, fixture, state_bytes))
    reject("raw State decoder changed", lambda: m.original_geometry(raw, arguments, proof, fixture, state_bytes+b'\n'), False)

    def changed_raw(label, node, word, value):
        mutated_raw = bytearray(raw)
        start = m.BASE + 144 + 552 * 16
        struct.pack_into('<Q', mutated_raw, start + node * 672 + word * 8, value)
        reject(label, lambda: m.original_geometry(bytes(mutated_raw), arguments, proof, fixture, state_bytes))

    changed_raw("actual direct root operation changed", 2, 5, 84)
    changed_raw("actual disabled scalar edge becomes enabled", 2, 10, 1)
    changed_raw("actual Scalar64 operand is F32", 3, 72, 0)
    changed_raw("actual pre-call preserve scratch is dirty", 1, 68, 2)
    changed_raw("actual leaf gradient incarnation differs", 5, 40, 6)
    changed_raw("actual noncontiguous seed stride lost", 4, 16, 1)
    bad_snapshot = copy.deepcopy(snapshot); del bad_snapshot['nodes']['6']
    reject("incomplete descriptor census", lambda: m.certify_graph_domain(bad_snapshot, proof, raw, arguments, fixture, state_bytes))
    bad_snapshot = copy.deepcopy(snapshot); bad_snapshot['nodes']['6'][83] = 1
    reject("one whole raw descriptor word omitted or changed", lambda: m.certify_graph_domain(bad_snapshot, proof, raw, arguments, fixture, state_bytes))
    bad_snapshot = copy.deepcopy(snapshot); bad_snapshot['edges']['4'] = []
    reject("nonactive seed edges not fully bound", lambda: m.certify_graph_domain(bad_snapshot, proof, raw, arguments, fixture, state_bytes))
    bad_snapshot = copy.deepcopy(snapshot); bad_snapshot['full_sha256'] = '0'*64
    reject("different raw Owner snapshot", lambda: m.certify_graph_domain(bad_snapshot, proof, raw, arguments, fixture, state_bytes))

    after = core.capture_sources(m.source_paths() + [args.actual, args.canonical, Path(__file__)])
    assert before == after
    report = dict(schema="heptatorch.successor2831.backward-marker-source-controls.v1",
        status="PASS_ALL_SOURCE_MUTANTS_AND_EXPLICIT_SYNTHETIC_DOMAIN_CONTROLS",
        negative_count=len(negatives), positive_count=len(positives), negatives=negatives, positives=positives,
        all_original_7_cases_executed=False, native_executed=False, Torch_executed=False,
        complete_original_Owner_verifier_or_actual_backward_graph_qualification=False,
        all_inputs_before=before, all_inputs_after=after)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n')
    print(json.dumps({k:report[k] for k in ('status','negative_count','positive_count','native_executed')},sort_keys=True))


if __name__ == '__main__':
    main()
