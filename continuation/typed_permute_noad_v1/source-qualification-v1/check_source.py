"""Actual CPython SOURCE checks for the fixed typed no-AD permute candidate.

Only original source parsers and structural validators execute. No HIA program,
compiler, native image, Tensor arithmetic, private probe or Torch executes.
The complete global source/call-graph gate remains a separate qualification.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

PINS = json.loads("[{\"role\":\"component\",\"path\":\"continuation/typed_permute_noad_v1/hia-candidate-v1/complete-component.json\",\"blob_sha\":\"bc2b5903bde88e41b243f0d6a716b6575fe5bd31\",\"bytes\":47696,\"sha256\":\"cca311b33a36ada85ab8428a28535a7fd8bf6cdd217497fab9121f4b29c11b90\"},{\"role\":\"before54\",\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_54.hepta\",\"blob_sha\":\"5abb5545dd947de128e4b83dba30dcbd95ed1a55\",\"bytes\":278266,\"sha256\":\"326fbda429031d4f64eabb14b50243d32447150ac07d2d4508bed523f2c5b134\"},{\"role\":\"after54\",\"path\":\"continuation/typed_permute_noad_v1/hia-candidate-v1/units/main_callforward_3908_v1_54.hepta\",\"blob_sha\":\"a45e68570e3c2d573b3c90682a2a9a886bb5a839\",\"bytes\":279430,\"sha256\":\"7c1ec9456c8526c5789d94b6676ccdec15444928243716377fddef08036b4b59\"},{\"role\":\"before55\",\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_55.hepta\",\"blob_sha\":\"60a6e8846a983beb7138bc4cc197baf4264c57f2\",\"bytes\":299020,\"sha256\":\"420b5c6651edee4424df0e7818d2c75b8a45e2b0c8aef0acfce284ae4b52df43\"},{\"role\":\"after55\",\"path\":\"continuation/typed_permute_noad_v1/hia-candidate-v1/units/main_callforward_3908_v1_55.hepta\",\"blob_sha\":\"4b765168b5c7897b96ff46a91f0efa8a3a4a7eb0\",\"bytes\":299022,\"sha256\":\"52b1675a21067da37397ff9e78537b9be6d4caf45d7e413c5e21b9884c24ab8e\"},{\"role\":\"parser\",\"blob_sha\":\"53eb2173ddc8175772a8b14f5ab491d2cf8658fe\",\"bytes\":18770,\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/build_portable.py\",\"sha256\":\"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20\"},{\"role\":\"structure\",\"blob_sha\":\"e9df6ff3ea4a94f1cdb9f5e5b68d72e64a8d2e56\",\"bytes\":9493,\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/checkers/structure.py\",\"sha256\":\"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7\"},{\"role\":\"ssa\",\"blob_sha\":\"fdd8acf28fee1fcdbda103a949219073e50695b4\",\"bytes\":3762,\"path\":\"tools/current_runtime/main3908_unified_f64_cumsum_v1/checkers/ssa.py\",\"sha256\":\"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7\"},{\"role\":\"plan\",\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"7c78876be41c0f9be3addcc0ebeb4dbb629452d1\",\"bytes\":142467,\"sha256\":\"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f\"},{\"role\":\"suite\",\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"8684405b1b38638dc2acc1e7d7df621bafbe03fa\",\"bytes\":26283,\"sha256\":\"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f\"}]")
EDITS = json.loads("[{\"name\":\"sd_permute_tensor\",\"offset\":896,\"before\":\"  branch pf_ok b2(pfs,pfr,pfd,pfsh,pfst,pfn) b3(pfs)\\n\",\"after\":\"  branch pf_ok b2(pfs,pfr,pfd,pfsh,pfst,pfn) pm_typed_noad(pfs,pfr,pfd,pfsh,pfst,pfn,pft)\\nblock pm_typed_noad(npd_s:mutbuf,npd_rank:u64,npd_dims:u64,npd_shape:u64,npd_stride:u64,npd_node:u64,npd_dtype:u64)\\n  npd_i64:u64 = const() {\\\"value\\\":2}\\n  npd_f16:u64 = const() {\\\"value\\\":5}\\n  npd_bf16:u64 = const() {\\\"value\\\":6}\\n  npd_is_i64:bool = compare.eq(npd_dtype,npd_i64)\\n  npd_is_f16:bool = compare.eq(npd_dtype,npd_f16)\\n  npd_is_bf16:bool = compare.eq(npd_dtype,npd_bf16)\\n  npd_half:bool = bool.or(npd_is_f16,npd_is_bf16)\\n  npd_supported:bool = bool.or(npd_is_i64,npd_half)\\n  branch npd_supported pm_typed_requires(npd_s,npd_rank,npd_dims,npd_shape,npd_stride,npd_node) b3(npd_s)\\nblock pm_typed_requires(npr_s:mutbuf,npr_rank:u64,npr_dims:u64,npr_shape:u64,npr_stride:u64,npr_node:u64)\\n  npr_pointer:u64 = call(npr_s,npr_node) {\\\"function\\\":\\\"dptr\\\"}\\n  npr_requires_offset:u64 = const() {\\\"value\\\":32}\\n  npr_requires_address:u64 = int.add.wrap(npr_pointer,npr_requires_offset)\\n  npr_requires:u64 = call(npr_s,npr_requires_address) {\\\"function\\\":\\\"getw\\\"}\\n  npr_zero:u64 = const() {\\\"value\\\":0}\\n  npr_plain:bool = compare.eq(npr_requires,npr_zero)\\n  branch npr_plain b2(npr_s,npr_rank,npr_dims,npr_shape,npr_stride,npr_node) b3(npr_s)\\n\"},{\"name\":\"to_command\",\"offset\":2272,\"before\":\"  rejected_half:bool = bool.and(v84,other_f64_command)\\n\",\"after\":\"  rejected_half:bool = bool.and(v84,rejected_f64_opcode)\\n\"}]")
EXPECTED_CONTROLS = 26

COMPONENT_SCHEMA = "heptatorch.typed-permute.noad.complete-HIA-component.v1"

NEGATIVE_CASES = json.loads("[{\"name\":\"reject-duplicate-SSA\",\"scope\":\"inner\",\"validator\":\"structure\",\"before\":\"  npr_zero:u64 = const() {\\\"value\\\":0}\\n\",\"after\":\"  npd_i64:u64 = const() {\\\"value\\\":0}\\n\"},{\"name\":\"reject-duplicate-block\",\"scope\":\"inner\",\"validator\":\"structure\",\"before\":\"block pm_typed_requires(\",\"after\":\"block pm_typed_noad(\"},{\"name\":\"reject-wrong-branch-arity\",\"scope\":\"inner\",\"validator\":\"structure\",\"before\":\"b2(npr_s,npr_rank,npr_dims,npr_shape,npr_stride,npr_node)\",\"after\":\"b2(npr_s,npr_rank,npr_dims,npr_shape,npr_stride)\"},{\"name\":\"reject-header-entry-mismatch\",\"scope\":\"inner\",\"validator\":\"entry\",\"before\":\"fn sd_permute_tensor(v0:mutbuf,\",\"after\":\"fn sd_permute_tensor(header_s:mutbuf,\"},{\"name\":\"reject-undeclared-callee\",\"scope\":\"unit54\",\"validator\":\"parse\",\"before\":\"  npr_pointer:u64 = call(npr_s,npr_node) {\\\"function\\\":\\\"dptr\\\"}\\n\",\"after\":\"  npr_pointer:u64 = call(npr_s,npr_node) {\\\"function\\\":\\\"missing_SOURCE_callee\\\"}\\n\"},{\"name\":\"reject-trailing-unit-bytes\",\"scope\":\"unit54\",\"validator\":\"parse\",\"before\":\"\",\"after\":\"unparsed_SOURCE_tail\\n\"},{\"name\":\"reject-extra-F64-body-edit\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  pm_result_f64:u64 = const() {\\\"value\\\":4}\\n\",\"after\":\"  pm_result_f64:u64 = const() {\\\"value\\\":2}\\n\"},{\"name\":\"reject-new-requires-one\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  npr_zero:u64 = const() {\\\"value\\\":0}\\n\",\"after\":\"  npr_zero:u64 = const() {\\\"value\\\":1}\\n\"},{\"name\":\"reject-bool-dtype-admission\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  npd_i64:u64 = const() {\\\"value\\\":2}\\n\",\"after\":\"  npd_i64:u64 = const() {\\\"value\\\":3}\\n\"},{\"name\":\"reject-lost-half111-admission\",\"scope\":\"outer\",\"validator\":\"outer_inverse\",\"before\":\"bool.and(v84,rejected_f64_opcode)\",\"after\":\"bool.and(v84,other_permute_command)\"},{\"name\":\"reject-lost-half116-admission\",\"scope\":\"outer\",\"validator\":\"outer_inverse\",\"before\":\"bool.and(v84,rejected_f64_opcode)\",\"after\":\"bool.and(v84,other_f64_command)\"},{\"name\":\"reject-wrong-requires-field\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  npr_requires_offset:u64 = const() {\\\"value\\\":32}\\n\",\"after\":\"  npr_requires_offset:u64 = const() {\\\"value\\\":40}\\n\"},{\"name\":\"reject-omitted-requires-read\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  npr_requires:u64 = call(npr_s,npr_requires_address) {\\\"function\\\":\\\"getw\\\"}\\n\",\"after\":\"  npr_requires:u64 = const() {\\\"value\\\":0}\\n\"},{\"name\":\"reject-new-call-ABI-edit\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"call(npr_s,npr_requires_address) {\\\"function\\\":\\\"getw\\\"}\",\"after\":\"call(npr_requires_address,npr_s) {\\\"function\\\":\\\"getw\\\"}\"},{\"name\":\"reject-widened-half-opcode-predicate\",\"scope\":\"outer\",\"validator\":\"outer_inverse\",\"before\":\"bool.and(v84,rejected_f64_opcode)\",\"after\":\"bool.or(v84,rejected_f64_opcode)\"},{\"name\":\"reject-extra-original-F32-edit\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"  pf_zero:u64 = const() {\\\"value\\\":0}\\n\",\"after\":\"  pf_zero:u64 = const() {\\\"value\\\":3}\\n\"},{\"name\":\"reject-widened-dtype-comparison\",\"scope\":\"inner\",\"validator\":\"inner_inverse\",\"before\":\"compare.eq(npd_dtype,npd_bf16)\",\"after\":\"compare.ge(npd_dtype,npd_bf16)\"},{\"name\":\"reject-extra-shape-alias-edit\",\"scope\":\"unit54\",\"validator\":\"unit_inverse\",\"before\":\"  v14:u64 = call(v0,v2,v3,v9,v10,v13) {\\\"function\\\":\\\"typed_descriptor\\\"}\\n\",\"after\":\"  v14:u64 = call(v0,v2,v3,v9,v10,v10) {\\\"function\\\":\\\"typed_descriptor\\\"}\\n\"}]")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(path, pin=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and 0 <= before.st_size <= (1 << 20),
         "canonical single-link bounded whole SOURCE input")
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read((1 << 20) + 1)
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(s, k) for k in fields) == tuple(getattr(before, k) for k in fields)
             for s in (opened, closed, after)) and len(raw) == before.st_size,
         "whole input remained unchanged")
    fact = identity(raw)
    if pin is not None:
        need(fact == {k: pin[k] for k in fact}, "exact whole SOURCE identity: " + str(path))
    return raw, fact


def module_from_complete(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def check(report, name, action):
    row = dict(name=name, status="ENTERED", observed=None)
    report["checks"].append(row)
    try:
        row["observed"] = action()
        row["status"] = "PASS"
    except BaseException:
        row["status"] = "FAIL"
        row["complete_error"] = traceback.format_exc()
        raise


def once(raw, before, after):
    need(raw.count(before) == 1, "one exact complete source substitution")
    return raw.replace(before, after, 1)


def function_inverse(before, after, edit):
    old, new = edit["before"].encode("ascii"), edit["after"].encode("ascii")
    at = edit["offset"]
    need(before[at:at + len(old)] == old and before.count(old) == 1,
         "original exact function edit")
    need(after == before[:at] + new + before[at + len(old):],
         "only the authorized function change")
    need(after[:at] + old + after[at + len(new):] == before,
         "complete function inverse")


def exact_entry(parser, name, body):
    header = parser.HEADER.match(body)
    need(header is not None and header[1].decode("ascii") == name,
         "original full function header")
    entry = re.fullmatch(rb"entry\(([A-Za-z_][A-Za-z_0-9]*)\)", header[5])
    need(entry is not None, "actual defined entry")
    blocks = re.findall(rb"^block " + re.escape(entry[1]) + rb"\(([^\n]*)\)$", body, re.M)
    need(len(blocks) == 1 and blocks[0] == header[2],
         "entry parameter names, types and order equal the complete function header")


def expect_refusal(action):
    try:
        action()
    except (ValueError, AssertionError) as error:
        return dict(expected_refusal=True, exception_type=type(error).__name__,
                    complete_message=str(error), complete_traceback=traceback.format_exc())
    raise ValueError("negative SOURCE control was accepted")


def parse_summary(parsed):
    signature = lambda value: [[x.decode("ascii") for x in group] for group in value]
    return dict(functions=parsed["functions"], blocks=parsed["blocks"],
                instructions=parsed["instructions"], exports=parsed["exports"],
                imports={k: signature(v) for k, v in parsed["imports"].items()},
                signatures={k: signature(v) for k, v in parsed["signatures"].items()},
                complete_definition_identities={name: identity(body)
                    for name, body in parsed["definitions"].items()},
                calls={name: sorted(values) for name, values in parsed["calls"].items()})


def run(args, report):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         "actual CPython3.12 -I -S -B without optimized assertions")
    root = Path(args.repository).resolve(strict=True)
    complete, modules, parsed = {}, {}, {}
    by_role = {pin["role"]: pin for pin in PINS}
    def read_inputs():
        need(len(PINS) == len(by_role) == 10, "exact ten fixed source inputs")
        for pin in PINS:
            raw, fact = whole(root / pin["path"], pin)
            complete[pin["role"]] = raw
            report["complete_inputs"].append(dict(role=pin["role"], pin=pin, actual_identity=fact))
        own, own_fact = whole(Path(__file__).resolve())
        report["actual_checker_program"] = own_fact
        plan = json.loads(complete["plan"].decode("utf-8"))
        need(plan["schema"] == "heptatorch.typed-permute-noad.actual-cases.v1"
             and plan["paired_case_count"] == len(plan["paired_cases"]) == 70
             and len({row["name"] for row in plan["paired_cases"]}) == 70
             and plan["native_only_control_count"] == len(plan["native_only_controls"]) == 15
             and len({row["name"] for row in plan["native_only_controls"]}) == 15
             and plan["kind_counts"] == {"forward": 60, "mutation": 10},
             "fixed actual plan population only; no cases executed")
        report["actual_plan_source_population"] = dict(paired=70, native_only=15, executed=False)
        return dict(original_input_files=10, actual_checker=own_fact,
                    actual_plan_source_population=report["actual_plan_source_population"])
    check(report, "complete-ten-fixed-inputs", read_inputs)
    component = json.loads(complete["component"].decode("utf-8"))
    need(component["schema"] == COMPONENT_SCHEMA and len(component["changed_functions"]) == 2
         and not component["added_functions"] and not component["moves"],
         "fixed two-function candidate schema and inventory")
    def load_modules():
        for role in ("parser", "structure", "ssa"):
            pin = by_role[role]
            modules[role] = module_from_complete(complete[role], root / pin["path"],
                                                "_typed_noad_SOURCE_" + role)
        need(modules["ssa"].LIMIT == 2047, "original SSA bound unchanged")
        compile(complete["suite"], str(root / by_role["suite"]["path"]),
                "exec", dont_inherit=True, optimize=0)
        report["actual_suite_compiled_only"] = True
        report["CPython_source_compiled"] = True
        return dict(original_complete_modules=[by_role[r] for r in ("parser", "structure", "ssa")],
                    actual_suite_compiled=by_role["suite"],
                    actual_suite_executed=False, cli_main_or_native_tools_called=False)
    check(report, "complete-original-source-modules", load_modules)
    B, S, A = (modules[r] for r in ("parser", "structure", "ssa"))
    def parse_units():
        for role in ("before54", "before55", "after54", "after55"):
            value = B.parse_source(complete[role], unit=True)
            parsed[role] = value
            report["complete_unit_envelopes"].append(dict(role=role, **parse_summary(value)))
        need(all(len(p["definitions"]) == 65 for p in parsed.values()),
             "all four original/candidate units have65 definitions")
        return dict(complete_units=4, definitions_per_unit=65)
    check(report, "original-four-complete-unit-envelope", parse_units)


    def structures():
        for role in ("before54", "before55", "after54", "after55"):
            for name, body in parsed[role]["definitions"].items():
                row = dict(role=role, name=name, status="ENTERED", source=identity(body))
                report["complete_function_checks"].append(row)
                try:
                    S.check_function(name, body)
                    exact_entry(B, name, body)
                    slot = A.highest_slot(body)
                    need(slot <= A.LIMIT, "original whole-function SSA slot capacity")
                    row.update(status="PASS", highest_ssa_slot=slot,
                               original_structure=True, exact_header_entry=True)
                except BaseException:
                    row.update(status="FAIL", complete_error=traceback.format_exc())
                    raise
        need(len(report["complete_function_checks"]) == 260,
             "260 original/candidate function examinations")
        report["original_parser_structure_ssa_executed"] = True
        return dict(complete_functions_examined=260, distinct_after_functions=130,
                    original_SSA_slot_limit=A.LIMIT)
    check(report, "original-structure-entry-and-SSA-for260-functions", structures)

    def whole_inverses():
        rows = []
        for i, (edit, function) in enumerate(zip(EDITS, component["changed_functions"])):
            number = 54 + i
            before = complete["before" + str(number)]
            after = complete["after" + str(number)]
            name = edit["name"]
            need(name == function["name"], "fixed ordered changed function")
            old = parsed["before" + str(number)]["definitions"][name]
            new = parsed["after" + str(number)]["definitions"][name]
            need(old == function["before"]["source"].encode("ascii")
                 and new == function["after"]["source"].encode("ascii"),
                 "actual complete component function bodies")
            need(identity(old) == {k: function["before"][k] for k in identity(old)}
                 and identity(new) == {k: function["after"][k] for k in identity(new)},
                 "all complete component function identities")
            need(function["literal_edit"] == {k: edit[k] for k in ("offset", "before", "after")},
                 "exact independently frozen source edit")
            function_inverse(old, new, edit)
            need(once(before, old, new) == after and once(after, new, old) == before,
                 "entire unit forward and inverse including all unchanged top-level bytes")
            rows.append(dict(name=name, before=identity(old), after=identity(new),
                             unit_before=identity(before), unit_after=identity(after),
                             complete_single_edit=function["literal_edit"]))
        report["complete_changed_function_inverses"] = rows
        return dict(changed_functions=2, exact_unit_inverses=2)
    check(report, "complete-two-function-and-whole-unit-inverses", whole_inverses)

    def unchanged_functions():
        rows = []
        for i, edit in enumerate(EDITS):
            before, after = (parsed[p + str(54 + i)] for p in ("before", "after"))
            need(list(before["definitions"]) == list(after["definitions"])
                 and before["imports"] == after["imports"]
                 and before["exports"] == after["exports"]
                 and before["signatures"] == after["signatures"],
                 "whole definition order, exports, imports and all ABI signatures unchanged")
            for name, raw in before["definitions"].items():
                if name != edit["name"]:
                    need(after["definitions"][name] == raw, "complete unchanged function: " + name)
                    rows.append(dict(unit=54 + i, name=name, source=identity(raw)))
        need(len(rows) == 128, "128 complete unchanged definitions")
        report["complete_unchanged_functions"] = rows
        return dict(unchanged_definitions=128)
    check(report, "128-original-functions-and-complete-ABI-preserved", unchanged_functions)


    inner = parsed["after54"]["definitions"]["sd_permute_tensor"]
    outer = parsed["after55"]["definitions"]["to_command"]
    old_inner = parsed["before54"]["definitions"]["sd_permute_tensor"]
    old_outer = parsed["before55"]["definitions"]["to_command"]
    def exact_guards():
        need(EDITS[0]["after"].encode("ascii") in inner
             and EDITS[1]["after"].encode("ascii") in outer, "whole independently frozen guards")
        need(EDITS[1]["before"] == "  rejected_half:bool = bool.and(v84,other_f64_command)\n"
             and EDITS[1]["after"] == "  rejected_half:bool = bool.and(v84,rejected_f64_opcode)\n",
             "half only shares existing111-or116 predicate")
        for old, new, increment in ((old_inner, inner, 2), (old_outer, outer, 0)):
            before_calls, after_calls = B.CALL.findall(old), B.CALL.findall(new)
            need(set(before_calls) == set(after_calls)
                 and len(after_calls) - len(before_calls) == increment,
                 "same complete callee inventory and exact added call count")
        profile = component["source_profile"]
        need(profile["new_dtype_codes"] == [2, 5, 6] and profile["requires_grad"] == 0
             and profile["original_dtype_codes"] == [0, 4]
             and profile["new_required_failure_status"] == 7
             and profile["additional_calls"] == 2 and profile["additional_blocks"] == 2,
             "exact scoped candidate source profile")
        return dict(original_F32_F64_and_all_axis_bodies_preserved=True,
                    new_callees=[], additional_calls=2, additional_blocks=2)
    check(report, "exact-typed-noAD-guards-and-local-callee-scope", exact_guards)
    def guard_domain():
        enums = [int(x) for x in re.findall(
            rb'npd_(?:i64|f16|bf16):u64 = const\(\) \{"value":([0-9]+)\}', inner)]
        need(enums == [2, 5, 6]
             and b'npr_zero:u64 = const() {"value":0}' in inner
             and b'npr_plain:bool = compare.eq(npr_requires,npr_zero)' in inner,
             "actual constant and equality spelling")
        rows = []
        for dtype in (0, 1, 2, 3, 4, 5, 6, 7, 255):
            for requires in (0, 1, 2, (1 << 64) - 1):
                route = ("original_F32" if dtype == 0 else "original_F64" if dtype == 4
                         else "original_axis_and_shape_alias" if dtype in enums and requires == 0
                         else "original_status7")
                rows.append(dict(dtype=dtype, requires_grad_u64=str(requires), route=route))
        need(len(rows) == 36, "complete fixed static predicate census")
        report["complete_static_guard_domain"] = rows
        return dict(rows=36, source_predicate_reasoning_only=True,
                    HIA_execution=False, numerical_tensor_math_performed=False)
    check(report, "static-new-guard-domain36-without-HIA-execution", guard_domain)


    def save_negative(name, original, mutated, verifier, mutation):
        directory = Path(args.output).absolute() / "negative-inputs"
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / (name + ".hepta")
        with path.open("xb") as stream:
            stream.write(mutated)
            stream.flush()
            os.fsync(stream.fileno())
        observed, fact = whole(path, identity(mutated))
        need(observed == mutated, "whole actual negative-input file readback")
        result = expect_refusal(lambda: verifier(observed))
        result.update(original_source=identity(original), complete_mutation=mutation,
                      actual_negative_file=dict(path="negative-inputs/" + path.name, **fact))
        return result
    def negative(name, original, old, new, verifier):
        need(original.count(old) == 1, "fixed negative source anchor: " + name)
        at = original.index(old)
        mutated = once(original, old, new)
        mutation = dict(offset_bytes=at, before=old.decode("ascii"), after=new.decode("ascii"))
        check(report, name, lambda: save_negative(name, original, mutated, verifier, mutation))
    strict_inner = lambda body: function_inverse(old_inner, body, EDITS[0])
    strict_outer = lambda body: function_inverse(old_outer, body, EDITS[1])


    validators = {
        "structure": lambda body: S.check_function("sd_permute_tensor", body),
        "entry": lambda body: exact_entry(B, "sd_permute_tensor", body),
        "parse": lambda raw: B.parse_source(raw, unit=True),
        "inner_inverse": strict_inner,
        "outer_inverse": strict_outer,
        "unit_inverse": lambda raw: need(
            once(complete["before54"], old_inner, inner) == raw,
            "only the complete authorized unit replacement"),
    }
    sources = dict(inner=inner, outer=outer, unit54=complete["after54"])
    need(len(NEGATIVE_CASES) == len({row["name"] for row in NEGATIVE_CASES}) == 18,
         "18 exact negative SOURCE controls")
    for spec in NEGATIVE_CASES:
        original = sources[spec["scope"]]
        verifier = validators[spec["validator"]]
        old, new = spec["before"].encode("ascii"), spec["after"].encode("ascii")
        if old:
            negative(spec["name"], original, old, new, verifier)
        else:
            mutation = dict(offset_bytes=len(original), before="", after=spec["after"])
            check(report, spec["name"], lambda spec=spec, original=original,
                  new=new, verifier=verifier, mutation=mutation:
                  save_negative(spec["name"], original, original + new, verifier, mutation))
    need(len(report["checks"]) == len({row["name"] for row in report["checks"]}) == EXPECTED_CONTROLS
         and all(row["status"] == "PASS" for row in report["checks"]),
         "all26 fixed SOURCE controls passed")
    for pin in PINS:
        observed, fact = whole(root / pin["path"], pin)
        need(observed == complete[pin["role"]], "all original source inputs still whole-identical")
    report.update(status="PASS_SOURCE_CONTROLS", positive_controls=8, negative_controls=18,
                  complete_functions_examined=260, new_guard_rows=36,
                  entire_changed_units_reversed=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    need(not output.exists() and output.resolve() == output, "new canonical SOURCE output directory")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(
        schema="heptatorch.typed-permute-noad.source-controls.v1",
        status="FAIL_SOURCE_CONTROLS", checks=[], complete_inputs=[],
        complete_unit_envelopes=[], complete_function_checks=[],
        complete_changed_function_inverses=[], complete_unchanged_functions=[],
        complete_static_guard_domain=[], CPython_source_compiled=False,
        actual_suite_compiled_only=False, actual_suite_executed=False,
        original_parser_structure_ssa_executed=False,
        HIA_execution=False, HIA_compiler_executed=False, native_executed=False,
        Torch_executed=False, numerical_tensor_math_performed=False,
        global64_callgraph_checked=False, full_PyTorch_qualification=False)
    try:
        run(args, report)
    except BaseException:
        report["status"] = "FAIL_SOURCE_CONTROLS"
        report["complete_failure"] = traceback.format_exc()
        for row in report["checks"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    target = output / "source-report.json"
    with target.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    retained, fact = whole(target, identity(raw))
    need(retained == raw, "complete actual SOURCE report readback")
    print(json.dumps(dict(status=report["status"], checks=len(report["checks"]),
                          report=fact), sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "PASS_SOURCE_CONTROLS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
