#!/usr/bin/env python3
"""Compile all new sources and bind exact current native interfaces without execution."""
import argparse
import ast
import importlib.util
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_tensor_source_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def check(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "source checks run in isolated unoptimized CPython")
    contract, inputs = c.sources()
    frontend = args.dtype_frontend.resolve(strict=True)
    native = args.native_producer.resolve(strict=True)
    compiled = []
    for name, expected in contract["production_files"].items():
        raw, fact = c.whole(ROOT / name, expected)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(ROOT / name))
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
            compiled.append(name)
        elif name.endswith(".json"):
            c.decode(raw)
    original = []
    for name, expected in contract["complete_original_dtype_files"].items():
        raw, fact = c.whole(frontend / name, expected)
        inputs[str(frontend / name)] = fact
        original.append(fact)
    abi = c.decode(c.whole(ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json")[0])
    c.need(abi["source"] == contract["exp_extension"]["historical_source"] and abi["Owner"] == contract["Owner"],
           "selected complete native interface identity")
    modules = {}
    for item in abi["complete_module_origins"]:
        raw, fact = c.whole(native / item["path"], {key: item[key] for key in ("bytes", "sha256")})
        modules[item["path"]] = raw
        inputs[fact["path"]] = fact
    selected = []
    for item in abi["complete_selected_functions"]:
        raw = modules[item["module"]]
        body = item["body"].encode("ascii")
        c.need(raw[item["offset"]:item["offset"] + len(body)] == body
               and c.identity(body) == {key: item[key] for key in ("bytes", "sha256")}
               and body.startswith(("fn " + item["name"] + "(").encode())
               and body.endswith(b"end\n"), "complete current source body/offset/identity: " + item["name"])
        calls = list(dict.fromkeys(re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body)))
        c.need([value.decode("ascii") for value in calls] == item["callees"],
               "complete selected direct-call sequence")
        selected.append(dict(name=item["name"], identity=c.identity(body), module=item["module"],
                             direct_callees=item["callees"]))
    owner = abi["complete_support_module"].encode("ascii")
    c.need(c.identity(owner) == contract["Owner"]
           and owner in modules.values()
           and len(re.findall(rb"^fn [^\n]+ external\(\)\n", owner, re.M)) == 21,
           "the complete unchanged 21-import current Owner")
    c.need(b"fn step(s0:readbuf,o0:mutbuf,st0:buffer,e0:readbuf) -> (buffer,u32)" in owner
           and b"fn close(state:buffer) -> ()" in owner
           and b"owner.drop(state)" in owner, "actual four-argument Owner ABI and final owner.drop")
    package = ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/package"
    for name, expected in contract["installed_package"].items():
        c.whole(package / name, expected)
    spec = c.decode(c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0])
    c.need(spec["source"] == contract["source"] and spec["native"] == contract["native"]
           and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 13
           and set(spec["helper_sources"]) == {"current", "catalog", "client", "protocol", "journal",
               "relocation_reader", "relocation_common", "native_contract", "source_plan",
               "exp_relocation_reader", "exp_relocation_common", "exp_native_contract", "exp_source_plan"}
           and spec["helper_sources"]["journal"]["identity"] == contract["request_journal"]["source"],
           "private explicit Exp launcher and all thirteen complete helper sources")
    public_root = package / "heptatorch"
    cli_item = spec["helper_sources"]["current"]
    cli = c.module(public_root / cli_item["path"],
        "public_tensor3908_bundled_current_cli", cli_item["identity"])
    catalogue = cli.catalog()
    selected_profile = catalogue["profiles"]["main3908-exp"]
    c.need(selected_profile["source"] == contract["source"]
           and selected_profile["native"] == contract["native"]
           and selected_profile["functions"] == 3908
           and selected_profile["units"] == 64
           and selected_profile["relocation_expectation"] == dict(
               all_source_calls=43561, external_calls=32729, strict_limit=32768),
           "bundled original public3908 catalogue and exact relocation scope")
    reader_item = spec["helper_sources"]["exp_relocation_reader"]
    reader = c.module(public_root / reader_item["path"],
        "public_tensor3908_bundled_relocation_reader", reader_item["identity"])
    c.need(reader.common.SOURCE == contract["source"]
           and reader.GLOBAL_LIMIT == 32768
           and reader.EXPECTED_ALL_CALLS == 43561
           and reader.EXPECTED_EXTERNAL_CALLS == 32729,
           "complete relocation reader resolves its exact bundled common module")
    native_contract = c.decode(c.whole(
        public_root / spec["helper_sources"]["exp_native_contract"]["path"],
        spec["helper_sources"]["exp_native_contract"]["identity"])[0])
    current_source_plan = c.decode(c.whole(
        public_root / spec["helper_sources"]["exp_source_plan"]["path"],
        spec["helper_sources"]["exp_source_plan"]["identity"])[0])
    source_plan = c.decode(c.whole(
        public_root / spec["helper_sources"]["source_plan"]["path"],
        spec["helper_sources"]["source_plan"]["identity"])[0])
    c.need(native_contract["candidate"] == contract["source"]
           and native_contract["repository_inputs"][native_contract["source_plan_path"]]
               == spec["helper_sources"]["exp_source_plan"]["identity"]
           and current_source_plan["source"] == contract["source"]
           and current_source_plan["units_planned"] == 64
           and current_source_plan["predicted_external_call_sites"] == 32729
           and current_source_plan["total_call_sites"] == 43561
           and source_plan["source"] == contract["exp_extension"]["historical_source"]
           and source_plan["units_planned"] == 64
           and source_plan["predicted_external_call_sites"] == 32732
           and source_plan["total_call_sites"] == 43583
           and native_contract["native_execution_enabled"] is False
           and native_contract["actual_native_identity"] is None,
           "complete new Exp source and explicit separate historical getw source plan")
    api = c.whole(package / "heptatorch/tensors.py")[0]
    tree = ast.parse(api)
    imports = [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
    c.need(not any(name.split(".")[0] in ("numpy", "torch") for name in imports),
           "production uses no substitute numerical package")
    c.need(b"current.verify_completed(SimpleNamespace(profile=selected, output=build," in api
           and b'repository=_HERE / "_tensor_sources")' in api
           and b'self._proof["actual_ELF_relocation_rows_per_cold"] == 32729' in api
           and b"self._wire.Session(self._executable" in api
           and b"self._session.finish()" in api
           and b"_values.load_dtype(dtype_runtime" in api
           and b"(13, value._handle, 0)" in api
           and b"(2, 1, left._handle, right._handle)" in api
           and b"(2, 2, left._handle, right._handle)" in api
           and b"(2, 3, left._handle, right._handle)" in api
           and b"(2, 4, left._handle, right._handle)" in api
           and b"(3, 5, value._handle)" in api
           and b"(3, 6, value._handle)" in api
           and b"(3, 26, value._handle)" in api
           and b"(3, 16, value._handle)" in api
           and b"(3, 11, value._handle)" in api
           and b"(3, 12, value._handle)" in api
           and b"(41, handle)" in api and b"(39, value._handle, start, amount)" in api
           and b"(4, 7, value._handle)" in api
           and b"(57, value._handle, seed, int(retain_graph))" in api
           and b"(91, value._handle)" in api and b"(92, value._handle, 0)" in api
           and b"(32, left._handle, right._handle)" in api and b"(93, value._handle)" in api,
           "complete actual runtime/dtype/command/close interfaces")
    functions = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    c.need(set(("Tensor", "Runtime", "tensor", "NativeError")) <= set(functions),
           "normal package public objects")
    fixture = c.decode(c.whole(HERE / "baseline-fixtures.json")[0])
    c.need(len(fixture["cases"]) == 8 and len(fixture["host_rejections"]) == 11
           and fixture["refusal"]["expected_status"] == 2
           and fixture["cases"][-1]["shape"] == [131073],
           "finite fixture includes ranks, empty tensors and the original read chunk boundary")
    original_fixture = c.decode(c.whole(HERE / "original-first-fixtures.json")[0])
    c.need(fixture["cases"] == original_fixture["cases"]
           and fixture["refusal"] == original_fixture["refusal"],
           "all original baseline numerical and native refusal objects unchanged")
    autograd = c.decode(c.whole(HERE / "autograd-fixtures.json")[0])
    c.need(autograd["schema"] == "heptatorch.public.tensor-autograd-fixtures.v1"
           and len(autograd["cases"]) == 88
           and sum(len(row["actions"]) for row in autograd["cases"]) == 1127
           and len(autograd["host_rejections"]) == 41
           and [action["native_status"] for row in autograd["cases"] for action in row["actions"]
                if "native_status" in action] == [5, 2, 5, 2, 2, 10, 2, 2],
           "entire finite public autograd and refusal matrix")
    c.need(spec["profile"] == "main3908-f32-autograd-v1"
           and spec["autograd_contract"]["Python_gradient_math"] is False
           and spec["autograd_contract"]["higher_order_autograd"] is False
           and spec["domain"]["ranks"] == [0, 1, 2, 3, 4]
           and spec["domain"]["requires_grad"] == [False, True],
           "closed F32 ordinary plus source-owned tracked-matmul domain")
    current_api = api
    current_tree = tree
    binder = c.module(HERE / "source_lineage.py", "public_autograd3908_complete_lineage",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/source_lineage.py"])
    neg_guard = c.module(HERE / "neg_source.py", "public_autograd3908_complete_neg_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/neg_source.py"])
    abs_guard = c.module(HERE / "abs_source.py", "public_autograd3908_complete_abs_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py"])
    exp_guard = c.module(HERE / "exp_source.py", "public_autograd3908_complete_exp_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/exp_source.py"])
    exp = exp_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)
    sqrt_guard = c.module(HERE / "sqrt_source.py", "public_autograd3908_complete_sqrt_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sqrt_source.py"])
    sqrt = sqrt_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, exp=exp)
    square_guard = c.module(HERE / "square_source.py", "public_autograd3908_complete_square_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/square_source.py"])
    square = square_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, sqrt=sqrt, exp=exp)
    div_guard = c.module(HERE / "div_source.py", "public_autograd3908_complete_div_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/div_source.py"])
    division = div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, square=square, sqrt=sqrt, exp=exp)
    sub_guard = c.module(HERE / "sub_source.py", "public_autograd3908_complete_sub_source",
        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"])
    subtraction = sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, division=division, square=square, sqrt=sqrt, exp=exp)
    absolute = abs_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard,
        subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    negation = neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs,
        absolute=absolute, subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    lineage_proof = binder.bind(c, ROOT, package, contract, abi, api, spec,
        native, source_plan, inputs, negation=negation, absolute=absolute, subtraction=subtraction, division=division, square=square, sqrt=sqrt, exp=exp)
    derivations = lineage_proof["parent"]
    integration = lineage_proof["integration"]
    historical_abi = lineage_proof["original_abi"]
    historical_profile_raw = lineage_proof["original_profile"].encode("utf-8")
    # Replay the original21-source and journal gates on their exact complete before-images.
    # source_lineage already bound each before-image to the current production file.
    api = lineage_proof["original_api"].encode("utf-8")
    tree = ast.parse(api)
    # The new layer proved all original cases and profiles complete; replay the old
    # historical assertions on those exact before-images, retaining each old gate.
    autograd = c.decode(negation["complete_parent_fixture"].encode("utf-8"))
    spec = c.decode(negation["complete_parent_profile"].encode("utf-8"))
    signed_zero = derivations["signed_zero_extension"]
    signed_zero_parent_raw = signed_zero["complete_parent_fixture"].encode("utf-8")
    signed_zero_parent = c.decode(signed_zero_parent_raw)
    c.need(c.identity(signed_zero_parent_raw) == signed_zero["parent_fixture_identity"]
           and len(signed_zero_parent["cases"]) == 26
           and autograd["cases"][:26] == signed_zero_parent["cases"]
           and autograd["host_rejections"][:len(signed_zero_parent["host_rejections"])] == signed_zero_parent["host_rejections"]
           and autograd["lifetime"] == signed_zero_parent["lifetime"]
           and autograd["native_final_audit"] == signed_zero_parent["native_final_audit"],
           "all original twenty-six cases and every prior boundary remain complete")
    c.need(autograd["signed_zero_extension"]["appended_case_names"] ==
               ["mul_relu_negative_weight_signed_zero", "relu_negative_upstream_selects_positive_zero"]
           and [row["name"] for row in autograd["cases"][26:28]] ==
               autograd["signed_zero_extension"]["appended_case_names"]
           and signed_zero["actual_values_normalized"] is False,
           "two explicit signed-zero cases; actual raw values are never normalized")
    extension = derivations["basic_operations_extension"]
    parent_fixture_raw = extension["complete_parent_fixture"].encode("utf-8")
    parent_fixture = c.decode(parent_fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 16 and len(parent_fixture["host_rejections"]) == 6
           and autograd["cases"][:16] == parent_fixture["cases"]
           and autograd["host_rejections"][:6] == parent_fixture["host_rejections"]
           and autograd["lifetime"] == parent_fixture["lifetime"]
           and autograd["native_final_audit"] == parent_fixture["native_final_audit"],
           "all complete original sixteen cases, six host boundaries, lifetime and audits unchanged")
    parent_api = extension["complete_parent_runtime"]
    c.need(c.identity(parent_api.encode("utf-8")) == extension["parent_runtime_identity"],
           "complete fixed journal/autograd Runtime parent")
    matmul = derivations["matmul_ownership_extension"]
    published_api = matmul["complete_parent_runtime"]
    c.need(c.identity(published_api.encode("utf-8")) == matmul["parent_runtime_identity"]
           and matmul["parent_runtime_publication"] == "ccec4745d5f0c92babe668187ea67cf3355d8475",
           "complete published ordinary-operation intermediate is preserved")
    parent_tree = ast.parse(parent_api)
    published_tree = ast.parse(published_api)
    for class_name, added in (("Tensor", {"mul", "relu", "__mul__"}), ("Runtime", {"_mul", "_relu"})):
        parent_class = next(node for node in parent_tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
        current_class = next(node for node in published_tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
        parent_methods = [node for node in parent_class.body if isinstance(node, ast.FunctionDef)]
        current_methods = [node for node in current_class.body if isinstance(node, ast.FunctionDef)]
        retained_methods = [node for node in current_methods if node.name not in added]
        c.need(len(retained_methods) == len(parent_methods)
               and [node.name for node in retained_methods] == [node.name for node in parent_methods]
               and all(ast.get_source_segment(parent_api, before) ==
                       ast.get_source_segment(published_api, after)
                       for before, after in zip(parent_methods, retained_methods))
               and {node.name for node in current_methods} - {node.name for node in parent_methods} == added,
               "every pre-existing method remains exact: " + class_name)
    c.need(spec["autograd_contract"]["ordinary_operations"] == ["create", "add", "sum", "mul", "relu", "matmul", "retain_grad"]
           and spec["autograd_contract"]["created_node_operations"] == [0, 1, 3, 5, 7, 25]
           and spec["autograd_contract"]["selected_matmul_DAG_not_admitted"] is True
           and spec["autograd_contract"]["existing_canonical_grad_protocol_unchanged"] is True
           and extension["actual_runtime_execution"] is False
           and matmul["actual_runtime_execution"] is False,
           "explicit current matmul source domain with no inherited numerical qualification")
    changed = {("Tensor", "__init__", 0), ("Tensor", "grad", 0),
               ("Runtime", "tensor", 0), ("Runtime", "_grad", 0)}
    allowed_new = {"Tensor": {"matmul", "retain_grad", "__matmul__"},
                   "Runtime": {"_matmul", "_retain_grad", "_balance_grad_acquire_locked"}}
    def method_rows(class_node, source):
        counts, rows = {}, {}
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef):
                ordinal = counts.get(node.name, 0)
                counts[node.name] = ordinal + 1
                rows[(node.name, ordinal)] = ast.get_source_segment(source, node)
        return rows
    for name in ("Tensor", "Runtime"):
        before_class = next(node for node in published_tree.body if isinstance(node, ast.ClassDef) and node.name == name)
        after_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == name)
        before_methods = method_rows(before_class, published_api)
        after_methods = method_rows(after_class, api.decode("utf-8"))
        c.need(set(after_methods) - set(before_methods) == {(key, 0) for key in allowed_new[name]}
               and set(before_methods) <= set(after_methods), "exact current added methods: " + name)
        for key, body in before_methods.items():
            is_changed = (name, key[0], key[1]) in changed
            c.need((body != after_methods[key]) is is_changed,
                   "only the declared existing method body changes: " + name + "." + key[0])
    pfixture = c.decode(matmul["complete_parent_fixture"].encode("utf-8"))
    c.need(c.identity(matmul["complete_parent_fixture"].encode("utf-8")) == matmul["parent_fixture_identity"]
           and autograd["cases"][:len(pfixture["cases"])] == pfixture["cases"]
           and autograd["cases"][len(pfixture["cases"]):] == matmul["complete_added_cases"]
           and autograd["host_rejections"][:len(pfixture["host_rejections"])] == pfixture["host_rejections"]
           and autograd["host_rejections"][len(pfixture["host_rejections"]):] == matmul["complete_added_host_boundaries"]
           and autograd["lifetime"] == pfixture["lifetime"]
           and autograd["native_final_audit"] == pfixture["native_final_audit"],
           "all published cases and exact four additional matmul trajectories")
    expected_bodies = {row["name"]: row["body"] for row in historical_abi["complete_selected_functions"]}
    lineage = autograd["matmul_extension"]
    c.need(lineage["historical_case_unchanged"] is True
           and lineage["complete_historical_case"] == matmul["complete_historical_case"]
           and lineage["complete_historical_case"]["recipe"]["freed_backward_expected_error"] == 10
           and lineage["current_error_derivation"]["historical_freed_status"] == 10
           and lineage["current_error_derivation"]["current_freed_status"] == 10
           and lineage["current_error_derivation"]["complete_current_check"] ==
               expected_bodies["history_original_partial_check_node"]
           and lineage["current_error_derivation"]["complete_current_backward_dispatch"] ==
               expected_bodies["backward_command"],
           "original legacy refusal and exact current low-rank route are bound to the complete current HIA")
    c.need(b"if value._grad_acquires:" in api
           and b"self._balance_grad_acquire_locked(handle)" in api
           and b"result._matmul_operand = True" in api
           and b"result._grad_acquires = False" in api
           and b'result._matmul_operand = fact["requires_grad"] == 1' in api
           and b"self._matmul_operand, self._grad_acquires = False, False" in api,
           "source-owned provenance and separate canonical and selected return paths")
    route = historical_abi["canonical_matmul_route"]
    correction = derivations["legacy_matmul_route_correction"]
    c.need(route["source"] == historical_abi["source"] and route["Owner"] == contract["Owner"]
           and route["domain"]["ranks"] == [0, 1, 2, 3, 4]
           and route["selection"]["successful_requires_grad_descriptor_keeps_nonzero_fields"] == [160, 256]
           and route["selection"]["source_induction_excludes_selected_graph_in_this_domain"] is True
           and route["publication"]["repeated_existing_handle_acquires_reference"] is False
           and route["publication"]["extra_public41_per_repeated_getter"] == 0
           and route["publication"]["tracked_matmul_output_remains_eligible_operand"] is True
           and route["backward"]["wrong_seed_status"] == 2
           and route["backward"]["freed_status"] == 10
           and correction["complete_source_route"] == route
           and lineage["current_error_derivation"]["source_route"] == route,
           "entire fixed low-rank selection, canonical publication and exact backward contract")
    body_rows = {row["name"]: row for row in historical_abi["complete_selected_functions"]}
    c.need(len(body_rows) == len(historical_abi["complete_selected_functions"])
           and all(name in body_rows for name in route["complete_body_names"]),
           "all complete route bodies have unique original source bindings")
    for caller, callee in route["complete_direct_edges"]:
        c.need(callee in body_rows[caller]["callees"], "complete source route edge: " + caller + " -> " + callee)
    previous_fixture_raw = correction["complete_previous_fixture"].encode("utf-8")
    previous_fixture = c.decode(previous_fixture_raw)
    c.need(c.identity(previous_fixture_raw) == correction["previous_fixture_identity"]
           and previous_fixture["cases"][28]["name"] == "matmul_original_rank2_triple_and_refusals"
           and previous_fixture["cases"][28]["actions"][34]["native_status"] == 7
           and previous_fixture["cases"][28]["actions"][34]["torch_exception"] == "RuntimeError",
           "the exact previously failed fixture is retained unchanged")
    previous_fixture["cases"][28]["actions"][34]["native_status"] = 10
    c.need(previous_fixture["cases"] == autograd["cases"]
           and previous_fixture["host_rejections"] == autograd["host_rejections"]
           and previous_fixture["lifetime"] == autograd["lifetime"]
           and previous_fixture["native_final_audit"] == autograd["native_final_audit"],
           "only one exact refusal code changes; every numerical, Owner and lifetime assertion remains")
    previous_runtime = correction["complete_previous_runtime"]
    c.need(c.identity(previous_runtime.encode("utf-8")) == correction["previous_runtime_identity"],
           "complete pre-correction Runtime retained")
    previous_runtime_tree = ast.parse(previous_runtime)
    previous_runtime_class = next(node for node in previous_runtime_tree.body
                                  if isinstance(node, ast.ClassDef) and node.name == "Runtime")
    current_runtime_class = next(node for node in tree.body
                                 if isinstance(node, ast.ClassDef) and node.name == "Runtime")
    previous_runtime_methods = method_rows(previous_runtime_class, previous_runtime)
    current_runtime_methods = method_rows(current_runtime_class, api.decode("utf-8"))
    c.need(set(previous_runtime_methods) == set(current_runtime_methods)
           and all((old != current_runtime_methods[key]) is (key == ("_matmul", 0))
                   for key, old in previous_runtime_methods.items()),
           "only _matmul changes; both original cached-gradient balance and exception branches stay exact")
    controls_raw = c.whole(HERE / "ownership_controls.py")[0]
    c.need(contract["matmul_ownership_extension"]["explicit_non_native_ownership_fixture"]["cases"] == 12
           and b"api.Runtime._matmul(tracked, left, tracked.right)" in controls_raw
           and b"api.Runtime._grad(tracked, left)" in controls_raw
           and b"canonical-lowrank-untracked-matmul-boundary" in controls_raw,
           "two production-method fixtures append to all ten existing non-native ownership controls")
    for path, row in derivations["complete_file_derivations"].items():
        parent = row["complete_parent"]
        current = row["complete_current"]
        forward = parent
        for edit in row["complete_edits"]:
            at, before, after = edit["offset"], edit["before"], edit["after"]
            c.need(forward[at:at + len(before)] == before, "complete exact forward edit")
            forward = forward[:at] + after + forward[at + len(before):]
        inverse = current
        for edit in reversed(row["complete_edits"]):
            at, before, after = edit["offset"], edit["before"], edit["after"]
            c.need(inverse[at:at + len(after)] == after, "complete exact reverse edit")
            inverse = inverse[:at] + before + inverse[at + len(after):]
        c.need(forward == current and inverse == parent
               and c.identity(parent.encode("utf-8")) == row["parent_identity"]
               and c.identity(current.encode("utf-8")) == row["current_identity"]
               and integration["complete_file_rebindings"][path]["complete_parent"] == current
               and c.whole(ROOT / integration["complete_file_rebindings"][path]["path"])[0] ==
                   integration["complete_file_rebindings"][path]["complete_current"].encode("utf-8"),
               "whole original and current source with all coordinate inverses")
    journal_composition = derivations["complete_journal_composition"]
    c.need(journal_composition["autograd_publication"] ==
               "678e71afb9641dcda514ef0b2adf306ca6833583"
           and journal_composition["journal_publication"] ==
               "9b6224e9fe448fe688b19701ba008fab74f8db56"
           and journal_composition["current_runtime"] == c.identity(api)
           and journal_composition["current_profile"] == c.identity(historical_profile_raw)
           and c.whole(package / "heptatorch/_tensor_journal.py",
                       contract["request_journal"]["source"])[0] ==
               journal_composition["complete_journal_module"].encode("utf-8"),
           "exact same native autograd package plus complete published journal module")
    c.need(set(journal_composition["complete_runtime_branches"]) ==
               {"journal_then_autograd", "autograd_then_journal"},
           "both explicit complete Runtime composition orders")
    for name, branch in journal_composition["complete_runtime_branches"].items():
        forward = branch["complete_parent"]
        for edit in branch["complete_edits"]:
            at, before, after = edit["offset"], edit["before"], edit["after"]
            c.need(forward[at:at + len(before)] == before,
                   "whole journal/autograd forward coordinate: " + name)
            forward = forward[:at] + after + forward[at + len(before):]
        inverse = api.decode("utf-8")
        for edit in reversed(branch["complete_edits"]):
            at, before, after = edit["offset"], edit["before"], edit["after"]
            c.need(inverse[at:at + len(after)] == after,
                   "whole journal/autograd inverse coordinate: " + name)
            inverse = inverse[:at] + before + inverse[at + len(after):]
        c.need(forward.encode("utf-8") == api and inverse == branch["complete_parent"]
               and c.identity(inverse.encode("utf-8")) == branch["parent_identity"],
               "entire current Runtime and both exact published parent inverse images")
    c.need(derivations["complete_current_profile"].encode("utf-8") == historical_profile_raw
           and spec["request_journal"]["original_final_request_array_preserved"] is True
           and spec["request_journal"]["complete_original_Session_unchanged"] is True
           and b"self._events" not in api,
           "same autograd profile and original final event fields with append-only request storage")
    reference_path = ROOT / "tests/public_tensor_autograd_main3908_reference_v1/source-contract.json"
    reference_raw = c.whole(reference_path, contract["reference_contract"])[0]
    reference = c.decode(reference_raw)
    c.need(reference["fixture"] == contract["autograd_fixture"]
           and c.whole(ROOT / "tests/public_tensor_autograd_main3908_reference_v1/fixtures.json")[0]
               == c.whole(HERE / "autograd-fixtures.json")[0]
           and reference["pinned_Torch"]["original_predicates"] == 11
           and reference["reference_execution"]["timeout_seconds"] == 300
           and reference["allow_unverified_local"] is False,
           "same whole fixture and original strict reference contract")
    c.recheck(inputs)
    result = dict(schema="heptatorch.public.tensor-autograd-source-admission.v1",
        status="PASS_PUBLIC_TENSOR_AUTOGRAD_SOURCE_AND_CURRENT_NATIVE_ABI_ONLY",
        complete_compiled_python=compiled, complete_original_dtype_files=original,
        complete_current_selected_interfaces=selected, complete_inputs=inputs,
        complete_original_lineage_and_current3908_binding=lineage_proof["admission"],
        complete_negation_source_admission=negation["admission"],
        complete_absolute_value_source_admission=absolute["admission"],
        complete_subtraction_source_admission=subtraction["admission"],
        complete_division_source_admission=division["admission"],
        complete_square_source_admission=square["admission"],
        complete_sqrt_source_admission=sqrt["admission"],
        complete_exp_source_admission=exp["admission"],
        native_variant="main3908-exp", old_image_qualification_transferred=False,
        complete_original_numerical_Runtime_retained=True,
        source_lineage_actual_Tensor_execution=False,
        source=contract["source"], native=contract["native"], Owner=contract["Owner"],
        complete_current_native_closure_reproved_here=False,
        Python_source_compiled_only=True, HIA_executed=False, native_executed=False,
        public_Tensor_API_executed=False, full_frontend_qualified=False,
        canonical_default_changed=False, global_coverage_counts_changed=False)
    c.dump(args.output, result)
    print(result["status"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dtype-frontend", "native-producer", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        return check(args)
    except BaseException:
        helper().dump(args.output, dict(status="FAIL_PUBLIC_TENSOR_AUTOGRAD_SOURCE_ADMISSION",
            traceback=traceback.format_exc(), native_executed=False, public_Tensor_API_executed=False))
        raise


if __name__ == "__main__":
    main()
