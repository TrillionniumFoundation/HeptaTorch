"""Execute complete HIA SOURCE controls for I64 heaviside, retaining fixed divrem ancestry."""
import copy
import hashlib
import json
from pathlib import Path
import types

MASK = (1 << 64) - 1
MIN = -(1 << 63)
MAX = (1 << 63) - 1
FIXED = json.loads(r'''{"original_input":{"path":"continuation/i64_signed_divrem_v1/input.json","blob_sha":"6a248d9b82ed125cf8f4996f9c36176ec92ef839","bytes":23802,"sha256":"1afd5c20fd6829b66f559c7b3839f5b659df840533e2ccdd9dcebb4713aa1493"},"original_apply":{"path":"continuation/i64_signed_divrem_v1/apply_repair.py","blob_sha":"07786a647c714583a37faf1497f9d3e47e449d99","bytes":19509,"sha256":"8ffadf97a1d4ada35e8fa9ce22070ccda32c77a8873fe16c802b090f3678aeba"},"original_source":{"path":"continuation/i64_signed_divrem_v1/source_controls.py","blob_sha":"b0d8058c9201a0784261a3fc3ca35c0bed3fd1d3","bytes":14013,"sha256":"e5142f7153a14499981892c66a17701ed88d5ac852d23035a06f3d85a48e98e6"},"original_cases":{"path":"continuation/i64_signed_divrem_v1/cases.py","blob_sha":"55e9856d9141e62dc149687e7022645538f0ccda","bytes":7563,"sha256":"0d1d5512f1272d47b076dcf521da01d77a1193a651b1860bbe2b650796be0e3a"},"command_interpreter":{"path":"continuation/i64_bitwise_shift_v1/source_controls.py","blob_sha":"cefbd09050b227fd0bba9bbb8658079b47141840","bytes":17932,"sha256":"e9c1f729580ef5da0492b8591e762ad7d19c6c67ad91dd55fce96162799b925e"},"upstream":{"path":"continuation/i64_bitwise_shift_v1/reference/BinaryOpsKernel.cpp","blob_sha":"1590e2ae24c75bb7c107bdc7d8996e25680b9b8c","bytes":57901,"sha256":"c0f2ca371d53453c95eb7cceb8bddf757ef32b56921595c2ecb2ae43ac5c9a4c"}}''')
INCREMENTAL_ROUTES = json.loads(r'''[{"name":"rankn_i64_binary_combine","owner_unit":"scan3920v1_08","before":{"path":"continuation/i64_signed_divrem_v1/hia/rankn_i64_binary_combine.after.hepta","blob_sha":"ca70326ce2fa9869e37ac07260b706893092ace0","bytes":3487,"sha256":"cb0f5e90f8fdeb2634d97be27cf79b8681b86747a71e3917ca397904d88ad58d"},"edits":[{"count":1,"before":"fn rankn_i64_binary_combine(action:u64,left:u64,right:u64) -> (u64) effects(read,write,trap) entry(start)\n","after":"fn rankn_i64_binary_combine(hv_action:u64,hv_left:u64,hv_right:u64) -> (u64) effects(read,write,trap) entry(heaviside_gate)\nblock heaviside_gate(hv_action:u64,hv_left:u64,hv_right:u64)\n  heaviside_action:u64 = const() {\"value\":7}\n  is_heaviside:bool = compare.eq(hv_action,heaviside_action)\n  branch is_heaviside heaviside_value(hv_left,hv_right) start(hv_action,hv_left,hv_right)\nblock heaviside_value(hs_left:u64,hs_right:u64)\n  hs_zero:u64 = const() {\"value\":0}\n  hs_one:u64 = const() {\"value\":1}\n  hs_sign:u64 = const() {\"value\":9223372036854775808}\n  input_zero:bool = compare.eq(hs_left,hs_zero)\n  input_nonnegative:bool = compare.lt(hs_left,hs_sign)\n  indicator:u64 = select(input_nonnegative,hs_one,hs_zero)\n  heaviside_result:u64 = select(input_zero,hs_right,indicator)\n  ret(heaviside_result)\n"}],"after":{"path":"continuation/i64_heaviside_v1/hia/rankn_i64_binary_combine.after.hepta","blob_sha":"68faf23c8b3567f4d4fc8337389932db2aaae08a","bytes":4184,"sha256":"23790e0299fa9157d593fb445a37b72023ad3cd6b46d7785e31a393ce2e58394"}},{"name":"rankn_i64_default_command","owner_unit":"scan3920v1_13","before":{"path":"continuation/i64_signed_divrem_v1/hia/rankn_i64_default_command.after.hepta","blob_sha":"4b8949c27c26ee49e47ff9c5c911d8a5ba506b54","bytes":3798,"sha256":"5641c885467b0dcdec030b4d0e1574f3e821ad87b64cfa53289e88d6b332ea5d"},"edits":[{"count":1,"before":"  ac_six:u64 = const() {\"value\":6}\n  above_floor:bool = compare.ge(operation,ac_one)\n  below_ceiling:bool = compare.le(operation,ac_six)\n","after":"  ac_seven:u64 = const() {\"value\":7}\n  above_floor:bool = compare.ge(operation,ac_one)\n  below_ceiling:bool = compare.le(operation,ac_seven)\n"}],"after":{"path":"continuation/i64_heaviside_v1/hia/rankn_i64_default_command.after.hepta","blob_sha":"ff27af02dfed4cc7f9b5de0217eee0e0e7955f59","bytes":3802,"sha256":"de7a4d458264f625951b46c11a417e05e8bc21047a03f20a83248d0773f68d1b"}}]''')
KERNEL = "void heaviside_kernel(TensorIteratorBase& iter) {\n  AT_DISPATCH_ALL_TYPES_AND3(\n      kHalf, kBool, kBFloat16, iter.dtype(), \"heaviside_cpu\", [&]() {\n        cpu_kernel(iter, [](scalar_t a, scalar_t b) -> scalar_t {\n          return a == 0 ? b : static_cast<scalar_t>(a > 0);\n        });\n      });\n}\n".encode("ascii")
KERNEL_OFFSET = 47491
TARGETS = ("rankn_i64_binary_combine", "rankn_i64_default_fill", "rankn_i64_default_command")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(custody, repository, pin, name):
    raw = custody.read(repository / pin["path"], pin, 1 << 20)
    value = types.ModuleType(name)
    value.__file__ = str(repository / pin["path"])
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def scalar_controls(D, old, current, C):
    values = sorted(set(range(-33, 34)) | {MIN, MIN + 1, MIN + 2, MAX, MAX - 1, MAX - 2,
                    -(1 << 62), 1 << 62, -(1 << 53), 1 << 53,
                    -(1 << 32), 1 << 32, -(1 << 31), 1 << 31})
    need(len(values) == 81, "same complete81 signed-divrem witnesses")
    trace = hashlib.sha256()
    old_comparisons, guards, new_comparisons = 0, 0, 0
    for left in values:
        for right in values:
            words = [left & MASK, right & MASK]
            for action in C.ACTIONS:
                prior = D.execute_pure(old, [action, *words])
                actual = D.execute_pure(current, [action, *words])
                if 4 <= action <= 6 and right == 0:
                    need(prior == actual == 0, "all original internal zero guards retained")
                    guards += 1
                else:
                    expected = C.scalar_expected(action, left, right) & MASK
                    need(prior == actual == expected, "all original actions1-6 on final HIA body")
                    old_comparisons += 1
                trace.update(("%d:%016x:%016x:%016x\n" % (action, *words, actual)).encode())
            actual = D.execute_pure(current, [7, *words])
            expected = (right if left == 0 else int(left > 0)) & MASK
            need(actual == expected, "heaviside exact signed I64 kernel contract")
            new_comparisons += 1
            trace.update(("7:%016x:%016x:%016x\n" % (*words, actual)).encode())
    need((old_comparisons, guards, new_comparisons) == (39123, 243, 6561),
         "all original and new scalar comparison populations")
    return dict(operand_values_decimal=[str(v) for v in values], original_nonzero_comparisons=old_comparisons,
                original_internal_zero_guards=guards, heaviside_comparisons=new_comparisons,
                complete_transcript_sha256=trace.hexdigest(), source_contract_not_Torch_observation=True)


def command_observation(S, program, version, action, reserves=(0, 0, 0), handles=(11, 22)):
    record = {8: version, 16: action, 24: handles[0], 32: handles[1],
              40: reserves[0], 48: reserves[1], 56: reserves[2]}
    observed, error = [], 0

    def call(name, values):
        nonlocal error
        observed.append([name, ["%016x" % value if type(value) is int else value for value in values]])
        if name == "getr":
            need(values[0] == "request" and values[1] in record, "command reads only complete fixed fields")
            return record[values[1]]
        if name == "r43_local_getw_scan3920v1_13":
            need(values == ["owner", 8], "command reads only original node count")
            return 99
        if name == "rankn_lookup":
            need(values[0] == "owner", "lookup owner")
            return {11: 101, 22: 202, 0: 0}[values[1]]
        if name == "rankn_i64_default_tensor":
            need(values == ["owner", 101, 202, action], "exact tensor dispatch arguments")
            return 303
        if name == "rankn_created_result":
            need(values == ["owner", 303, 99], "exact created result arguments")
            return 404
        if name == "rankn_i64_default_emit_response":
            need(values[:3] == ["owner", "output", 128] and values[3:] in ([404, 0], [0, 0]),
                 "exact original response arguments")
            return 512
        if name == "terror":
            need(values == ["owner", 7], "original format error code")
            error = 7
            return 0
        raise ValueError("unexpected SOURCE call: " + name)

    result = S.execute(program, ["request", "output", "owner", 0, 128, 0], call)
    return dict(result=result, error=error, calls=observed)


def command_controls(S, before, after):
    old, current = S.parse(before), S.parse(after)
    observations, preserved = [], 0
    actions = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 1 << 63, MASK)
    for version in (0, 1, 2, MASK):
        for action in actions:
            for reserves in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
                prior = command_observation(S, old, version, action, reserves)
                actual = command_observation(S, current, version, action, reserves)
                expected = version == 1 and 1 <= action <= 7 and reserves == (0, 0, 0)
                dispatch = [row for row in actual["calls"] if row[0] == "rankn_i64_default_tensor"]
                need(bool(dispatch) == expected and actual["error"] == (0 if expected else 7),
                     "exact1-7 dispatch; original version/reserved/action rejection")
                if action != 7 or version != 1:
                    need(prior == actual, "whole original command trace unchanged")
                    preserved += 1
                elif expected:
                    need(prior["error"] == 7 and not any(row[0] == "rankn_lookup" for row in prior["calls"]),
                         "old public command really refused newly introduced action7")
                observations.append(dict(version_word_hex="%016x" % version, action_word_hex="%016x" % action,
                    reserved=list(reserves), expected_admission=expected,
                    original_observation=prior, final_observation=actual))
    missing = []
    for action in range(1, 8):
        for handles in ((0, 22), (11, 0)):
            actual = command_observation(S, current, 1, action, handles=handles)
            need(not any(row[0] == "rankn_i64_default_tensor" for row in actual["calls"]),
                 "failed lookup cannot enter new or inherited arithmetic")
            if action <= 6:
                need(actual == command_observation(S, old, 1, action, handles=handles),
                     "complete original missing-handle flow preserved")
            missing.append(dict(action=action, handles=list(handles), observation=actual))
    need(len(observations) == 192 and preserved == 188 and len(missing) == 14,
         "complete protocol boundary populations")
    return dict(complete_command_observations=observations, unchanged_original_trace_pairs=preserved,
                complete_missing_handle_observations=missing,
                callbacks_are_SOURCE_observers_not_actual_Owner_transactions=True)


def fill_observation(D, S, pure, fill, action, left, right):
    need(len(left) == len(right) and len(left) <= 2, "bounded SOURCE fill fixture")
    count = len(left)
    pointers = {11: 1000, 22: 2000, 33: 3000}
    fixed = {1000: 1, 2000: 1, 3000: 1, 3008: count, 1016: 10000, 2016: 20000}
    calls, combines, stores = [], [], []
    status = 0

    def evidence(value):
        return "%016x" % value if type(value) is int else value

    def call(name, args):
        nonlocal status
        calls.append(dict(function=name, arguments=[evidence(v) for v in args]))
        if name == "rankn_i64_binary_available":
            need(args[0] == "owner" and args[1] in (11, 22), "original input availability")
            return max(1, count)
        if name == "dptr":
            need(args[0] == "owner" and args[1] in pointers, "original descriptor")
            return pointers[args[1]]
        if name == "r43_local_getw_scan3920v1_08":
            need(args[0] == "owner", "original whole word reader")
            at = args[1]
            if at in fixed:
                return fixed[at]
            for base, values in ((10000, left), (20000, right)):
                if base <= at < base + 8 * len(values) and (at - base) % 8 == 0:
                    return values[(at - base) // 8] & MASK
            raise ValueError("unexpected SOURCE owner address")
        if name == "rankn_shape_base":
            need(args[0] == "owner" and args[1] in pointers, "shape provenance")
            return pointers[args[1]] + 100
        if name == "rankn_stride_base":
            need(args[0] == "owner" and args[1] in (11, 22), "stride provenance")
            return pointers[args[1]] + 200
        if name == "rankn_checked_broadcast_offset":
            need(args[:4] == ["owner", 1, 3100, 1] and args[4:6] in ([1100, 1200], [2100, 2200]) and
                 0 <= args[6] < count and args[7] == max(1, count), "unchanged checked offset ABI")
            return args[6] + 1
        if name == "rankn_i64_binary_combine":
            need(args[0] == action, "unchanged complete action reaches combine")
            value = D.execute_pure(pure, args)
            combines.append(dict(action=action, left_word_hex="%016x" % args[1],
                                 right_word_hex="%016x" % args[2], result_word_hex="%016x" % value))
            return value
        if name == "rankn_i64_default_store":
            need(args[:2] == ["owner", 33] and args[2] == len(stores), "original sequential store ABI")
            stores.append(dict(index=args[2], word_hex="%016x" % args[3]))
            return 1
        if name == "terror":
            need(args == ["owner", 7], "unchanged original integral-zero status")
            status = 7
            return 0
        raise ValueError("unrecognized SOURCE call " + name)

    result = S.execute(fill, ["owner", 11, 22, 33, action], call)
    return dict(result=result, error=status, complete_calls=calls, complete_combines=combines,
                complete_stores=stores)


def fill_controls(D, S, old_pure, new_pure, fill_raw, C):
    fill = S.parse(fill_raw)
    rows, inherited = [], 0
    for left in (-1, 0, 1):
        for right in (0, -7, MIN, MAX):
            for action in range(1, 8):
                actual = fill_observation(D, S, new_pure, fill, action, [left], [right])
                rejected = 4 <= action <= 6 and right == 0
                need(actual["error"] == (7 if rejected else 0) and actual["result"] == int(not rejected),
                     "exact fill error/result distinction")
                if rejected:
                    need(actual["complete_stores"] == [] and actual["complete_combines"] == [],
                         "zero divisor is rejected before arithmetic/store")
                else:
                    expected = (right if left == 0 else int(left > 0)) if action == 7 else C.scalar_expected(action, left, right)
                    need(actual["complete_stores"] == [dict(index=0, word_hex="%016x" % (expected & MASK))],
                         "complete stored raw word, including rhs0/MIN/MAX")
                if action <= 6:
                    need(actual == fill_observation(D, S, old_pure, fill, action, [left], [right]),
                         "all inherited complete fill traces preserved")
                    inherited += 1
                rows.append(dict(action=action, left_decimal=str(left), right_decimal=str(right),
                                 complete_observation=actual))
    for action in (4, 5, 6):
        actual = fill_observation(D, S, new_pure, fill, action, [-7, MIN], [3, 0])
        need(actual == fill_observation(D, S, old_pure, fill, action, [-7, MIN], [3, 0]) and
             actual["error"] == 7 and len(actual["complete_stores"]) == 1,
             "unchanged late-zero prefix before outer Owner rollback")
        rows.append(dict(action=action, kind="late-zero", complete_observation=actual))
        inherited += 1
    for action in range(1, 8):
        actual = fill_observation(D, S, new_pure, fill, action, [], [])
        need(actual["result"] == 1 and actual["error"] == 0 and not actual["complete_stores"]
             and not actual["complete_combines"], "empty fill never observes any divisor")
        if action <= 6:
            need(actual == fill_observation(D, S, old_pure, fill, action, [], []),
                 "inherited empty fill trace")
            inherited += 1
        rows.append(dict(action=action, kind="empty", complete_observation=actual))
    need(len(rows) == 94 and inherited == 81, "complete fill populations")
    return dict(complete_observations=rows, original_trace_pairs=inherited,
                complete_original_fill_body_unchanged=True,
                actual_outer_Owner_rollback_still_requires_native_worker=True)


def mutation_controls(D, S, current_raw, command_raw, fill_raw, signatures):
    tests = [
        ("new-action-dispatch", b'heaviside_action:u64 = const() {"value":7}',
         b'heaviside_action:u64 = const() {"value":4}', (7, 0, MIN)),
        ("zero-branch", b"input_zero:bool = compare.eq(hs_left,hs_zero)",
         b"input_zero:bool = compare.ne(hs_left,hs_zero)", (7, 0, MIN)),
        ("signed-order", b"input_nonnegative:bool = compare.lt(hs_left,hs_sign)",
         b"input_nonnegative:bool = compare.ge(hs_left,hs_sign)", (7, -1, 0)),
        ("positive-boundary", b'hs_sign:u64 = const() {"value":9223372036854775808}',
         b'hs_sign:u64 = const() {"value":9223372036854775807}', (7, MAX, 0)),
        ("zero-keeps-values", b"select(input_zero,hs_right,indicator)",
         b"select(input_zero,hs_zero,indicator)", (7, 0, MIN)),
        ("indicator-word", b"select(input_nonnegative,hs_one,hs_zero)",
         b"select(input_nonnegative,hs_zero,hs_one)", (7, 1, MIN)),
        ("original-floor-adjustment", b"int.sub.wrap(trunc_quotient,floor_adjustment)",
         b"int.add.wrap(trunc_quotient,floor_adjustment)", (4, -7, 3)),
        ("original-remainder-sign", b"select(adjust_floor,shifted_remainder,trunc_remainder)",
         b"select(adjust_floor,trunc_remainder,trunc_remainder)", (5, -7, 3)),
        ("original-fmod-sign", b"select(left_negative,negative_remainder,remainder_magnitude)",
         b"select(left_negative,remainder_magnitude,remainder_magnitude)", (6, -7, 3)),
    ]
    valid = D.parse_function(current_raw, signatures)
    results = []
    for label, before, after, values in tests:
        need(current_raw.count(before) == 1, "one complete semantic mutation")
        mutated = D.parse_function(current_raw.replace(before, after), signatures)
        arguments = [values[0], values[1] & MASK, values[2] & MASK]
        expected, actual = D.execute_pure(valid, arguments), D.execute_pure(mutated, arguments)
        need(expected != actual, "semantic control detects concrete mutant")
        results.append(dict(name=label, expected_rejection=True, action=values[0],
                            left_word_hex="%016x" % arguments[1], right_word_hex="%016x" % arguments[2],
                            correct_word_hex="%016x" % expected, mutant_word_hex="%016x" % actual))
    needle = b'fmod_action:u64 = const() {"value":6}'
    need(fill_raw.count(needle) == 1, "one unchanged division ceiling")
    mutated = S.parse(fill_raw.replace(needle, b'fmod_action:u64 = const() {"value":7}'))
    observed = fill_observation(D, S, valid, mutated, 7, [0], [0])
    need(observed["error"] == 7 and not observed["complete_stores"],
         "real final fill control rejects accidentally widened division guard")
    results.append(dict(name="new-action-must-not-enter-divrem-zero-guard",
                        expected_rejection=True, complete_mutated_observation=observed))
    needle = b'ac_seven:u64 = const() {"value":7}'
    need(command_raw.count(needle) == 1, "one exact current action ceiling")
    for value, action, expected_error in ((6, 7, 7), (8, 8, 0)):
        mutated = S.parse(command_raw.replace(needle, ('ac_seven:u64 = const() {"value":%d}' % value).encode()))
        observed = command_observation(S, mutated, 1, action)
        need(observed["error"] == expected_error, "specific narrowed/widened protocol mutant reached")
        results.append(dict(name="action-ceiling-%d" % value, expected_rejection=True,
                            complete_mutated_observation=observed))
    need(len(results) == 12, "complete12 semantic and protocol mutants")
    return results


def source_controls(builder, parsed, I, repository, custody):
    repository = Path(repository)
    A = module(custody, repository, FIXED["original_apply"], "heaviside_original_source_utilities")
    D = module(custody, repository, FIXED["original_source"], "heaviside_original_divrem_controls")
    S = module(custody, repository, FIXED["command_interpreter"], "heaviside_original_command_interpreter")
    C = module(custody, repository, FIXED["original_cases"], "heaviside_complete_original50_cases")
    new_cases = module(custody, repository, I["programs"]["cases"], "heaviside_additional52_cases")
    old_I = A.decode(custody.read(repository / FIXED["original_input"]["path"], FIXED["original_input"], 1 << 20))
    need(A.same(I["heaviside_fixed"], FIXED) and A.same(I["incremental_routes"], INCREMENTAL_ROUTES),
         "fixed exact full composition records")
    upstream = custody.read(repository / FIXED["upstream"]["path"], FIXED["upstream"], 1 << 20)
    need(upstream.count(KERNEL) == 1 and upstream[KERNEL_OFFSET:KERNEL_OFFSET + len(KERNEL)] == KERNEL,
         "full pinned31a77 signed integral heaviside source contract")
    need(list(I["targets"]) == list(TARGETS) and [row["name"] for row in I["whole_function_routes"]] == list(TARGETS),
         "three complete composed functions")
    definitions, signatures = parsed["definitions"], parsed["signatures"]
    need(identity(definitions["rankn_i64_dim_previous_command"]) == {"blob_sha":"7b36e7611f1d8376375cb44f1d3ed544ec7f8234","bytes":782,"sha256":"fac1bddc2cf9a898ad845b2c1563430fb28126fc4027e237ca7f0e38b2cd13df"},
         "complete original opcode150 I64 default dispatcher unchanged")
    structures = {}
    for route in I["whole_function_routes"]:
        name = route["name"]
        raw = custody.read(repository / route["after"]["path"], route["after"], 1 << 20)
        need(definitions[name] == raw, "whole exact final composed HIA function")
        structures[name] = D.parse_function(raw, signatures)
    restored = dict(definitions)
    complete_inverse = []
    for route in INCREMENTAL_ROUTES:
        prior = custody.read(repository / route["before"]["path"], route["before"], 1 << 20)
        final = custody.read(repository / route["after"]["path"], route["after"], 1 << 20)
        inverse = final
        for edit in reversed(route["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1 and inverse.count(after) == 1,
                 "one complete incremental inverse")
            inverse = inverse.replace(after, before)
        need(inverse == prior and definitions[route["name"]] == final,
             "complete original divrem function recovered without projection")
        restored[route["name"]] = inverse
        complete_inverse.append(dict(name=route["name"], before=route["before"], after=route["after"],
                                     full_inverse=True))
    old_fill = custody.read(repository / old_I["whole_function_routes"][1]["after"]["path"],
                            old_I["whole_function_routes"][1]["after"], 1 << 20)
    need(definitions[TARGETS[1]] == old_fill, "divrem fill is entirely unchanged")
    ancestor_parsed = dict(parsed, definitions=restored)
    original_controls = D.source_controls(builder, ancestor_parsed, old_I, repository, custody)
    need(original_controls["pure_comparisons"] == 39123 and original_controls["zero_divisor_pure_guards"] == 243
         and original_controls["recipes"] == 50 and original_controls["action_observations"] == 183
         and len(original_controls["rejected_semantic_mutants"]) == 3, "all original controls retained")
    old_pure = D.parse_function(restored[TARGETS[0]], signatures)
    current_pure = structures[TARGETS[0]]
    scalars = scalar_controls(D, old_pure, current_pure, C)
    commands = command_controls(S, restored[TARGETS[2]], definitions[TARGETS[2]])
    fill = fill_controls(D, S, old_pure, current_pure, old_fill, C)
    mutants = mutation_controls(D, S, definitions[TARGETS[0]], definitions[TARGETS[2]], old_fill, signatures)
    recipes = new_cases.source_recipe_controls(C)
    custody.stable()
    return dict(schema="heptatorch.i64-heaviside.source-controls.v1",
                status="PASS_COMPLETE_COMPOSED_HEAVISIDE_AND_ORIGINAL_DIVREM_SOURCE_ONLY",
                authority=dict(native_compilation=False, native_execution=False, Torch=False,
                               Owner_lifetime=False, full_pytorch_rewrite=False),
                complete_final_functions={name: identity(definitions[name]) for name in TARGETS},
                complete_incremental_inverse=complete_inverse,
                complete_original_divrem_controls=original_controls,
                original_controls_scope="full recovered divrem ancestor; all numerical witnesses separately rerun on final body",
                final_body_scalar_controls=scalars, complete_command_controls=commands,
                complete_fill_controls=fill, complete_semantic_mutants=mutants,
                complete_recipe_controls=recipes, source_semantics_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
                actual_oracle_build_commit_separate=True, all_input_bytes_and_nine_fields_unchanged=True,
                actual_REFERENCE_and_native_qualification_pending=True)
