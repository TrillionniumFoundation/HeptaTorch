#!/usr/bin/env python3
"""Add private Int32 bitwise operations to the exact complete acquire2440 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
PARENT_FUNCTIONS = 2440
FUNCTIONS = 2443
LEDGER_SHA = "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
PREVIOUS_SHA = "732332e5406d8fbae1c271b9f537633e2eeb9d6ef7abcc22a620d2d9846a9623"
ADDED = ("rankn_int32_bitwise_fill", "rankn_int32_bitwise_tensor", "rankn_int32_bitwise_dispatch")
CHANGED = ("rankn_i64_bitwise_command",)
TOOLS = {
    "tools/current_runtime/dual_autograd_v1/compose.py":
        "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py":
        "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "tools/current_runtime/rankn_roll_actual_v1/compose.py":
        "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
}
RNG_PATH = "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"
RNG_SHA = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 bitwise: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "all source bytes stable through the complete read")
    return raw


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "whole source unchanged after import")
    return value


def edit(original, edits):
    current, history = original, []
    for row in edits:
        old, new, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(type(count) is int and count > 0 and old != new and current.count(old) == count,
             "each declared complete-function edit")
        cursor = 0
        for _ in range(count):
            position = current.index(old, cursor)
            current = current[:position] + new + current[position + len(old):]
            history.append((position, old, new))
            cursor = position + len(new)
    inverse = current
    for position, old, new in reversed(history):
        need(inverse[position:position + len(new)] == new, "each exact inverse position")
        inverse = inverse[:position] + old + inverse[position + len(new):]
    need(inverse == original, "every byte of the complete original function restored")
    return current


def combined_fallback(ledger, current, capture, primitives):
    row = ledger["current_combined_fallback_source"]
    name = row["name"]
    need(name == "rankn_i64_bitwise_previous_command"
         and row["original_path"] == "tools/current_runtime/rankn_i64_bitwise_v1/added/" + name + ".hepta"
         and row["both_complete_function_inverses_required"]
         and row["all_other_current_parent_function_checks_retained"]
         and row["no_native_body_changed"],
         "one explicit historical dispatcher source mapping; no parent-check exception")
    old = capture(ROOT / row["original_path"], row["original"])
    need(name in current and current[name] == old
         and ledger["original_sources"][row["original_path"]] == row["original"],
         "the whole original standalone component fallback is retained and identified")
    inputs = {}
    raw = {}
    for key in ("complete_preceding_dispatcher", "complete_composition", "complete_component_order"):
        fact = row[key]
        raw[key] = capture(ROOT / fact["path"], {key:fact[key] for key in ("bytes", "sha256")})
        inputs[fact["path"]] = identity(raw[key])
    need(row["complete_preceding_dispatcher"]["path"] ==
             "tools/current_runtime/rankn_i64_unary_v1/after/command.hepta"
         and row["complete_composition"]["path"] == "tools/current_runtime/rankn_kernels_v1/compose.py"
         and row["complete_component_order"]["path"] == "tools/current_runtime/rankn_kernels_v1/components.json",
         "the complete frozen combined1434-to1466 dispatcher producer and preceding unary command")
    order = json.loads(raw["complete_component_order"])
    need(order["schema"] == "heptatorch.rankn-kernel-components.v1"
         and [part["opcode"] for part in order["components"]] == [156, 157, 158]
         and order["components"][-1]["previous_dispatcher"] == name
         and order["components"][-2]["previous_dispatcher"] == "rankn_i64_unary_previous_command",
         "the exact original composition order and full preceding component")
    unary = raw["complete_preceding_dispatcher"]
    declarations = primitives.functions(unary)
    need(tuple(declarations) == ("command",) and b"".join(declarations.values()) == unary,
         "the entire canonical preceding outer dispatcher")
    mapped = edit(old, row["original_to_current_edits"])
    repeated = edit(unary, row["preceding_to_current_edits"])
    need(mapped == repeated and identity(mapped) == row["current"]
         and row["current"] == dict(bytes=782,
             sha256="5179a72e7378a388a11353b47675df40bdc1f82a94ef0eee864a9e6d95516818")
         and primitives.abi(mapped) == primitives.abi(old) == primitives.abi(unary)
         and set(primitives.direct(mapped)) ==
             {"getr", "rankn_i64_unary_command", "rankn_i64_unary_previous_command"},
         "two complete byte inverses bind the exact current opcode157 fallback and unchanged ABI")
    return mapped, dict(name=name, original_standalone=row["original"],
        complete_preceding_dispatcher=identity(unary), current=identity(mapped),
        original_to_current_edits=row["original_to_current_edits"],
        preceding_to_current_edits=row["preceding_to_current_edits"],
        complete_original_standalone_inverse=True, complete_preceding_dispatcher_inverse=True,
        complete_original_combination_sources=inputs,
        all_other_current_parent_function_checks_retained=True,
        actual_parent_body_still_compared_in_full=True, native_function_modified=False)


def validate_native(kernels, command, ledger, originals, primitives, ssa):
    added = primitives.functions(kernels)
    changed = primitives.functions(command)
    need(tuple(added) == ADDED and b"".join(added.values()) == kernels
         and tuple(changed) == CHANGED and b"".join(changed.values()) == command,
         "exact complete new function order and no unparsed source bytes")
    actual = {**added, **changed}
    for name, body in actual.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete callable ABI bounds")
        need(not re.search(rb"\b(?:float|f32|f64)\.", body), "only integer/raw-byte native operations")
    proofs = {}
    for row in ledger["whole_original_derivations"]:
        name, original = row["new_name"], originals[row["new_name"]]
        need(identity(original) == row["original_function"], "whole exact original function")
        need(edit(original, row["edits"]) == actual[name]
             and identity(actual[name]) == row["derived"], "entire native function matches its full original inverse")
        need(primitives.abi(actual[name]) == primitives.abi(original), "whole original callable ABI preserved")
        proofs[name] = dict(original=row["original_function"], derived=row["derived"],
                            edits=row["edits"], complete_original_function_inverse=True)
    need(identity(kernels) == ledger["kernels"] and identity(command) == ledger["command"],
         "every byte of the declared complete native containers")
    fill, tensor, dispatch = (added[name] for name in ADDED)
    need(fill.count(b'width:u64 = const() {"value":4}') == 1
         and fill.count(b'"function":"get4"') == 2
         and fill.count(b'"function":"rankn_f32_binary_available"') == 2
         and fill.count(b'"function":"rankn_f32_binary_store"') == 1
         and fill.count(b'"function":"rankn_i64_bitwise_combine"') == 1,
         "both bounded raw32 reads, four-byte capacity/store and the unchanged full bitwise combiner")
    need(tensor.count(b'width:u64 = const() {"value":8}') == 1
         and tensor.count(b'dtype:u64 = const() {"value":7}') == 1
         and tensor.count(b'"function":"rankn_int32_binary_layout"') == 1
         and tensor.count(b'"function":"rankn_triidx32_make_descriptor"') == 1
         and tensor.count(b'"function":"rankn_int32_unary_admit"') == 2
         and tensor.count(b'"function":"rankn_int32_bitwise_fill"') == 1,
         "full64 geometry, both no-gradient same-Int32 admissions and the current corrected four-byte layout")
    need(set(primitives.direct(dispatch)) ==
         {"tensor_dtype", "rankn_int32_bitwise_tensor", "rankn_i64_bitwise_tensor"},
         "one private Int32 route and the whole unchanged I64 fallback")
    need(command.count(b'"function":"rankn_int32_bitwise_dispatch"') == 1
         and len(ledger["whole_original_derivations"][-1]["edits"]) == 1,
         "one tensor callee substitution in the entire original opcode158/version1 command")
    return added, changed, proofs


def static_sources():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete inputs equal")
        return raw
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-bitwise.whole-source-derivations.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["result_functions"] == FUNCTIONS
         and ledger["parent_source_sha256"] == PARENT_SHA
         and ledger["parent_profile"] == "nestedint32publicadacquire_2440"
         and ledger["added_functions"] == list(ADDED) and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["opcode"] == 158 and ledger["version"] == 1
         and ledger["actions"] == {"1":"bitwise_and", "2":"bitwise_or", "3":"bitwise_xor"}
         and ledger["input_dtype_id"] == ledger["output_dtype_id"] == 7
         and ledger["input_dtype_width"] == ledger["output_dtype_width"] == 4
         and ledger["geometry_width"] == 8 and ledger["word_maximum"] == 4294967295
         and ledger["maximum_rank"] == 64 and ledger["maximum_nonempty_output_elements"] == 262144
         and ledger["same_dtype_no_gradient_only"],
         "exact fixed receiving image and bounded same-Int32 bitwise contract")
    need([row["new_name"] for row in ledger["whole_original_derivations"]] == [*ADDED, *CHANGED]
         and len(ledger["original_sources"]) == 12, "all four whole-body derivations and twelve full source containers")
    for relative, pin in TOOLS.items():
        capture(ROOT / relative, dict(sha256=pin))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_bitwise_complete_functions")
    ssa = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_bitwise_complete_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_bitwise_complete_calls")
    prior = ledger["prior_complete_empty_layout"]
    need(prior["path"] == "tools/current_runtime/rankn_int32_binary_empty_layout_v1/patch.py"
         and prior["sha256"] == PREVIOUS_SHA, "complete current private32 empty-layout constructor")
    capture(ROOT / prior["path"], {key:prior[key] for key in ("bytes", "sha256")})
    previous = load(ROOT / prior["path"], "int32_bitwise_complete_corrected_layout")
    previous_ledger, previous_data, previous_inputs = previous.static_sources()
    for path, fact in previous_inputs.items():
        capture(path, fact)
    prior_check = previous.check_sources()
    need(prior_check["status"] == "PASS_COMPLETE_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES"
         and prior_check["rejected_source_control_count"] == 12
         and prior_check["complete_previous_source_check"]["rejected_source_control_count"] == 12
         and prior_check["complete_previous_source_check"]["complete_prior_binary_source"]["rejected_source_control_count"] == 7
         and prior_check["complete_previous_source_check"]["complete_prior_binary_source"]["prior_unary_source_control_count"] == 7
         and not prior_check["native_executed"] and not prior_check["runtime_qualified"],
         "all original empty, checked-layout, binary and unary source controls remain mandatory")
    for path, fact in prior_check["inputs"].items():
        capture(path, fact)
    containers = {}
    for relative, fact in ledger["original_sources"].items():
        raw = capture(ROOT / relative, fact)
        bodies = primitives.functions(raw)
        need(b"".join(bodies.values()) == raw, "entire canonical original function container")
        containers[relative] = bodies
    originals = {}
    for row in ledger["whole_original_derivations"]:
        need(row["original_path"] in containers
             and row["original_container"] == ledger["original_sources"][row["original_path"]],
             "complete original container for every declared function")
        body = containers[row["original_path"]][row["original_name"]]
        need(identity(body) == row["original_function"], "whole original selected body")
        originals[row["new_name"]] = body
    current = {}
    def retain(name, body):
        need(name not in current or current[name] == body, "no inconsistent current parent function")
        current[name] = body
    for relative, bodies in containers.items():
        for name, body in bodies.items():
            if relative.endswith("rankn_int32_binary_v1/kernels.hepta") and name == "rankn_int32_binary_tensor":
                continue
            if relative.endswith("rankn_int32_binary_layout_v1/kernels.hepta") and name == "rankn_int32_binary_permuted_strides":
                continue
            retain(name, body)
    for name, body in previous_data["prior_bodies"]["frozen"].items():
        retain(name, body)
    byte_helpers = previous_data["prior_bodies"]["previous_bodies"]["unary_bodies"]["byte_helpers"]
    for name, body in byte_helpers.items():
        need(not re.search(rb"\b(?:float|f32|f64)\.", body), "full existing four-byte helper is raw storage only")
        retain(name, body)
    fallback, fallback_inverse = combined_fallback(ledger, current, capture, primitives)
    current[ledger["current_combined_fallback_source"]["name"]] = fallback
    need(current["rankn_int32_binary_permuted_strides"] == previous_data["gateway"]
         and current["rankn_int32_binary_empty_permuted_strides"] == previous_data["kernels"]
         and current["rankn_i64_empty_normalize_strides"] == previous_data["normalizer"]
         and current["rankn_int32_binary_tensor"] == previous_data["prior_bodies"]["tensor"],
         "the current complete corrected Int32 tensor and both empty-layout bodies, never their obsolete templates")
    need(ledger["original_fixed_helper_identities"] ==
         previous_data["prior_bodies"]["previous"]["original_fixed_helpers"],
         "every original private constructor, checked geometry, raw storage and Owner helper identity retained")
    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    added, changed, proofs = validate_native(kernels, command, ledger, originals, primitives, ssa)
    for name in ("rankn_i64_bitwise_combine", "rankn_i64_bitwise_fill",
                 "rankn_i64_bitwise_tensor", "rankn_i64_bitwise_emit_response",
                 "rankn_i64_bitwise_previous_command", "rankn_i64_bitwise_command"):
        need(name in current, "all six whole original I64 bitwise bodies")
    capture(ROOT / RNG_PATH, dict(sha256=RNG_SHA))
    for name in ("patch.py", "README.md", "PROTOCOL.md"):
        capture(HERE / name)
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs remain unchanged")
    return ledger, dict(primitives=primitives, ssa=ssa, calls=calls, originals=originals,
        current=current, kernels=kernels, command=command, added=added, changed=changed,
        combined_fallback_source_inverse=fallback_inverse,
        whole_original_function_inverses=proofs, complete_previous_source_check=prior_check), inputs


def check_sources():
    ledger, data, inputs = static_sources()
    kernels, command = data["kernels"], data["command"]
    rejected = []
    def reject(label, changed_kernels=kernels, changed_command=command):
        try:
            validate_native(changed_kernels, changed_command, ledger, data["originals"],
                            data["primitives"], data["ssa"])
        except (ValueError, AssertionError):
            rejected.append(label)
        else:
            raise ValueError("changed complete native source admitted: " + label)
    def changed(label, old, new):
        need(old != new and kernels.count(old) == 1, "one exact independent source mutation")
        reject(label, kernels.replace(old, new, 1))
    reject("truncated-source", kernels[:-1])
    reject("duplicate-function", data["added"][ADDED[0]] + kernels)
    reject("unparsed-top-level", kernels + b"unparsed\n")
    first_definition = re.search(rb"^  \w+:\w+ = [^\n]+\n", kernels, re.M)[0]
    changed("duplicate-SSA", first_definition, first_definition + first_definition)
    changed("branch-arity",
            b"right_capacity(s,left,right,output,action,left_available)",
            b"right_capacity(s,left,right,output,action)")
    changed("wrong-data-width", b'width:u64 = const() {"value":4}', b'width:u64 = const() {"value":8}')
    changed("wrong-geometry-width", b'width:u64 = const() {"value":8}', b'width:u64 = const() {"value":4}')
    changed("arithmetic-combiner-substituted", b'"function":"rankn_i64_bitwise_combine"',
            b'"function":"rankn_int32_binary_combine"')
    changed("obsolete-empty-layout-route", b'"function":"rankn_int32_binary_layout"',
            b'"function":"rankn_f32_binary_layout"')
    changed("I64-fallback-changed", b'"function":"rankn_i64_bitwise_tensor"',
            b'"function":"rankn_i64_default_tensor"')
    need(command.count(b'"function":"rankn_int32_bitwise_dispatch"') == 1, "one original command hook")
    reject("Int32-command-bypassed", kernels,
           command.replace(b'"function":"rankn_int32_bitwise_dispatch"',
                           b'"function":"rankn_i64_bitwise_tensor"', 1))
    need(len(rejected) == len(set(rejected)) == 11, "all eleven complete source controls rejected")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete original source remains unchanged after all controls")
    return dict(schema="heptatorch.int32-bitwise.static-source.v1",
        status="PASS_COMPLETE_INT32_BITWISE_SOURCE_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        parent_source_sha256=PARENT_SHA, parent_profile=ledger["parent_profile"],
        added_functions=list(ADDED), changed_functions=list(CHANGED), new_opcodes=[],
        whole_original_function_inverses=data["whole_original_function_inverses"],
        complete_current_parent_function_identities={name:identity(body) for name, body in data["current"].items()},
        complete_combined_fallback_source_inverse=data["combined_fallback_source_inverse"],
        original_fixed_helper_identities=ledger["original_fixed_helper_identities"],
        complete_previous_source_check=data["complete_previous_source_check"],
        rejected_source_controls=rejected, rejected_source_control_count=11,
        current_corrected_Int32_binary_and_empty_layout_reused=True,
        complete_original_I64_bitwise_bodies_retained=True,
        both_input_and_output_words_32_bits=True, complete_geometry_words_64_bits=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        original_owner_allocation_release_and_transaction_paths_unchanged=True,
        all_original_and_new_same_image_populations_required=ledger["original_I64_same_image_requirement"],
        source_only=True, complete_parent_reconstruction_required=True,
        parent_reconstructed_by_this_patch=False, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=inputs)


def apply(parent, parent_identity):
    ledger, data, inputs = static_sources()
    primitives, ssa, calls = data["primitives"], data["ssa"], data["calls"]
    need(type(parent) is bytes and identity(parent) == parent_identity
         and parent_identity["sha256"] == PARENT_SHA, "one exact complete fixed acquire2440 parent")
    before = primitives.functions(parent)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent,
         "every byte of the full fixed2440 native source")
    for name, body in data["current"].items():
        need(name in before and before[name] == body, "whole current parent implementation: " + name)
    for name, fact in ledger["original_fixed_helper_identities"].items():
        need(name in before and identity(before[name]) == fact, "entire original geometry/storage/Owner helper")
    for row in ledger["whole_original_derivations"]:
        need(before[row["original_name"]] == data["originals"][row["new_name"]],
             "each new function reverses to the actual complete receiving-parent body")
    need(not set(ADDED).intersection(before), "all three private symbols are new")
    after = dict(before)
    after.update(data["changed"])
    after.update(data["added"])
    need(len(after) == FUNCTIONS and list(after) == [*before, *ADDED]
         and [name for name in before if before[name] != after[name]] == list(CHANGED),
         "all2439 other parent bodies and the complete original function order preserved")
    candidate = HEADER + b"".join(after.values())
    need(primitives.functions(candidate) == after, "strict full candidate source extent")
    restored = {name:after[name] for name in before}
    command_row = ledger["whole_original_derivations"][-1]
    original_command = restored[CHANGED[0]]
    for row in reversed(command_row["edits"]):
        old, new, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(original_command.count(new) == count, "complete command inverse count")
        original_command = original_command.replace(new, old)
    restored[CHANGED[0]] = original_command
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent, "every byte of the exact whole acquire2440 source recovered")
    need(primitives.abi(after[CHANGED[0]]) == primitives.abi(before[CHANGED[0]])
         and primitives.external(after) == primitives.external(before),
         "entire original public command ABI and external dependency set preserved")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete current native callable ABI")
    rng = read(ROOT / RNG_PATH)
    need(identity(rng)["sha256"] == RNG_SHA, "complete original RNG support source")
    audit = calls.audit(after, calls.functions(rng))
    todo, reached = ["command"], set()
    while todo:
        name = todo.pop()
        if name in reached or name not in after:
            continue
        reached.add(name)
        todo.extend(primitives.direct(after[name]))
    need(set((*ADDED, *CHANGED, "rankn_i64_bitwise_tensor")).issubset(reached),
         "all new operations and original I64 fallback belong to the actual complete outer command closure")
    family = {name:sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items() if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no session-family selector introduced")
    static = check_sources()
    for path, fact in static["inputs"].items():
        need(identity(read(path)) == fact, "all source controls bind unchanged complete inputs")
        need(inputs.setdefault(path, fact) == fact, "all complete repeated source controls equal")
    need(static["whole_original_function_inverses"] == data["whole_original_function_inverses"],
         "all repeated full function proofs agree")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete sources stable after whole-parent and call audits")
    return candidate, dict(schema="heptatorch.int32-bitwise.complete-source.v1",
        status="PASS_COMPLETE_INT32_BITWISE_PARENT_AND_FUNCTION_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, parent_profile=ledger["parent_profile"],
        parent=identity(parent), source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        added_functions=list(ADDED), changed_functions=list(CHANGED), unchanged_parent_functions=2439,
        new_opcodes=[], opcode=158, version=1, actions=ledger["actions"],
        input_dtype_id=7, output_dtype_id=7, input_dtype_width=4, output_dtype_width=4, geometry_width=8,
        same_dtype_no_gradient_only=True,
        whole_original_function_inverses=data["whole_original_function_inverses"],
        complete_current_parent_function_identities={name:identity(body) for name, body in data["current"].items()},
        complete_combined_fallback_source_inverse=data["combined_fallback_source_inverse"],
        original_fixed_helper_identities=ledger["original_fixed_helper_identities"],
        complete_call_audit=audit, complete_actual_outer_command_closure=sorted(reached),
        complete_static_source_check=static, current_corrected_Int32_binary_and_empty_layout_reused=True,
        original_I64_bitwise_tensor_and_all_other_functions_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        original_owner_allocation_release_and_transaction_paths_unchanged=True,
        no_session_family_selector=True, selector_census=dict(functions=FUNCTIONS,
            family_callees=family, selector_offset_functions=selectors),
        full_parent_reconstruction_required_by_caller=True, parent_reconstructed_by_this_patch=False,
        all_original_and_new_same_image_populations_required=ledger["original_I64_same_image_requirement"],
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    else:
        raw = read(args.parent)
        candidate, report = apply(raw, identity(raw))
        need(read(args.parent) == raw, "complete supplied parent unchanged")
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        with (args.output / "source-admission.json").open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key:report[key] for key in
                     ("status", "functions", "parent_functions", "native_executed", "runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
