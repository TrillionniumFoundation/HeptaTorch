"""Complete source-only relations for generic GC guard reorderings."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import types
HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError("3485 generic GC relation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(name, filename):
    path = HERE/filename
    raw = path.read_bytes()
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "unchanged complete relation dependency")
    return result


def helpers():
    fe = module("_candidate_fe_helpers", "fe_domain.py")
    partition = fe.load("_candidate_complete_partition", fe.PARTITION, "fe_partition.py")
    return fe, partition, partition.load_guard()


def readonly_closure(fe, bodies, root, count):
    names = fe.closure(bodies, root)
    need(len(names) == count, "complete readonly closure census: " + root)
    allowed = {"const", "call", "buffer.load", "bit.and", "bit.or", "bit.xor", "bool.and", "bool.or",
        "compare.eq", "compare.ge", "compare.gt", "compare.le", "compare.lt", "compare.ne",
        "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked", "int.rem.checked",
        "int.shl.checked", "int.shr.checked", "int.cast", "select"}
    result = {}
    for name in names:
        body = bodies[name]
        operations = {x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', body, re.M)}
        need(operations <= allowed and not re.search(rb'buffer\.(?:store|fill|resize)|atomic\.', body),
             "no mutating or unknown operation in complete readonly closure: " + name)
        need(not set(fe.calls(body)) & {"terror", "putw", "so_uput", "alloc", "free"},
             "no error, Owner or allocator mutation hidden in readonly closure")
        result[name] = dict(bytes=len(body), sha256=sha(body), operations=sorted(operations))
    return dict(root=root, functions=result, complete_readonly_closure=True)


def cut(fe, body, label, replacement):
    original = fe.block(body, label)
    result = fe.once(body, original, replacement)
    need(fe.once(result, replacement, original) == body, "whole continuation cut inverse")
    return result, dict(block=label, original_sha256=sha(original),
                        replacement_sha256=sha(replacement), complete_inverse=True)


def continuation(fe, body, label, target, positive=None):
    header = fe.block(body, label).splitlines(True)[0]
    params = re.fullmatch(rb'block \w+\(([^\n]*)\)\n', header)[1]
    names = [p.split(b":", 1)[0] for p in params.split(b",") if p]
    need(len(names) == 2, "complete original two-argument continuation")
    args = b",".join(names)
    replacement = header + b'  proof_value:u64 = call(' + args + b') {"function":"' + target.encode() + b'"}\n'
    if positive is None:
        replacement += b"  ret(proof_value)\n"
    else:
        replacement += (b'  proof_one:u64 = const() {"value":1}\n'
            b'  proof_true:bool = compare.eq(proof_value,proof_one)\n'
            b'  branch proof_true ' + positive.encode() + b'(' + args + b') legacy(' + args + b')\n')
    return cut(fe, body, label, replacement)


def readonly_inverses(fe, old):
    selected = "f64ranknfill3219_readonly_ranknmmad3128_selected"
    valid = "f64ranknfill3219_readonly_rankn_previous_valid"
    normalized = fe.rename(old[selected], selected, "ranknmmad3128_selected")
    normalized = fe.once(normalized, ('{"function":"' + valid + '"}').encode(),
                         b'{"function":"rankn_previous_valid"}')
    need(normalized == old["ranknmmad3128_selected"], "entire readonly selected inverse")
    restored = fe.rename(old[valid], valid, "rankn_previous_valid")
    restored = fe.once(restored, b'  v26:u64 = const() {"value":0}\n',
                       b'  v26:u64 = call(v21,v25) {"function":"terror"}\n')
    restored = fe.once(restored, b'  v38:u64 = const() {"value":0}\n',
                       b'  v38:u64 = call(v33,v37) {"function":"terror"}\n')
    need(restored == old["rankn_previous_valid"], "entire readonly valid two-error inverse")
    return dict(selected=selected, valid=valid, complete_selected_inverse=True,
        complete_valid_inverse=True, removed_effects="two invalid-node terror(1) calls returning zero",
        selected_readonly_closure=readonly_closure(fe, old, selected, 8))


def half_reorder(fe, partition, g, old, actual, names):
    h_name, u_name = "halfclone2806_selected", "unifiedhalf2876_selected"
    need(fe.block(old[u_name], "start") == b'''block start(start_s:mutbuf,start_node:u64)
  selected:u64 = call(start_s,start_node) {"function":"halfclone2806_selected"}
  one:u64 = const() {"value":1}
  found:bool = compare.eq(selected,one)
  branch found validate(start_s,start_node) no()
''', "entire unified selected entry implies the original half predicate")
    need(fe.block(old[u_name], "no") == b'''block no()
  zero:u64 = const() {"value":0}
  ret(zero)
''', "unified selected cannot return one when the half predicate is false")
    readonly = readonly_closure(fe, old, u_name, 40)
    S, X = g.Symbol("state"), g.Symbol("allocated_node", minimum=1)
    legacy, validated = g.Symbol("original_legacy_return"), g.Symbol("original_validation_return")
    rows, cuts = [], []
    for name in names:
        before, after = old[name], actual[name]
        condition = b"v21" if name.endswith("tensor_row_release") else b"v19"
        old_classify, new_classify = fe.block(before, "classify"), fe.block(after, "classify")
        need(new_classify == fe.once(old_classify,
            b'  branch ' + condition + b' validate(classify_s,classify_node) legacy(classify_s,classify_node)\n',
            b'  branch ' + condition + b' start(classify_s,classify_node) legacy(classify_s,classify_node)\n'),
            "all complete classify predicates preserved: " + name)
        for label in ("validate", "legacy", "bad"):
            need(fe.block(before, label) == fe.block(after, label), "entire original continuation: " + name + ":" + label)
        proofs = {}
        for origin, body, positive in (("before", before, "validate"), ("after", after, "start")):
            body, one = continuation(fe, body, "classify", "proof_original_classify", positive)
            body, two = continuation(fe, body, "validate", "proof_original_validate")
            body, three = continuation(fe, body, "legacy", "proof_original_legacy")
            proofs[origin] = body
            cuts.append(dict(function=name, origin=origin, cuts=[one, two, three]))
        for h, valid_result, classified in itertools.product((0, 1), repeat=3):
            unified = h & valid_result
            executions = []
            for origin in ("before", "after"):
                called = []

                def value(target, result):
                    def handler(arguments):
                        need(arguments == (S, X), "every original wrapper argument unchanged")
                        called.append(target)
                        return result
                    return handler

                delegates = {h_name: value(h_name, h), u_name: value(u_name, unified),
                    "proof_original_classify": value("classify", classified),
                    "proof_original_validate": value("validate", validated),
                    "proof_original_legacy": value("legacy", legacy)}
                vm = g.GuardVM({name: proofs[origin]}, delegates=delegates)
                result = vm.run(name, (S, X))
                expected = validated if unified and classified else legacy
                need(result == expected, "all H/V/C partitions preserve the entire original return")
                need([n for n in called if n in ("validate", "legacy")] == ["validate" if unified and classified else "legacy"],
                     "exactly the same entire effectful continuation, once")
                executions.append(dict(origin=origin, evidence=vm.evidence(), called=called,
                                       returned=partition.serial(result, g)))
            rows.append(dict(function=name, half_predicate=h, readonly_validation=valid_result,
                             original_classify=classified, executions=executions))
    return dict(cases=rows, case_count=len(rows), cuts=cuts, readonly=readonly,
        relation="U implies H; (U and C) equals (H and C and U) for every original C",
        original_classify_condition_not_weakened=True, full_effectful_continuations_preserved=True,
        scope="all original predicate return classes on complete valid objects")


def f64_relation(fe, partition, g, old, actual):
    name = "f64ad_geometry"
    original_tail = old[name].split(b"\n", 1)[1]
    need(actual[name].endswith(original_tail), "entire F64 original continuation byte preserved")
    readonly = readonly_closure(fe, old, name, 21)
    S, X = g.Symbol("state"), g.Symbol("allocated_node", minimum=1)
    D = g.Symbol("descriptor", minimum=1, maximum=g.U64_MAX-672)
    V = g.Symbol("version_token")
    reject_rows = []
    for lo, hi in ((0, 3), (5, g.U64_MAX)):
        dtype = g.Symbol("non_f64_dtype", minimum=lo, maximum=hi)
        fields = {0: g.Symbol("rank"), 576: dtype, 64: g.Symbol("self_index"),
                  320: g.Symbol("incarnation"), 32: g.Symbol("requires_grad"), 224: V}

        def make_vm():
            def dptr(args):
                need(args == (S, X), "F64 original dptr arguments")
                return D

            def getw(args):
                need(args[0] == S and isinstance(args[1], g.Symbol) and args[1].name == D.name
                     and args[1].offset in fields, "complete original F64 descriptor read")
                return fields[args[1].offset]

            def version(args):
                need(args == (S, V), "F64 original version arguments")
                return g.Symbol("version_live_return")

            def structure(args):
                need(args == (S, X), "entire readonly geometry original arguments")
                return g.Symbol("entire_readonly_geometry_return")

            return g.GuardVM(old, readers={"dptr": dptr, "getw": getw, "so_version_live": version},
                delegates={"typed_autograd217_gradient_structure": structure}, inline={name})

        proof = partition.complete(g, make_vm, name, (S, X),
            lambda value, vm: need(value == 0, "every non-F64 u64 partition returns zero before the change"))
        proof.update(dtype_minimum=lo, dtype_maximum=hi)
        reject_rows.append(proof)
    proof_body, cut_row = fe.terminal_cut(actual[name], "start", 1)
    prefix_rows = []
    cases = [(0, g.Symbol("any_dtype"), False)] + [
        (X, g.Symbol("dtype", minimum=0, maximum=3), False), (X, 4, True),
        (X, g.Symbol("dtype", minimum=5), False)]
    NEXT = g.Symbol("next_descriptor")
    for node, dtype, selected in cases:
        def make_vm():
            def dptr(args):
                need(args == (S, node), "bounded prefix preserves node")
                return D

            def getw(args):
                need(args[0] == S, "bounded prefix preserves state")
                if args[1] == 8:
                    return NEXT
                need(isinstance(args[1], g.Symbol) and args[1].name == D.name
                     and args[1].offset == 576, "only the entire original dtype field")
                return dtype

            return g.GuardVM({name: proof_body}, readers={"dptr": dptr, "getw": getw})

        def check(value, vm):
            allocated = node != 0 and g.compare("lt", node, NEXT)
            need(value == int(allocated and selected), "only valid F64 candidates reach the unchanged full continuation")
            return dict(original_continuation_reached=bool(allocated and selected),
                        no_mutation_or_tensor_kernel_call=True)

        proof = partition.complete(g, make_vm, name, (S, node), check)
        proof.update(node=partition.serial(node, g), dtype=partition.serial(dtype, g))
        prefix_rows.append(proof)
    return dict(non_f64_complete_return_proofs=reject_rows, candidate_prefix_proofs=prefix_rows,
        readonly=readonly, complete_original_continuation_preserved=True, proof_only_cut=cut_row,
        dtype_partition=[[0, 3], [4, 4], [5, g.U64_MAX]],
        no_numerical_or_owner_expected_values_computed=True)


def valid_and_held_relations(fe, partition, g, old):
    S, X, NEXT = g.Symbol("state"), g.Symbol("node"), g.Symbol("next_descriptor")
    ERROR, OWN = g.Symbol("original_error_word"), g.Symbol("owned_word")
    D = g.Symbol("descriptor", minimum=1, maximum=g.U64_MAX-672)
    readonly = "f64ranknfill3219_readonly_rankn_previous_valid"

    def make_vm(name):
        writes = []

        def getw(args):
            need(args[0] == S, "valid reader preserves original state")
            if args[1] == 0: return ERROR
            if args[1] == 8: return NEXT
            need(isinstance(args[1], g.Symbol) and args[1].name == D.name and args[1].offset == 304,
                 "valid reads only its original owned field")
            return OWN

        def dptr(args):
            need(args == (S, X), "valid dptr preserves complete original arguments")
            return D

        def putw(args):
            need(args == (S, 0, 1), "the only original invalid-node error write")
            writes.append(partition.serial(args, g))
            return g.Symbol("ignored_original_putw_return")

        vm = g.GuardVM(old, readers={"getw": getw, "dptr": dptr}, delegates={"putw": putw},
                       inline={name, "terror"})
        vm.error_write_intents = writes
        return vm

    def check(value, vm):
        successor = make_vm(readonly)
        result = successor.run(readonly, (S, X))
        need(result == value, "readonly valid preserves every u64 return partition")
        need(not successor.error_write_intents, "readonly valid never publishes an error")
        need(len(vm.error_write_intents) <= 1, "only the declared original error write may be omitted")
        return dict(readonly_evidence=successor.evidence(), original_error_write_intents=vm.error_write_intents,
                    candidate_error_write_intents=[], all_returns_equal=True)

    validity = partition.complete(g, lambda: make_vm("rankn_previous_valid"),
                                  "rankn_previous_valid", (S, X), check)
    X = g.Symbol("allocated_node", minimum=1)
    name = "ranknmmad3128_held_plain_input"

    def make_held():
        def dptr(args):
            need(args == (S, X), "held path preserves node")
            return D

        def getw(args):
            need(args[0] == S and isinstance(args[1], g.Symbol) and args[1].name == D.name
                 and args[1].offset == 208, "only the original incoming count is needed")
            return 0

        def plain(args):
            need(args == (S, X), "complete readonly plain validation arguments")
            return g.Symbol("entire_readonly_plain_return")

        return g.GuardVM(old, readers={"dptr": dptr, "getw": getw},
            delegates={"ranknmmad3128_plain": plain}, inline={name})

    held = partition.complete(g, make_held, name, (S, X),
        lambda value, vm: need(value == 0, "incoming zero never selects a held input for any original plain result"))
    return dict(valid_return_partition=validity, held_incoming_zero_partition=held,
        plain_readonly_closure=readonly_closure(fe, old, "ranknmmad3128_plain", 24),
        error_ownership="invalid GC eligibility is read-only; the original release handles its own errors",
        physical_error_state_not_mutated=True)


def metadata_classes(g):
    return (
        [(0, False), (1, True), (g.Symbol("requires_grad", minimum=2), False)],
        [(g.Symbol("kind", maximum=24), False), (25, True), (g.Symbol("kind", minimum=26), False)],
        [(0, True), (g.Symbol("dtype", minimum=1, maximum=3), False), (4, True),
         (g.Symbol("dtype", minimum=5), False)],
    )


def selected_necessary(fe, partition, g, old):
    S, X = g.Symbol("state"), g.Symbol("allocated_node", minimum=1)
    D = g.Symbol("descriptor", minimum=1, maximum=g.U64_MAX-672)
    name = "ranknmmad3128_selected"
    rows = []
    for req, kind, dtype in itertools.product(*metadata_classes(g)):
        if req[1] and kind[1] and dtype[1]:
            continue
        fields = {32: req[0], 40: kind[0], 576: dtype[0]}

        def make_vm():
            def dptr(args):
                need(args == (S, X), "selected preserves node")
                return D

            def getw(args):
                need(args[0] == S and isinstance(args[1], g.Symbol) and args[1].name == D.name
                     and args[1].offset in fields, "only complete original selected metadata read")
                return fields[args[1].offset]

            def valid(args):
                need(args == (S, X), "selected preserves original valid arguments")
                return g.Symbol("entire_original_valid_return")

            return g.GuardVM(old, readers={"dptr": dptr, "getw": getw},
                delegates={"rankn_previous_valid": valid}, inline={name, "ranknmmad3128_dtype"})

        proof = partition.complete(g, make_vm, name, (S, X),
            lambda value, vm: need(value == 0, "every excluded metadata class makes original selected return zero"))
        proof.update(requires_grad=partition.serial(req[0], g), kind=partition.serial(kind[0], g),
                     dtype=partition.serial(dtype[0], g))
        rows.append(proof)
    need(len(rows) == 34, "every excluded cell of the complete 3 by 3 by 4 u64 partition")
    return dict(cases=rows, metadata_partition=dict(requires_grad=[[0, 0], [1, 1], [2, g.U64_MAX]],
        kind=[[0, 24], [25, 25], [26, g.U64_MAX]], dtype=[[0, 0], [1, 3], [4, 4], [5, g.U64_MAX]]),
        eligible_cells=2, excluded_cells=34, complete_u64_metadata_partition=True)


def gc_relation(fe, partition, g, old, actual):
    name = "ranknmmad3128_gc_selected"
    selected = "ranknmmad3128_selected"
    readonly_selected = "f64ranknfill3219_readonly_ranknmmad3128_selected"
    for label in ("geometry", "held", "one"):
        need(fe.block(old[name], label) == fe.block(actual[name], label),
             "entire original high-rank/held return continuation preserved: " + label)
    need(fe.block(actual[name], "start") == fe.once(fe.block(old[name], "start"),
         ('{"function":"' + selected + '"}').encode(), ('{"function":"' + readonly_selected + '"}').encode()),
         "only the proven readonly selected callee differs at the original entry")
    need(fe.block(actual[name], "rank") == fe.once(fe.block(old[name], "rank"),
         b'  branch v7 geometry(rank_s,rank_node) held(rank_s,rank_node)\n',
         b'  branch v7 geometry(rank_s,rank_node) gc_incoming(rank_s,rank_node)\n'),
         "high-rank classification and complete geometry continuation preserved")
    S = g.Symbol("state")
    X = g.Symbol("allocated_node", minimum=1, maximum=g.U64_MAX-1)
    NEXT = g.Symbol("next_descriptor")
    D = g.Symbol("descriptor", minimum=1, maximum=g.U64_MAX-672)
    ANY, HELD = g.Symbol("entire_high_rank_return"), g.Symbol("entire_held_return")
    rows = []
    for req, kind, dtype in itertools.product(*metadata_classes(g)):
        eligible = req[1] and kind[1] and dtype[1]
        for rank, incoming, result in itertools.product(
                (g.Symbol("rank", maximum=4), g.Symbol("rank", minimum=5)),
                (0, g.Symbol("incoming", minimum=1)), (0, 1) if eligible else (0,)):
            fields = {0: rank, 32: req[0], 40: kind[0], 208: incoming,
                      304: g.Symbol("nonzero_owned", minimum=1), 576: dtype[0]}

            def create(bodies, use_readonly):
                calls = []

                def dptr(args):
                    need(args == (S, X), "GC dptr preserves every original argument")
                    return D

                def getw(args):
                    need(args[0] == S, "GC state preserved")
                    if args[1] == 8: return NEXT
                    need(isinstance(args[1], g.Symbol) and args[1].name == D.name
                         and args[1].offset in fields, "only the declared complete GC header fields")
                    return fields[args[1].offset]

                def delegate(target, value):
                    def handler(args):
                        need(args == (S, X), "entire GC continuation arguments preserved")
                        calls.append(target)
                        return value
                    return handler

                choice = readonly_selected if use_readonly else selected
                vm = g.GuardVM(bodies, readers={"dptr": dptr, "getw": getw},
                    delegates={choice: delegate("selected", result),
                        "ranknmmad3128_any": delegate("geometry", ANY),
                        "ranknmmad3128_held_plain_input": delegate("held", 0 if incoming == 0 else HELD)},
                    inline={name, "ranknmmad3128_dtype"})
                vm.continuations = calls
                return vm

            def check(value, vm):
                allocated = g.compare("lt", X, NEXT)
                if not allocated:
                    need(value == 0 and not vm.continuations, "invalid bounds select no GC path or mutation")
                    return dict(bounds_rejected_without_mutation=True, original_release_retains_error_ownership=True)
                before = create(old, False)
                old_value = before.run(name, (S, X))
                need(value == old_value, "all valid-object GC return classes preserved")
                need([n for n in vm.continuations if n != "selected"] ==
                     [n for n in before.continuations if n != "selected" and not (n == "held" and incoming == 0)],
                     "the exact high-rank/held continuation is preserved; only proven zero held work omitted")
                return dict(original_evidence=before.evidence(), original_return=partition.serial(old_value, g),
                    candidate_return=partition.serial(value, g), original_full_arguments_preserved=True)

            proof = partition.complete(g, lambda: create(actual, True), name, (S, X), check)
            proof.update(requires_grad=partition.serial(req[0], g), kind=partition.serial(kind[0], g),
                dtype=partition.serial(dtype[0], g), rank=partition.serial(rank, g),
                incoming=partition.serial(incoming, g), original_selected_return=result)
            rows.append(proof)
    need(len(rows) == 152, "complete metadata/rank/incoming/selected return matrix")
    return dict(cases=rows, case_count=len(rows),
        complete_u64_metadata_rank_and_incoming_classes=True,
        high_rank_and_held_returns="opaque complete original u64 return values",
        physical_error_state_not_mutated=True, invalid_bounds_fail_closed=True)


def selected_return_classes(fe, partition, g, old):
    S, X = g.Symbol("state"), g.Symbol("allocated_node", minimum=1)
    LEFT, RIGHT = g.Symbol("left_parent"), g.Symbol("right_parent")
    D = g.Symbol("descriptor", minimum=1, maximum=g.U64_MAX-672)
    DL = g.Symbol("left_descriptor", minimum=1, maximum=g.U64_MAX-672)
    DR = g.Symbol("right_descriptor", minimum=1, maximum=g.U64_MAX-672)
    name = "ranknmmad3128_selected"
    rows = []
    for dtype in (0, 4):
        fields = {40: 25, 32: 1, 576: dtype, 48: LEFT, 56: RIGHT}

        def make_vm():
            def dptr(args):
                need(args[0] == S and args[1] in (X, LEFT, RIGHT), "complete original selected node/parent arguments")
                return {X: D, LEFT: DL, RIGHT: DR}[args[1]]

            def getw(args):
                need(args[0] == S and isinstance(args[1], g.Symbol), "complete original selected field read")
                address = args[1]
                if address.name == D.name:
                    need(address.offset in fields, "declared complete selected metadata")
                    return fields[address.offset]
                need(address.name in (DL.name, DR.name) and address.offset == 0,
                     "only the entire original parent ranks")
                return g.Symbol(address.name + "_rank")

            def valid(args):
                need(args == (S, X), "original valid arguments unchanged")
                return g.Symbol("entire_original_valid_return")

            return g.GuardVM(old, readers={"dptr": dptr, "getw": getw},
                delegates={"rankn_previous_valid": valid}, inline={name, "ranknmmad3128_dtype"})

        proof = partition.complete(g, make_vm, name, (S, X),
            lambda value, vm: need(type(value) is int and value in (0, 1), "selected has only its complete two return classes"))
        proof.update(dtype=dtype)
        rows.append(proof)
    return dict(eligible_cell_proofs=rows, returns=[0, 1],
        all_parent_indices_and_parent_ranks_cover_full_u64=True)


def source_paths():
    producer = module("_candidate_paths", "candidate.py")
    return [HERE/"candidate_relations.py", *producer.source_paths(), *[
        HERE/n for n in ("fe_domain.py", "fe_partition.py", "fe_routes_basis.py", "bounded_guard.py")]]


def prove(basis, candidate):
    producer = module("_candidate_whole_source", "candidate.py")
    paths = source_paths()
    before = {str(p): p.read_bytes() for p in paths}
    expected, derivation = producer.derive(basis)
    need(candidate == expected, "whole candidate, not isolated bodies or substituted source")
    fe, partition, g = helpers()
    old, actual = fe.functions(basis), fe.functions(candidate)
    names = [row["function"] for row in producer.configuration()["patches"]][2:]
    result = dict(schema="heptatorch.f64-factory3485.generic-gc-source-relations.v1",
        status="PASS_GENERIC_GC_SOURCE_RELATIONS_ONLY", complete_source_derivation=derivation,
        readonly_selected_and_valid_inverses=readonly_inverses(fe, old),
        original_valid_returns_and_held_zero=valid_and_held_relations(fe, partition, g, old),
        excluded_selected_metadata=selected_necessary(fe, partition, g, old),
        eligible_selected_return_classes=selected_return_classes(fe, partition, g, old),
        full_gc_return_relation=gc_relation(fe, partition, g, old, actual),
        f64_geometry_necessary_dtype=f64_relation(fe, partition, g, old, actual),
        six_half_gc_guard_reorderings=half_reorder(fe, partition, g, old, actual, names),
        basis_sha256=sha(basis), candidate_sha256=sha(candidate),
        original_full_FE99_predicate_execution_separately_required=True,
        invalid_GC_classification_publishes_no_new_error=True,
        original_release_retains_error_ownership=True,
        valid_object_high_rank_plain_and_held_returns_preserved=True,
        unknown_names_discarded=False, native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False,
        actual_new_physical_cold_build_and_original_numeric_gates_still_required=True)
    need(all(Path(p).read_bytes() == raw for p, raw in before.items()), "every complete relation producer unchanged")
    result["complete_producers_before_after"] = {p: dict(bytes=len(raw), sha256=sha(raw)) for p, raw in before.items()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    basis, candidate = args.basis.read_bytes(), args.candidate.read_bytes()
    report = prove(basis, candidate)
    need(args.basis.read_bytes() == basis and args.candidate.read_bytes() == candidate,
         "both complete source inputs unchanged")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], candidate_sha256=sha(candidate),
        gc_cases=report["full_gc_return_relation"]["case_count"],
        half_reorder_cases=report["six_half_gc_guard_reorderings"]["case_count"],
        native_execution_performed=False, output=str(args.output)), sort_keys=True))


if __name__ == "__main__":
    main()
