"""Complete original-domain proof for the actual3397 publication call.

The full original command proof remains necessary after two explicit whole
inverses. Every original opcode cell is retained except independently qualified
unary3. Success and failed validation have separate proofs. All comparisons
whose opaque operands remain undecidable are explored in both directions by
the unchanged complete partition reader. No tensor computation is performed.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

SOURCE = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
GUARD = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
PARTITION = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
BODY_PINS = json.loads("{\"int64mm2962_publish\":{\"bytes\":957,\"sha256\":\"5f9726f4556b4e3b5141f0d15cadbf05b8feda73cf40e966b75640fc95cf4be3\"},\"ranknf64legacy3_previous_int64mm2962_publish\":{\"bytes\":1866,\"sha256\":\"995035d0053f00ba8050fe4d3e623653aa69ad2903ddb9865a8ee1d0540a5115\"},\"rankndetach3227_previous_int64mm2962_publish\":{\"bytes\":1419,\"sha256\":\"7d6eb71e9d83443a644349437aaa912a3804cdb13aa17da2719c0f909847349e\"},\"ranknmm_restore_v1_previous_publish\":{\"bytes\":1247,\"sha256\":\"6e12876f40b7308f5b701303f9c03f5260921d9dde3c3e4070c867e4d115c640\"},\"ranknmmad3128_matmul_publish\":{\"bytes\":696,\"sha256\":\"67ca874803654a09bbc1563d9dc4a7414d0bd3b8f6b3cf2aa65390ebaadac8de\"},\"ranknmm_restore_v1_publish\":{\"bytes\":10254,\"sha256\":\"ebca1690a00db1eb4a1d2accf6ae808e537c7e6fd9c0cfd61cd3184387871a1e\"},\"int64mm_v2_publish\":{\"bytes\":10243,\"sha256\":\"212d6a0d692e4dccd51068abc1a92e8acbe7847243c19f4a3fc11e499251a523\"},\"ranknmmad3128_selected\":{\"bytes\":2362,\"sha256\":\"93e62309c2dba303bd10a3d8a95901d74721cc773054fbd29a050172af6e35c9\"},\"rankndetach3227_candidate\":{\"bytes\":900,\"sha256\":\"a9b40d2623a826840f216d5774d448023401d04365fe283fe36d422a283cc052\"},\"f64ranknfill3219_readonly_rankn_previous_valid\":{\"bytes\":1238,\"sha256\":\"a8de43e04b367c58d498d908d9468422d4c4a66cbaa42e1d2d7906072309f885\"},\"rankn_previous_valid\":{\"bytes\":1244,\"sha256\":\"edf3332ebd46e5646fb7a68e77ae60632b54baf2d33a349106e2de73fa009051\"},\"valid\":{\"bytes\":692,\"sha256\":\"c000e0c516eb395221d6421ce5acac12d1357c46bfa3822ec2fbaefbb9598f94\"},\"publish_tensor\":{\"bytes\":1732,\"sha256\":\"70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227\"},\"terror\":{\"bytes\":419,\"sha256\":\"ca2fb5ca86e859a3557392147009ee27974dbb7232ffa77ab448759f205e8837\"},\"dptr\":{\"bytes\":475,\"sha256\":\"627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038\"},\"getw\":{\"bytes\":809,\"sha256\":\"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a\"},\"tensor_dtype\":{\"bytes\":269,\"sha256\":\"357e064da75d4c12f9d75e51647b993a8465a50f8aa2640cd805536a227ecc18\"},\"ranknmmad3128_dtype\":{\"bytes\":387,\"sha256\":\"e972234f0d6d648be6e95906f66b790b9ae58ad42958d209f53b82dc41e2e059\"},\"ranknmm_restore_v1_dtype\":{\"bytes\":596,\"sha256\":\"ccea3dc31549439ae392f336d6b173c3e4d9d6f08ff609c4c024f41571fd4d5e\"},\"object_address\":{\"bytes\":607,\"sha256\":\"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549\"},\"so_data_base\":{\"bytes\":227,\"sha256\":\"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5\"},\"so_uget\":{\"bytes\":827,\"sha256\":\"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf\"}}")
READONLY_NAMES = ["dptr","f64ranknfill3219_readonly_rankn_previous_valid","getw","object_address","so_data_base","so_uget","tensor_dtype"]
READONLY_OPS = ["bit.and","bit.or","buffer.load","call","compare.eq","compare.ge","compare.lt","compare.ne","const","int.add.wrap","int.cast","int.mul.wrap","int.shl.checked","int.shr.checked"]
LEGACY = "softmin_protocol_previous_command"
U64_MAX = (1 << 64) - 1

def need(value, message):
    if not value:
        raise ValueError("original3397 publication domain: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def renamed(raw, before, after):
    source, target = ("fn " + before + "(").encode(), ("fn " + after + "(").encode()
    need(raw.startswith(source) and raw.count(source) == 1, "one complete declared alias header")
    value = raw.replace(source, target, 1)
    need(value.replace(target, source, 1) == raw, "complete alias header inverse")
    return value

def import_pinned(path, sha, name):
    path = Path(path)
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == sha, "complete frozen helper: " + path.name)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(path.read_bytes() == raw, "complete helper remained unchanged through import")
    return module

def readonly_closure(actual, guard):
    pending = ["f64ranknfill3219_readonly_rankn_previous_valid", "dptr", "getw", "tensor_dtype"]
    seen = set()
    records = {}
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        parsed_name, first, blocks = guard.parse(actual[name])
        need(parsed_name == name, "complete reader function header")
        operations, calls = set(), set()
        for parameters, lines in blocks.values():
            for line in lines:
                if guard.EDGE.fullmatch(line) or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n", line):
                    continue
                m = guard.ASSIGN.fullmatch(line)
                need(m is not None, "complete reader instruction")
                operation = m[3]
                need(operation in READONLY_OPS, "no write or unknown operation in complete reader closure")
                operations.add(operation)
                if operation == "call":
                    extra = json.loads(m[5])
                    need(set(extra) == {"function"}, "one complete read-only callee")
                    calls.add(extra["function"])
        pending.extend(calls)
        records[name] = dict(body=identity(actual[name]), calls=sorted(calls), operations=sorted(operations))
    need(seen == set(READONLY_NAMES), "all complete read-only callees, including unused branches")
    return records

def proof(actual, old, basis, here=None):
    here = Path(here) if here is not None else Path(__file__).resolve().parent
    need(len(actual) == 3397 and len(old) == 800, "entire actual and original function inventories")
    for name, expected in BODY_PINS.items():
        need(identity(actual[name]) == expected, "entire actual publication body: " + name)
    need(actual["publish_tensor"] == old["publish_tensor"], "complete original publisher remains byte exact")
    need(renamed(actual["rankn_previous_valid"], "rankn_previous_valid", "valid") == old["valid"],
         "the complete old validator is retained without any callee replacement")
    for name in ("terror", "dptr", "getw", "object_address", "so_uget", "so_data_base", "tensor_dtype"):
        need(actual[name] == old[name], "entire original primitive remains unchanged: " + name)

    partition = import_pinned(here / "fe_partition.py", PARTITION, "_publication_complete_partition")
    guard = partition.load_guard(here / "bounded_guard.py")
    closure = readonly_closure(actual, guard)

    readonly = actual["f64ranknfill3219_readonly_rankn_previous_valid"]
    restored = renamed(readonly, "f64ranknfill3219_readonly_rankn_previous_valid", "rankn_previous_valid")
    replacements = (
        (b'  v26:u64 = const() {"value":0}\n', b'  v26:u64 = call(v21,v25) {"function":"terror"}\n'),
        (b'  v38:u64 = const() {"value":0}\n', b'  v38:u64 = call(v33,v37) {"function":"terror"}\n'),
    )
    for before, after in replacements:
        need(restored.count(before) == 1 and after not in restored, "one declared read-only failure return")
        restored = restored.replace(before, after, 1)
    need(restored == actual["rankn_previous_valid"], "entire read-only validator inverse")
    forward = restored
    for before, after in reversed(replacements):
        forward = forward.replace(after, before, 1)
    forward = renamed(forward, "rankn_previous_valid", "f64ranknfill3219_readonly_rankn_previous_valid")
    need(forward == readonly, "entire read-only validator forward roundtrip")

    S = guard.Symbol("original-state")
    N = guard.Symbol("original-result-node")
    L = guard.Symbol("original-left-parent")
    R = guard.Symbol("original-right-parent")
    NEXT = guard.Symbol("original-next-node")
    ERROR = guard.Symbol("original-error-word")
    OWNED = guard.Symbol("original-owned-word")
    RANK = guard.Symbol("original-rank", minimum=0, maximum=4)
    DTYPE = guard.Symbol("original-dtype", minimum=0, maximum=3)
    KIND = guard.Symbol("original-kind")
    REQUIRES = guard.Symbol("original-requires-grad")
    TOKEN = guard.Symbol("unchanged-original-publication-result")
    descriptors = {
        N: guard.Symbol("descriptor-result"),
        L: guard.Symbol("descriptor-left"),
        R: guard.Symbol("descriptor-right"),
    }

    def descriptor(args):
        need(len(args) == 2 and args[0] == S and args[1] in descriptors,
             "only exact original result/parent descriptor reads")
        return descriptors[args[1]]

    def metadata(args):
        need(len(args) == 2 and args[0] == S and isinstance(args[1], guard.Symbol),
             "only explicitly resolved descriptor word reads")
        address = args[1]
        need(address.name in {x.name for x in descriptors.values()}, "one admitted descriptor")
        if address.offset == 0:
            return guard.Symbol(address.name + "-rank", minimum=0, maximum=4)
        need(address.name == descriptors[N].name, "parent metadata is limited to its complete rank word")
        fields = {32: REQUIRES, 40: KIND, 48: L, 56: R, 576: DTYPE}
        need(address.offset in fields, "no unspecified original metadata assumption")
        return fields[address.offset]

    def successful_validator(args):
        need(args == (S, N), "repeated validator uses the same original state and result node")
        return 1

    def failed_validator(args):
        need(args == (S, N), "the shared effectful failed validator receives unchanged arguments")
        return 0

    def read_only_validator(args):
        need(args == (S, N), "read-only detach probe preserves its original arguments")
        return guard.Symbol("read-only-valid-result", minimum=0, maximum=1)

    def publish(args):
        need(args == (S, N), "the exact original publication arguments reach the retained body")
        return TOKEN

    facts = []

    def record(name, root, args, make_vm, check, **kwargs):
        value = partition.complete(guard, make_vm, root, args, check,
                                   maximum_leaves=128, maximum_attempts=511, **kwargs)
        facts.append(dict(name=name, root=root, partition=value))
        return value

    def validator_read(args):
        need(len(args) == 2 and args[0] == S, "validator reads only original state")
        if args[1] == 0:
            return ERROR
        if args[1] == 8:
            return NEXT
        need(args[1] == guard.add(descriptors[N], 304), "only the original ownership word")
        return OWNED

    def original_terror(args):
        need(args == (S, 1), "the complete old validator retains its exact error argument")
        return 0

    # The terminal value of the unchanged terror body is exactly zero on both
    # branches. No claim that the failure path is read-only is made.
    _, _, terror_blocks = guard.parse(actual["terror"])
    need(terror_blocks["b3"][1] == [
        '  v13:u64 = const() {"value":0}\n', '  ret(v13)\n'],
        "the original error primitive returns exactly zero")

    def check_validation(value, vm):
        need(type(value) is int and value in (0, 1), "complete boolean range of the original validator")
        effects = [c for c in vm.calls if c["function"] == "terror"]
        need(not effects if value == 1 else len(effects) <= 1,
             "success has no writes; every failure keeps its original error call")
        return dict(result=value, success_read_only=value != 1 or not effects,
                    complete_original_error_body=identity(actual["terror"]),
                    effectful_error_calls=len(effects))

    record("all-original-validation-results-and-effectful-failures", "rankn_previous_valid", (S, N),
           lambda: guard.GuardVM(actual,
               readers={"getw": validator_read, "dptr": descriptor},
               delegates={"terror": original_terror}, max_steps=256),
           check_validation)

    for answer in (0, 1):
        def make_valid(answer=answer):
            def retained(args):
                need(args == (S, N), "actual valid delegates exact original inputs")
                return answer
            return guard.GuardVM(actual, readers={"getw": metadata, "dptr": descriptor},
                                 delegates={"rankn_previous_valid": retained}, max_steps=128)
        def check_valid(value, vm, answer=answer):
            need(value == answer and sum(c["function"] == "rankn_previous_valid" for c in vm.calls) == 1,
                 "actual valid preserves the old result and all old failure effects")
            return dict(original_result=answer, actual_result=value, rank_interval=[0, 4])
        record("actual-valid-preserves-original-result-" + str(answer), "valid", (S, N), make_valid, check_valid)

    def candidate_vm():
        return guard.GuardVM(actual,
            readers={"getw": metadata, "dptr": descriptor,
                     "f64ranknfill3219_readonly_rankn_previous_valid": read_only_validator}, max_steps=256)
    def candidate_check(value, vm):
        need(value == 0 and not any(c["function"] == "f64ranknfill3219_readonly_ranknmmad3128_any" for c in vm.calls),
             "all original ranks exclude the detach extension without writes")
        return dict(returned_zero=True, complete_readonly_closure_checked=True, rank_interval=[0, 4])
    record("detach19-entire-original-rank-domain", "rankndetach3227_candidate", (S, N), candidate_vm, candidate_check)

    def selected_vm():
        return guard.GuardVM(actual,
            readers={"getw": metadata, "dptr": descriptor, "rankn_previous_valid": successful_validator},
            inline={"ranknmmad3128_dtype"}, max_steps=512)
    def selected_check(value, vm):
        need(value == 0, "every metadata partition with both original parent ranks excludes rankN matmul AD")
        return dict(returned_zero=True, all_kind_requires_parent_and_dtype_branches_completed=True,
                    both_parent_rank_intervals=[0, 4])
    record("matmul32-all-original-parent-metadata", "ranknmmad3128_selected", (S, N), selected_vm, selected_check)

    chain = {
        "int64mm2962_publish", "ranknf64legacy3_previous_int64mm2962_publish",
        "rankndetach3227_previous_int64mm2962_publish", "ranknmm_restore_v1_previous_publish",
        "ranknmmad3128_matmul_publish", "ranknmm_restore_v1_publish", "int64mm_v2_publish",
        "ranknmmad3128_selected", "rankndetach3227_candidate", "tensor_dtype",
        "ranknmmad3128_dtype", "ranknmm_restore_v1_dtype",
    }

    def chain_vm():
        return guard.GuardVM(actual,
            readers={"getw": metadata, "dptr": descriptor, "rankn_previous_valid": successful_validator,
                     "f64ranknfill3219_readonly_rankn_previous_valid": read_only_validator},
            inline=chain, delegates={"publish_tensor": publish}, max_steps=2048)

    def chain_check(value, vm):
        calls = [c for c in vm.calls if c["function"] == "publish_tensor"]
        need(value == TOKEN and len(calls) == 1 and calls[0]["arguments"] == (S, N),
             "one exact retained publisher and its complete unchanged return")
        need(not any(c["function"] in {"terror", "ranknmmad3128_publish", "rankn_descriptor_valid"}
                     for c in vm.calls), "no new mutating or rankN branch before retained publication")
        return dict(one_complete_original_publisher=True, exact_argument_order=True,
                    original_result_preserved=True, prior_successful_validation_is_read_only=True)

    cells = ((0, 2), (4, 18), (19, 19), (20, 31), (32, 32), (33, 119))
    covered = [value for lo, hi in cells for value in range(lo, hi + 1)]
    need(covered == [value for value in range(120) if value != 3],
         "entire original opcode population, with only the declared independent unary3 exclusion")
    for lo, hi in cells:
        opcode = lo if lo == hi else guard.Symbol("original-opcode-" + str(lo) + "-" + str(hi),
                                                 minimum=lo, maximum=hi)
        record("all-original-publication-opcodes-" + str(lo) + "-" + str(hi),
               "int64mm2962_publish", (S, N, opcode), chain_vm, chain_check)

    failed = []
    for name in ("int64mm2962_publish", "publish_tensor"):
        def make_failed(name=name):
            return guard.GuardVM(actual,
                readers={"getw": metadata, "dptr": descriptor},
                inline=chain | {"valid"},
                delegates={"rankn_previous_valid": failed_validator}, max_steps=512)
        def check_failed(value, vm):
            boundary = [c for c in vm.calls if c["function"] == "rankn_previous_valid"]
            need(value == 0 and len(boundary) == 1 and boundary[0]["arguments"] == (S, N),
                 "one identical effectful failed validation and the same zero result")
            need(not any(c["function"] in {"retained_row", "retained_publish_original", "so_uput", "terror"}
                         for c in vm.calls),
                 "no publication or additional error after the shared failed validator")
            return dict(shared_effectful_validator=identity(actual["rankn_previous_valid"]),
                        exact_old_error_side_effects_preserved=True, result=0)
        failed.append(record("failed-matmul32-publication-" + name, name,
                             (S, N, 32) if name == "int64mm2962_publish" else (S, N),
                             make_failed, check_failed))

    entry = renamed(actual["ua2019_entry"], "ua2019_entry", "entry")
    entry_proof = basis.entry_guard(entry, old["entry"])
    command = renamed(actual[LEGACY], LEGACY, "command")
    changes = (
        (b'"function":"native_parameterized_elu_unary"', b'"function":"native_parameterized_leaky_unary"'),
        (b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n',
         b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'),
    )
    normalized = command
    inverse = []
    for current, previous in changes:
        need(normalized.count(current) == 1 and previous not in normalized, "one explicit complete command change")
        normalized = normalized.replace(current, previous, 1)
        inverse.append(dict(current=current.decode(), previous=previous.decode()))
    replay = normalized
    for current, previous in reversed(changes):
        need(replay.count(previous) == 1, "one complete command inverse replay target")
        replay = replay.replace(previous, current, 1)
    need(replay == command, "entire command roundtrip without any other changed byte")
    command_proof = basis.command_guard(normalized, old["command"])
    _, new_blocks = basis.blocks(normalized)
    _, old_blocks = basis.blocks(old["command"])
    need(all(new_blocks[n]["raw"] == old_blocks[n]["raw"] for n in ("b119", "b120", "b122")),
         "whole original error-before-publication, opcode-mask and publication blocks preserved")
    total_leaves = sum(row["partition"]["leaf_count"] for row in facts)
    need(all(row["partition"]["unfinished_branches"] == row["partition"]["discarded_branches"] == 0
             for row in facts), "no incomplete or discarded symbolic partition")
    return dict(schema="heptatorch.actual3397-original-publisher-domain.r150.v1",
        status="PASS_COMPLETE_ORIGINAL_PUBLICATION_SOURCE_DOMAIN",
        actual_source_sha256=SOURCE, canonical_source_sha256=CANONICAL,
        actual_body_pins=BODY_PINS, complete_readonly_closure=closure,
        whole_readonly_validator_inverse=True, whole_readonly_validator_forward_roundtrip=True,
        original_opcode_interval=[0, 119], independently_qualified_excluded_unary_opcode=3,
        opcode19_detach_and_opcode32_matmul_both_included=True,
        original_rank_interval=[0, 4], all_referenced_original_parent_ranks=[0, 4],
        original_dtype_domain=[0, 1, 2, 3], complete_cases=len(facts), complete_leaves=total_leaves,
        no_concrete_numeric_samples_used_as_a_source_domain_proof=True,
        partitions=facts, complete_command_inverses=inverse,
        entire_actual_command_forward_roundtrip=True,
        original_entry_predicate=entry_proof, original_command_predicate=command_proof,
        exact_original_publisher=identity(actual["publish_tensor"]),
        validation_failures_preserve_the_same_effectful_boundary=True,
        successful_repeated_validation_reads_only_unchanged_state=True,
        original_source_domain_observations_still_required=True,
        native_executed=False, Torch_executed=False, original_numeric_predicates_modified=False,
        historical_alias_presented_as_actual_entry=False, full_original35_qualified=False)

def retained_bodies(actual, old, basis):
    return proof(actual, old, basis)
