"""Keep the original backward preserve-allocation obligation on actual2831.

This is a source and observed-Owner proof, not a tensor oracle. The 24 original
HIA obligations, complete original recipe, allocation arithmetic and native
rollback/recovery assertions remain mandatory. Only the direct op3, one enabled
F32 leaf, disabled Scalar64 operand domain of that recipe is admitted here.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
U64_MAX = (1 << 64) - 1
TAG = 1 << 63
BASE = 139264
MARK_SHA = "4669ddb77a176a3c7ff163ae3e8ddfcacdb3ae4eaca439114bfc2e06fd90f45e"
FIXTURE_SHA = "def39c8661ec66d4fda92c41d6cc8c7da720d976250cfd954c85e28b9f302371"
OBLIGATIONS_SHA = "6549ff1e0a853340be3706c256eec646005d1f70649df3885a903ea1c73c3af7"
STATE_SHA = "7d98289bb7f827d12359839c40b0c2269af6c28e6aee147671b19534972ce77d"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
FIXTURE = "tests/backward_private_cache_resource_review/driver.py"
OBLIGATIONS = "tests/backward_private_cache_resource_review/obligations.json"
STATE = "tests/wrapped_scalar_resource_review/portable07b/owner_state.py"
CHANGED = frozenset(("incoming_mark_preserve_targets", "history_backward_root",
                     "scalar_previous_incoming_mark_preserve_targets"))


def need(value, message):
    if not value:
        raise ValueError("original backward allocation domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def normalized(value):
    """Use the same complete JSON value at capture and both independent readers."""
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))


def load_raw(name, raw, path):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def dependencies():
    path = HERE / "resource_mark_domain.py"
    raw = path.read_bytes()
    need(sha(raw) == MARK_SHA, "complete fixed word-interpreter support before import")
    mark = load_raw("backward_frozen_marker_support", raw, path)
    need(path.read_bytes() == raw, "same complete support after import")
    return mark, *mark.dependencies()


def source_paths():
    return [Path(__file__).resolve(), HERE / "resource_mark_domain.py",
            HERE / "resource_audit_domain.py", HERE / "bounded_guard.py",
            HERE / "fe_partition.py", HERE / "resource-audit-pins.json.gz",
            ROOT / FIXTURE, ROOT / OBLIGATIONS, ROOT / STATE]


def definition(raw, name):
    tree = ast.parse(raw)
    found = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name]
    need(len(found) == 1, "one whole original Python definition: " + name)
    n = found[0]
    first = min([n.lineno, *[d.lineno for d in n.decorator_list]])
    return b"".join(raw.splitlines(True)[first - 1:n.end_lineno])


def fixture_proof(original_obligations, original_fixture):
    need(type(original_fixture) is bytes and sha(original_fixture) == FIXTURE_SHA,
         "complete fixed original backward driver, including every native assertion")
    need(type(original_obligations) is bytes and sha(original_obligations) == OBLIGATIONS_SHA,
         "complete fixed original 24-function allocation obligation")
    need((ROOT / FIXTURE).read_bytes() == original_fixture
         and (ROOT / OBLIGATIONS).read_bytes() == original_obligations,
         "physical original driver and obligation match the complete supplied bytes")
    state = (ROOT / STATE).read_bytes()
    need(sha(state) == STATE_SHA, "whole original raw State implementation")
    obligations = json.loads(original_obligations)
    need(len(obligations["functions"]) == 24 and obligations["recipe"] == dict(
        count=65536, source_shape=[65536], source_requires_grad=1,
        scalar_binary64_hex="3ff0000000000000", seed_backing_shape=[131072],
        seed_shape=[65536], seed_stride=[2], retain_graph=1),
        "entire original recipe geometry and 24-function denominator")
    whole_loop = (b"        for name,pin in obligations['functions'].items():\n"
                  b"            guard(sha(functions[name])==pin,'exact-HIA-allocation-function',name=name)\n"
                  b"            (extra/(name+'.hepta')).write_bytes(functions[name])\n")
    main = definition(original_fixture, "main")
    need(original_fixture.count(whole_loop) == main.count(whole_loop) == 1,
         "one exact original source-obligation loop, only in main before native")
    geometry = definition(original_fixture, "geometry")
    run_case = definition(original_fixture, "run_case")
    need(run_case.count(b"state,proof=geometry(c,x,y,seed,count)") == 3,
         "all three original geometry call sites, including the bounded filler loop")
    return obligations, dict(original_driver=identity(original_fixture),
        original_obligations=identity(original_obligations), original_raw_state=identity(state),
        complete_geometry=identity(geometry), complete_run_case=identity(run_case),
        complete_main=identity(main), original_obligation_loop_hex=whole_loop.hex(),
        complete_slot_headroom=identity(definition(original_fixture, "slot_headroom")),
        recipe="backward_private_preserve_allocation_oom_recovery",
        original_native_recipe_and_all_assertions_unchanged_required=True)


def whole_inverses(actual, canonical, obligations, core):
    rows = {}
    for name, pin in obligations["functions"].items():
        need(sha(canonical[name]) == pin, "every whole original allocation body: " + name)
        changed = actual[name] != canonical[name]
        need(changed == (name in CHANGED), "exact three changed and 21 unchanged original bodies: " + name)
        rows[name] = dict(actual=identity(actual[name]), original=identity(canonical[name]),
                          original_pin=pin, byte_identical=not changed)
    layout = core.renamed(actual["layout_previous_incoming_mark_preserve_targets"],
                         "layout_previous_incoming_mark_preserve_targets", "incoming_mark_preserve_targets")
    need(layout == canonical["incoming_mark_preserve_targets"], "complete original 4315-byte layout wrapper inverse")
    scalar = actual["scalar_previous_incoming_mark_preserve_targets"]
    before = core.block(canonical["scalar_previous_incoming_mark_preserve_targets"], "b8")
    after = core.block(scalar, "b8")
    need(core.once(scalar, after, before) == canonical["scalar_previous_incoming_mark_preserve_targets"],
         "complete original 3840-byte scalar scan inverse, no omitted block")
    root = core.renamed(actual["softmin_output_previous_backward_root"],
                       "softmin_output_previous_backward_root", "history_backward_root")
    need(root == canonical["history_backward_root"], "complete original 1975-byte backward-root inverse")
    need(core.calls(actual["incoming_mark_preserve_targets"]) == [
        "layout_previous_incoming_mark_preserve_targets", "native_incoming_mark_merge_preserve_targets"],
        "only full original layout delegation then the explicit new merge scan")
    return dict(function_count=24, byte_identical_functions=21,
        changed_functions=sorted(CHANGED), all_original_bodies=rows,
        whole_layout_alias=identity(actual["layout_previous_incoming_mark_preserve_targets"]),
        whole_history_alias=identity(actual["softmin_output_previous_backward_root"]),
        scalar_whole_block_inverse=dict(block="b8", original_hex=before.hex(), actual_hex=after.hex()),
        full_layout_inverse=True, full_history_inverse=True, full_scalar_inverse=True,
        original_24_body_pins_never_replaced=True)


def selector_partition(actual, canonical, core, guard, partition):
    name = "scalar_previous_incoming_mark_preserve_targets"
    new, old = actual[name], canonical[name]
    cuts = []
    for label in ("b10", "b11"):
        new, a = core.cut_delegate(new, label, "same_continuation_" + label)
        old, b = core.cut_delegate(old, label, "same_continuation_" + label)
        need(a["original"] == b["original"], "whole unchanged scalar continuation")
        cuts.append(dict(block=label, actual=a, original=b))
    records = []
    for operation in (0, 3):
        state = guard.Symbol("original-state")
        high = guard.Symbol("original-highest", minimum=1, maximum=238)
        epoch = guard.Symbol("original-new-epoch", minimum=1)
        node = guard.Symbol("original-row-index", minimum=1, maximum=238)
        descriptor = guard.Symbol("complete-tagged-row", minimum=TAG, maximum=U64_MAX - 672)
        returned = guard.Symbol("whole-unchanged-continuation-result")

        def make(body):
            def getw(args):
                need(args == (state, guard.add(descriptor, 40)), "exact original operation read")
                return operation

            def continuation(args):
                need(args[:4] == (state, high, epoch, node), "all original scalar continuation arguments")
                return returned

            return guard.GuardVM({name: body}, readers={"getw": getw},
                delegates={"same_continuation_" + label: continuation for label in ("b10", "b11")})

        def compare(value, vm):
            previous = make(old)
            out = previous.run(name, (state, high, epoch, node, descriptor), entry="b8")
            need(value == out == returned and vm.calls == previous.calls,
                 "all complete scalar selector reads, delegate arguments and return preserved")
            return previous.evidence()

        records.append(dict(operation=operation, **partition.complete(guard, lambda: make(new), name,
            (state, high, epoch, node, descriptor), compare, entry="b8")))
    return dict(partitions=records, complete_continuation_cuts=cuts,
        actual_active_operations=[0, 3], discarded_branches=0, unfinished_branches=0,
        domain_requires_original_geometry_and_complete_graph_observation=True)


def history_partition(actual, canonical, core, guard):
    name, alias = "history_backward_root", "softmin_output_previous_backward_root"
    need(core.renamed(actual[alias], alias, name) == canonical[name], "whole old history-root delegate")
    rows = []
    for zero in (True, False):
        state = guard.Symbol("same-original-state")
        argument = guard.Symbol("same-original-root-argument", minimum=1, maximum=238)
        returned = 0 if zero else guard.Symbol("old-root-result", minimum=1, maximum=238)
        pointer = guard.Symbol("complete-tagged-return-row", minimum=TAG, maximum=U64_MAX - 672)
        seen = []

        def delegate(args):
            need(args == (state, argument), "all original history-root delegate arguments")
            seen.append(args)
            return returned

        def dptr(args):
            need(not zero and args == (state, returned), "only actual returned node is observed")
            return pointer

        def getw(args):
            need(not zero and args == (state, guard.add(pointer, 40)), "only full returned operation field")
            return 3

        vm = guard.GuardVM({name: actual[name]}, readers={"dptr": dptr, "getw": getw},
                           delegates={alias: delegate})
        value = vm.run(name, (state, argument))
        need(value == returned and seen == [(state, argument)], "one unchanged delegation and exact full return")
        need([r["function"] for r in vm.calls] == ([alias] if zero else [alias, "dptr", "getw"]),
             "no new call, write or allocation on zero/direct-op3 root paths")
        rows.append(dict(zero_original_result=zero, result_equal=True, actual=vm.evidence()))
    return dict(partitions=rows, original_alias=identity(actual[alias]),
        direct_op3_result_must_be_rechecked_on_complete_observed_rows=True,
        no_additional_allocation_or_write=True)


def compare_marker(actual, canonical, rows, high, epoch, mark, guard):
    before = {str(k): list(v) for k, v in sorted(rows.items())}
    previous = mark.WordModel(canonical, rows, high, epoch, guard).run("incoming_mark_preserve_targets")
    current = mark.WordModel(actual, rows, high, epoch, guard).run("incoming_mark_preserve_targets")
    need(previous["result"] == current["result"] and previous["header"] == current["header"]
         and previous["rows"] == current["rows"], "all old and actual final word states, errno and return equal")
    need(before == {str(k): list(v) for k, v in sorted(rows.items())}, "proof never changes supplied observed rows")
    return dict(initial_all_rows=before, original=previous, actual=current,
        full_final_row_and_header_equality=True, both_complete_HIA_control_flows_executed=True,
        all_actual_read_and_write_events_retained=True, native_tensor_execution=False)


def source_models(actual, canonical, mark, guard):
    models = []
    for high in (3, 238):
        for epoch in (1, U64_MAX):
            rows = {i: [0] * 84 for i in range(1, high + 1)}
            leaf, root, scalar = 1, 2, 3
            for i in (leaf, root):
                rows[i][0], rows[i][1], rows[i][21], rows[i][38] = 1, 65536, epoch, 1
            rows[root][5], rows[root][6], rows[root][7], rows[root][9] = 3, leaf, scalar, 1
            rows[scalar][1], rows[scalar][38], rows[scalar][72] = 1, 1, 3
            result = compare_marker(actual, canonical, rows, high, epoch, mark, guard)
            need(result["actual"]["result"] == 1 and result["actual"]["rows"][str(leaf)][68] == 1,
                 "original Scalar64 marker still requires the real leaf preserve buffer")
            writes = result["actual"]["writes"]
            need(writes == [dict(row=leaf, word=68, before=0, after=1),
                            dict(row="header", word=0, before=0, after=0)],
                 "new merge scan makes only the same final errno write in this explicit graph")
            models.append(dict(kind="synthetic_source_word_model_not_native", highest=high, epoch=epoch, proof=result))
    return models


def original_geometry(raw_owner, arguments, returned_proof, fixture_bytes, state_bytes):
    need(type(arguments) is dict and set(arguments) == {"x", "y", "seed", "count"}
         and all(type(v) is int and 0 <= v <= U64_MAX for v in arguments.values())
         and arguments["count"] == 65536, "all four original geometry arguments, exact count")
    need(sha(fixture_bytes) == FIXTURE_SHA and sha(state_bytes) == STATE_SHA,
         "complete original geometry and State source before re-execution")
    derived = state_bytes
    changes = []
    for before, after in ((b"HTVSHP02", b"HTSINT02"), (b"HTOVSHP2", b"HTOSIN02")):
        need(derived.count(before) == 1, "one exact original State format binding")
        derived = derived.replace(before, after, 1)
        changes.append((before, after))
    restored = derived
    for before, after in reversed(changes):
        need(restored.count(after) == 1, "one exact State format inverse")
        restored = restored.replace(after, before, 1)
    need(restored == state_bytes, "whole original State inverse, no decoder predicate removed")
    state_module = load_raw("backward_complete_original_state", derived, ROOT / STATE)
    driver = load_raw("backward_complete_original_geometry", fixture_bytes, ROOT / FIXTURE)
    state = state_module.State(raw_owner)
    case = types.SimpleNamespace(state=lambda: state)
    observed_state, proof = driver.geometry(case, arguments["x"], arguments["y"], arguments["seed"], arguments["count"])
    need(observed_state is state and observed_state.raw is raw_owner,
         "original geometry consumes this exact full raw Owner")
    need(json.dumps(proof, sort_keys=True, allow_nan=False) == json.dumps(returned_proof, sort_keys=True, allow_nan=False),
         "entire actual returned geometry proof recomputed by original source, including JSON scalar types")
    return state, dict(original_arguments=arguments, complete_original_returned_proof=normalized(proof),
        original_geometry=identity(definition(fixture_bytes, "geometry")),
        original_driver=identity(fixture_bytes), original_State=identity(state_bytes),
        derived_State=identity(derived), whole_State_source_inverse_exact=True,
        sole_State_changes=[dict(before_hex=a.hex(), after_hex=b.hex()) for a, b in changes],
        original_geometry_executed_without_native_or_Torch=True)


def certify_graph_domain(snapshot, geometry_proof, raw_owner, original_arguments, fixture_bytes, state_bytes):
    need(type(raw_owner) is bytes and len(raw_owner) >= BASE + 128
         and sha(raw_owner) == snapshot["full_sha256"] and len(raw_owner) == snapshot["length"],
         "whole raw Owner equals the fully decoded original snapshot")
    state, geometry = original_geometry(raw_owner, original_arguments, geometry_proof, fixture_bytes, state_bytes)
    high, previous_epoch = state.next - 1, state.q(24)
    need(state.q(0) == 0 and state.q(3984) == 0 and 0 < high < 239
         and state.next == snapshot["header"]["next"] and previous_epoch < U64_MAX,
         "original committed errno, pending work, high-water and next epoch bounds")
    need(snapshot["source_sha256"] == "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
         and snapshot["native_sha256"] == IMAGE, "actual source and native snapshot profile")
    need(state.slots == snapshot["header"]["slots"] and state.pool == snapshot["header"]["pool"]
         and 0 < state.pool <= 1 << 30 and state.data + state.pool == len(raw_owner),
         "complete original storage extent and table geometry")
    need(set(snapshot["nodes"]) == {str(i) for i in range(1, high + 1)}, "all original descriptor rows present")
    rows, edges = {}, {}
    for i in range(1, high + 1):
        address = state.q(4096 + 8 * (i >> 8))
        need(address & TAG, "whole original tagged descriptor page")
        offset = (address & (TAG - 1)) + (i & 255) * 672
        need(offset <= state.pool and 672 <= state.pool - offset, "all 672 row bytes physically contained, no wrap")
        words = list(state.node(i))
        need(words == snapshot["nodes"][str(i)], "every physical descriptor word equals original complete decoder")
        rows[i] = words
        if not words[38]:
            continue
        need(words[21] != previous_epoch + 1, "fresh epoch never aliases an unvisited live descriptor")
        need(words[5] in (0, 3, 44), "only original live leaf, wrapped multiply, and seed view operations")
        pairs = [] if words[5] == 0 else [[words[6], words[9]], [words[7], words[10]]]
        need(snapshot["edges"][str(i)] == pairs, "complete original live edge list equals all raw words")
        need(all(enabled in (0, 1) and 0 <= parent <= high for parent, enabled in pairs),
             "every original edge flag and node index in bounds")
        edges[i] = pairs
    leaf, root = geometry_proof["leaf_node"], geometry_proof["output_node"]
    scalar, seed = geometry_proof["scalar_node"], geometry_proof["seed_node"]
    need(len({leaf, root, scalar, seed}) == 4, "four distinct original graph/seed/Scalar64 descriptors")
    need(edges[root] == [[leaf, 1], [scalar, 0]] and edges[leaf] == [],
         "only the original enabled leaf edge of the direct op3 root")
    need(rows[root][5] == 3 and rows[root][72] == rows[leaf][72] == 0 and rows[scalar][72] == 3,
         "actual direct F32 multiply and disabled Scalar64 operand")
    for node in (leaf, root):
        need(all(rows[node][q] == 0 for q in (52, 55, 68, 69, 70, 71)),
             "all original active pending and preserve marker words empty before call")
        need(rows[node][1] == 65536 and rows[node][4] == 1,
             "both original active nodes require grad and retain exact count")
    order = lambda n: rows[n][79] or rows[n][40]
    need(0 < order(leaf) < order(root), "exact original history order decreases on the sole enabled edge")
    reachable, pending = set(), [root]
    while pending:
        node = pending.pop()
        if node in reachable:
            continue
        need(node in edges, "every active node is actually live")
        reachable.add(node)
        pending.extend(parent for parent, enabled in edges[node] if enabled and parent)
    need(reachable == {leaf, root}, "entire original active graph consists of these two nodes")
    need(set(snapshot["edges"]) == {str(n) for n in edges}, "all live edges are covered, no extra decoded row")
    return dict(schema="heptatorch.successor2831.backward-marker-observed-domain.v1",
        full_owner=identity(raw_owner), source_sha256=snapshot["source_sha256"], native_sha256=snapshot["native_sha256"],
        highest=high, previous_epoch=previous_epoch, next_epoch=previous_epoch + 1,
        root_node=root, leaf_node=leaf, scalar_node=scalar, seed_node=seed,
        complete_reachable_nodes=sorted(reachable), complete_nodes={str(k): v for k, v in rows.items()},
        complete_live_edges={str(k): v for k, v in edges.items()}, complete_original_geometry=geometry,
        full_original_decode_and_verify_snapshot_still_required=True,
        original_fixture_scope="backward_private_preserve_allocation_oom_recovery",
        R3_graph_domain_transferred=False)


def observed_history(actual, canonical, rows, high, epoch, root, mark, guard):
    results = []
    for bodies in (canonical, actual):
        model = mark.WordModel(bodies, rows, high, epoch, guard)
        primitives = {"dptr", "getw", "putw"}
        vm = guard.GuardVM(bodies, readers={"dptr": model.dptr, "getw": model.getw},
            delegates={"putw": model.putw}, inline=set(bodies) - primitives)
        value = vm.run("history_backward_root", (model.state, root))
        need(value == root and not model.writes, "whole old/actual root code returns actual op3 node without write")
        results.append(dict(result=value, all_reads=model.reads, all_writes=model.writes, HIA=vm.evidence()))
    return dict(original=results[0], actual=results[1], complete_original_return_equal=True)


def prove_observed_graph(actual, canonical, snapshot, geometry_proof, raw_owner, original_arguments):
    mark, core, guard, _ = dependencies()
    before = core.capture_sources(source_paths())
    actual, canonical = mark.checked_sources(actual, canonical, core)
    fixture_bytes, state_bytes = (ROOT / FIXTURE).read_bytes(), (ROOT / STATE).read_bytes()
    domain = certify_graph_domain(snapshot, geometry_proof, raw_owner, original_arguments, fixture_bytes, state_bytes)
    closure = mark.no_allocation_closure(actual, canonical, core)
    rows = {int(k): list(v) for k, v in domain["complete_nodes"].items()}
    epoch, high = domain["next_epoch"], domain["highest"]
    root_proof = observed_history(actual, canonical, rows, high, epoch, domain["root_node"], mark, guard)
    # A proof-only active-epoch representation of the unchanged original
    # partial_mark caller; no intermediate native PC or state is claimed.
    for node in domain["complete_reachable_nodes"]:
        rows[node][21] = epoch
    comparison = compare_marker(actual, canonical, rows, high, epoch, mark, guard)
    leaf, root = domain["leaf_node"], domain["root_node"]
    need(comparison["original"]["result"] == 1
         and comparison["actual"]["rows"][str(leaf)][68] == 1
         and comparison["actual"]["rows"][str(root)][68] == 0,
         "the same exact original enabled leaf still requires its preserve allocation")
    need(comparison["actual"]["writes"] == [dict(row=leaf, word=68, before=0, after=1),
         dict(row="header", word=0, before=0, after=0)], "all actual marker writes, with no omitted temporary mutation")
    for name in ("partial_execute", "partial_mark", "history_push", "history_order", "ensure_backward_work"):
        need(actual[name] == canonical[name], "entire unchanged original activation/allocation caller: " + name)
    after = core.capture_sources(source_paths())
    need(before == after, "all complete observed-graph producers unchanged")
    return normalized(dict(schema="heptatorch.successor2831.backward-marker-observed-proof.v1",
        status="PASS_COMPLETE_OBSERVED_BACKWARD_GRAPH_OLD_AND_ACTUAL_WORD_STATES",
        domain=domain, complete_root_equivalence=root_proof, complete_marker_equivalence=comparison,
        no_allocation_closure=closure, whole_inputs_before=before, whole_inputs_after=after,
        original_allocation_arithmetic_and_native_assertions_still_required=True,
        intermediate_native_PC_observed=False, native_executed=False, numerical_qualification_transferred=False))


def prove(actual, canonical, original_obligations, original_fixture):
    mark, core, guard, partition = dependencies()
    before = core.capture_sources(source_paths())
    actual, canonical = mark.checked_sources(actual, canonical, core)
    obligations, fixture = fixture_proof(original_obligations, original_fixture)
    inverses = whole_inverses(actual, canonical, obligations, core)
    closure = mark.no_allocation_closure(actual, canonical, core)
    scalar = selector_partition(actual, canonical, core, guard, partition)
    root = history_partition(actual, canonical, core, guard)
    models = source_models(actual, canonical, mark, guard)
    after = core.capture_sources(source_paths())
    need(before == after, "all complete source-proof producers unchanged")
    return normalized(dict(schema="heptatorch.successor2831.backward-marker-source-domain.v1",
        status="PASS_SOURCE_STRUCTURE_REQUIRES_COMPLETE_OBSERVED_BACKWARD_GRAPH_JOIN",
        original_fixture=fixture, complete_24_obligations=inverses, complete_no_allocation_closure=closure,
        scalar_selector_full_partitions=scalar, history_wrapper_full_partitions=root,
        synthetic_source_word_models=models, synthetic_models_are_not_native_cases=True,
        actual_source_sha256=core.ACTUAL_SOURCE, canonical_source_sha256=core.CANONICAL_SOURCE,
        mandatory_runtime_reader="prove_observed_graph(actual,canonical,snapshot,geometry_proof,raw_owner,original_arguments)",
        all_original_24_obligations_and_allocation_bounds_retained=True,
        all_original_numeric_Owner_ROLLBACK_recovery_predicates_retained=True,
        complete_runtime_graph_join_executed_here=False, complete_original7_qualification=False,
        native_executed=False, full_pytorch_rewrite_complete=False,
        whole_inputs_before=before, whole_inputs_after=after))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("actual", "canonical", "obligations", "fixture", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    _, core, _, _ = dependencies()
    paths = source_paths() + [args.actual, args.canonical, args.obligations, args.fixture]
    before = core.capture_sources(paths)
    report = prove(args.actual.read_bytes(), args.canonical.read_bytes(), args.obligations.read_bytes(), args.fixture.read_bytes())
    after = core.capture_sources(paths)
    need(before == after, "entire actual and original HIA/fixture inputs unchanged")
    report["physical_inputs_before"], report["physical_inputs_after"] = before, after
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], original_obligations=24, unchanged=21, changed=3,
                         complete_no_allocation_functions=closure_count(report), native_executed=False), sort_keys=True))


def closure_count(report):
    return report["complete_no_allocation_closure"]["complete_functions"]


if __name__ == "__main__":
    main()
