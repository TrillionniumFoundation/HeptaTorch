"""Strict, conditional source proof for the current NONSCAN public lookup.

This is a standalone component. It is deliberately not a preflight callback.
The unchanged original API must still reject this source identity.
"""
import hashlib
import json
import re


def need(value, message):
    if not value:
        raise ValueError("current NONSCAN lookup: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def serial(value, G):
    if isinstance(value, G.Symbol):
        return dict(symbol=value.name, offset=value.offset,
                    minimum=value.minimum, maximum=value.maximum)
    if isinstance(value, (list, tuple)):
        return [serial(x, G) for x in value]
    if isinstance(value, dict):
        return {k: serial(v, G) for k, v in value.items()}
    return value


def partition(regions, maximum):
    need(regions[0][0] == 0 and regions[-1][1] == maximum,
         "complete unsigned partition endpoints")
    for i, (low, high) in enumerate(regions):
        need(type(low) is int and type(high) is int
             and 0 <= low <= high <= maximum, "ordered nonempty interval")
        if i:
            need(regions[i - 1][1] + 1 == low,
                 "no gap or overlap in the full unsigned partition")


def selector_cell(a, G, node_range, kind_range):
    state = G.Symbol("fixed-state")
    node = G.Symbol("node", minimum=node_range[0], maximum=node_range[1])
    pointer = G.Symbol("descriptor")
    kind = G.Symbol("kind", minimum=kind_range[0], maximum=kind_range[1])
    fields = []
    def dptr(args):
        need(args == (state, node), "selector keeps the selected node")
        return pointer
    def getw(args):
        need(args[0] == state, "selector keeps the state")
        if args[1] == 8:
            fields.append("capacity")
            return 65536
        need(args[1] == G.add(pointer, 40), "selector reads only descriptor kind")
        fields.append("kind")
        return kind
    vm = G.GuardVM(a, inline={"scanad3845_selected"},
                   readers={"getw": getw, "dptr": dptr})
    value = vm.run("scanad3845_selected", (state, node))
    admitted = node_range[0] > 0 and node_range[1] < 65536
    scan = kind_range[0] == kind_range[1] and kind_range[0] in (63320, 63321)
    expected = int(admitted and scan)
    need(type(value) is int and value == expected, "whole selector cell result")
    need(fields == (["capacity", "kind"] if admitted else ["capacity"]),
         "invalid nodes do not trigger a descriptor read")
    return dict(node_interval=list(node_range), kind_interval=list(kind_range),
                expected=expected, actual=value, reads=fields,
                complete_path=vm.evidence())


def prove_selector(a, G, lemmas):
    nodes = [(0, 0), (1, 65535), (65536, 65536), (65537, G.U64_MAX)]
    kinds = [(0, 63319), (63320, 63320), (63321, 63321), (63322, G.U64_MAX)]
    partition(nodes, G.U64_MAX)
    partition(kinds, G.U64_MAX)
    return dict(status="PASS_COMPLETE_U64_NODE_AND_KIND_PARTITION",
                capacity=65536, node_domain=[0, G.U64_MAX],
                kind_domain=[0, G.U64_MAX],
                actual_body_sha256=sha(a["scanad3845_selected"]),
                cells=[selector_cell(a, G, n, k) for n in nodes for k in kinds],
                complete_read_only_closure=lemmas.readonly_closure(
                    a, "scanad3845_selected", G))


class ByteExpression:
    """Exact sum of nonoverlapping 8-bit input bytes, not sampled values."""
    def __init__(self, terms):
        terms = tuple(sorted(terms))
        need(len(set(terms)) == len(terms), "unique symbolic byte terms")
        bits = set()
        for offset, shift in terms:
            need(type(offset) is int and 0 <= offset < 8
                 and type(shift) is int and 0 <= shift <= 56,
                 "valid exact byte term")
            current = set(range(shift, shift + 8))
            need(not (bits & current), "byte bit ranges do not overlap")
            bits.update(current)
        self.terms = terms
    def record(self):
        return dict(expression="sum(byte[offset] * 2**shift)",
                    independent_byte_domain=[0, 255],
                    terms=[dict(offset=o, shift=s) for o, s in self.terms])


def byte_frame(a, G, name, word=None):
    """Execute all eight actual primitive-loop iterations with exact bytes.

    GuardVM is not modified. This independent tiny evaluator admits only the
    operations occurring in getw/putw at logical offset zero, follows every
    actual branch, and keeps the original 4096-step upper bound.
    """
    need(name in ("getw", "putw"), "explicit error-word primitive")
    if name == "putw":
        need(type(word) is int and word in (1, 7), "exact error code domain")
    state = G.Symbol("same-state")
    actual_name, block, blocks = G.parse(a[name])
    need(actual_name == name, "complete actual primitive declaration")
    incoming = (state, 0) if name == "getw" else (state, 0, word)
    path = []
    instructions = []
    loads = []
    stores = []
    calls = []
    steps = 0

    def encoded(value):
        return value.record() if isinstance(value, ByteExpression) else serial(value, G)

    while True:
        need(block in blocks, "declared byte-loop block")
        params, lines = blocks[block]
        need(len(params) == len(incoming), "complete byte-loop edge arity")
        values = dict(zip(params, incoming))
        path.append(block)
        for position, line in enumerate(lines):
            steps += 1
            need(steps <= 4096, "original guard step budget is not increased")
            ret = re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n", line)
            if ret:
                need(position == len(lines) - 1, "complete return terminator")
                result = values[ret[1]]
                if name == "getw":
                    need(isinstance(result, ByteExpression)
                         and result.terms == tuple((i, 8 * i) for i in range(8)),
                         "getw returns exactly all eight little-endian bytes")
                    need(loads == list(range(8)) and not stores,
                         "getw exact read-only physical footprint")
                else:
                    need(result == word and not loads
                         and stores == [(i, (word >> (8 * i)) & 255) for i in range(8)],
                         "putw exact eight-byte value and footprint")
                need(len(calls) == 1, "exactly one complete object_address resolution")
                return dict(status="PASS_EXACT_ERROR_WORD_BYTE_FRAME",
                            function=name, actual_sha256=sha(a[name]),
                            logical_offset=0, physical_interval=[0, 8],
                            required_buffer_extent_at_least=8,
                            word=word, result=encoded(result), steps=steps,
                            complete_block_path=path, complete_instructions=instructions,
                            loads=loads, stores=[list(x) for x in stores], calls=calls,
                            normal_return_claim=True,
                            partial_store_prefixes=(
                                [list(range(k)) for k in range(9)]
                                if name == "putw" else []),
                            failed_access_rolls_back=False)
            edge = G.EDGE.fullmatch(line)
            if edge:
                need(position == len(lines) - 1, "complete byte-loop edge")
                if edge[1]:
                    target, spelling = edge[1], edge[2]
                else:
                    condition = values[edge[3]]
                    need(type(condition) is bool, "no guessed byte-loop branch")
                    target, spelling = ((edge[4], edge[5]) if condition
                                        else (edge[6], edge[7]))
                instructions.append(dict(block=block, instruction=line,
                                         target=target))
                incoming = tuple(values[x] for x in spelling.split(",") if x)
                block = target
                break
            store = re.fullmatch(r"  _ = buffer\.store\(([^)]*)\)\n", line)
            if store:
                need(name == "putw", "getw may not write")
                args = tuple(values[x] for x in store[1].split(","))
                need(len(args) == 3 and args[0] == state
                     and type(args[1]) is int and 0 <= args[1] < 8
                     and type(args[2]) is int and 0 <= args[2] <= 255,
                     "store must be one byte in the exact error word")
                stores.append((args[1], args[2]))
                instructions.append(dict(block=block, instruction=line,
                                         arguments=serial(args, G)))
                continue
            m = G.ASSIGN.fullmatch(line)
            need(m is not None, "every actual primitive instruction parsed")
            target, kind, op = m[1], m[2], m[3]
            need(target not in values, "one SSA definition per primitive block")
            args = tuple(values[x] for x in m[4].split(",") if x)
            extra = json.loads(m[5]) if m[5] else {}
            if op == "call":
                need(extra == {"function": "object_address"} and args == (state, 0),
                     "only exact logical zero address call admitted")
                vm = G.GuardVM(a, inline={"object_address"})
                value = vm.run("object_address", args)
                need(value == 0 and not vm.calls,
                     "zero resolves to zero without tagged-owner reads")
                calls.append(vm.evidence())
            elif op == "const":
                need(not args and kind == "u64" and set(extra) == {"value"}
                     and type(extra["value"]) is int
                     and 0 <= extra["value"] <= G.U64_MAX, "literal primitive word")
                value = extra["value"]
            elif op == "compare.lt":
                need(kind == "bool" and len(args) == 2 and not extra
                     and all(type(x) is int for x in args), "concrete loop comparison")
                value = args[0] < args[1]
            elif op in ("int.add.wrap", "int.mul.wrap"):
                need(kind == "u64" and len(args) == 2 and not extra
                     and all(type(x) is int and 0 <= x <= G.U64_MAX for x in args),
                     "complete concrete primitive arithmetic")
                value = ((args[0] + args[1]) if op == "int.add.wrap"
                         else (args[0] * args[1])) & G.U64_MAX
            elif op == "buffer.load":
                need(name == "getw" and kind == "u8" and not extra
                     and len(args) == 2 and args[0] == state
                     and type(args[1]) is int and 0 <= args[1] < 8,
                     "load is one independent byte of the exact error word")
                loads.append(args[1])
                value = ByteExpression(((args[1], 0),))
            elif op == "int.cast":
                need(len(args) == 1 and extra == {"mode": "wrap"}
                     and kind in ("u8", "u64", "usize"), "explicit primitive cast")
                if isinstance(args[0], ByteExpression):
                    need(kind == "u64" and args[0].terms
                         and all(s == 0 for _, s in args[0].terms),
                         "symbolic byte widening is an exact identity")
                    value = args[0]
                else:
                    need(type(args[0]) is int, "concrete primitive wrapping cast")
                    value = args[0] & ((1 << (8 if kind == "u8" else 64)) - 1)
            elif op in ("int.shl.checked", "int.shr.checked"):
                need(kind == "u64" and len(args) == 2 and not extra
                     and type(args[1]) is int and 0 <= args[1] < 64,
                     "in-range primitive shift")
                if isinstance(args[0], ByteExpression):
                    need(op == "int.shl.checked", "only exact symbolic widening shift")
                    value = ByteExpression(tuple((o, s + args[1]) for o, s in args[0].terms))
                else:
                    need(type(args[0]) is int and 0 <= args[0] <= G.U64_MAX,
                         "concrete unsigned shift input")
                    value = (args[0] << args[1]) if op == "int.shl.checked" else (args[0] >> args[1])
                    need(0 <= value <= G.U64_MAX, "checked shift does not overflow")
            elif op == "bit.or":
                need(kind == "u64" and len(args) == 2 and not extra,
                     "complete byte accumulation")
                terms = []
                for value in args:
                    if isinstance(value, ByteExpression):
                        terms.extend(value.terms)
                    else:
                        need(value == 0, "only zero may join symbolic bytes")
                value = ByteExpression(tuple(terms))
            else:
                raise ValueError("current NONSCAN lookup: unadmitted byte operation: " + op)
            values[target] = value
            instructions.append(dict(block=block, instruction=line, result=encoded(value)))
        else:
            raise ValueError("current NONSCAN lookup: missing primitive terminator")


def prove_error_writer(a, G):
    byte_read = byte_frame(a, G, "getw")
    byte_writes = {str(code): byte_frame(a, G, "putw", code) for code in (1, 7)}
    rows = []
    for code in (1, 7):
        for clean in (False, True):
            state = G.Symbol("same-state")
            existing = 0 if clean else G.Symbol("existing-error", minimum=1)
            calls = []
            def getw(args):
                need(args == (state, 0), "terror reads the exact state error word")
                calls.append(["getw", 0])
                return existing
            def putw(args):
                need(args == (state, 0, code), "terror writes only its exact code at zero")
                calls.append(["putw", 0, code])
                return code
            vm = G.GuardVM(a, inline={"terror"}, readers={"getw": getw},
                           delegates={"putw": putw})
            need(vm.run("terror", (state, code)) == 0,
                 "every normal terror return is zero")
            expected_calls = [["getw", 0]] + ([["putw", 0, code]] if clean else [])
            need(calls == expected_calls, "sticky errors retain their complete previous word")
            rows.append(dict(code=code, initial_error_zero=clean,
                             initial_error=serial(existing, G),
                             final_error=code if clean else serial(existing, G),
                             physical_write_interval=[0, 8] if clean else None,
                             complete_path=vm.evidence()))
    return dict(status="PASS_NORMAL_ERROR_1_AND_7_STICKY_BYTE_FRAMES",
                primitive_read=byte_read, primitive_writes=byte_writes, cases=rows,
                all_other_bytes_unchanged=True,
                normal_memory_premise="State byte interval [0,8) is valid for the executed loads/stores.",
                failure_prefix_preserved=True, rollback_claimed=False)


def validate_success_readonly(a, G, legacy):
    proof = legacy.successful_lookup_is_read_only(a, G)
    roots = proof["roots"]
    need(roots["rankn_previous_public_node"]["complete_direct_callees"].count(
         "resolve_handle") == 1, "one actual resolver call in the whole alias")
    need("resolve_handle" not in roots["resolve_handle"]["complete_direct_callees"],
         "resolver cannot recurse through the effectful alias")
    union = {}
    for closure in proof["complete_read_only_callee_closures"].values():
        for name, pin in closure["complete_functions"].items():
            need(name not in union or union[name] == pin,
                 "every repeated dependency has the same whole source")
            union[name] = pin
    required = {"getw", "dptr", "so_tensor_live", "so_uget",
                "so_slot_lookup", "object_address",
                "native_softmin_protocol_public_count"}
    need(required <= set(union), "all real owner/address/public-count dependencies covered")
    proof["complete_unique_read_only_functions"] = dict(sorted(union.items()))
    proof["single_resolver_call_verified"] = True
    proof["normal_return_only"] = True
    proof["no_interleaved_memory_mutation_required"] = True
    proof["valid_reads_and_original_owner_geometry_proved_here"] = False
    return proof


def wrapper_case(a, G, rank_range=None, kind_range=None):
    state = G.Symbol("same-state")
    handle = G.Symbol("same-handle")
    node = G.Symbol("same-node", minimum=1, maximum=65535)
    pointer = G.Symbol("same-descriptor")
    alias_calls = []
    fields = []
    writes = []
    zero = rank_range is None
    def alias(args):
        need(args == (state, handle), "every alias call preserves both original arguments")
        alias_calls.append(args)
        return 0 if zero else node
    def dptr(args):
        need(not zero and args == (state, node), "same admitted descriptor node")
        return pointer
    def getw(args):
        need(not zero and args[0] == state, "zero result has no later memory reads")
        if args[1] == 8:
            fields.append("capacity")
            return 65536
        if args[1] == 0:
            fields.append("error")
            return 0
        if args[1] == pointer:
            fields.append("rank")
            return G.Symbol("rank", minimum=rank_range[0], maximum=rank_range[1])
        need(args[1] == G.add(pointer, 40), "only the current kind field is added")
        fields.append("kind")
        return G.Symbol("kind", minimum=kind_range[0], maximum=kind_range[1])
    def putw(args):
        need(not zero and args == (state, 0, 7), "higher rank writes only error 7")
        writes.append(args)
        return 7
    vm = G.GuardVM(a, inline={"public_node", "scanad3845_previous_public_node",
                              "scanad3845_selected", "terror"},
                   delegates={"rankn_previous_public_node": alias, "putw": putw},
                   readers={"getw": getw, "dptr": dptr})
    result = vm.run("public_node", (state, handle))
    if zero:
        need(result == 0 and len(alias_calls) == 1 and not fields and not writes,
             "zero result preserves every inherited effect and performs no extra access")
        need([c["function"] for c in vm.calls] == ["rankn_previous_public_node"],
             "no selector, second lookup, owner read or new error call on zero")
        expected = 0
    else:
        need(kind_range in ((0, 63319), (63322, G.U64_MAX)),
             "explicit NONSCAN kind premise")
        accepted = rank_range == (0, 4)
        need(accepted or rank_range == (5, G.U64_MAX), "complete rank partition")
        expected = node if accepted else 0
        need(result == expected and len(alias_calls) == 2,
             "same nonzero alias result is repeated exactly twice")
        need(fields == ["capacity", "kind", "rank"] + ([] if accepted else ["error"]),
             "complete ordered added field reads")
        need(writes == ([] if accepted else [(state, 0, 7)]),
             "exact rank refusal and no mutation on accepted rank")
        need(not any(c["function"] == "scanad3845_chain" for c in vm.calls),
             "NONSCAN proof does not assume any SCAN chain result")
    return dict(first_alias_zero=zero,
                rank_interval=list(rank_range) if rank_range else None,
                kind_interval=list(kind_range) if kind_range else None,
                expected=serial(expected, G), actual=serial(result, G),
                alias_calls=len(alias_calls), read_fields=fields,
                error_word_writes=serial(writes, G),
                complete_path=vm.evidence())


def prove_wrapper(a, G):
    partition([(0, 4), (5, G.U64_MAX)], G.U64_MAX)
    return dict(status="PASS_CURRENT_NONSCAN_WRAPPER_AND_COMPLETE_RANK_SPLIT",
                zero_path=wrapper_case(a, G),
                nonzero_cases=[wrapper_case(a, G, rank, kind)
                               for kind in ((0, 63319), (63322, G.U64_MAX))
                               for rank in ((0, 4), (5, G.U64_MAX))],
                successful_repeat_requires_proved_readonly_alias=True,
                first_nonzero_alias_implies_clean_error_prefix=True,
                selection_has_no_mutation=True,
                scan_kinds_63320_63321_claimed=False)


def prove(a, previous, historical, G, modules, legacy):
    ancestor = legacy.prove(a, previous, historical, G, modules["lookup"])
    name = "scanad3845_previous_public_node"
    header = ("fn " + name + "(").encode()
    need(a[name].count(header) == 1, "one complete current previous-wrapper declaration")
    projected_body = a[name].replace(header, b"fn public_node(", 1)
    need(projected_body == previous["public_node"], "whole explicit wrapper projection")
    need(previous["public_node"].replace(b"fn public_node(", header, 1) == a[name],
         "complete inverse of the header projection")
    projected = dict(a)
    projected["public_node"] = projected_body
    projected_proof = modules["lookup"].prove(projected, historical, G)
    purity = validate_success_readonly(a, G, legacy)
    selectors = prove_selector(a, G, modules["lemmas"])
    error = prove_error_writer(a, G)
    wrapper = prove_wrapper(a, G)
    return dict(
        schema="heptatorch.current-nonscan-lookup.conditional-source.v1",
        status="PASS_CONDITIONAL_CURRENT_LOOKUP_COMPONENT",
        complete_unchanged_predecessor_proof=ancestor,
        explicit_header_projection=dict(actual_alias=name,
            actual_alias_sha256=sha(a[name]), projected_sha256=sha(projected_body),
            compiled_current_public_node_sha256=sha(a["public_node"]),
            compiled_body_substituted=False, forward_and_inverse_exact=True,
            original_checker_executed_on_explicit_projection=projected_proof),
        repeated_success_readonly=purity,
        complete_selector=selectors, complete_error_frames=error,
        actual_current_wrapper=wrapper,
        premises=[
            "The original queried descriptor population, including same-frame temporaries, is NONSCAN: kind is neither 63320 nor 63321.",
            "The admitted original owner/layout/capacity proof supplies capacity 65536 and valid normal reads for every actual transitive lookup dependency.",
            "The memory is unchanged between the two successful alias calls; no concurrent or external mutation intervenes.",
            "For equivalence to canonical800, original public flags are in {0,1}; accepted original ranks are in [0,4].",
            "State bytes [0,8) are valid for the actual error-word load/store operations. Trap prefixes are not rolled back."
        ],
        exact_conclusion=(
            "On a normal first alias return of zero the current wrapper returns zero without any additional call or memory access, preserving all inherited effects. "
            "On a normal nonzero first alias return in the stated NONSCAN population, all successful alias dependencies and selection are read-only; the same alias repeats with the same result. "
            "Rank [0,4] returns that node without writes; rank [5,2**64-1] returns zero and installs error 7 in the clean error word. "
            "Error 1/7 normal writer paths return zero and preserve any preexisting nonzero error word."
        ),
        population_provenance_complete=False, owner_geometry_complete=False,
        scan_chain_qualified=False, source33_qualified=False,
        original35_qualified=False, default_promoted=False,
        runtime_qualification_transferred=False, native_executed=False,
        Torch_executed=False, full_rewrite_qualified=False)
