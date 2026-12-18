"""Conditional actual2831 equivalence of three original R4 lookup obligations.

The original HIA bodies, request fixture, numeric assertions and complete Owner
verifier remain authoritative. This module proves actual wrappers and requires
an additional complete observed graph domain; it is never a tensor evaluator.
"""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FIXTURE = "9925244a326107793255fe8ea2681797e8f7bf00adf6d1b03022a94c6f3a3e72"
OBLIGATIONS = "4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb"
GUARD = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
PARTITION = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
U64_MAX = (1 << 64) - 1
NAMES = ("binary_saved_get", "public_node", "scalar_peek_public")


def need(ok, message):
    if not ok:
        raise ValueError("original R4 lookup domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def source_paths():
    return [Path(__file__).resolve(), HERE / "bounded_guard.py", HERE / "fe_partition.py"]


def functions(raw):
    found = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n", raw, re.M | re.S))
    result = {row[1].decode(): row[0] for row in found}
    need(len(result) == len(found), "unique complete source functions")
    return result


def load(path, expected, name):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "entire helper before import: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(Path(path).read_bytes() == raw, "whole helper unchanged through import")
    return module


def once(raw, old, new):
    need(raw.count(old) == 1 and new not in raw, "one exact source region inverse")
    result = raw.replace(old, new, 1)
    need(result.count(new) == 1 and result.replace(new, old, 1) == raw, "entire source forward roundtrip")
    return result


def rename(raw, old, new):
    return once(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


PUBLIC_REGIONS = {
    "public_node": (
        b'  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
        b'  v87:u64 = const() {"value":0}\n'
        b'  v88:bool = compare.eq(public_count,v87)\n',
        b'  v87:u64 = const() {"value":1}\n'
        b'  v88:bool = compare.ne(v86,v87)\n'),
    "scalar_peek_public": (
        b'  peek_public_count:u64 = call(v84) {"function":"native_softmin_protocol_public_count"}\n'
        b'  v85:u64 = const() {"value":0}\n'
        b'  v86:bool = compare.eq(peek_public_count,v85)\n',
        b'  v85:u64 = const() {"value":1}\n'
        b'  v86:bool = compare.ne(v84,v85)\n'),
}


def complete_aliases(actual, canonical, guard):
    records = {}
    for name in NAMES:
        alias = "softmin_output_previous_saved_get" if name == "binary_saved_get" else "rankn_previous_" + name
        restored = rename(actual[alias], alias, name)
        extension = None
        if name in PUBLIC_REGIONS:
            after, before = PUBLIC_REGIONS[name]
            normalized = once(restored, after, before)
            need(normalized == canonical[name], "complete retained lookup with its one declared public-count region")
            rows = []
            for public in (0, 1):
                vm = guard.GuardVM(actual, max_steps=128)
                value = vm.run("native_softmin_protocol_public_count", (public,))
                need((value == 0) == (public != 1), "old complete public visibility decision")
                need(not vm.calls, "public-count selector is pure integer arithmetic with no callees")
                rows.append(dict(public_word=public, returned=value, original_rejected=public != 1,
                                 actual_rejected=value == 0, actual=vm.evidence()))
            extension = dict(whole_alias_region_inverse=True, original_region=identity(before),
                actual_region=identity(after), complete_public_word_domain=[0, 1], cases=rows,
                actual_helper=identity(actual["native_softmin_protocol_public_count"]))
            restored = normalized
        need(restored == canonical[name], "entire original historical lookup body, not substituted into actual")
        records[name] = dict(alias=alias, actual_alias=identity(actual[alias]),
            canonical=identity(canonical[name]), restored=identity(restored),
            complete_inverse=True, public_count_extension=extension)
    return records


def complete_readonly_closure(actual, canonical, guard):
    todo, seen, rows = ["dptr", "getw"], set(), {}
    allowed = {"const", "int.add.wrap", "int.mul.wrap", "int.shr.checked", "int.shl.checked",
               "int.cast", "bit.and", "bit.or", "compare.ge", "compare.lt", "buffer.load", "call"}
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        body = actual[name]
        need(body == canonical[name], "complete original read primitive: " + name)
        parsed_name, entry, blocks = guard.parse(body)
        need(parsed_name == name, "whole primitive name")
        calls, operations = [], set()
        for _, lines in blocks.values():
            for line in lines:
                text = line.strip()
                if text.startswith(("branch ", "jump ", "ret(")):
                    continue
                match = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*:[a-z0-9]+ = ([a-z0-9_.]+)\(.*", text)
                need(match is not None and match[1] in allowed, "only complete explicitly read-only primitive operations")
                operations.add(match[1])
                if match[1] == "call":
                    target = re.search(r'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}$', text)
                    need(target is not None, "whole primitive callee")
                    calls.append(target[1])
                    todo.append(target[1])
        rows[name] = dict(source=identity(body), canonical=identity(canonical[name]),
                          entry=entry, blocks=sorted(blocks), calls=calls, operations=sorted(operations))
    need(seen == {"dptr", "getw", "object_address", "so_uget", "so_data_base"},
         "complete five-function read-only closure, with no hidden allocators or writes")
    return dict(functions=rows, complete_source_closure=True, writes=0, allocations=0,
        original_complete_descriptor_extent_required=True,
        logical_pointer_domain=[1, U64_MAX - 672],
        tagged_addresses_not_restricted_to_the_physical_pool=True,
        pointer_read_safety_requires_the_original_full_Owner_verifier=True)


def wrapper_partitions(actual, aliases, guard, partition):
    results = {}
    for name in ("public_node", "scalar_peek_public"):
        alias = aliases[name]["alias"]
        rows = []
        for success in (False, True):
            state = guard.Symbol("entire-original-state")
            token = guard.Symbol("unrestricted-original-public-token")
            prior = guard.Symbol("unrestricted-nonzero-original-result", minimum=1) if success else 0
            descriptor = guard.Symbol("entire-valid-tagged-descriptor", minimum=1, maximum=U64_MAX - 672)
            rank = guard.Symbol("original-rank", minimum=0, maximum=4)

            def make_vm():
                def previous(args):
                    need(args == (state, token), "all original lookup arguments, in order")
                    return prior
                def dptr(args):
                    need(success and args == (state, prior), "only the valid original lookup result is inspected")
                    return descriptor
                def getw(args):
                    need(success and args == (state, descriptor), "only the complete original rank word is read")
                    return rank
                return guard.GuardVM(actual, readers={"dptr": dptr, "getw": getw},
                                     delegates={alias: previous}, max_steps=128)

            def check(value, vm):
                expected = [dict(function=alias, arguments=(state, token))]
                if success:
                    expected += [dict(function="dptr", arguments=(state, prior)),
                                 dict(function="getw", arguments=(state, descriptor))]
                need(vm.calls == expected and value == prior,
                     "one complete legacy call, precise additional reads and identical return bits")
                return dict(original_result=prior, exact_arguments=True, exact_return=True,
                            new_error_calls=0, new_state_writes=0)
            rows.append(dict(original_result_nonzero=success, rank_interval=[0, 4],
                **partition.complete(guard, make_vm, name, (state, token), check)))
        results[name] = dict(complete_rank_interval=[0, 4], original_token_interval=[0, U64_MAX],
                             zero_and_all_nonzero_original_returns=True, partitions=rows)

    alias = aliases["binary_saved_get"]["alias"]
    rows = []
    for low, high in ((0, 19), (21, 83), (85, U64_MAX)):
        state = guard.Symbol("entire-original-state")
        node = guard.Symbol("original-validated-node", minimum=1)
        slot = guard.Symbol("entire-original-unsigned-Saved-slot")
        descriptor = guard.Symbol("entire-valid-tagged-descriptor", minimum=1, maximum=U64_MAX - 672)
        operation = guard.Symbol("original-graph-operation-excluding20and84", minimum=low, maximum=high)
        returned = guard.Symbol("entire-original-Saved-result-or-error-bits")

        def make_vm():
            def dptr(args):
                need(args == (state, node), "the original validated Saved owner node")
                return descriptor
            def getw(args):
                need(args == (state, guard.add(descriptor, 40)), "the sole new read is the original graph-operation word")
                return operation
            def previous(args):
                need(args == (state, node, slot), "all three complete original Saved arguments, in order")
                return returned
            return guard.GuardVM(actual, readers={"dptr": dptr, "getw": getw},
                                 delegates={alias: previous}, max_steps=128)

        def check(value, vm):
            expected = [dict(function="dptr", arguments=(state, node)),
                        dict(function="getw", arguments=(state, guard.add(descriptor, 40))),
                        dict(function=alias, arguments=(state, node, slot))]
            need(vm.calls == expected and value == returned,
                 "all Saved slots including the original invalid slot2 preserve old target/args/return")
            return dict(exact_original_saved_call=True, exact_original_return=True,
                        new_saved_result_handler_reached=False, new_state_writes=0)
        rows.append(dict(graph_operation_interval=[low, high], slot_interval=[0, U64_MAX],
            **partition.complete(guard, make_vm, "binary_saved_get", (state, node, slot), check)))
    results["binary_saved_get"] = dict(complete_slot_interval=[0, U64_MAX],
        complete_graph_operation_intervals=[[0, 19], [21, 83], [85, U64_MAX]],
        excluded_operations=[20, 84], original_invalid_slot2_included=True, partitions=rows,
        complete_actual_observed_owner_graph_domain_required=True)
    return results


def fixture_saved_calls(fixture_raw, actual, canonical, guard):
    need(sha(fixture_raw) == FIXTURE and len(fixture_raw) == 27359, "entire unchanged original R4 recipe")
    tree = ast.parse(fixture_raw)
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    rows = []
    for item in ast.walk(tree):
        if not isinstance(item, ast.Constant) or type(item.value) is not int or item.value != 107:
            continue
        parent = parents[item]
        if isinstance(parent, ast.Call):
            need(isinstance(parent.func, ast.Attribute) and parent.func.attr == "one"
                 and len(parent.args) == 4 and parent.args[1] is item
                 and isinstance(parent.args[2], ast.Name) and parent.args[2].id == "output"
                 and isinstance(parent.args[3], ast.Constant) and parent.args[3].value == 1,
                 "whole original public Saved scalar method")
            slot, target = 1, "output"
        else:
            need(isinstance(parent, ast.Tuple) and parent.elts[0] is item
                 and len(parent.elts) in (3, 4) and isinstance(parent.elts[1], ast.Name)
                 and parent.elts[1].id == "y" and isinstance(parent.elts[2], ast.Constant)
                 and parent.elts[2].value in (1, 2), "every fixed original opcode107 tuple")
            slot, target = parent.elts[2].value, "y"
        ancestor = parent
        while ancestor in parents and not isinstance(ancestor, (ast.FunctionDef, ast.AsyncFunctionDef)):
            ancestor = parents[ancestor]
        need(isinstance(ancestor, ast.FunctionDef), "original request function identity")
        rows.append(dict(line=item.lineno, function=ancestor.name, slot=slot, target=target,
                         complete_expression=ast.get_source_segment(fixture_raw.decode(), parent),
                         ast_sha256=sha(ast.dump(parent, include_attributes=False).encode())))
    need(len(rows) == 5 and sum(row["slot"] == 2 for row in rows) == 1,
         "all five source occurrences and the original invalid-slot refusal remain present")
    entry = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name == "entry_guards_and_relative_tokens")
    bad = [node for node in ast.walk(entry) if isinstance(node, ast.Call)
           and isinstance(node.func, ast.Attribute) and node.func.attr == "refusal"
           and node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == "107_bad_slot"]
    need(len(bad) == 1 and ast.literal_eval(bad[0].args[-1]) == 7,
         "the original invalid Saved slot continues to require exact status7")
    assignments = [node for node in ast.walk(entry) if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "y" for target in node.targets)]
    need(len(assignments) == 1, "the entire original bad-slot target has one binding")
    target = assignments[0].value
    need(isinstance(target, ast.Subscript) and isinstance(target.slice, ast.Constant)
         and target.slice.value == "value" and isinstance(target.value, ast.Call)
         and isinstance(target.value.func, ast.Attribute) and target.value.func.attr == "one"
         and isinstance(target.value.args[1], ast.Constant) and target.value.args[1].value == 114,
         "original bad-slot target is the real opcode114 result")
    for name in ("wrapped_scalar_mul", "record", "binary_saved_command"):
        need(actual[name] == canonical[name], "complete unchanged original Saved producer/caller: " + name)
    _, _, blocks = guard.parse(actual["wrapped_scalar_mul"])
    need(blocks["b17"][1] == [
        '  v166:u64 = const() {"value":3}\n',
        '  v167:u64 = call(v150,v156,v166,v151,v154) {"function":"record"}\n',
        '  ret(v167)\n'], "the original completed multiply calls record with unchanged tag3 and exact arguments")
    callers = sorted(name for name, body in actual.items()
                     if b'{"function":"binary_saved_get"}' in body)
    need(callers == ["binary_saved_command"], "complete actual aggregate Saved getter caller census")
    return dict(original_fixture=identity(fixture_raw), saved107_occurrences=sorted(rows, key=lambda row: row["line"]),
        invalid_slot2_status7_retained=True, bad_slot_target_binding=ast.get_source_segment(fixture_raw.decode(), assignments[0]),
        sole_actual_HIA_caller=callers[0], complete_original_bodies={name: identity(actual[name])
            for name in ("wrapped_scalar_mul", "record", "binary_saved_command")},
        completed_multiply_record_tag=3, full_observed_graph_domain_still_required=True,
        no_assumption_that_all_original_functions_or_graphs_are_tag3=True)


def certify_observed_owner_certificate(certificate):
    """Consume the full old certificate after complete raw decode + verification.

    The caller must retain and independently recompute the entire old certificate
    from the original raw Owner. This additional certificate neither replaces
    that operation nor accepts a summary in its place.
    """
    need(type(certificate) is dict
         and certificate.get("schema") == "heptatorch.successor2831.resource-audit-owner-domain.v1"
         and certificate.get("status") == "PASS_COMPLETE_OBSERVED_ORIGINAL_RESOURCE_AUDIT_DOMAIN"
         and certificate.get("original_complete_owner_verification_separately_required") is True
         and certificate.get("original_owner_assertions_modified") is False,
         "the entire original additional Owner certificate is required")
    need(certificate.get("source_sha256") == SOURCE, "same actual2831 whole-source identity")
    digest, length = certificate.get("original_owner_full_sha256"), certificate.get("original_owner_bytes")
    need(type(digest) is str and re.fullmatch(r"[0-9a-f]{64}", digest)
         and type(length) is int and length >= 0, "complete actual raw Owner identity")
    count, rows = certificate.get("descriptors_examined"), certificate.get("live_descriptors")
    need(type(count) is int and 0 <= count <= 65535 and type(rows) is list,
         "complete original descriptor census")
    seen, operations = set(), []
    for row in rows:
        need(type(row) is dict and set(row) == {"node", "rank", "dtype", "public", "graph_operation", "owned", "elements"},
             "every complete original live descriptor certificate row")
        need(all(type(value) is int and 0 <= value <= U64_MAX for value in row.values()),
             "entire unsigned original descriptor fields")
        need(1 <= row["node"] <= count and row["node"] not in seen,
             "every actual live descriptor appears once within the full population")
        seen.add(row["node"])
        need(row["rank"] <= 4 and row["dtype"] in (0, 1, 2, 3) and row["public"] in (0, 1),
             "original rank/dtype/public predicates remain complete")
        need(row["graph_operation"] not in (20, 84),
             "new Saved-result graph20/84 is absent from every original live descriptor")
        operations.append(dict(node=row["node"], graph_operation=row["graph_operation"]))
    if length == 0:
        need(certificate.get("empty") is True and count == 0 and rows == [] and digest == sha(b""),
             "the exact original empty Owner")
    raw = json.dumps(certificate, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return dict(schema="heptatorch.successor2831.resource-r4-lookup-observed-domain.v1",
        status="PASS_COMPLETE_OBSERVED_R4_LOOKUP_DOMAIN_ONLY", source_sha256=SOURCE,
        original_owner_full_sha256=digest, original_owner_bytes=length,
        entire_original_certificate=identity(raw), descriptors_examined=count,
        live_descriptors_examined=len(rows), complete_live_graph_operations=operations,
        excluded_operations=[20, 84], original_certificate_preserved_without_changes=True,
        original_raw_decode_and_verifier_still_required=True, native_qualification_transferred=False)


def prove(source, canonical, obligations_raw, fixture_raw):
    need(type(source) is bytes and sha(source) == SOURCE, "complete actual2831 source")
    need(type(canonical) is bytes and sha(canonical) == CANONICAL, "complete original800 source")
    need(type(obligations_raw) is bytes and sha(obligations_raw) == OBLIGATIONS,
         "all original37 HIA obligations remain unchanged")
    need(type(fixture_raw) is bytes and sha(fixture_raw) == FIXTURE, "whole original R4 fixture remains unchanged")
    before = {str(path): path.read_bytes() for path in source_paths()}
    partition = load(HERE / "fe_partition.py", PARTITION, "_r4_lookup_partition")
    guard = partition.load_guard(HERE / "bounded_guard.py")
    actual, old = functions(source), functions(canonical)
    need(len(actual) == 3398 and len(old) == 800, "complete actual and original function populations")
    obligations = json.loads(obligations_raw)
    need(len(obligations["functions"]) == 37, "the entire original obligation population")
    for name in NAMES:
        need(sha(old[name]) == obligations["functions"][name], "original entire body matches its original obligation")
    aliases = complete_aliases(actual, old, guard)
    readonly = complete_readonly_closure(actual, old, guard)
    wrappers = wrapper_partitions(actual, aliases, guard, partition)
    fixture = fixture_saved_calls(fixture_raw, actual, old, guard)
    rows = {name: dict(name=name, original_sha256=sha(old[name]), actual_sha256=sha(actual[name]),
        conditional_dtype_domain=[0, 1, 2, 3], relation="complete original body inverse plus actual wrapper domain",
        complete_alias=aliases[name], actual_wrapper=wrappers[name],
        required_original_rank_interval=[0, 4], required_original_public_counts=[0, 1],
        required_absent_graph_operations=[20, 84],
        complete_observed_owner_certificate_required=True,
        historical_body_substituted_for_actual=False) for name in NAMES}
    need(all(Path(path).read_bytes() == raw for path, raw in before.items()), "all proof helpers unchanged")
    return dict(schema="heptatorch.successor-image16.actual2831-original-r4-lookup-source.v1",
        status="PASS_ACTUAL_R4_LOOKUPS_CONDITIONAL_SOURCE_DOMAIN_ONLY",
        actual_source=identity(source), canonical_source=identity(canonical),
        original_obligations=identity(obligations_raw), obligations=rows,
        complete_readonly_primitive_closure=readonly, original_saved_fixture=fixture,
        source_inputs={path: identity(raw) for path, raw in before.items()},
        required_live_descriptor_graph_exclusions=[20, 84],
        original_domain_callee_proofs_separately_required=["resource_lookup_domain", "resource_audit_domain",
            "command_route_domain", "constructor_domain", "original full resource Owner verifier"],
        original_numeric_assertions_changed=False, native_executed=False, Torch_executed=False,
        actual7_qualified=False, actual35_qualified=False, runtime_qualification_transferred=False)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source", "canonical", "obligations", "fixture", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new source evidence output")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated asserted source execution")
    paths = [args.source, args.canonical, args.obligations, args.fixture, *source_paths()]
    before = {str(path.resolve(strict=True)): path.read_bytes() for path in paths}
    result = prove(args.source.read_bytes(), args.canonical.read_bytes(), args.obligations.read_bytes(), args.fixture.read_bytes())
    need(all(Path(path).read_bytes() == raw for path, raw in before.items()), "all full input files unchanged")
    result["all_full_input_files"] = {path: identity(raw) for path, raw in before.items()}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], obligations=sorted(result["obligations"]),
                         actual7_qualified=False, native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
