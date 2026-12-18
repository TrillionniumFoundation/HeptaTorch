"""Inspect the complete current audit on the original resource recipe domain.

This checker does not execute tensors and does not confer numerical qualification.
The old scalar audit, including every scratch-counter write, is recovered as a
whole byte body. Actual extensions are proved on explicit original row domains;
the independent original resource recipes and complete Owner checks remain due.
"""
import argparse
import hashlib
import gzip
import itertools
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
U64_MAX = (1 << 64) - 1
ACTUAL_SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
CANONICAL_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BASIS_SHA = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
PARTITION_SHA = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
GUARD_SHA = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
TEMPLATE_SHA = "3e1e9874407af28920fce076660aa1159f0702fd66959d72e0fa717a3e0f070f"
PINS_SHA = "c0f55643e372453e4952137a3e1e5ca724505295162c2714b5a709a6c4ae1645"
PINS_ARCHIVE_SHA = "79bca748e3d9f51b59bea23331d64bda6ae5c30d16efc8d37d66332672b3b990"
PINS_BYTES = 606483


def need(value, message):
    if not value:
        raise ValueError("original resource audit domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in rows}
    need(result and len(result) == len(rows), "complete unique function population")
    return result


def calls(body):
    return [m.decode() for m in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', body)]


def closure(bodies, root):
    pending, seen = [root], set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in bodies, "complete callee closure: " + name)
        seen.add(name)
        pending.extend(calls(bodies[name]))
    return sorted(seen)


def load(name, path, expected):
    path = Path(path)
    raw = path.read_bytes()
    need(sha(raw) == expected, "entire fixed dependency before import: " + str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "same dependency after import")
    return result


def source_paths():
    return [Path(__file__).resolve(), HERE / "resource-audit-pins.json.gz",
            HERE / "command_routes_basis.py", HERE / "fe_partition.py", HERE / "bounded_guard.py",
            HERE / "resource_owner_domain.py", HERE / "resource_lookup_domain.py"]


def capture_sources(paths):
    rows = []
    for path in sorted({Path(p).resolve() for p in paths}):
        rows.append(dict(path=str(path), **identity(path.read_bytes())))
    return rows


def block(body, label):
    matches = list(re.finditer(rb'^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n', body, re.M))
    selected = [(i, m) for i, m in enumerate(matches) if m[1].decode() == label]
    need(len(selected) == 1, "one whole block: " + label)
    i, match = selected[0]
    end = matches[i + 1].start() if i + 1 < len(matches) else len(body) - 4
    return body[match.start():end]


def once(body, before, after):
    need(before and body.count(before) == 1, "one exact inverse fragment")
    return body.replace(before, after, 1)


def renamed(body, previous, current):
    return once(body, ("fn " + previous + "(").encode(), ("fn " + current + "(").encode())


def inverse_body(actual, original, actual_name, original_name, replacements=(), removals=()):
    before = actual[actual_name]
    restored = renamed(before, actual_name, original_name) if actual_name != original_name else before
    edits = []
    for label in replacements:
        old, new = block(original[original_name], label), block(restored, label)
        restored = once(restored, new, old)
        edits.append(dict(kind="whole_block_replacement", block=label,
                          actual=new.hex(), canonical=old.hex()))
    for label in removals:
        new = block(restored, label)
        restored = once(restored, new, b"")
        edits.append(dict(kind="whole_added_block", block=label, actual=new.hex()))
    need(restored == original[original_name], "complete original function inverse: " + actual_name)
    rebuilt = restored
    # Reconstruction checks the full edited bytes, including insertion positions.
    positions = []
    for label in removals:
        raw = block(before, label)
        positions.append(dict(block=label, offset=before.index(raw), bytes=len(raw), sha256=sha(raw)))
    return dict(actual_name=actual_name, canonical_name=original_name,
                actual=identity(before), original=identity(restored), whole_byte_inverse_exact=True,
                edited_blocks=edits, added_block_positions=positions,
                original_calls=calls(restored), actual_calls=calls(before),
                original_writes_preserved=[identity(block(restored, name.decode())) for name in
                    re.findall(rb'^block (\w+)\(', restored, re.M)
                    if b'"function":"putw"' in block(restored, name.decode())])


def complete_inverses(actual, canonical, template):
    result = {}
    specs = [
        ("ua2019_scalar_previous_dtype_audit", "scalar_previous_dtype_audit", ("b17",), ("strict_leaf",)),
        ("ua2077_scalar_previous_dtype_audit", "scalar_previous_dtype_audit", ("b17", "b19"),
         ("strict_leaf", "typed_autograd217_bound_leaf")),
        ("f64ad_global_dtype_audit", "scalar_previous_dtype_audit", ("b17",), ("f64ad_legacy", "strict_leaf")),
        ("f64_dtype_audit", "f64_dtype_audit", ("no_ad",), ("strict_leaf",)),
        ("binary_saved_audit", "binary_saved_audit", ("b6",), ()),
        ("so_saved_live", "so_saved_live", ("b6",), ()),
        ("so_tensor_live", "so_tensor_live", ("encoded_empty", "ordinary_byte_guard"),
         ("encoded_f64", "encoded_f32_valid", "large_f32_offset")),
        ("to_view_base_node", "to_view_base_node", ("b4",), ()),
        ("softmin_protocol_previous_history_audit", "history_audit", (), ()),
        ("rankn_previous_private_tensor", "private_tensor", (), ()),
    ]
    for name, old, changes, additions in specs:
        result[name] = inverse_body(actual, canonical, name, old, changes, additions)
    result["half_dtype_audit"] = inverse_body(actual, functions(template), "half_dtype_audit",
        "half_dtype_audit", ("no_ad", "geometry_count"),
        ("strict_leaf", "rankn_half_inline", "rankn_half_geometry"))
    for name in ("dtype_audit", "so_storage_live", "to_view_audit"):
        need(actual[name] == canonical[name], "complete unchanged original audit: " + name)
        result[name] = dict(whole_byte_equal=True, **identity(actual[name]))
    old_closure = closure(canonical, "scalar_previous_dtype_audit")
    changed = sorted(n for n in old_closure if actual[n] != canonical[n])
    need(changed == ["binary_saved_audit", "history_audit", "private_tensor", "scalar_previous_dtype_audit",
                     "so_saved_live", "so_tensor_live", "to_view_base_node"],
         "all seven actual differences in the entire 22-function historical audit closure")
    result["historical_closure"] = dict(functions=old_closure, changed=changed,
        unchanged={n: identity(actual[n]) for n in old_closure if n not in changed})
    return result


GEOMETRY_ROOTS = ("u1524_rankn_leaf_geometry_valid", "u1542_rankn_adview_geometry_valid",
                  "typed_autograd217_gradient_structure", "strided60015_gradient_structure",
                  "so_version_live")
READONLY_OPS = {"const", "call", "buffer.load", "bit.and", "bit.or", "bit.xor", "bool.and", "bool.or",
    "compare.eq", "compare.ge", "compare.gt", "compare.le", "compare.lt", "compare.ne",
    "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked", "int.rem.checked",
    "int.shl.checked", "int.shr.checked", "int.cast", "select"}


def geometry_readonly(actual):
    reports = {}
    for root in GEOMETRY_ROOTS:
        names = closure(actual, root)
        rows = {}
        for name in names:
            body = actual[name]
            ops = set(x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', body, re.M))
            need(ops <= READONLY_OPS and not re.search(rb'buffer\.(?:store|fill|resize)', body),
                 "entire geometry closure has only reads and checked integer operations: " + name)
            rows[name] = dict(**identity(body), operations=sorted(ops), calls=calls(body))
        reports[root] = dict(functions=rows, complete_readonly_closure=True,
            output_domain="all unsigned64 results, partitioned at exact comparisons; no success value assumed",
            original_complete_legal_Owner_geometry_required=True)
    return reports


def cut_delegate(body, label, delegate):
    original = block(body, label)
    header = original.splitlines(True)[0]
    names = re.fullmatch(rb'block \w+\(([^\n]*)\)\n', header)[1]
    args = b",".join(x.split(b":")[0] for x in names.split(b",") if x)
    replacement = header + b'  audit_cut:u64 = call(' + args + b') {"function":"' + delegate.encode() + b'"}\n  ret(audit_cut)\n'
    modified = once(body, original, replacement)
    need(once(modified, replacement, original) == body, "complete proof-only continuation cut inverse")
    return modified, dict(block=label, original=identity(original), replacement=identity(replacement),
                         whole_inverse_exact=True, production_body_modified=False)


def machine(actual, guard, state, node, descriptor, fields, geometry_results, *, family=0, delegates=None,
            readonly_summaries=None):
    reads = []
    def dptr(args):
        need(args == (state, node), "same opaque original node argument")
        return descriptor
    def getw(args):
        need(len(args) == 2 and args[0] == state, "same original state argument")
        at = args[1]
        if at == 4088:
            value = family
            origin = "complete ua_family projection from low eight bits"
        elif at == 8:
            value = guard.Symbol("original-next-descriptor", minimum=1, maximum=65536)
            origin = "original complete descriptor census count at state+8"
        else:
            need(isinstance(at, guard.Symbol) and at.name == descriptor.name,
                 "only declared complete descriptor fields may be read: " + repr(at))
            need(at.offset in fields, "known original field origin: " + str(at.offset))
            value, origin = fields[at.offset], "original complete Owner descriptor word +" + str(at.offset)
        reads.append(dict(address=at, value=value, origin=origin))
        return value
    def geometry(name):
        def result(args):
            expected = (state, fields[224]) if name == "so_version_live" else (state, node)
            need(args == expected, "same arguments to complete read-only predicate or lookup")
            return geometry_results[name]
        return result
    readers = {"getw": getw, "dptr": dptr, **{n: geometry(n) for n in GEOMETRY_ROOTS}}
    def arbitrary_readonly(name):
        def result(args):
            need(len(args) in (2, 3) and args[:2] == (state, node)
                 and (len(args) == 2 or type(args[2]) is int and args[2] in (0, 1)),
                 "whole read-only extension keeps the exact state, node and scratch flag")
            suffix = "" if len(args) == 2 else ":" + str(args[2])
            return guard.Symbol("all-normal-u64-results:" + name + suffix)
        return result
    for name, proof in (readonly_summaries or {}).items():
        need(proof["actual"] == identity(actual[name]) and proof["complete_readonly_closure"],
             "full read-only extension summary binds the actual source")
        readers[name] = arbitrary_readonly(name)
    admitted = set(actual) - set(readers) - set(delegates or {})
    vm = guard.GuardVM(actual, readers=readers, inline=admitted, delegates=delegates or {}, max_steps=4096)
    vm.source_reads = reads
    return vm


def symbols(guard, dtype, rank=None):
    state = guard.Symbol("original-state")
    node = guard.Symbol("original-node", minimum=1, maximum=65535)
    descriptor = guard.Symbol("complete-tagged-descriptor", minimum=1, maximum=U64_MAX - 672)
    fields = {offset: guard.Symbol("original-full-row-word:" + str(offset)) for offset in range(0, 672, 8)}
    fields.update({0: guard.Symbol("original-rank", maximum=4) if rank is None else rank,
              32: guard.Symbol("original-requires-word"), 64: node,
              200: guard.Symbol("original-public-flag", maximum=1),
              224: guard.Symbol("original-Version-token"),
              240: guard.Symbol("original-owned-flag", maximum=1),
              304: guard.Symbol("original-live-flag", maximum=1),
              312: guard.Symbol("original-private-count"),
              320: guard.Symbol("original-incarnation", minimum=1),
              384: guard.Symbol("original-gradient-binding"), 576: dtype})
    geometry = {n: guard.Symbol("complete-readonly-result:" + n) for n in GEOMETRY_ROOTS}
    return state, node, descriptor, fields, geometry


def predicate_exclusions(actual, guard, partition):
    records = []
    roots = ("u1542_rankn_adview_admit", "u1542_rankn_adview_base_valid", "f64ad_node_valid")
    for dtype, family, root in itertools.product((1, 2, 3), (0, 217, 220, 1), roots):
        state, node, descriptor, fields, geometry = symbols(guard, dtype)
        current = []
        def factory():
            vm = machine(actual, guard, state, node, descriptor, fields, geometry, family=family)
            current[:] = [vm]
            return vm
        def check(value, vm):
            need(value == 0, "new typed/F64 predicate excludes every original non-F32 dtype")
            return dict(value=0, source_reads=vm.source_reads, writes=0)
        try:
            proof = partition.complete(guard, factory, root, (state, node), check,
                                       maximum_leaves=1024, maximum_attempts=4095)
        except ValueError as error:
            raise ValueError(repr((dtype, family, root, current[0].path[-8:])) + ": " + str(error)) from error
        records.append(dict(dtype=dtype, family_class=family, root=root, **proof))
    return dict(partitions=records, completed_leaves=sum(x["leaf_count"] for x in records),
                unfinished_branches=0, discarded_branches=0,
                original_float32_skips_the_entire_nonzero_dtype_branch=True)


def scalar_continuations(actual, canonical, guard, partition):
    records, cuts = [], []
    for name in ("ua2019_scalar_previous_dtype_audit", "ua2077_scalar_previous_dtype_audit", "f64ad_global_dtype_audit"):
        derived = actual[name]
        for label in ("b18",):
            derived, proof = cut_delegate(derived, label, "audit_original_continuation")
            cuts.append(dict(function=name, **proof))
        bodies = dict(actual, **{name: derived})
        # The whole original b15 sends dtype0 directly to b18 and only nonzero
        # dtypes through b17. The same b19 gradient-binding check is retained.
        need(block(actual[name], "b15") == block(canonical["scalar_previous_dtype_audit"], "b15"),
             "entire old dtype dispatch precedes every new selector")
        for dtype, family in itertools.product((1, 2, 3), (0, 217, 220, 1)):
            state, node, descriptor, fields, geometry = symbols(guard, dtype)
            prior = guard.Symbol("original-accumulated-error")
            result = guard.Symbol("unchanged-continuation-result")
            def factory():
                observed = []
                def extension(args):
                    need(args == (state, node), "proved exclusion receives identical state and node")
                    return 0
                def continuation(args):
                    need(len(args) == 5 and args[:4] == (state, prior, node, descriptor),
                         "all four original continuation values are preserved")
                    observed.append(args)
                    return result
                vm = machine(bodies, guard, state, node, descriptor, fields, geometry, family=family,
                    delegates={"u1542_rankn_adview_admit": extension,
                               "u1542_rankn_adview_base_valid": extension,
                               "f64ad_node_valid": extension,
                               "audit_original_continuation": continuation})
                vm.continuations = observed
                return vm
            def check(value, vm):
                need(value == result and len(vm.continuations) == 1, "one exact original continuation")
                got = vm.continuations[0][4]
                expected = guard.compare("ne", fields[32], 0) or guard.compare("ne", fields[384], 0)
                need(got == expected, "the full original requires/binding rejection condition is identical")
                return dict(arguments=vm.continuations[0], unchanged_result=result, writes=0)
            proof = partition.complete(guard, factory, name, (state, prior, node, descriptor), check,
                                       entry="b17", maximum_leaves=64, maximum_attempts=255)
            records.append(dict(function=name, dtype=dtype, family_class=family, **proof))
    return dict(partitions=records, cuts=cuts, all_original_counter_loops_preserved_by_whole_inverse=True,
                counter_field=616, count_compare_field=600,
                reset_writes_retained_for_all_descriptors=True)


def public_scan_and_history(actual, canonical, guard, partition):
    audit = actual["native_softmin_protocol_public_audit"]
    old = b"  jump scan(v67,v68,v71)\n"
    new = b"  ret(v71)\n"
    step = once(audit, old, new)
    need(once(step, new, old) == audit, "entire scan backedge cut inverse")
    bodies = dict(actual, native_softmin_protocol_public_audit=step)
    steps = []
    for live in (0, 1):
        state, node, descriptor, fields, geometry = symbols(guard, 0)
        fields[304] = live
        def factory():
            return machine(bodies, guard, state, node, descriptor, fields, geometry)
        def check(value, vm):
            need(value == guard.add(node, 1), "whole arbitrary original row advances once without mutation")
            return dict(next=value, writes=0, fields=vm.source_reads)
        steps.append(partition.complete(guard, factory, "native_softmin_protocol_public_audit",
            (state, 1, node), check, entry="node"))
    _, _, rows = guard.parse(audit)
    need(rows["start"][1] == ['  v2:u64 = const() {"value":1}\n', '  jump scan(v0,v1,v2)\n'],
         "complete scan starts at first descriptor")
    need(rows["scan"][1] == ['  v6:u64 = const() {"value":8}\n',
        '  v7:u64 = call(v3,v6) {"function":"getw"}\n',
        '  v8:bool = compare.lt(v5,v7)\n', '  branch v8 node(v3,v4,v5) pass()\n'],
        "complete bounded loop and exit")
    need(rows["pass"][1] == ['  v74:u64 = const() {"value":0}\n', '  ret(v74)\n'], "whole zero return")
    state, result = guard.Symbol("original-state"), guard.Symbol("complete-old-history-return")
    def make_wrapper():
        def scanned(args):
            need(args == (state, 1), "history uses exactly policy1")
            return 0
        def previous(args):
            need(args == (state,), "whole old history argument preserved")
            return result
        return guard.GuardVM(actual, delegates={"native_softmin_protocol_public_audit": scanned,
            "softmin_protocol_previous_history_audit": previous})
    def check_wrapper(value, vm):
        need(value == result and len(vm.calls) == 2, "one original history call and identical result")
        return dict(original_return_preserved=True, entire_original_history_writes_retained=True)
    wrapper = partition.complete(guard, make_wrapper, "history_audit", (state,), check_wrapper)
    return dict(inductive_steps=steps, wrapper=wrapper,
        invariant="1 <= i <= next <= 65536; earlier rows read without writes; live public is 0 or 1",
        variant="next-i decreases by one at every taken backedge", zero_iteration_case="next=1",
        all_lengths_proved_by_induction=True, whole_scan=identity(audit), proof_step=identity(step),
        whole_inverse_exact=True, production_body_modified=False)


def private_returns(actual, canonical, guard, partition, basis):
    records = []
    summaries = {}
    for name in ("strided60015_node_valid", "rankn_clone_ad_copy_valid", "typed_autograd217_gradient_valid",
                 "typedview2765_view_valid", "retainedlayout_leaf_valid", "rankn_views_geometry_valid"):
        rows = {}
        for callee in closure(actual, name):
            raw = actual[callee]
            ops = {x.decode() for x in re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(', raw, re.M)}
            need(ops <= READONLY_OPS and not re.search(rb'buffer\.(?:store|fill|resize)', raw),
                 "all actual private-extension predicate instructions are read-only: " + callee)
            rows[callee] = dict(**identity(raw), operations=sorted(ops), calls=calls(raw))
        summaries[name] = dict(actual=identity(actual[name]), complete_readonly_closure=True,
            functions=rows, all_normal_unsigned64_results_allowed=True,
            no_success_value_assumed=True, original_legal_owner_geometry_required=True)
    need(renamed(actual["rankn_previous_private_tensor"], "rankn_previous_private_tensor", "private_tensor")
         == canonical["private_tensor"], "entire canonical private lookup retained")
    for dtype, family, present, root in itertools.product(range(4), (0, 217, 220, 1), (False, True),
            ("private_tensor", "rankn_adview_common_private_base")):
        state, node, descriptor, fields, geometry = symbols(guard, dtype)
        incarnation = guard.Symbol("original-incarnation-argument")
        previous = descriptor if present else 0
        current = []
        def factory():
            def original(args):
                need(args == (state, node, incarnation), "every old private lookup preserves all arguments")
                return previous
            vm = machine(actual, guard, state, node, descriptor, fields, geometry, family=family,
                         delegates={"rankn_previous_private_tensor": original}, readonly_summaries=summaries)
            current[:] = [vm]
            return vm
        def check(value, vm):
            need(value == previous, "actual private chain returns exactly the whole historical lookup")
            originals = [r for r in vm.calls if r["function"] == "rankn_previous_private_tensor"]
            need(originals, "at least one real canonical lookup delegation")
            return dict(historical_result=previous, original_calls=originals, writes=0, source_reads=vm.source_reads)
        try:
            proof = partition.complete(guard, factory, root, (state, node, incarnation), check,
                                       maximum_leaves=1024, maximum_attempts=4095)
        except ValueError as error:
            raise ValueError(repr((dtype, family, present, root, current[0].path[-12:])) + ": " + str(error)) from error
        records.append(dict(dtype=dtype, family_class=family, root=root,
                            historical_result_nonzero=present, **proof))
    return dict(partitions=records, complete_readonly_extension_summaries=summaries,
                completed_leaves=sum(x["leaf_count"] for x in records),
                rank_bounds=[0, 4], dtype_domain=list(range(4)),
                all_original_ViewInfo_markers_allowed=[0, 1, 3],
                ViewInfo_fields_640_648_656_664_assumed_zero=False,
                full_U64_tagged_pointer_domain=True, unfinished_branches=0, discarded_branches=0)


def historical_template_proof(actual, canonical, template, basis):
    # This is explicitly the historical geometry-v2 branch, never the actual
    # successor. The unchanged original reader executes in its complete form.
    historical = dict(canonical, half_dtype_audit=functions(template)["half_dtype_audit"])
    class Reader:
        @staticmethod
        def read(path, bind=None):
            need(str(path).endswith("half_view_owner_audit/geometry_v2/audit.hepta"), "exact historical template request")
            return template
    proof = basis.resource_half_audit_path(historical, canonical, Reader(), None)
    return dict(scope="historical800_with_original_geometry_v2_template_only",
                original_reader_sha256=BASIS_SHA, original_reader_executed=True,
                actual_successor_body_substituted=False, proof=proof)


def certify_owner_domain(snapshot):
    module = load("resource_audit_original_owner_domain", HERE / "resource_owner_domain.py",
                  "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4")
    return module.certify_owner_domain(snapshot)



def scalar_dispatch(actual, guard, partition):
    records = []
    targets = ("ua2019_scalar_previous_dtype_audit", "ua2077_scalar_previous_dtype_audit",
               "f64ad_global_dtype_audit")
    for family in (0, 217, 220, 1):
        state, returned = guard.Symbol("original-state"), guard.Symbol("whole-original-scalar-audit-result")
        expected = targets[1] if family == 217 else targets[0] if family == 220 else targets[2]
        def make_vm():
            def getw(args):
                need(args == (state, 4088), "actual family projection reads the original state word")
                return family
            def delegate(name):
                def invoke(args):
                    need(args == (state,), "complete scalar audit receives unchanged original state")
                    return returned
                return invoke
            return guard.GuardVM(actual, readers={"getw": getw},
                inline=("ua_family", "f64ad_previous_scalar_previous_dtype_audit"),
                delegates={name: delegate(name) for name in targets})
        def check(value, vm):
            delegated = [row for row in vm.calls if row["function"] in targets]
            need(value == returned and len(delegated) == 1 and delegated[0]["function"] == expected,
                 "one correct actual scalar target and exact original return")
            return dict(target=expected, all_arguments_preserved=True, original_result_preserved=True)
        records.append(dict(family=family, **partition.complete(
            guard, make_vm, "scalar_previous_dtype_audit", (state,), check)))
    need(actual["ua_family"] == (
        b'fn ua_family(v0:mutbuf) -> (u64) effects(read,write,trap) entry(start)\n'
        b'block start(v0:mutbuf)\n'
        b'  v1:u64 = const() {"value":4088}\n'
        b'  v2:u64 = call(v0,v1) {"function":"getw"}\n'
        b'  v3:u64 = const() {"value":255}\n'
        b'  v4:u64 = bit.and(v2,v3)\n'
        b'  ret(v4)\nend\n'), "complete low-byte family projection, regardless of higher state bits")
    return dict(actual_dispatches=records, required_original_family_domain=[0, 217, 220],
                additional_other_value_control=1, original_family_state_proof_separately_required=True)


def complete_audit_scans(actual, guard, partition):
    reports = {}
    for name, prior_name in (("f64_dtype_audit", "scalar_previous_dtype_audit"),
                              ("half_dtype_audit", "f64_dtype_audit")):
        raw = actual[name]
        before, after = b"  jump loop(s7,next7)\n", b"  ret(next7)\n"
        step = once(raw, before, after)
        need(once(step, after, before) == raw, "whole actual audit loop-step inverse")
        bodies = dict(actual, **{name: step})
        records = []
        for dtype, live in itertools.product(range(4), (0, 1)):
            state, node, descriptor, fields, geometry = symbols(guard, dtype)
            fields[304] = live
            def make_vm():
                return machine(bodies, guard, state, node, descriptor, fields, geometry)
            def check(value, vm):
                need(value == guard.add(node, 1), "each complete old-dtype row only reads and advances")
                need([row["function"] for row in vm.calls] == ["dptr", "getw", "getw"],
                     "no new validation or mutation is reached for the original row domain")
                return dict(next=value, source_reads=vm.source_reads, state_writes=0)
            records.append(dict(dtype=dtype, live=live, **partition.complete(
                guard, make_vm, name, (state, node), check, entry="inspect")))
        _, _, rows = guard.parse(raw)
        need(rows["start"][1] == [
            '  prior:u64 = call(s) {"function":"' + prior_name + '"}\n',
            '  zero:u64 = const() {"value":0}\n',
            '  failed:bool = compare.ne(prior,zero)\n',
            '  branch failed done(prior) begin(s)\n'], "complete original audit executes before the added scan")
        need(rows["done"][1] == ['  ret(result)\n'], "nonzero original audit result returns unmodified")
        need(rows["begin"][1] == ['  one1:u64 = const() {"value":1}\n', '  jump loop(s1,one1)\n'],
             "whole scan initialization at first node")
        need(rows["loop"][1] == [
            '  eight2:u64 = const() {"value":8}\n',
            '  count2:u64 = call(s2,eight2) {"function":"getw"}\n',
            '  more2:bool = compare.lt(index2,count2)\n',
            '  branch more2 inspect(s2,index2) success()\n'], "whole bound and final branch")
        need(rows["success"][1] == ['  zero3:u64 = const() {"value":0}\n', '  ret(zero3)\n'],
             "whole added scan final zero")
        prefix, cut = cut_delegate(raw, "begin", "proved_complete_original_dtype_scan")
        state, previous = guard.Symbol("original-state"), guard.Symbol("arbitrary-original-audit-result")
        def prefix_vm():
            def prior(args):
                need(args == (state,), "the entire preceding audit receives the exact original state")
                return previous
            def scan(args):
                need(args == (state,), "the proved complete scan receives the same state")
                return 0
            return guard.GuardVM({name: prefix}, delegates={
                prior_name: prior, "proved_complete_original_dtype_scan": scan})
        def prefix_check(value, vm):
            failed = guard.compare("ne", previous, 0)
            need(value == (previous if failed else 0), "complete old nonzero error or proved zero scan result")
            need(vm.calls[0] == dict(function=prior_name, arguments=(state,)),
                 "original audit is first with identical argument")
            need(len(vm.calls) == (1 if failed else 2), "exact source-defined call ordering")
            return dict(original_result=previous, original_error_identity_preserved=True)
        prefix_proof = partition.complete(guard, prefix_vm, name, (state,), prefix_check)
        reports[name] = dict(actual=identity(raw), inductive_steps=records,
            whole_prefix=prefix_proof, prefix_cut=cut,
            scan_step=dict(original=identity(raw), derived=identity(step), complete_inverse=True),
            invariant="all prior original-dtype rows were read without writes; 1 <= i <= next <= 65536",
            variant="next-i decreases by one", zero_iteration_case="next=1 returns zero",
            original_error_order_preserved=True, all_lengths_proved_by_induction=True)
    return reports


def binary_original_graph_domain(actual, canonical, guard, partition):
    names = ("b7", "b8")
    new_body, old_body = actual["binary_saved_audit"], canonical["binary_saved_audit"]
    cuts = []
    for label in names:
        new_body, a = cut_delegate(new_body, label, "original_binary_continuation_" + label)
        old_body, b = cut_delegate(old_body, label, "original_binary_continuation_" + label)
        need(a["original"] == b["original"], "complete binary continuations are the original bodies")
        cuts.append(dict(block=label, actual=a, canonical=b))
    records = []
    for low, high in ((0, 80), (82, U64_MAX)):
        state = guard.Symbol("original-state")
        descriptor = guard.Symbol("complete-tagged-descriptor", minimum=1, maximum=U64_MAX - 672)
        base = guard.Symbol("original-complete-Saved-pair")
        operation = guard.Symbol("original-graph-operation-excluding81", minimum=low, maximum=high)
        returned = guard.Symbol("unchanged-binary-continuation-result")
        def make(body):
            events = []
            def getw(args):
                need(args == (state, guard.add(descriptor, 40)), "exact original graph operation word")
                return operation
            def continuation(label):
                def call(args):
                    need(args[:3] == (state, descriptor, base), "all unchanged original continuation arguments")
                    need(len(args) == (3 if label == "b7" else 4), "whole original continuation arity")
                    events.append(dict(block=label, arguments=args))
                    return returned
                return call
            vm = guard.GuardVM({"binary_saved_audit": body}, readers={"getw": getw},
                delegates={"original_binary_continuation_" + label: continuation(label) for label in names})
            vm.boundaries = events
            return vm
        def factory():
            return make(new_body)
        def check(value, vm):
            old_vm = make(old_body)
            old_value = old_vm.run("binary_saved_audit", (state, descriptor, base), entry="b6")
            need(value == old_value == returned and vm.boundaries == old_vm.boundaries
                 and vm.calls == old_vm.calls, "actual binary guard preserves every original read, argument and target")
            return dict(original_boundary=old_vm.boundaries, actual_boundary=vm.boundaries,
                        canonical_execution=old_vm.evidence(), original_counter_writes_unchanged=True)
        records.append(dict(operation_interval=[low, high], **partition.complete(
            guard, factory, "binary_saved_audit", (state, descriptor, base), check, entry="b6")))
    return dict(actual=identity(actual["binary_saved_audit"]), canonical=identity(canonical["binary_saved_audit"]),
        cuts=cuts, exhaustive_allowed_operation_intervals=[[0, 80], [82, U64_MAX]], partitions=records,
        excluded_new_operation=81, actual_complete_owner_census_required=True,
        original_binary_Saved_counter_increment_616_preserved=True)


def prove(actual, canonical, template, *, original_reader_path=None):
    need(type(actual) is dict and type(canonical) is dict and type(template) is bytes, "explicit complete sources")
    sources_before = capture_sources(source_paths() + ([Path(original_reader_path)] if original_reader_path else []))
    archive = (HERE / "resource-audit-pins.json.gz").read_bytes()
    need(sha(archive) == PINS_ARCHIVE_SHA, "whole fixed complete pin archive")
    raw = gzip.decompress(archive)
    need(len(raw) == PINS_BYTES and sha(raw) == PINS_SHA, "complete fixed source pin manifest")
    pins = json.loads(raw)
    for label, bodies in (("actual", actual), ("canonical", canonical)):
        census = {n: identity(b) for n, b in sorted(bodies.items())}
        need(census == pins[label + "_functions"], "entire " + label + " function population and every body")
    need(sha(template) == TEMPLATE_SHA, "whole original geometry-v2 implementation")
    basis = load("resource_audit_original_command_routes", original_reader_path or HERE / "command_routes_basis.py", BASIS_SHA)
    partition = load("resource_audit_partition", HERE / "fe_partition.py", PARTITION_SHA)
    guard = partition.load_guard(HERE / "bounded_guard.py")
    original = historical_template_proof(actual, canonical, template, basis)
    inverses = complete_inverses(actual, canonical, template)
    readonly = geometry_readonly(actual)
    predicates = predicate_exclusions(actual, guard, partition)
    continuations = scalar_continuations(actual, canonical, guard, partition)
    history = public_scan_and_history(actual, canonical, guard, partition)
    private = private_returns(actual, canonical, guard, partition, basis)
    dispatch = scalar_dispatch(actual, guard, partition)
    scans = complete_audit_scans(actual, guard, partition)
    binary = binary_original_graph_domain(actual, canonical, guard, partition)
    lookup = load("resource_audit_original_lookup_domain", HERE / "resource_lookup_domain.py",
                  "a716dbe1fbd4d3cdf1233c1b8b547e168601bf4182e149bb6c0fad41c45c0365")
    lookup_proof = lookup.prove(actual, canonical, guard, partition)
    owner = load("resource_audit_original_owner_domain", HERE / "resource_owner_domain.py",
                 "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4")
    need(callable(owner.certify_owner_domain), "actual independent complete Owner domain reader present")
    result = dict(schema="heptatorch.successor2831.resource-audit-source-domain.v1",
        status="PASS_ACTUAL_RESOURCE_AUDIT_CONDITIONAL_SOURCE_DOMAIN",
        actual_source_sha256=ACTUAL_SOURCE, canonical_source_sha256=CANONICAL_SOURCE,
        actual_functions=len(actual), historical_functions=len(canonical),
        historical_template_proof=original, complete_body_inverses=inverses,
        complete_readonly_geometry=readonly, actual_predicate_exclusions=predicates,
        original_scalar_continuations=continuations, actual_history_wrapper=history,
        complete_private_lookup_equivalence=private, actual_scalar_dispatch=dispatch,
        complete_F64_Half_audit_scans=scans, original_binary_graph_domain=binary,
        complete_original_lookup_equivalence=lookup_proof,
        mandatory_actual_owner_domain=dict(
            module="resource_owner_domain.py",
            sha256="11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4",
            every_original_full_owner_required=True, all_eight_tables_and_all_descriptor_rows=True,
            includes_zero_span_rows=True, relative_byte_offsets=[0, 1 << 30],
            excluded_graph_operation=81, dtypes=[0, 1, 2, 3], ranks=[0, 4], public_flags=[0, 1],
            original_owner_implies_all_added_bounds=False, observations_executed_by_this_checker=False),
        required_original_recipe_source_manifest_sha256="863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a",
        original_7_recipes_all_numeric_owner_allocation_and_failure_assertions_still_required=True,
        actual_family_state_proof_separately_required=True, audit_source_proof_complete=True,
        native_executed=False, numerical_qualification_transferred=False,
        full_resource7_qualification_complete=False, full_pytorch_rewrite_complete=False)
    sources_after = capture_sources(source_paths() + ([Path(original_reader_path)] if original_reader_path else []))
    need(sources_before == sources_after, "all complete checker inputs unchanged through proof")
    result["checker_sources_before"] = sources_before
    result["checker_sources_after"] = sources_after
    return result


def resource_half_audit_path(actual, canonical, rt, bind):
    path = HERE.parent / "half_view_owner_audit/geometry_v2/audit.hepta"
    template = rt.read(path, bind=bind)
    for dependency in source_paths():
        bind(dependency)
    return prove(actual, canonical, template)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actual", required=True, type=Path)
    parser.add_argument("--canonical", required=True, type=Path)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    inputs = [args.actual, args.canonical, args.template] + source_paths()
    before = capture_sources(inputs)
    actual, canonical, template = [p.read_bytes() for p in (args.actual, args.canonical, args.template)]
    need(sha(actual) == ACTUAL_SOURCE and sha(canonical) == CANONICAL_SOURCE, "whole actual and canonical source bytes")
    result = prove(functions(actual), functions(canonical), template)
    after = capture_sources(inputs)
    need(before == after, "entire source files unchanged through the complete proof")
    result["whole_inputs_before"] = before
    result["whole_inputs_after"] = after
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "actual_functions", "historical_functions")}, sort_keys=True))


# Explicit whole-source successor; the complete original predicates above remain.
_r151_basis_scalar_dispatch = scalar_dispatch
_r151_basis_source_paths = source_paths

def source_paths():
    return _r151_basis_source_paths() + [HERE / "resource_audit_successor.py", HERE / "f64_clone_guard.py"]

def scalar_dispatch(actual, guard, partition):
    successor = load("resource_audit_whole_successor_r151", HERE / "resource_audit_successor.py", "6981da8f2aaf8d32844b292c0e37f6f3baca2b9cdb2fc5f159e3cba79a28c99a")
    f64 = load("resource_audit_whole_f64_guard_r151", HERE / "f64_clone_guard.py", "a1ae8dd13615c2d337cfa68671a8a907f141440a5a34803d1c64f2731fc71213")
    return successor.prove(actual, guard, partition, f64, _r151_basis_scalar_dispatch)


if __name__ == "__main__":
    main()
