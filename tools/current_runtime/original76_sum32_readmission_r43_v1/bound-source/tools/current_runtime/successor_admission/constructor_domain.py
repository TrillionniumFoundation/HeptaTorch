"""Actual2831 constructor admission on the unchanged original35 F32 domain.

This module proves source relationships, never executes tensor computations or
transfers an old native qualification. The original84-word observer, original
three constructor inverses and all original numerical tests remain mandatory.
"""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
PINS_SHA = "7384461d4812308a4301cceecb675d0a37fc39b22d534f0126a2f678cbbf02fc"
PARTITION_SHA = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
CHANGED = ("graph_reset", "to_view_base_node", "to_view_base_release", "cross_entropy_probs", "linear", "to_view_root_retain")
GEOMETRY = "u1542_rankn_adview_geometry_valid"
CALL = re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')
IDS = itertools.count()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual2831 constructor domain: " + message)


def load_partition(path):
    path = Path(path)
    raw = path.read_bytes()
    need(sha(raw) == PARTITION_SHA, "complete unchanged full-partition reader")
    name = "_constructor_partition_" + str(next(IDS))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(path.read_bytes() == raw, "partition source remains unchanged")
    return module


def alias(actual, historical, renamed, original):
    need(renamed in actual and original in historical, "complete alias source present")
    before = b"fn " + renamed.encode() + b"("
    after = b"fn " + original.encode() + b"("
    raw = actual[renamed]
    need(raw.startswith(before) and raw.count(before) == 1,
         "unique alias declaration: " + renamed)
    restored = after + raw[len(before):]
    need(restored == historical[original], "entire alias inverse: " + renamed)
    return dict(actual_name=renamed, original_name=original,
                actual_sha256=sha(raw), historical_sha256=sha(restored),
                whole_body_inverse_exact=True, only_function_declaration_changed=True)


def read_only_geometry(actual, guard, pins):
    """Check the entire read-only closure before abstracting its Boolean result.

The abstract result ranges over BOTH0/1. It is not a guessed successful guard.
The unchanged original owner supplies complete valid rows and inline geometry.
The two geometry loops are bounded by rank<=4; byte readers run exactly8 steps.
"""
    pending, seen = [GEOMETRY], set()
    allowed = {"call", "const", "select", "buffer.load", "int.cast",
               "bit.and", "bit.or", "bool.and", "bool.or",
               "int.add.wrap", "int.sub.wrap", "int.mul.wrap",
               "int.div.checked", "int.rem.checked",
               "int.shl.checked", "int.shr.checked",
               "compare.eq", "compare.ne", "compare.lt", "compare.le",
               "compare.gt", "compare.ge"}
    definitions = {}
    all_cycles = {}
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        need(name in actual and name in pins, "every read-only callee has its fixed whole body")
        body = actual[name]
        need(sha(body) == pins[name], "entire read-only body pin: " + name)
        parsed_name, entry, blocks = guard.parse(body)
        need(parsed_name == name, "read-only source declaration")
        operations, calls = set(), set()
        for params, lines in blocks.values():
            for i, line in enumerate(lines):
                assignment = guard.ASSIGN.fullmatch(line)
                if assignment:
                    op = assignment[3]
                    need(op in allowed, "unknown operation or state mutation in geometry: " + op)
                    operations.add(op)
                    if op == "call":
                        extra = json.loads(assignment[5])
                        need(set(extra) == {"function"}, "one explicit read-only callee")
                        calls.add(extra["function"])
                else:
                    need(i == len(lines) - 1
                         and (guard.EDGE.fullmatch(line)
                              or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n", line)),
                         "all read-only instructions and terminators parsed")
        definitions[name] = dict(sha256=sha(body), calls=sorted(calls),
                                 operations=sorted(operations))
        edges = {}
        for block, (_, lines) in blocks.items():
            edge = guard.EDGE.fullmatch(lines[-1])
            edges[block] = ([edge[1]] if edge and edge[1]
                            else [edge[4], edge[6]] if edge else [])
        # Tarjan's complete SCC inventory prevents an unreviewed loop from
        # disappearing behind a source hash or a read-only function name.
        index, low, stack, active, components = {}, {}, [], set(), []
        def connect(block):
            index[block] = low[block] = len(index)
            stack.append(block)
            active.add(block)
            for target in edges[block]:
                need(target in blocks, "every parsed read-only edge target exists")
                if target not in index:
                    connect(target)
                    low[block] = min(low[block], low[target])
                elif target in active:
                    low[block] = min(low[block], index[target])
            if low[block] == index[block]:
                component = []
                while True:
                    target = stack.pop()
                    active.remove(target)
                    component.append(target)
                    if target == block:
                        break
                if len(component) > 1 or block in edges[block]:
                    components.append(sorted(component))
        for block in blocks:
            if block not in index:
                connect(block)
        if components:
            all_cycles[name] = sorted(components)
        pending.extend(calls)
    need(seen == set(pins), "complete fixed geometry closure, no omitted or extra callee")
    # No recursion is hidden behind a read-only function label.
    def visit(name, active, done):
        need(name not in active, "acyclic read-only call graph")
        if name in done:
            return
        for child in definitions[name]["calls"]:
            visit(child, active | {name}, done)
        done.add(name)
    visit(GEOMETRY, set(), set())
    expected_cycles = {
        "getw": [["b1", "b2"]], "so_uget": [["b1", "b2"]],
        "native_f32_empty_byte_offset_live": [["dimension", "scan"]],
        "native_half_empty_byte_offset_live": [["dimension", "scan"]],
        "rankn_geometry_count": [
            ["extent", "extent_axis", "g46", "g59", "stride_check"],
            ["g23", "prefix", "prefix_check", "prefix_product", "scan", "scan_axis"]],
    }
    need(all_cycles == expected_cycles, "all and only the six reviewed read-only loops")
    for name in ("native_f32_empty_byte_offset_live", "native_half_empty_byte_offset_live"):
        raw = actual[name]
        obligations = (
            b'  max_rank:u64 = const() {"value":4}\n',
            b'  too_many:bool = compare.gt(rank,max_rank)\n',
            b'  branch bad_k invalid() scan(sd,rd,p,rank,zero_d)\n',
            b'  more:bool = compare.lt(axis,ns)\n',
            b'  one_e:u64 = const() {"value":1}\n',
            b'  next_axis:u64 = int.add.wrap(ae,one_e)\n'
            b'  branch empty valid(re) scan(se,re,pe,ne,next_axis)\n',
        )
        need(all(raw.count(x) == 1 for x in obligations), "whole empty-offset loop invariant: " + name)
    # The top guard's only returns are literal0/1, checked from every block.
    _, _, blocks = guard.parse(actual[GEOMETRY])
    returns = []
    for block, (_, lines) in blocks.items():
        constants = {}
        for line in lines:
            match = guard.ASSIGN.fullmatch(line)
            if match and match[3] == "const":
                constants[match[1]] = json.loads(match[5])["value"]
            ret = re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n", line)
            if ret:
                need(constants.get(ret[1]) in (0, 1), "every geometry return is Boolean0/1")
                returns.append(dict(block=block, value=constants[ret[1]]))
    need(sorted(x["value"] for x in returns) == [0, 1], "both complete return blocks")
    count = actual["rankn_geometry_count"]
    obligations = (
        b"  v10:bool = compare.lt(axis_scan,rank_scan)\n",
        b"  v28:u64 = int.add.wrap(axis_g23,v26)\n"
        b"  jump scan(buf_g23,rank_g23,shape_g23,stride_g23,storage_g23,offset_g23,v28,v27,prefix_g23)\n",
        b"  prefix_is_zero:bool = compare.eq(prefix_prefix,prefix_zero)\n"
        b"  branch prefix_is_zero g23(buf_prefix,rank_prefix,shape_prefix,stride_prefix,storage_prefix,offset_prefix,axis_prefix,empty_prefix,size_prefix,step_prefix,prefix_zero) prefix_check(buf_prefix,rank_prefix,shape_prefix,stride_prefix,storage_prefix,offset_prefix,axis_prefix,empty_prefix,size_prefix,step_prefix,prefix_prefix)\n",
        b"  v38:bool = compare.lt(axis_extent,rank_extent)\n",
        b"  v52:u64 = int.add.wrap(axis_g46,v48)\n",
        b"  v61:u64 = int.add.wrap(axis_g59,v60)\n",
        b"  branch v51 extent(buf_g46,rank_g46,shape_g46,stride_g46,storage_g46,offset_g46,v52,v47,remaining_g46) stride_check(buf_g46,rank_g46,shape_g46,stride_g46,storage_g46,offset_g46,axis_g46,v47,remaining_g46,v49)\n",
    )
    need(all(count.count(x) == 1 for x in obligations), "complete pinned geometry loop/divisor obligations")
    return dict(complete_read_only_closure=definitions, returns=returns,
                complete_cyclic_block_components=all_cycles,
                state_writes=0, external_calls=0, call_graph_acyclic=True,
                input_domain="original valid84-word rows; dtype0; rank0..4; inline shape/stride",
                termination={"scan": "axis starts0, increments1, tests axis<rank; at most4 iterations",
                             "extent": "axis starts0, every backedge increments1; at most4 iterations",
                             "empty_offsets": "both entire native F32/Half guards reject rank>4; scan starts0 and increments1",
                             "byte_readers": "getw and so_uget each use their fixed8-byte loop"},
                division_safety={"geometry": "dtype0 has width4; all four width divisions/remainders are nonzero",
                                 "prefix": "division reached only when prefix is nonzero",
                                 "extent_product": "nonempty scan and bounded products preserve positive product",
                                 "extent_stride": "size-1 divisor reached only when it is nonzero"},
                abstract_result="complete set {0,1}, same call arguments share one result",
                original_physical_validation_still_required=True)


def private_base_proof(actual, guard, partition, pins):
    geometry = read_only_geometry(actual, guard, pins["geometry"])
    joint, payload = load_joint()
    leaf_readonly = joint.readonly_leaf(actual, guard, pins)
    inline = set(pins["private_chain"]) | {"owned_rankn_adam_previous_private_tensor"}
    records = []
    for family in (0, 217, 220, 1):
        # Family1 represents the other253 low-byte values: the entire dispatcher
        # compares only217/220, and the irrelevant momentum route is unreachable.
        for present in (False, True):
            state = guard.Symbol("original-state")
            node = guard.Symbol("original-base-node", minimum=0, maximum=65535)
            incarnation = guard.Symbol("original-base-incarnation")
            descriptor = guard.Symbol("complete-tagged-descriptor", minimum=1,
                                      maximum=guard.U64_MAX - 672)
            previous = descriptor if present else 0
            def make_vm():
                reads = []
                def private(args):
                    need(args == (state, node, incarnation), "the complete original private_tensor arguments")
                    return previous
                def dptr(args):
                    need(args == (state, node), "the same physical base descriptor")
                    return descriptor
                def getw(args):
                    need(len(args) == 2 and args[0] == state, "same original state read")
                    at = args[1]
                    if at == 4088:
                        value = family
                        origin = "low8 bits of original family word; whole ua_family uses mask255"
                    else:
                        need(isinstance(at, guard.Symbol) and at.name == descriptor.name,
                             "read only the complete original descriptor")
                        offset = at.offset
                        fields = {0: guard.Symbol("original-rank", maximum=4),
                                  576: 0, 32: guard.Symbol("original-requires-grad", maximum=1),
                                  64: node,
                                  320: guard.Symbol("original-descriptor-incarnation", minimum=1)}
                        need(offset in fields, "all source-domain field origins declared: " + str(offset))
                        value, origin = fields[offset], "unchanged original35 full-owner field " + str(offset)
                    reads.append(dict(at=at, value=value, origin=origin))
                    return value
                def geometry_result(args):
                    need(args == (state, node), "same pure geometry input")
                    return guard.Symbol("whole-read-only-geometry-result", maximum=1)
                def extension_result(args):
                    need(args == (state, node), "same complete original base at the new read-only extension")
                    return guard.Symbol("whole-new-read-only-leaf-result", maximum=1)
                vm = guard.GuardVM(actual, readers={"getw": getw, "dptr": dptr},
                                   inline=inline,
                                   delegates={"rankn_previous_private_tensor": private,
                                              GEOMETRY: geometry_result,
                                              "scanad3845_leaf_strict": extension_result})
                vm.source_reads = reads
                return vm
            def check(value, vm):
                need(value == previous, "common private base returns exactly the historical result")
                old_calls = [x for x in vm.calls if x["function"] == "rankn_previous_private_tensor"]
                need(old_calls and all(x["arguments"] == (state, node, incarnation) for x in old_calls),
                     "all historical private calls preserve all arguments")
                return dict(historical_return=previous, complete_return_equal=True,
                            state_writes=0, field_origins=vm.source_reads)
            proof = partition.complete(guard, make_vm, "rankn_adview_common_private_base",
                                       (state, node, incarnation), check,
                                       maximum_leaves=256, maximum_attempts=1023)
            records.append(dict(family_class=family, historical_result_nonzero=present, **proof))
    dispatch = actual["strided60015_previous_private_tensor"]
    family_constants = re.findall(rb'const\(\) \{"value":([0-9]+)\}', dispatch)
    need(family_constants == [b"220", b"217"], "all family discriminator literals are217/220")
    # Exact family mask and branch classification justify all256 low-byte values.
    need(actual["ua_family"].count(b'  v3:u64 = const() {"value":255}\n') == 1
         and actual["ua_family"].count(b"  v4:u64 = bit.and(v2,v3)\n  ret(v4)\n") == 1,
         "entire unsigned family projection")
    return dict(geometry=geometry, new_leaf_readonly=leaf_readonly, partitions=records,
                family_partition={"0": [0], "217": [217], "220": [220],
                                  "other": [x for x in range(256) if x not in (0, 217, 220)]},
                historical_results_partition=["zero", "any nonzero complete tagged descriptor"],
                rank_bounds=[0, 4], dtype=0,
                full_opaque_descriptor_address_domain=True,
                all_original_ViewInfo_markers_allowed=[0, 1, 3],
                ViewInfo_fields_640_648_656_664_assumed_zero=False,
                completed_leaves=sum(x["leaf_count"] for x in records),
                unfinished_branches=0, discarded_branches=0)


def reset_proof(actual, historical, guard, partition):
    audit = actual["native_softmin_protocol_public_audit"]
    before = b"  jump scan(v67,v68,v71)\n"
    after = b"  ret(v71)\n"
    need(audit.count(before) == 1 and after not in audit, "one exact loop backedge cutpoint")
    step = audit.replace(before, after, 1)
    need(step.replace(after, before, 1) == audit, "complete audit proof-cutpoint inverse")
    proof_bodies = {**actual, "native_softmin_protocol_public_audit": step}
    records = []
    for live in (0, 1):
        state = guard.Symbol("original-state")
        index = guard.Symbol("arbitrary-scanned-node", minimum=1, maximum=65535)
        descriptor = guard.Symbol("complete-tagged-scan-descriptor", minimum=1,
                                  maximum=guard.U64_MAX - 672)
        def make_vm():
            def dptr(args):
                need(args == (state, index), "same arbitrary scan index")
                return descriptor
            def getw(args):
                need(args[0] == state, "same immutable scan state")
                at = args[1]
                need(isinstance(at, guard.Symbol) and at.name == descriptor.name,
                     "only complete descriptor reads in inductive step")
                if at.offset == 304:
                    return live
                if at.offset == 200:
                    return guard.Symbol("original-public-flag", maximum=1)
                raise ValueError("unadmitted scan field " + str(at.offset))
            return guard.GuardVM(proof_bodies, readers={"getw": getw, "dptr": dptr})
        def check(value, vm):
            need(value == guard.add(index, 1), "each whole inductive step advances exactly one node")
            return dict(next_index=value, state_writes=0, original_live_flag=live)
        records.append(partition.complete(guard, make_vm, "native_softmin_protocol_public_audit",
                                          (state, 0, index), check, entry="node"))
    _, _, blocks = guard.parse(audit)
    need(blocks["start"][1] == ['  v2:u64 = const() {"value":1}\n',
                                '  jump scan(v0,v1,v2)\n'], "whole loop initialization at1")
    need(blocks["scan"][1] == ['  v6:u64 = const() {"value":8}\n',
                               '  v7:u64 = call(v3,v6) {"function":"getw"}\n',
                               '  v8:bool = compare.lt(v5,v7)\n',
                               '  branch v8 node(v3,v4,v5) pass()\n'],
         "whole invariant bound and exit branch")
    need(blocks["pass"][1] == ['  v74:u64 = const() {"value":0}\n', '  ret(v74)\n'],
         "whole loop exit returns zero")
    old_alias = alias(actual, historical, "softmin_protocol_previous_graph_reset", "graph_reset")
    state, keep, returned = (guard.Symbol(x) for x in ("original-state", "original-keep", "old-reset-result"))
    def make_wrapper():
        def admitted_audit(args):
            need(args == (state, 0), "the proved scan called with exact policy0")
            return 0
        def previous(args):
            need(args == (state, keep), "old graph_reset receives all original arguments")
            return returned
        return guard.GuardVM(actual, delegates={"native_softmin_protocol_public_audit": admitted_audit,
                                               "softmin_protocol_previous_graph_reset": previous})
    def wrapper_check(value, vm):
        need(value == returned and len(vm.calls) == 2, "exact old graph_reset call and result")
        return dict(original_arguments_preserved=True, original_return_preserved=True)
    wrapper = partition.complete(guard, make_wrapper, "graph_reset", (state, keep), wrapper_check)
    return dict(original_alias=old_alias, induction_steps=records,
                invariant="1<=i<=next<=65536; all earlier rows were read without writes; public<=1 for live rows",
                decreasing_variant="next-i on each taken scan backedge",
                zero_iteration_case="next=1 immediately returns0",
                all_lengths_proved_by_induction=True,
                cutpoint=dict(original_sha256=sha(audit), proof_step_sha256=sha(step),
                              before=before.decode(), after=after.decode(),
                              whole_inverse_exact=True, production_body_modified=False),
                wrapper=wrapper, original_physical_validation_still_required=True)


def semantic_domain(actual, historical, published_pins, constructor_names, profile, data,
                    *, guard_path=None, partition_path=None, pins_path=None):
    need(not sys.flags.optimize and __debug__, "all original and new assertions enabled")
    pins_path = Path(pins_path) if pins_path else HERE / "constructor-domain-pins.json"
    raw_pins = pins_path.read_bytes()
    need(sha(raw_pins) == PINS_SHA, "complete independent source-domain pin inventory")
    pins = json.loads(raw_pins)
    need(list(constructor_names) == data["constructor_names"]
         and len(constructor_names) == len(set(constructor_names)) == 20,
         "all original20 constructors in their unchanged order")
    need(published_pins == profile["function_pins"]
         and {n: published_pins[n] for n in constructor_names} == data["published_constructor_pins"],
         "entire published original profile and20 constructor pins")
    names = sorted(set(constructor_names) | set(data["viewinfo_root_names"]) | set(data["expected_helpers"]))
    need(len(names) == 27 and set(names) == set(data["body_pins"]), "complete original27 body domain")
    for name in names:
        need(name in actual and name in historical and sha(historical[name]) == data["body_pins"][name],
             "every historical body remains physically exact: " + name)
        if name not in CHANGED:
            need(actual[name] == historical[name], "entire unchanged actual constructor/helper: " + name)
    partition_path = Path(partition_path) if partition_path else HERE.parent / "successor_image16_v1/fe_partition.py"
    guard_path = Path(guard_path) if guard_path else HERE.parent / "successor_image16_v1/bounded_guard.py"
    partition = load_partition(partition_path)
    guard = partition.load_guard(guard_path)
    joint, payload = load_joint()
    previous_source = native_functions(__import__("gzip").decompress(payload["previous-runtime.hepta.gz"]))
    joint_pins = json.loads(payload["joint-pins.json"])
    pins, delta = joint.geometry_delta(actual, historical, previous_source, guard, pins, joint_pins)
    pins["leaf_closure"] = joint_pins["leaf_closure"]
    need(sorted(n for n in names if actual[n] != historical[n]) == sorted(CHANGED),
         "all original27 roots and every current changed root explicitly proved")
    for group in ("private_chain", "geometry", "changed_and_aliases"):
        for name, expected in pins[group].items():
            if group == "private_chain" and name == "private_tensor":
                current = actual[name]
                need(sha(current) == "bf6ea5d0fcb91c64e125b1fdef53c60a15aa5827914048ed81672ebc958f8ea6",
                     "the complete current private_tensor wrapper")
                alias_name = "owned_rankn_adam_previous_private_tensor"
                previous = actual[alias_name]
                declaration = ("fn " + alias_name + "(").encode()
                need(previous.startswith(declaration) and previous.count(declaration) == 1,
                     "the entire unique preserved private_tensor declaration")
                restored = b"fn private_tensor(" + previous[len(declaration):]
                need(sha(restored) == expected,
                     "the whole original private_tensor pin remains unchanged after declaration inverse")
            else:
                need(name in actual and sha(actual[name]) == expected, "whole admitted actual body: " + name)
    private_alias = alias(actual, historical, "rankn_previous_private_tensor", "private_tensor")
    inverses = joint.view_inverses(actual, historical)
    root_domain = joint.root_retain_domain(actual, historical, guard)
    inverses["to_view_root_retain"] = root_domain
    view_domains = joint.view_prefix_proofs(actual, historical, previous_source, guard)
    linear = joint.linear_admission(actual, historical, payload)
    private = private_base_proof(actual, guard, partition, pins)
    reset = reset_proof(actual, historical, guard, partition)
    probability_path = HERE / "probability_domain.py"
    probability_raw = probability_path.read_bytes()
    need(len(probability_raw) == 15023 and sha(probability_raw) == "0ab06231e5f08be23e945799fc318b6e9526e15d35f5a8a97df87b6a5126642c",
         "the entire frozen original-input probability-prefix proof")
    probability_derived = payload["probability_domain.py"]
    probability_addition = joint.probability_source_addition(probability_raw, probability_derived, actual, previous_source)
    probability_module = types.ModuleType("retained800_original_probability_constructor")
    probability_module.__file__ = str(probability_path)
    exec(compile(probability_derived, str(probability_path), "exec", dont_inherit=True, optimize=0), probability_module.__dict__)
    probability = probability_module.prove(actual, historical, guard, partition)
    need(probability_path.read_bytes() == probability_raw, "whole probability proof helper final reread")
    final_joint, final_payload = load_joint()
    need(final_payload == payload, "every entire added proof input unchanged through all domains")
    selected = {name: sha(actual[name]) for name in names}
    return selected, dict(schema="heptatorch.actual2831.original35-constructor-domain.v1",
                          selected_whole_bodies=27, unchanged_whole_bodies=len(names)-len(CHANGED),
                          changed_functions=list(CHANGED), actual_body_sha256=selected,
                          historical_body_sha256={n: sha(historical[n]) for n in names},
                          private_tensor_alias=private_alias, ViewInfo_body_inverses=inverses,
                          private_base_domain=private, graph_reset_domain=reset,
                          actual_ViewInfo_prefix_domains=view_domains,
                          actual_root_retain_domain=root_domain,
                          actual_linear_domain=linear, explicit_new_helper_domains=delta,
                          probability_constructor_domain=probability,
                          explicit_probability_geometry_source_addition=probability_addition,
                          pins_sha256=sha(raw_pins), source_admission_only=True,
                          complete_original35_numeric_owner_and_journal_gate_still_required=True,
                          original_observe_frozen_domain_unchanged=True,
                          native_execution_performed=False, numerical_qualification_transferred=False,
                          full_pytorch_rewrite_complete=False)


def native_functions(raw):
    rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    result={m[1].decode():m[0]for m in rows}
    need(len(rows)==len(result)==3632,"whole fixed previous source inventory")
    return result

def load_joint():
    root=HERE/"constructor_joint_v1"
    lock_raw=(root/"source-lock.json").read_bytes()
    need((len(lock_raw),sha(lock_raw))==(1811, '8721b66e74dd884ba4cb33d9ed7b9b5a8fe824e576179bd29faf70882e37506b'),"whole independently pinned current source proof additions")
    lock=json.loads(lock_raw);payload={}
    for name,expected in lock["files"].items():
        path=Path(name)
        need(not path.is_absolute()and ".."not in path.parts,"closed joint proof input")
        raw=(root/path).read_bytes()
        need(dict(bytes=len(raw),sha256=sha(raw))==expected,"entire joint proof input "+name)
        payload[name]=raw
    raw=payload["previous-runtime.hepta.gz"];previous=__import__("gzip").decompress(raw)
    need(len(previous)==11423800 and sha(previous)=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2",
         "whole separately bound preceding source, no historical execution")
    module=types.ModuleType("joint_constructor_domains");module.__file__=str(root/"domains.py")
    exec(compile(payload["domains.py"],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module,payload
