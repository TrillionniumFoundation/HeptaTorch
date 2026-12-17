"""Source and full observed-graph admission for the original R3 OOM marker path.

This is restricted to preserve_capacity_oom_recovery. The other two R3 recipes
retain their complete native assertions and receive no graph-domain transfer.
The word interpreter executes HIA control flow only; it is not a tensor oracle.
"""
import argparse
import ast
import copy
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
U64_MAX = (1 << 64) - 1
TAG = 1 << 63
BASE = 139264
CORE_SHA = "75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643"
GUARD_SHA = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
PARTITION_SHA = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
FIXTURE_SHA = "edb879dff167e41fb72b37f6d14d2ad7cfd7f48eef87fade1c96146cee7308bc"
BUDGET_SHA = "367850ae1abec083e2430592bb1c1615cf98575eaf2da5079b4f071a836fed34"
ORIGINAL_MARK_SHA = "58071702960c733dab18cea23b8fce23018242ae36f0aa80d6416f1abc0eac50"


def need(ok, label):
    if not ok:
        raise ValueError("original R3 OOM marker domain: " + label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def load(name, path, expected):
    path = Path(path)
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete fixed dependency before import: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete dependency unchanged after import")
    return module


def dependencies():
    core = load("resource_mark_frozen_audit_core", HERE / "resource_audit_domain.py", CORE_SHA)
    guard = load("resource_mark_frozen_guard", HERE / "bounded_guard.py", GUARD_SHA)
    partition = load("resource_mark_frozen_partition", HERE / "fe_partition.py", PARTITION_SHA)
    return core, guard, partition


def source_paths():
    return [Path(__file__).resolve(), HERE / "resource_audit_domain.py", HERE / "bounded_guard.py",
            HERE / "fe_partition.py", HERE / "resource-audit-pins.json.gz"]


def checked_sources(actual, canonical, core):
    if isinstance(actual, bytes):
        need(sha(actual) == core.ACTUAL_SOURCE, "whole fixed actual HIA source")
        actual = core.functions(actual)
    if isinstance(canonical, bytes):
        need(sha(canonical) == core.CANONICAL_SOURCE, "whole fixed historical HIA source")
        canonical = core.functions(canonical)
    need(type(actual) is dict and type(canonical) is dict, "complete explicit function maps")
    packed = (HERE / "resource-audit-pins.json.gz").read_bytes()
    need(sha(packed) == core.PINS_ARCHIVE_SHA, "whole complete function pin archive")
    raw = gzip.decompress(packed)
    need(len(raw) == core.PINS_BYTES and sha(raw) == core.PINS_SHA, "complete decompressed function pins")
    pins = json.loads(raw)
    for label, source in (("actual", actual), ("canonical", canonical)):
        need({n: identity(b) for n, b in sorted(source.items())} == pins[label + "_functions"],
             "entire " + label + " function population and all bytes")
    return actual, canonical


def no_allocation_closure(actual, canonical, core):
    names = core.closure(actual, "incoming_mark_preserve_targets")
    need(len(names) == 19, "complete actual 19-function marker closure")
    rows = {}
    for name in names:
        raw = actual[name]
        if name == "putw":
            need(raw == canonical[name], "entire original low-level eight-byte word writer")
        else:
            ops = {m.decode() for m in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', raw, re.M)}
            need(ops <= core.READONLY_OPS, "only original reads, integer control flow and explicit calls: " + name)
            need(not re.search(rb'buffer\.(?:store|fill|resize)', raw), "no hidden buffer mutation: " + name)
        dead_results = []
        for match in re.finditer(rb'^  (\w+):u64 = call\([^\n]*\) \{"function":"putw"\}\n', raw, re.M):
            name_bytes = match[1]
            need(len(re.findall(rb'\b' + name_bytes + rb'\b', raw)) == 1,
                 "explicit word-write return is unused: " + name)
            dead_results.append(name_bytes.decode())
        rows[name] = dict(**identity(raw), calls=core.calls(raw), unused_putw_results=dead_results)
    need(all(call in names for row in rows.values() for call in row["calls"]), "all transitive calls are in the complete closure")
    for name in ("dptr", "getw", "putw", "object_address", "gradient_parent_at", "gradient_parent_count",
                 "graph_edge_enabled", "graph_parent_at", "tensor_dtype", "terror"):
        need(actual[name] == canonical[name], "whole original primitive or graph lookup: " + name)
    return dict(functions=rows, complete_functions=len(rows), no_allocation_primitive_or_call=True,
                all_effectful_low_level_writes_are_original_putw=True,
                no_claim_of_zero_writes=True, every_word_writer_return_unused=True)


def whole_inverses(actual, canonical, budget, core):
    original = core.renamed(canonical["scalar_previous_incoming_mark_preserve_targets"],
        "scalar_previous_incoming_mark_preserve_targets", "incoming_mark_preserve_targets")
    need(sha(original) == ORIGINAL_MARK_SHA == budget["source_sha256"]["incoming_mark_preserve_targets"],
         "complete original 627-body is recovered through the fixed historical alias")
    actual_scalar = actual["scalar_previous_incoming_mark_preserve_targets"]
    changed, retained = core.block(actual_scalar, "b8"), core.block(canonical["scalar_previous_incoming_mark_preserve_targets"], "b8")
    restored = core.once(actual_scalar, changed, retained)
    need(restored == canonical["scalar_previous_incoming_mark_preserve_targets"], "whole scalar expansion inverse")
    layout = core.renamed(actual["layout_previous_incoming_mark_preserve_targets"],
        "layout_previous_incoming_mark_preserve_targets", "incoming_mark_preserve_targets")
    need(layout == canonical["incoming_mark_preserve_targets"], "whole historical layout wrapper retained")
    need(actual["dview_previous_mark_preserve_targets"] == canonical["dview_previous_mark_preserve_targets"]
         and sha(actual["dview_previous_mark_preserve_targets"]) == budget["source_sha256"]["dview_previous_mark_preserve_targets"],
         "entire original initial marker validation and writes retained")
    callers = {}
    for name in ("partial_execute", "partial_mark", "mark_graph", "history_push", "history_order", "ensure_backward_work"):
        need(actual[name] == canonical[name], "whole original marking/caller body remains unchanged: " + name)
        callers[name] = identity(actual[name])
    return dict(original_budget_body=identity(original), canonical_alias=identity(canonical["scalar_previous_incoming_mark_preserve_targets"]),
        actual_scalar=identity(actual_scalar), replaced_whole_block="b8", actual_block_hex=changed.hex(),
        canonical_block_hex=retained.hex(), entire_scalar_inverse=True,
        entire_layout_inverse=True, layout_actual=identity(actual["layout_previous_incoming_mark_preserve_targets"]),
        whole_original_caller_bodies=callers, original_caller_numerical_qualification_transferred=False)


def selector_partition(actual, canonical, core, guard, partition):
    name = "scalar_previous_incoming_mark_preserve_targets"
    new, old = actual[name], canonical[name]
    cuts = []
    for label in ("b10", "b11"):
        new, a = core.cut_delegate(new, label, "same_continuation_" + label)
        old, b = core.cut_delegate(old, label, "same_continuation_" + label)
        need(a["original"] == b["original"], "entire scalar continuation is unchanged")
        cuts.append(dict(block=label, actual=a, canonical=b))
    records = []
    for operation in (0, 44):
        state = guard.Symbol("original-state")
        high = guard.Symbol("original-highest", minimum=1, maximum=127)
        epoch = guard.Symbol("original-current-mark-epoch", minimum=1)
        node = guard.Symbol("original-row-index", minimum=1, maximum=127)
        descriptor = guard.Symbol("complete-tagged-descriptor", minimum=1, maximum=U64_MAX - 672)
        returned = guard.Symbol("whole-original-continuation-result")
        def make(body):
            boundaries = []
            def getw(args):
                need(args == (state, guard.add(descriptor, 40)), "complete original operation field read")
                return operation
            def continuation(label):
                def invoke(args):
                    need(args[:4] == (state, high, epoch, node), "all original scalar continuation arguments")
                    boundaries.append(dict(block=label, arguments=args))
                    return returned
                return invoke
            vm = guard.GuardVM({name: body}, readers={"getw": getw},
                delegates={"same_continuation_" + label: continuation(label) for label in ("b10", "b11")})
            vm.boundaries = boundaries
            return vm
        def check(value, vm):
            previous = make(old)
            old_value = previous.run(name, (state, high, epoch, node, descriptor), entry="b8")
            need(value == old_value == returned and vm.calls == previous.calls and vm.boundaries == previous.boundaries,
                 "entire operation selector preserves reads, arguments, target and result")
            return dict(original=previous.evidence(), original_boundaries=previous.boundaries)
        records.append(dict(operation=operation, **partition.complete(guard, lambda: make(new), name,
            (state, high, epoch, node, descriptor), check, entry="b8")))
    return dict(partitions=records, complete_inverse_cuts=cuts, allowed_original_operations=[0, 44],
                unfinished_branches=0, discarded_branches=0)


class WordModel:
    """Explicit modeled word effects; every interpreted HIA instruction is real."""
    def __init__(self, bodies, rows, high, epoch, guard, errno=0):
        self.bodies, self.guard = bodies, guard
        self.rows = {int(k): list(v) for k, v in rows.items()}
        self.header = {0: errno, 8: high + 1, 24: epoch}
        self.state = guard.Symbol("complete-observed-original-state")
        self.pointers = {i: guard.Symbol("complete-descriptor-" + str(i), minimum=1, maximum=U64_MAX - 672) for i in self.rows}
        self.writes = []
        self.reads = []
        self.high, self.epoch = high, epoch

    def address(self, at):
        if type(at) is int:
            need(at in self.header, "only complete declared header words")
            return "header", at
        need(isinstance(at, self.guard.Symbol), "explicit descriptor address")
        index = next((i for i, pointer in self.pointers.items() if pointer.name == at.name), None)
        need(index is not None and at.offset % 8 == 0 and 0 <= at.offset < 672,
             "complete original descriptor row address without wrap")
        return index, at.offset // 8

    def dptr(self, args):
        need(len(args) == 2 and args[0] == self.state and type(args[1]) is int and args[1] in self.rows,
             "actual graph lookup uses an observed descriptor index")
        return self.pointers[args[1]]

    def getw(self, args):
        need(len(args) == 2 and args[0] == self.state, "same original state for every word read")
        row, column = self.address(args[1])
        value = self.header[column] if row == "header" else self.rows[row][column]
        self.reads.append(dict(row=row, word=column, value=value))
        return value

    def putw(self, args):
        need(len(args) == 3 and args[0] == self.state and type(args[2]) is int and 0 <= args[2] <= U64_MAX,
             "explicit whole unsigned word write")
        row, column = self.address(args[1])
        need((row == "header" and column == 0) or (row != "header" and column == 68),
             "only original errno or marker544 may be written by this closure")
        memory = self.header if row == "header" else self.rows[row]
        self.writes.append(dict(row=row, word=column, before=memory[column], after=args[2]))
        memory[column] = args[2]
        # Whole closure source proof requires every putw result to be unused.
        return 0

    def run(self, name):
        primitive = {"getw", "dptr", "putw"}
        vm = self.guard.GuardVM(self.bodies, readers={"getw": self.getw, "dptr": self.dptr},
            delegates={"putw": self.putw}, inline=set(self.bodies) - primitive, max_steps=1000000)
        value = vm.run(name, (self.state, self.high, self.epoch))
        return dict(result=value, header=dict(self.header), rows={str(k): v for k, v in sorted(self.rows.items())},
            writes=self.writes, reads=self.reads, actual_HIA_execution=vm.evidence(),
            native_tensor_execution=False, allocation_operations=0)


def compare_graph(actual, canonical, rows, high, epoch, core, guard):
    old = dict(canonical)
    old["incoming_mark_preserve_targets"] = core.renamed(canonical["scalar_previous_incoming_mark_preserve_targets"],
        "scalar_previous_incoming_mark_preserve_targets", "incoming_mark_preserve_targets")
    before = {str(k): list(v) for k, v in sorted(rows.items())}
    previous = WordModel(old, rows, high, epoch, guard).run("incoming_mark_preserve_targets")
    current = WordModel(actual, rows, high, epoch, guard).run("incoming_mark_preserve_targets")
    need(previous["result"] == current["result"] and previous["header"] == current["header"]
         and previous["rows"] == current["rows"], "entire original and actual final modeled word states and return agree")
    need(before == {str(k): list(v) for k, v in sorted(rows.items())}, "caller observed rows unchanged by interpretation")
    return dict(initial_all_rows=before, original=previous, actual=current,
        all_original_and_actual_final_words_equal=True, all_actual_writes_retained=True,
        original_allocation_budget_unchanged=True, native_executed=False)


def certify_graph_domain(snapshot, reachable_nodes, root_node, raw_owner):
    """Run only after the complete original decoder and verify_snapshot."""
    need(type(raw_owner) is bytes and len(raw_owner) >= BASE + 128 and sha(raw_owner) == snapshot["full_sha256"]
         and len(raw_owner) == snapshot["length"], "whole actual Owner bytes equal the original decoded snapshot")
    q = lambda at: struct.unpack_from("<Q", raw_owner, at)[0]
    high, previous_epoch = q(8) - 1, q(24)
    need(q(0) == 0 and 0 < high < 128 and high + 1 == snapshot["header"]["next"],
         "original committed zero errno and exact OOM highest bound")
    need(previous_epoch < U64_MAX, "original caller must reach marker before epoch overflow refusal")
    slots, pool = q(BASE + 16), q(BASE + 24)
    start = BASE + 144 + 552 * slots
    need(len(raw_owner) == start + pool and 0 < pool <= 1 << 30, "whole original Owner storage extent")
    expected_keys = {str(i) for i in range(1, high + 1)}
    need(set(snapshot["nodes"]) == expected_keys, "every original descriptor is supplied")
    rows, edges = {}, {}
    for i in range(1, high + 1):
        address = q(4096 + 8 * (i >> 8))
        need(address & TAG, "actual descriptor page has the original tagged address")
        offset = (address & (TAG - 1)) + (i & 255) * 672
        need(offset <= pool and 672 <= pool - offset, "whole physical descriptor row lies in original Owner")
        words = list(struct.unpack_from("<84Q", raw_owner, start + offset))
        need(words == snapshot["nodes"][str(i)], "all 84 raw words equal the complete original decoder")
        need(all(words[n // 8] == 0 for n in (544, 552, 560, 568)), "original committed marker scratch is zero")
        rows[i] = words
        if not words[38]:
            continue
        need(words[72] == 0 and words[5] in (0, 44), "all original live OOM descriptors are F32 op0/op44")
        pairs = [] if words[5] == 0 else [[words[6], words[9]], [words[7], words[10]]]
        need(snapshot["edges"][str(i)] == pairs, "full edge list equals original raw descriptor words")
        need(all(enabled in (0, 1) and 0 <= parent <= high for parent, enabled in pairs), "complete original graph edge bounds")
        if words[5] == 44:
            need(len(pairs) == 2 and pairs[1] == [0, 0] and pairs[0][1] == 1 and pairs[0][0] != 0,
                 "one real original enabled view parent and disabled second edge")
        edges[i] = pairs
    need(type(root_node) is int and type(reachable_nodes) in (list, tuple, set)
         and all(type(n) is int for n in reachable_nodes), "explicit original integer root and reachable node population")
    for child, pairs in edges.items():
        child_order = rows[child][79] or rows[child][40]
        for parent, enabled in pairs:
            if parent and enabled:
                need(parent in edges, "every enabled original parent is live")
                parent_order = rows[parent][79] or rows[parent][40]
                need(0 < parent_order < child_order, "complete original history_order strictly decreases on every enabled edge")
    reachable = set()
    pending = [root_node]
    while pending:
        node = pending.pop()
        if node in reachable:
            continue
        need(type(node) is int and node in edges, "all reachable nodes are complete live original descriptors")
        reachable.add(node)
        pending.extend(parent for parent, enabled in edges[node] if parent and enabled)
    need(reachable == set(reachable_nodes) and 0 < len(reachable) <= 4, "full original root closure and original E bound")
    need(all(0 < rows[n][1] <= 4 for n in reachable), "original nonempty OOM reachable numel bound")
    return dict(schema="heptatorch.successor2831.r3-marker-observed-graph-domain.v1",
        status="PASS_COMPLETE_ORIGINAL_OOM_OBSERVED_GRAPH_DOMAIN", source_sha256=snapshot["source_sha256"],
        native_sha256=snapshot["native_sha256"], full_owner_sha256=sha(raw_owner), full_owner_bytes=len(raw_owner),
        highest=high, previous_marker_epoch=previous_epoch, next_marker_epoch=previous_epoch + 1,
        root_node=root_node, complete_reachable_nodes=sorted(reachable), complete_nodes={str(k): v for k, v in rows.items()},
        complete_live_edges={str(k): v for k, v in edges.items()}, full_original_Owner_verification_separately_required=True,
        original_fixture_scope="preserve_capacity_oom_recovery", other_R3_recipes_covered=False)


def prove_observed_graph(actual, canonical, snapshot, reachable_nodes, root_node, raw_owner):
    core, guard, _ = dependencies()
    sources_before = core.capture_sources(source_paths())
    actual, canonical = checked_sources(actual, canonical, core)
    allocation_proof = no_allocation_closure(actual, canonical, core)
    domain = certify_graph_domain(snapshot, reachable_nodes, root_node, raw_owner)
    need(domain["source_sha256"] == core.ACTUAL_SOURCE, "actual observed graph is bound to the full actual source")
    rows = {int(k): list(v) for k, v in domain["complete_nodes"].items()}
    epoch = domain["next_marker_epoch"]
    # This is a proof-only representation of the unchanged original partial_mark
    # caller's active graph, not a claim to have observed an intermediate PC.
    for n in rows:
        need(rows[n][21] != epoch, "original fresh epoch cannot alias a committed descriptor mark")
        if n in reachable_nodes:
            rows[n][21] = epoch
    proof = compare_graph(actual, canonical, rows, domain["highest"], epoch, core, guard)
    need(proof["original"]["result"] == 1, "the complete old marker succeeds on the original OOM graph")
    sources_after = core.capture_sources(source_paths())
    need(sources_before == sources_after, "all complete observed-graph proof sources unchanged")
    return dict(schema="heptatorch.successor2831.r3-marker-observed-source-execution.v1",
        status="PASS_COMPLETE_OBSERVED_GRAPH_OLD_AND_ACTUAL_MARKER_WORD_STATES", domain=domain,
        complete_word_interpretation=proof, complete_no_allocation_closure=allocation_proof,
        whole_sources_before=sources_before, whole_sources_after=sources_after,
        original_partial_mark_full_body_identity_required=True,
        intermediate_native_PC_observed=False, native_executed=False, numerical_qualification_transferred=False)


def fixture_proof(fixture, budget):
    need(type(fixture) is bytes and sha(fixture) == FIXTURE_SHA, "complete fixed original three-recipe source")
    need(type(budget) is bytes and sha(budget) == BUDGET_SHA, "whole original OOM allocation budget")
    tree = ast.parse(fixture)
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "preserve_capacity_oom_recovery")
    body = b"".join(fixture.splitlines(True)[node.lineno - 1:node.end_lineno])
    original_loop = b"    for name,pin in budget['source_sha256'].items():assert sha(functions[name])==pin\n"
    need(fixture.count(original_loop) == body.count(original_loop) == 1, "the sole original budget call occurs only in the OOM recipe")
    parsed = json.loads(budget)
    need(len(parsed["source_sha256"]) == 10 and parsed["workspace_scratch_upper"] == 112
         and parsed["per_small_extent_upper"] == 16, "original allocation denominator and numeric bounds")
    return parsed, dict(whole_fixture=identity(fixture), whole_budget=identity(budget),
        complete_OOM_recipe=identity(body), source_binding_loop=original_loop.hex(),
        recipe_scope="preserve_capacity_oom_recovery_only", other_R3_recipes_receive_no_domain_transfer=True)


def source_models(actual, canonical, core, guard):
    cases = []
    for length in range(1, 5):
        for epoch in (1, U64_MAX):
            rows = {}
            for i in range(1, length + 1):
                words = [0] * 84
                words[0], words[1], words[21], words[38], words[72] = 1, 4, epoch, 1, 0
                if i > 1:
                    words[5], words[6], words[9] = 44, i - 1, 1
                rows[i] = words
            proof = compare_graph(actual, canonical, rows, length, epoch, core, guard)
            need(proof["actual"]["result"] == 1, "synthetic source-model chain succeeds")
            cases.append(dict(kind="synthetic_chain_source_model", length=length, epoch=epoch, proof=proof))
    # Exercise the real new temporary marker, cleanup and errno restoration.
    # This is outside the nonempty-child OOM premise, never a native case.
    rows = {1: [0] * 84, 2: [0] * 84}
    for words in rows.values():
        words[0], words[21], words[38] = 1, 9, 1
    rows[1][1] = 1
    rows[2][5], rows[2][6], rows[2][9] = 44, 1, 1
    model = WordModel(actual, rows, 2, 9, guard).run("native_incoming_mark_merge_preserve_targets")
    writes = [w for w in model["writes"] if w["row"] == 1 and w["word"] == 68]
    need([(w["before"], w["after"]) for w in writes] == [(0, 2), (2, 0)], "real temporary2 write is followed by full cleanup0")
    need(model["rows"] == {str(k): v for k, v in rows.items()} and model["header"][0] == 0 and model["result"] == 1,
         "complete modeled temporary-cycle final words, errno and return")
    error_rows = {n: list(w) for n, w in rows.items()}
    error_rows[1][68] = 2
    error_model = WordModel(actual, error_rows, 2, 9, guard, errno=7).run("native_incoming_mark_merge_preserve_targets")
    need(error_model["result"] == 0 and error_model["header"][0] == 7 and error_model["rows"]["1"][68] == 0,
         "actual cleanup preserves the whole prior nonzero errno and failure return")
    return dict(synthetic_positive_models=cases, synthetic_models_are_not_native_cases=True,
        actual_prior_error_cleanup_source_path=error_model,
        actual_temporary2_cleanup_source_path=model, original_nonempty_child_domain_not_asserted_for_cleanup_control=True)


def prove(actual, canonical, original_budget, original_fixture):
    core, guard, partition = dependencies()
    before = core.capture_sources(source_paths())
    actual, canonical = checked_sources(actual, canonical, core)
    budget, fixture = fixture_proof(original_fixture, original_budget)
    inverses = whole_inverses(actual, canonical, budget, core)
    closure = no_allocation_closure(actual, canonical, core)
    selectors = selector_partition(actual, canonical, core, guard, partition)
    models = source_models(actual, canonical, core, guard)
    after = core.capture_sources(source_paths())
    need(before == after, "all complete proof producers unchanged")
    return dict(schema="heptatorch.successor2831.r3-marker-source-domain.v1",
        status="PASS_SOURCE_STRUCTURE_WITH_REQUIRED_COMPLETE_OBSERVED_OOM_GRAPH_JOIN",
        whole_original_fixture=fixture, whole_body_inverses=inverses, complete_no_allocation_closure=closure,
        complete_original_selector_partition=selectors, actual_source_word_models=models,
        actual_source_sha256=core.ACTUAL_SOURCE, canonical_source_sha256=core.CANONICAL_SOURCE,
        mandatory_runtime_reader="prove_observed_graph(actual,canonical,snapshot,reachable_nodes,root_node,raw_owner)",
        all_original_numeric_budget_and_Owner_assertions_still_required=True,
        complete_runtime_observed_graph_join_executed_here=False, complete_original7_qualification=False,
        whole_checker_inputs_before=before, whole_checker_inputs_after=after,
        native_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("actual", "canonical", "budget", "fixture", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    core, _, _ = dependencies()
    paths = source_paths() + [args.actual, args.canonical, args.budget, args.fixture]
    before = core.capture_sources(paths)
    result = prove(args.actual.read_bytes(), args.canonical.read_bytes(), args.budget.read_bytes(), args.fixture.read_bytes())
    after = core.capture_sources(paths)
    need(before == after, "entire actual HIA and original source inputs unchanged")
    result["whole_inputs_before"], result["whole_inputs_after"] = before, after
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"status": result["status"], "actual_source_sha256": result["actual_source_sha256"],
        "actual_closure_functions": result["complete_no_allocation_closure"]["complete_functions"],
        "native_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
