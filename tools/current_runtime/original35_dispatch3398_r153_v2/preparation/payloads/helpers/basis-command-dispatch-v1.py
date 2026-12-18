"""Complete original opcode-domain source proof for the actual3398 dispatcher.

This checks actual complete HIA bodies, whole legacy-body inverses, opaque
argument identity, every literal comparison partition and an explicit bounded
frame-loop induction. It never computes Tensor values or grants native credit.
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
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
GUARD = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
BASIS = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
U64_MAX = (1 << 64) - 1
LEGACY = "softmin_protocol_previous_command"
FAMILY_WRAPPER = "rankn_expand225_previous_command"


def need(value, message):
    if not value:
        raise ValueError("actual3397 original dispatch: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(result) == len(rows) and result, "complete unique function bodies")
    return result


def load(path, expected, name, extra=None):
    raw = path.read_bytes()
    need(sha(raw) == expected, "entire frozen helper: " + path.name)
    changed = raw if extra is None else extra(raw)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(changed, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "frozen helper unchanged through import")
    return module


def rename(raw, old, new):
    start = ("fn " + old + "(").encode()
    need(raw.startswith(start) and raw.count(start) == 1, "one complete declared alias header")
    result = ("fn " + new + "(").encode() + raw[len(start):]
    need(result.replace(("fn " + new + "(").encode(), start, 1) == raw,
         "complete alias inverse without body substitutions")
    return result


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def source_paths():
    return [HERE / name for name in ("command_dispatch.py", "command_routes_basis.py", "bounded_guard.py",
        "publisher_domain.py", "binary_prefix.py", "fe_partition.py",
        "command_dispatch_r146.py", "command-dispatch-r147-inverse.json",
        "command_dispatch_r147.py", "command-dispatch-r150-inverse.json",
        "binary-prefix-r147.py", "binary-prefix-r150-inverse.json",
        "publisher-domain-r149.py", "publisher-domain-r150-inverse.json",
        "argument_domain.py", "f64_clone_guard.py", "public_lookup_effects.py",
        "previous-f64-clone-guard.py", "f64-helper-inverse.json")]


def actual_retained_bodies(actual, old, basis):
    helper = load(HERE / "publisher_domain.py", "f9f1ccde832ab5795701de450d64a14603e0b91b06e5434eea414e3959bd8994", "_actual3397_complete_publication")
    return helper.retained_bodies(actual, old, basis)


def actual_resource_binary(actual, old, basis):
    helper = load(HERE / "binary_prefix.py", "d9ab0b116b2a24c5e8632ee7550144bd0745fe33cf0b57b464fad7da6d0337b6", "_actual3397_complete_binary")
    partition = load(HERE / "fe_partition.py", "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b", "_actual3397_complete_partition")
    return helper.prove_binary(actual, old, basis, partition)


def actual_argument_domain(actual, old, basis):
    helper = load(HERE / "argument_domain.py", "eca82d69465c28b3ad8c0b3b54c57957367d22bafc73fe86f88ba576c5dfe20c", "_actual3397_complete_argument")
    readonly = load(HERE / "f64_clone_guard.py", "a1ae8dd13615c2d337cfa68671a8a907f141440a5a34803d1c64f2731fc71213", "_actual3397_complete_clone_readonly")
    lookup = load(HERE / "public_lookup_effects.py", "d861151780860d2db58398618e7eee0f475029f11112d4516d7c11aa2231bdd4", "_actual3397_complete_lookup_effects")
    binary = load(HERE / "binary_prefix.py", "d9ab0b116b2a24c5e8632ee7550144bd0745fe33cf0b57b464fad7da6d0337b6", "_actual3397_original_error_writer")
    partition = load(HERE / "fe_partition.py", "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b", "_actual3397_argument_partition")
    original = types.SimpleNamespace(command_argument_domain=command_argument_domain)
    return helper.prove(actual, old, basis, original, partition, readonly, lookup, binary)

def retained_bodies(actual, old, basis):
    entry = rename(actual["ua2019_entry"], "ua2019_entry", "entry")
    entry_proof = basis.entry_guard(entry, old["entry"])
    command = rename(actual[LEGACY], LEGACY, "command")
    current = b'"function":"native_parameterized_elu_unary"'
    previous = b'"function":"native_parameterized_leaky_unary"'
    need(command.count(current) == 1 and previous not in command,
         "one declared actual unary extension target")
    normalized = command.replace(current, previous, 1)
    need(normalized.replace(previous, current, 1) == command,
         "entire actual unary target normalization is reversible")
    command_proof = basis.command_guard(normalized, old["command"])
    return dict(actual_entry_alias=identity(actual["ua2019_entry"]),
                actual_command_alias=identity(actual[LEGACY]),
                complete_alias_header_inverses=True,
                complete_single_unary_target_inverse=True,
                original_entry_predicate=entry_proof,
                original_command_predicate=command_proof,
                historical_alias_presented_as_actual_entry=False,
                actual_unary3_requires_its_original_independent_numeric_gates=True)


def command_prefixes(actual, guard):
    args = tuple(guard.Symbol("original-command-argument-" + str(i)) for i in range(6))
    opcode = guard.Symbol("original-full64-opcode", minimum=0, maximum=119)
    result = guard.Symbol("unchanged-original-command-result")
    inline = {n for n in actual if n.endswith("previous_command")}
    inline.update(("command", "ua2019_command", "ua2077_command", "ua2071_command"))
    proofs = []
    for root, terminal in (("command", FAMILY_WRAPPER),
                           ("ua2019_command", LEGACY),
                           ("ua2077_command", LEGACY),
                           ("ua2071_command", LEGACY)):
        def getr(operands):
            need(operands == (args[0], args[3]), "prefix reads only the unchanged full64 opcode")
            return opcode

        def delegate(operands):
            need(operands == args, "all six original arguments reach the exact next boundary")
            return result

        vm = guard.GuardVM(actual, readers={"getr": getr},
            inline=inline - {terminal}, delegates={terminal: delegate}, max_steps=4096)
        value = vm.run(root, args)
        need(value == result and sum(c["function"] == terminal for c in vm.calls) == 1,
             "one unchanged terminal result, with no writes or extra calls")
        proofs.append(dict(root=root, terminal=terminal, opcode_interval=[0, 119],
                           entire_interval_evaluated_symbolically=True,
                           argument_order_and_return_identity_preserved=True,
                           actual=vm.evidence()))
    return proofs


def literal_partition(basis, lines, variable, expected_literals, expected_uses):
    """Certify all uses before evaluating representatives of every u64 cell."""
    constants = {}
    comparisons = []
    uses = []
    for line in lines:
        if line.startswith("  branch ") or line.startswith("  jump ") or line.startswith("  ret("):
            need(not re.search(r'\b' + re.escape(variable) + r'\b', line),
                 "partitioned field cannot escape in a branch argument")
            continue
        name, kind, operation, args, extra = basis.instruction(line)
        if operation == "const":
            constants[name] = extra["value"]
        if variable not in args:
            continue
        need(operation.startswith("compare.") and len(args) == 2,
             "partitioned word is used only in literal comparisons")
        other = args[1] if args[0] == variable else args[0]
        need(other in constants and operation in ("compare.eq", "compare.ne"),
             "all partition boundaries are explicit equality literals")
        comparisons.append(constants[other]); uses.append((operation, constants[other]))
    need(set(comparisons) == set(expected_literals) and uses == expected_uses,
         "complete known comparison inventory, without an undeclared use")
    representatives = {0, U64_MAX}
    for value in comparisons:
        representatives.update(x for x in (value - 1, value, value + 1) if 0 <= x <= U64_MAX)
    return dict(variable=variable, literals=sorted(set(comparisons)),
                representatives=sorted(representatives), uses=[list(use) for use in uses],
                complete_u64_equality_partition=True)


def command_family_suffix(actual, guard, basis):
    _, blocks = basis.blocks(actual[FAMILY_WRAPPER])
    need(set(blocks) == {"start", "ieee", "classify", "chain", "base", "complete", "effect", "claim", "return"},
         "entire family wrapper block inventory")
    parameter = literal_partition(basis, blocks["effect"]["lines"], "v59", {1, 2, 6, 7, 10},
        [("compare.eq", 1), ("compare.eq", 6), ("compare.eq", 7), ("compare.eq", 10), ("compare.eq", 2)])
    reply = literal_partition(basis, blocks["effect"]["lines"], "v62", {0}, [("compare.ne", 0)])
    status = literal_partition(basis, blocks["complete"]["lines"], "v47", {0}, [("compare.eq", 0)])
    args = tuple(guard.Symbol("original-command-argument-" + str(i)) for i in range(6))
    opcode = guard.Symbol("original-full64-opcode", minimum=0, maximum=119)
    original_return = guard.Symbol("unchanged-original-command-result")
    roots = {0: "ua2019_command", 217: "ua2077_command", 220: "ua2071_command"}
    witnesses = []
    for family, param, reply_word, status_word in itertools.product(
            roots, parameter["representatives"], reply["representatives"], status["representatives"]):
        def getr(operands):
            need(operands[0] == args[0], "original request buffer identity")
            if operands[1] == args[3]:
                return opcode
            need(operands[1] == guard.add(args[3], 16), "only the declared original parameter word")
            return param

        def getw(operands):
            if operands == (args[2], 4088):
                return family
            if operands == (args[2], 0):
                return status_word
            need(operands == (args[1], guard.add(args[4], 16)), "only the original reply token")
            return reply_word

        def delegate(operands):
            need(operands == args, "all original family-selected command arguments")
            return original_return

        vm = guard.GuardVM(actual, readers={"getr": getr, "getw": getw}, inline={"ua_family"},
            delegates={n: delegate for n in roots.values()}, max_steps=1024)
        value = vm.run(FAMILY_WRAPPER, args)
        selected = [c for c in vm.calls if c["function"] in roots.values()]
        need(value == original_return and len(selected) == 1 and selected[0]["function"] == roots[family],
             "every complete cell returns the original selected result unchanged")
        need(all(c["function"] != "putw" for c in vm.calls), "no state-claim write on any original opcode")
        witnesses.append(dict(family=family, parameter=param, reply=reply_word, status=status_word,
                              actual=vm.evidence()))
    return dict(actual=identity(actual[FAMILY_WRAPPER]), opcode_interval=[0, 119],
                accepted_frame_families=list(roots), parameter_partition=parameter,
                reply_partition=reply, status_partition=status, complete_cells=len(witnesses),
                cells=witnesses, all_original_arguments_and_results_unchanged=True,
                mutation_calls_reachable=False, original_error_statuses_preserved=True)


def exact_block(basis, body, label, expected):
    _, rows = basis.blocks(body)
    need("".join(rows[label]["lines"]) == expected, "entire inductive block: " + label)


def frame_family_induction(actual, old, guard, basis):
    body = actual["ua_frame_family"]
    need(actual["frame_valid"] == old["frame_valid"], "complete original frame validation remains unchanged")
    need(b'  v11:u64 = const() {"value":1048576}\n' in actual["frame_valid"]
         and b'  v44:u64 = const() {"value":32}\n' in actual["frame_valid"]
         and b'  v46:u64 = const() {"value":64}\n' in actual["frame_valid"]
         and b'  v47:u64 = int.div.checked(v45,v46)\n' in actual["frame_valid"]
         and b'  v48:bool = compare.gt(v41,v47)\n' in actual["frame_valid"],
         "the complete frozen frame validator supplies the exact bounded record count")
    exact_block(basis, body, "loop", '  v23:bool = compare.lt(v20,v19)\n'
        '  branch v23 record(v18,v19,v20,v21,v22) done(v21,v22)\n')
    exact_block(basis, body, "next", '  v69:u64 = const() {"value":1}\n'
        '  v70:u64 = int.add.wrap(v66,v69)\n'
        '  jump loop(v64,v65,v70,v67,v68)\n')
    _, blocks = basis.blocks(body)
    record_prefix = ('  v29:u64 = const() {"value":32}\n'
        '  v30:u64 = const() {"value":64}\n'
        '  v31:u64 = int.mul.wrap(v26,v30)\n'
        '  v32:u64 = int.add.wrap(v29,v31)\n'
        '  v33:u64 = call(v24,v32) {"function":"getr"}\n')
    need("".join(blocks["record"]["lines"]).startswith(record_prefix)
         and blocks["record"]["lines"][-1] ==
         '  branch v53 next(v24,v25,v26,v27,v28) selected(v24,v25,v26,v27,v51)\n',
         "complete per-record address and unchanged old-family continuation")
    # The arbitrary step may use the loop index only to locate its record.
    # Every condition after that read is a closed expression of that one opcode.
    region = blocks["record"]["lines"][len(record_prefix.splitlines()):-1]
    available = {"v33"}
    for line in region:
        name, kind, operation, arguments, extra = basis.instruction(line)
        need(set(arguments) <= available and name not in available
             and (operation == "const" or operation.startswith("compare.")
                  or operation in ("bool.and", "bool.or", "select")),
             "every arbitrary-record selector is independent of index, count and state")
        available.add(name)
    need("v53" in available, "the complete next/selected condition is in the closed opcode expression")
    exact_block(basis, body, "scan", '  v14:u64 = const() {"value":8}\n'
        '  v15:u64 = call(v12,v14) {"function":"getr"}\n'
        '  v16:u64 = const() {"value":0}\n'
        '  v17:u64 = const() {"value":0}\n'
        '  jump loop(v12,v15,v16,v13,v17)\n')
    exact_block(basis, body, "done", '  v73:u64 = const() {"value":256}\n'
        '  v74:u64 = bit.or(v71,v73)\n'
        '  v75:u64 = const() {"value":0}\n'
        '  v76:bool = compare.ne(v72,v75)\n'
        '  v77:u64 = select(v76,v74,v71)\n'
        '  ret(v77)\n')
    need(set(blocks) == {"start", "scan", "loop", "record", "selected", "next", "done", "bad"},
         "no unparsed frame-family path")
    request, state = guard.Symbol("original-frame"), guard.Symbol("original-state")
    opcode = guard.Symbol("original-full64-opcode", minimum=0, maximum=119)
    facts = []
    for family, count in itertools.product((0, 217, 220), (0, 1)):
        def getw(operands):
            need(operands == (state, 4088), "only the declared family header")
            return family

        def getr(operands):
            need(operands[0] == request, "the unchanged original frame buffer")
            if operands[1] == 8:
                return count
            need(count == 1 and operands[1] == 32, "one arbitrary record's exact declared address")
            return opcode

        vm = guard.GuardVM(actual, readers={"getw": getw, "getr": getr}, max_steps=512)
        value = vm.run("ua_frame_family", (request, state))
        need(value == family and ("ua_frame_family", "selected") not in vm.path
             and ("ua_frame_family", "bad") not in vm.path,
             "each arbitrary original record preserves family and the zero new-family flag")
        facts.append(dict(family=family, count=count, actual=vm.evidence()))
    maximum = (1048576 - 32) // 64
    need(maximum == 16383 and 32 + 64 * (maximum - 1) + 8 <= 1048576
         and maximum + 1 <= U64_MAX, "induction arithmetic cannot wrap and every read is within a validated frame")
    return dict(actual=identity(body), frame_validator=identity(actual["frame_valid"]),
        induction=dict(initial_index=0, step=1, stop="index >= validated count", maximum_count=maximum,
            arbitrary_record_opcode_interval=[0, 119], index_is_used_only_in_record_address_and_increment=True,
            arbitrary_record_guard_independent_of_index=True, family_and_seen_flag_arguments_preserved=True,
            every_original_record_routes_to_next=True, finite_and_nonwrapping=True),
        base_and_arbitrary_step_facts=facts, actual_source_body_checked=True,
        frame_loop_executed_as_full_native_test=False,
        initial_and_returned_family_values=[0, 217, 220], writes_or_allocations=False)


def entry_vm_source(raw):
    """Add only the actual read-only buffer.len primitive to a private VM copy."""
    before = '                    if op == "call":\n'
    after = ('                    if op == "buffer.len":\n'
        '                        need(kind == "usize" and len(args) == 1 and not extra, "declared original buffer length read")\n'
        '                        value = self.call("__original_buffer_length__", args)\n'
        '                    elif op == "call":\n')
    need(raw.count(before.encode()) == 1 and after.encode() not in raw, "one private read-only VM extension")
    changed = raw.replace(before.encode(), after.encode(), 1)
    need(changed.replace(after.encode(), before.encode(), 1) == raw,
         "entire private guard reader inverse")
    return changed


def boolean_vm_source(raw):
    before = '                    elif op in ("bool.and", "bool.or"):\n'
    after = ('                    elif op == "bool.not":\n'
        '                        need(kind == "bool" and len(args) == 1 and type(args[0]) is bool and not extra, "pure boolean negation")\n'
        '                        value = not args[0]\n'
        '                    elif op in ("bool.and", "bool.or"):\n')
    need(raw.count(before.encode()) == 1 and after.encode() not in raw, "one pure private boolean extension")
    changed = raw.replace(before.encode(), after.encode(), 1)
    need(changed.replace(after.encode(), before.encode(), 1) == raw,
         "entire private boolean reader inverse")
    return changed


def command_argument_domain(actual, old, basis):
    before = b'  branch v141 b9(v72,v73,v76) b10(v72,v76,v141)\n'
    after = (b'  typed_detach_opcode:u64 = const() {"value":19}\n'
        b'  typed_detach_selected_opcode:bool = compare.eq(v73,typed_detach_opcode)\n'
        b'  typed_detach_selected_dtype:bool = bool.or(v123,v138)\n'
        b'  typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)\n'
        b'  typed_detach_not_permitted:bool = bool.not(typed_detach_permitted)\n'
        b'  typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)\n'
        b'  branch typed_detach_enforce b9(v72,v73,v76) b10(v72,v76,typed_detach_enforce)\n')
    current = actual["command_argument"]
    need(current.count(after) == 1 and current.replace(after, before, 1) == old["command_argument"],
         "entire command_argument differs only in its declared typed-detach guard")
    need(old["command_argument"].count(before) == 1
         and old["command_argument"].replace(before, after, 1) == current,
         "entire command_argument forward roundtrip")
    need(actual["scalar_previous_command_argument"] == old["scalar_previous_command_argument"],
         "complete original scalar argument resolver remains unchanged")
    _, new = basis.blocks(current); _, previous = basis.blocks(old["command_argument"])
    first = '  v84:u64 = call(v72,v76) {"function":"tensor_dtype"}\n'
    need(new["b7"]["lines"][0] == previous["b7"]["lines"][0] == first,
         "guard dtype is the actual resolved original operand dtype")
    region = new["b7"]["lines"][1:-1]
    old_region = previous["b7"]["lines"][1:-1]
    available = {"v73", "v84"}
    for line in region:
        name, kind, operation, arguments, extra = basis.instruction(line)
        need(set(arguments) <= available and name not in available
             and (operation == "const" or operation.startswith("compare.")
                  or operation in ("bool.and", "bool.or", "bool.not")),
             "typed-detach decision is a closed pure function of exact opcode and operand dtype")
        available.add(name)
    def isolated(lines, result):
        return ('fn checked_argument_guard(v73:u64,v84:u64) -> (bool) effects(read) entry(start)\n'
            'block start(v73:u64,v84:u64)\n' + ''.join(lines)
            + '  ret(' + result + ')\nend\n').encode()
    new_body = isolated(region, "typed_detach_enforce")
    old_body = isolated(old_region, "v141")
    guard = load(HERE / "bounded_guard.py", GUARD, "_command_argument_boolean_guard", boolean_vm_source)
    facts = []
    for opcode, dtype in itertools.product(range(120), range(4)):
        values = []
        paths = []
        for body in (new_body, old_body):
            vm = guard.GuardVM({"checked_argument_guard": body}, max_steps=256)
            values.append(vm.run("checked_argument_guard", (opcode, dtype)))
            paths.append(vm.evidence())
        need(type(values[0]) is bool and values[0] == values[1],
             "every original opcode/dtype retains the complete old refusal decision")
        facts.append(dict(opcode=opcode, dtype=dtype, original_and_actual_refusal=values[0],
                           actual_region=paths[0], historical_region=paths[1]))
    return dict(actual=identity(current), historical=identity(old["command_argument"]),
        complete_single_guard_inverse=True, complete_forward_roundtrip=True,
        all_other_allocation_error_and_argument_resolution_bytes_unchanged=True,
        actual_guard_region=identity(new_body), historical_guard_region=identity(old_body),
        all_guard_field_origins_checked=True, opcode_interval=[0, 119], original_dtype_domain=[0, 1, 2, 3],
        complete_cases=len(facts), cases=facts, shared_guard_modified=False,
        private_pure_boolean_extension_whole_inverse=True, tensor_computation_executed=False)


def entry_protocol(actual, old, basis):
    guard = load(HERE / "bounded_guard.py", GUARD, "_command_entry_private_guard", entry_vm_source)
    args = tuple(guard.Symbol("original-entry-argument-" + str(i)) for i in range(4))
    returned = guard.Symbol("unchanged-original-entry-result", maximum=(1 << 32) - 1)
    proofs = []
    # Each buffer length is used only in its displayed one literal inequality.
    # Frame status and final reply status are each tested only against zero.
    _, rows = basis.blocks(actual["entry"])
    need(set(rows) == {"start", "frame", "state", "preflight", "run", "success", "return", "original", "refuse"},
         "complete actual outer entry block set")
    exact_block(basis, actual["entry"], "start",
        '  v4:usize = buffer.len(v1)\n'
        '  v5:u64 = int.cast(v4) {"mode":"wrap"}\n'
        '  v6:u64 = const() {"value":32}\n'
        '  v7:bool = compare.lt(v5,v6)\n'
        '  branch v7 original(v0,v1,v2,v3) frame(v0,v1,v2,v3)\n')
    exact_block(basis, actual["entry"], "state",
        '  v19:usize = buffer.len(v17)\n'
        '  v20:u64 = int.cast(v19) {"mode":"wrap"}\n'
        '  v21:u64 = const() {"value":4096}\n'
        '  v22:bool = compare.ge(v20,v21)\n'
        '  branch v22 preflight(v15,v16,v17,v18) refuse(v16)\n')
    frame_status_partition = literal_partition(basis, rows["frame"]["lines"], "v12", {0}, [("compare.eq", 0)])
    reply_status_partition = literal_partition(basis, rows["run"]["lines"], "v42", {0}, [("compare.eq", 0)])
    for reply_length, valid_frame, state_length, family, final_status in itertools.product(
            (0, 31, 32, U64_MAX), (0, 1), (4096, U64_MAX), (0, 217, 220), (0, 1)):
        writes = []
        def length(operands):
            need(len(operands) == 1 and operands[0] in (args[1], args[2]), "only original reply/state lengths")
            return reply_length if operands[0] == args[1] else state_length

        def frame(operands):
            need(operands == (args[0],), "unchanged complete frame validator argument")
            return valid_frame

        def selected_family(operands):
            need(operands == (args[0], args[2]), "unchanged complete family scanner arguments")
            return family

        def getw(operands):
            if operands == (args[2], 4088):
                return family
            need(operands == (args[1], 24), "only actual original reply status")
            return final_status

        def write_same(operands):
            need(operands == (args[2], 4088, family), "family-only idempotent header write")
            writes.append(operands)
            return 0

        def original(operands):
            need(operands == args, "all four exact original entry arguments")
            return returned

        vm = guard.GuardVM(actual,
            readers={"__original_buffer_length__": length, "frame_valid": frame,
                     "ua_frame_family": selected_family, "getw": getw},
            delegates={"putw": write_same, "ua2019_entry": original}, max_steps=512)
        result = vm.run("entry", args)
        need(result == returned and sum(c["function"] == "ua2019_entry" for c in vm.calls) == 1,
             "every admitted original entry cell retains all original arguments and return bits")
        expected_writes = 0 if reply_length < 32 or valid_frame else (2 if final_status == 0 else 1)
        need(len(writes) == expected_writes, "all actual outer writes are the declared same-value family writes")
        proofs.append(dict(reply_length=reply_length, frame_status=valid_frame, state_length=state_length,
                           family=family, final_reply_status=final_status, idempotent_writes=len(writes),
                           actual=vm.evidence()))
    return dict(actual_entry=identity(actual["entry"]), complete_cells=len(proofs), cells=proofs,
        private_guard_source_inverse_exact=True, shared_guard_source_modified=False,
        complete_length_partitions={"reply": [0, 31, 32, U64_MAX], "admitted_state": [4096, U64_MAX]},
        frame_status_partition=frame_status_partition, reply_status_partition=reply_status_partition,
        required_original_state_bytes_minimum=4096,
        required_original_family_preserved_by_legacy_domain=[0, 217, 220],
        successful_and_failed_original_reply_partitions_checked=True,
        short_reply_and_bad_frame_delegation_preserved=True,
        only_additional_writes_are_same_value_family_header=True,
        state_buffers_below4096_or_new_family_requests_not_claimed_legacy_equivalent=True,
        full_original_numeric_and_Owner_execution_still_required=True)


def lookup_domains(actual, old, guard):
    facts = []
    aliases = {}
    for name in ("scalar_peek_public", "valid"):
        alias = "rankn_previous_" + name
        restored = rename(actual[alias], alias, name)
        public_proof = None
        if name == "scalar_peek_public":
            after = (b'  peek_public_count:u64 = call(v84) {"function":"native_softmin_protocol_public_count"}\n'
                     b'  v85:u64 = const() {"value":0}\n'
                     b'  v86:bool = compare.eq(peek_public_count,v85)\n')
            before = (b'  v85:u64 = const() {"value":1}\n'
                      b'  v86:bool = compare.ne(v84,v85)\n')
            need(restored.count(after) == 1 and restored.replace(after, before, 1) == old[name],
                 "entire public-count extension inverse in the retained lookup")
            normalized = restored.replace(after, before, 1)
            need(normalized.replace(before, after, 1) == restored,
                 "entire public-count extension forward roundtrip")
            rows = []
            for public_count in (0, 1):
                vm = guard.GuardVM(actual, max_steps=128)
                value = vm.run("native_softmin_protocol_public_count", (public_count,))
                need((value == 0) == (public_count != 1), "identical old public visibility decision")
                rows.append(dict(public_count=public_count, actual=vm.evidence()))
            public_proof = dict(complete_single_region_inverse=True, actual_helper=identity(
                actual["native_softmin_protocol_public_count"]), required_original_public_counts=[0, 1],
                actual_paths=rows, encoded_new_public_counts_outside_original_domain=True)
            restored = normalized
        need(restored == old[name], "complete original lookup alias: " + name)
        aliases[alias] = dict(actual=identity(actual[alias]), original=identity(old[name]), entire_inverse=True,
                              public_count_extension=public_proof)
        state, node = guard.Symbol("original-state"), guard.Symbol("original-node-or-token")
        pointer = guard.Symbol("original-logical-descriptor-address")
        for success in (False, True):
            prior = guard.Symbol("original-nonzero-lookup-result", minimum=1) if success else 0
            def delegate(operands):
                need(operands == (state, node), "complete original lookup argument identity")
                return prior

            def dptr(operands):
                wanted = prior if name == "scalar_peek_public" else node
                need(success and operands == (state, wanted), "descriptor belongs only to the successful original result")
                return pointer

            def getw(operands):
                need(success and operands == (state, pointer), "only the declared original rank")
                return guard.Symbol("original-rank", minimum=0, maximum=4)

            vm = guard.GuardVM(actual, readers={"dptr": dptr, "getw": getw},
                               delegates={alias: delegate}, max_steps=128)
            value = vm.run(name, (state, node))
            need(value == prior and sum(c["function"] == alias for c in vm.calls) == 1,
                 "complete original zero/nonzero lookup result retained on every rank0..4")
            facts.append(dict(function=name, original_result_nonzero=success, original_rank_interval=[0, 4],
                              actual=vm.evidence()))
    return dict(complete_original_aliases=aliases, actual_paths=facts,
                no_descriptor_address_upper_bound_assumed=True,
                opaque_token_and_return_values_preserved=True,
                required_original_rank_interval=[0, 4], required_original_public_counts=[0, 1],
                extra_writes_or_errors=False)


def prove(source, canonical):
    need(sha(source) == SOURCE and sha(canonical) == CANONICAL, "complete exact source inputs")
    actual, old = functions(source), functions(canonical)
    need(len(actual) == 3398 and len(old) == 800, "full actual and historical populations")
    basis = load(HERE / "command_routes_basis.py", BASIS, "_command_original_routes")
    guard = load(HERE / "bounded_guard.py", GUARD, "_command_readonly_guard")
    for name in ("getr", "getw", "object_address", "dptr", "so_uget", "tensor_dtype", "frame_valid"):
        need(actual[name] == old[name], "complete unchanged primitive: " + name)
    result = dict(schema="heptatorch.successor3398-original-dispatch-source.r153.v1",
        source_sha256=SOURCE, canonical_source_sha256=CANONICAL, actual_functions=3398,
        status="PASS_ACTUAL_ORIGINAL_DISPATCH_CONDITIONAL_SOURCE_DOMAIN_ONLY",
        original_opcode_interval=[0, 119], retained_whole_body_inverses=actual_retained_bodies(actual, old, basis),
        actual_outer_command_prefixes=command_prefixes(actual, guard),
        actual_family_tail=command_family_suffix(actual, guard, basis),
        actual_frame_family_induction=frame_family_induction(actual, old, guard, basis),
        actual_entry=entry_protocol(actual, old, basis),
        actual_lookup_original_domain=lookup_domains(actual, old, guard),
        actual_command_argument=actual_argument_domain(actual, old, basis),
        original_actual_predicate_delegations=basis.predicate_routes(actual),
        original_actual_to_command_delegations=basis.to_command_routes(actual["to_command"], old["to_command"]),
        original_actual_logical_dispatch=basis.logical_previous_route(actual, old),
        original_actual_owner_offset=basis.original_owner_offset_path(actual, old),
        original_actual_resource_binary=actual_resource_binary(actual, old, basis),
        native_executed=False, Torch_executed=False, runtime_qualification_transferred=False,
        full_original35_qualified=False,
        remaining_required=["original request/Owner domain observations and complete source binding",
            "original dtype audit domains", "all 33 source gates",
            "same-image full35 numeric/resource/Owner/refusal readers and independent Generator gates"])
    return result


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new independent source report")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "asserted CPython3.12 isolated source proof")
    paths = [args.source.resolve(strict=True), args.canonical.resolve(strict=True), *source_paths()]
    def snapshot(path):
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete input physical identity stable during read: " + str(path))
        return dict(path=str(path), bytes=len(raw), sha256=sha(raw),
                    physical={key: getattr(after, key) for key in fields})
    bound = {str(p): snapshot(p) for p in paths}
    source, canonical = args.source.read_bytes(), args.canonical.read_bytes()
    result = prove(source, canonical)
    need(args.source.read_bytes() == source and args.canonical.read_bytes() == canonical,
         "both complete source inputs unchanged after all source proofs")
    need(bound == {str(p): snapshot(p) for p in paths}, "every entire producer and source input unchanged")
    result["whole_inputs"] = bound
    result["all_source_and_producer_inputs_unchanged"] = True
    result["interpreter"] = dict(path=sys.executable, version=sys.version,
        isolated=bool(sys.flags.isolated), no_site=bool(sys.flags.no_site),
        dont_write_bytecode=bool(sys.flags.dont_write_bytecode), assertions_enabled=__debug__)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "source_sha256", "actual_functions", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
