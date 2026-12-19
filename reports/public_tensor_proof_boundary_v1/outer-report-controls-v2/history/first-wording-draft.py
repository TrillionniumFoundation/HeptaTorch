#!/usr/bin/env python3
"""Exercise the complete JSON proof boundary in three real source readers.

These are isolated CPython fixtures. The original journal reader is replaced only
inside each fixture function's globals, and execution stops immediately after
the actual runtime-boundary predicate. No native process or numerical kernel runs.
Outer controls call the full original CLI verifier on non-native disk fixtures,
use the exact final observation return expression, and stop both original outer
readers before result writing. Observation and process execution remain fixtures.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import traceback
from types import FunctionType, SimpleNamespace

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
OLD = '           and runtime["complete_original_build_readback"] == build_proof'
NEW = '           and c.canonical(runtime["complete_original_build_readback"]) == c.canonical(build_proof)'
PROFILES = (
    ("public_tensor_frontend_v1", (("readback.py", "read_session"),),
     "heptatorch.public.tensor-runtime.v1"),
    ("public_tensor_autograd_frontend_v1",
     (("baseline_readback.py", "read_session"), ("readback.py", "load_session")),
     "heptatorch.public.tensor-autograd-runtime.v1"),
)


def need(condition, message):
    if not condition:
        raise ValueError("proof-boundary controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_common(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    need(name not in sys.modules, "fresh source helper")
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(path.read_bytes() == raw, "complete helper bytes unchanged")
    return module


class BoundaryReached(Exception):
    pass


class BoundaryRejected(Exception):
    pass


def invoke(original, c, runtime, proof, contract, row, expected):
    raw = c.canonical(runtime)
    checks = []

    def whole(path, wanted=None):
        if path == Path(row["journal"]) / "runtime.json":
            return raw, dict(path=str(path), identity=identity(raw))
        need(path == Path(row["journal"]) / "session/transport.json",
             "fixture stops at the first original post-boundary transport read")
        raise BoundaryReached()

    def predicate(condition, message):
        checks.append(dict(message=message, passed=bool(condition)))
        if not condition:
            raise BoundaryRejected(message)

    def journal(root, received, support):
        need(root == Path(row["journal"]) and received == c.decode(raw),
             "only the explicit journal fixture is substituted")
        return {}, []

    globals_copy = dict(original.__globals__, read_request_journal=journal)
    selected = FunctionType(original.__code__, globals_copy, original.__name__,
                            original.__defaults__, original.__closure__)
    support = SimpleNamespace(whole=whole, decode=c.decode, canonical=c.canonical, need=predicate)
    try:
        selected(row, support, contract, proof)
    except BoundaryReached:
        result = "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE"
    except BoundaryRejected:
        result = "REJECTED_COMPLETE_BOUNDARY_FIXTURE"
    else:
        raise ValueError("boundary fixture continued beyond its exact stopping point")
    need(result == expected and len(checks) == 1, "one exact actual reader boundary result")
    need(checks[0]["passed"] == (expected == "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE"),
         "the real boundary predicate determines the fixture outcome")
    return dict(result=result, complete_predicate_checks=checks,
                complete_fixture_runtime=identity(raw),
                complete_fixture_live_proof=identity(c.canonical(proof)),
                original_function_code_used=True, original_journal_fixture_substituted=True,
                stopped_before_transport_or_native_read=True)


def leaves(value, path=()):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from leaves(value[key], path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, path + (index,))
    else:
        yield path, value


def changed(value):
    if type(value) is bool:
        return not value
    if type(value) is int:
        return value + 1
    if type(value) is str:
        return value + ":changed"
    raise ValueError("unexpected fixture leaf type")


def set_leaf(value, path, replacement):
    current = value
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = replacement


OUTER_OLD = 'result == report["complete_readback"][index]'
OUTER_NEW = 'c.canonical(result) == c.canonical(report["complete_readback"][index])'
OUTER_MESSAGES = (
    "entire independent observation re-read agrees",
    "entire independent readback and actual supervised observer PID",
)


def outer_cli_fixture(current, c, root):
    """Call the full original CLI verifier on explicit non-native disk fixtures."""
    root = root.resolve(strict=True)
    source = b"NON_NATIVE_VERIFY_COMPLETED_JSON_FIXTURE_SOURCE\n"
    image = b"\x7fELFNON_NATIVE_JSON_FIXTURE_NEVER_EXECUTE\n"
    profile = dict(name="NON_NATIVE_VERIFY_COMPLETED_SERIALIZATION_FIXTURE",
        run_schema="NON_NATIVE_REGISTRY_FIXTURE_V1", run_status="PASS_NON_NATIVE_REGISTRY",
        source=identity(source), native=identity(image), functions=1, units=1,
        limits=dict(non_native_fixture_only=True), phases=[])
    written = {}

    def write(name, raw, executable=False):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        if executable:
            path.chmod(0o700)
        received, fact = current.read_file(path, identity(raw))
        need(received == raw, "whole explicit non-native file fixture")
        written[name] = fact
        return identity(raw)

    def document(name, value):
        return write(name, c.canonical(value))

    write("admission/complete-source/composed.hepta", source)
    products = {
        "heptatorch": image,
        "runtime.hepta": source,
        "manifest.json": c.canonical(dict(non_native_fixture_only=True)),
        "link.request.bin": b"NON_NATIVE_REQUEST_NOT_SUBMITTED\n",
        "fixture_unit.hepta": b"NON_NATIVE_UNIT_NOT_COMPILED\n",
        "fixture_unit.o": b"NON_NATIVE_OBJECT_NOT_LINKED\n",
    }
    builds = {}
    for side in ("a", "b"):
        for name, raw in products.items():
            write("cold/" + side + "/native/" + name, raw, name == "heptatorch")
        build = dict(
            processes=[dict(non_native_fixture_only=True, ordinal=i) for i in range(2)],
            units=[dict(name="fixture_unit")], source_sha256=profile["source"]["sha256"],
            functions=1, blocks=1, instructions=1, units_planned=1,
            complete_core_bodies_matched=1, global_exports=["fixture_only"],
            module_dependencies=dict(fixture_unit=[]), limits=profile["limits"],
            native_bytes=len(image), native_sha256=profile["native"]["sha256"],
            stack=dict(non_native_fixture_only=True),
            linker_image16_derivation=dict(non_native_fixture_only=True),
            qualified_streamed_linker_derivation=dict(non_native_fixture_only=True))
        builds[side] = document("cold/" + side + "/native/build.json", build)
    cold = dict(status="PASS_NON_NATIVE_PHASE_cold",
        native=profile["native"], source=profile["source"],
        functions=1, units_per_cold=1, independently_produced_objects=2,
        application_compiler_linker_children=4, separately_recorded_fresh_linker_children=8,
        original_global_source_prediction_accepted=False, application_executed=False,
        Torch_executed=False, runtime_qualified=False, original_build_reports=builds,
        complete_compared_files=[dict(path=name, identity=identity(raw), distinct_inodes=True)
                                 for name, raw in products.items()])
    phase_rows = []
    for ordinal, name in enumerate(current.PHASES):
        path = "cold/result.json" if name == "cold" else "phases/%02d-%s.json" % (ordinal, name)
        status = "PASS_NON_NATIVE_PHASE_" + name
        pin = document(path, cold if name == "cold" else
                       dict(status=status, non_native_fixture_only=True))
        profile["phases"].append(dict(name=name, path=path, status=status))
        phase_rows.append(dict(phase=name, status="PASS", report_path=path,
            producer_status=status, all_fixed_inputs_unchanged=True,
            complete_producer_report=pin))
    registry = dict(schema=profile["run_schema"], status=profile["run_status"],
        source=profile["source"], failed_phases=[], runtime_qualified=False,
        full_pytorch_rewrite_complete=False, application_executed=False,
        Torch_executed=False, phases=phase_rows)
    document("run.json", registry)
    proof = current.verify_completed(SimpleNamespace(profile=profile, output=root))
    received = c.decode(c.canonical(proof))
    need(proof["profile"] == profile["name"]
         and type(proof["image_physical_facts"]["a"]["physical"]) is tuple
         and type(proof["image_physical_facts"]["b"]["physical"]) is tuple
         and all(len(proof["image_physical_facts"][s]["physical"]) == 7 for s in ("a", "b"))
         and all(type(received["image_physical_facts"][s]["physical"]) is list for s in ("a", "b"))
         and received != proof and c.canonical(received) == c.canonical(proof),
         "the complete original verify_completed return has the actual JSON representation boundary")
    for name, original in written.items():
        need(current.read_file(root / name, original["identity"])[1] == original,
             "every non-native disk fixture remains byte and physical identical")
    return proof, dict(non_native_fixture_only=True,
        complete_fixture_profile=profile, complete_fixture_files=written,
        complete_original_verify_completed_return=proof,
        original_verify_completed_function_called=True, original_read_file_function_called=True,
        placeholder_ELF_prefix_was_never_executed=True, native_processes_started=0)


def outer_return_expression(source, filename):
    tree = ast.parse(source, filename=filename)
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "review_observation"]
    need(len(functions) == 1, "one complete current observation reader")
    fn = functions[0]
    returns = [node for node in fn.body if isinstance(node, ast.Return)]
    need(len(returns) == 1 and fn.body[-1] is returns[0],
         "the exact final complete observation return")
    expression = returns[0].value
    need(isinstance(expression, ast.Call) and isinstance(expression.func, ast.Name)
         and expression.func.id == "dict" and not expression.args
         and all(keyword.arg is not None for keyword in expression.keywords),
         "explicit complete original return fields without inferred or omitted fields")
    names = [keyword.arg for keyword in expression.keywords]
    need(len(names) == len(set(names)) and "complete_original_build_readback" in names,
         "all original observation fields and complete proof retained")
    code = compile(ast.Expression(body=expression), filename, "eval",
                   dont_inherit=True, optimize=0)
    return code, names, ast.get_source_segment(source, returns[0])


def outer_observation_fixture(code, fields, c, root, proof, side):
    report_path = root / ("fixture-observation-" + side + ".json")
    fixture_path = root / ("fixture-plan-" + side + ".json")
    c.dump(report_path, dict(non_native_fixture_only=True, side=side))
    c.dump(fixture_path, dict(non_native_fixture_only=True, ordered_steps=[1, 2]))
    unused, report_file = c.whole(report_path)
    unused, fixture_file = c.whole(fixture_path)
    sessions = [dict(non_native_fixture_only=True, ordinal=i, pid=7000 + i,
                     complete_created_handles=[2 * i + 1, 2 * i + 2]) for i in range(3)]
    captures = [dict(non_native_fixture_only=True, ordinal=i, words=[i, i + 1]) for i in range(2)]
    host = [dict(non_native_fixture_only=True, exception="FixtureRejection")]
    cases = [dict(non_native_fixture_only=True, name="case-" + str(i),
                  actions=["fixture-start", "fixture-stop"]) for i in range(2)]
    report = dict(actual_parent_pid=8000 + (side == "b"), captures=captures,
        host_rejections=host, lifetime=dict(non_native_fixture_only=True,
                                          ordered_events=["fixture-open", "fixture-close"]))
    environment = dict(side=side, report_file=report_file, fixture_file=fixture_file,
        proof=proof, sessions=sessions, report=report, wanted_cases=cases,
        rollback=dict(non_native_fixture_only=True, preserved_words=[3, 4]),
        cases=cases, captures=captures, host=host,
        returned_report=dict(non_native_fixture_only=True, closed=True, events=[5, 6]),
        controls=dict(non_native_fixture_only=True, checked_names=["fixture-a", "fixture-b"]),
        fixture=dict(cases=cases))
    result = eval(code, {"__builtins__": dict(dict=dict, len=len, sum=sum)}, environment)
    need(list(result) == fields and result["complete_original_build_readback"] is proof,
         "exact original return expression preserves every field and the whole live CLI proof")
    return result


def outer_reverse_keys(value):
    if isinstance(value, dict):
        return {key: outer_reverse_keys(child) for key, child in reversed(list(value.items()))}
    if isinstance(value, list):
        return [outer_reverse_keys(child) for child in value]
    return value


def outer_sequences(value, path=()):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from outer_sequences(value[key], path + (key,))
    elif isinstance(value, list):
        if len(value) > 1 and value != list(reversed(value)):
            yield path
        for index, child in enumerate(value):
            yield from outer_sequences(child, path + (index,))


def outer_get(value, path):
    for key in path:
        value = value[key]
    return value


def outer_invoke(original, c, contract, installed, observed, args, installation_pin,
                 producer, live, expected, rejected_side=None):
    """Exercise the unchanged read code with explicit process/observation fixtures."""
    c.dump(args.application / "report.json", producer)
    raw, unused = c.whole(args.application / "report.json")
    checks, events = [], []

    def installation(path):
        need(path == args.installation, "the original read uses the exact fixture installation")
        c.whole(path, installation_pin)
        return contract, installed, observed

    def predicate(condition, message):
        checks.append(dict(message=message, passed=bool(condition)))
        if not condition:
            raise BoundaryRejected(message)

    def receipt(record, support, selected_contract):
        need(support is helper_value and selected_contract is contract
             and record == producer["records"][len(events) // 2],
             "only the explicit non-native process receipt fixture is substituted")
        events.append(dict(kind="non-native-process-fixture", side=record["side"]))
        return dict(non_native_fixture_only=True, side=record["side"])

    def observation(selected_contract, selected_installed, output, side):
        need(selected_contract is contract and selected_installed is installed
             and side in ("a", "b")
             and output == str(args.application.resolve() / side / "actual")
             and events[-1] == dict(kind="non-native-process-fixture", side=side),
             "the original reader requests the complete source-derived observation fixture")
        events.append(dict(kind="original-return-expression-fixture", side=side))
        return live[side]

    def recheck(value):
        need(value is observed and events == [
            dict(kind=kind, side=side) for side in ("a", "b")
            for kind in ("non-native-process-fixture", "original-return-expression-fixture")
        ], "both original outer predicates completed before the exact fixture stopping point")
        raise BoundaryReached()

    helper_value = SimpleNamespace(installation=installation, whole=c.whole,
        decode=c.decode, canonical=c.canonical, need=predicate, recheck=recheck)
    globals_copy = dict(original.__globals__, helper=lambda: helper_value,
                        process_receipt=receipt, review_observation=observation)
    selected = FunctionType(original.__code__, globals_copy, original.__name__,
                            original.__defaults__, original.__closure__)
    try:
        selected(args)
    except BoundaryReached:
        result = "ACCEPTED_COMPLETE_OUTER_BOUNDARY_FIXTURE"
    except BoundaryRejected:
        result = "REJECTED_COMPLETE_OUTER_BOUNDARY_FIXTURE"
    else:
        raise ValueError("outer fixture continued beyond the exact post-comparison stopping point")
    need(result == expected, "the actual complete outer predicate has the expected fixture result")
    if rejected_side is None:
        need(result == "ACCEPTED_COMPLETE_OUTER_BOUNDARY_FIXTURE" and len(checks) == 5
             and all(row["passed"] for row in checks) and len(events) == 4,
             "both a and b complete original predicates accept the whole fixture")
    else:
        count = 3 if rejected_side == "a" else 5
        need(rejected_side in ("a", "b") and len(checks) == count
             and all(row["passed"] for row in checks[:-1])
             and checks[-1]["passed"] is False
             and checks[-1]["message"] in OUTER_MESSAGES
             and events[-1] == dict(kind="original-return-expression-fixture", side=rejected_side),
             "rejection is from the selected complete outer predicate, not an earlier fixture gate")
    need(c.whole(args.application / "report.json")[0] == raw,
         "the complete persisted producer report is unchanged by the actual read function")
    return dict(result=result, rejected_side=rejected_side,
        complete_predicate_checks=checks, complete_fixture_events=events,
        complete_persisted_producer=identity(raw),
        complete_live_conclusion_identities={side: identity(c.canonical(live[side]))
                                             for side in ("a", "b")},
        original_read_code_used=True, non_native_process_receipt_fixture=True,
        exact_original_final_return_expression_fixture=True,
        stopped_before_result_writer=True, native_processes_started=0)


def check_outer_reader(module, c, current, production_contract, reader_raw, profile, filename, root):
    root = root.resolve(strict=True)
    build_root = root / "non-native-build"
    build_root.mkdir()
    proof, cli_fixture = outer_cli_fixture(current, c, build_root)
    source = reader_raw.decode("utf-8")
    need(source.count(OUTER_NEW) == 1 and OUTER_OLD not in source,
         "the exact complete current outer comparison")
    code, fields, return_source = outer_return_expression(source, str(ROOT / "tests" / profile / filename))
    live = {side: outer_observation_fixture(code, fields, c, root, proof, side)
            for side in ("a", "b")}
    persisted = {side: c.decode(c.canonical(live[side])) for side in ("a", "b")}
    need(all(live[side] != persisted[side]
             and c.canonical(live[side]) == c.canonical(persisted[side]) for side in ("a", "b")),
         "both complete source-derived conclusions cross the actual tuple/list JSON boundary")
    application = root / "application"
    application.mkdir()
    package = root / "non-native-package"
    package.mkdir()
    installation_path = root / "non-native-installation.json"
    installation_pin = c.dump(installation_path, dict(non_native_fixture_only=True))
    args = SimpleNamespace(installation=installation_path, application=application,
                           output=root / "must-not-be-written.json")
    fixture_contract = dict(production_contract, source=proof["source"], native=proof["native"])
    installed = dict(package_root=str(package), non_native_fixture_only=True)
    observed = dict(non_native_fixture_only=True)
    autograd = "actual_observer_pid" in fields
    observer = "baseline_observe.py" if filename == "baseline_readback.py" else "observe.py"
    records = []
    for side in ("a", "b"):
        output = application / side / "actual"
        output.mkdir(parents=True)
        argv = [sys.executable, "-I", "-S", "-B", str(module.HERE / observer),
            "--installation", str(installation_path.resolve()), "--build", str(build_root),
            "--side", side, "--output", str(output)]
        records.append(dict(side=side, actual_argv=argv, output=str(output),
            actual_cwd=str(package), actual=dict(qualification_pid=8000 + (side == "b"))))
    producer = dict(
        status=("PASS_FINITE_PUBLIC_TENSOR_AUTOGRAD_BOTH_COLD_APPLICATIONS" if autograd
                else "PASS_FINITE_PUBLIC_TENSOR_BOTH_COLD_APPLICATIONS"),
        expected_owned_processes=2, actual_owned_processes_started=2, records=records,
        installation=str(installation_path.resolve()), source=proof["source"],
        native=proof["native"], build=str(build_root),
        complete_readback=[persisted[side] for side in ("a", "b")],
        non_native_fixture_only=True)
    old_namespace = dict(__name__="proof_boundary_outer_old_fixture",
                         __file__=str(ROOT / "tests" / profile / filename))
    old_source = source.replace(OUTER_NEW, OUTER_OLD)
    need(old_source.replace(OUTER_OLD, OUTER_NEW) == source,
         "the original outer direct comparison is recovered by one full-source inverse")
    exec(compile(old_source, str(ROOT / "tests" / profile / filename),
                 "exec", dont_inherit=True, optimize=0), old_namespace)
    accepted = "ACCEPTED_COMPLETE_OUTER_BOUNDARY_FIXTURE"
    rejected = "REJECTED_COMPLETE_OUTER_BOUNDARY_FIXTURE"

    def run(function, report, conclusions, expected, side=None):
        return outer_invoke(function, c, fixture_contract, installed, observed, args,
                            installation_pin, report, conclusions, expected, side)

    old_controls = [
        dict(name="old-direct-a-rejects-live-CLI-tuples",
             **run(old_namespace["read"], producer, live, rejected, "a")),
        dict(name="old-direct-b-rejects-live-CLI-tuples-after-a-lists",
             **run(old_namespace["read"], producer,
                   dict(a=persisted["a"], b=live["b"]), rejected, "b")),
    ]
    positive = []
    for name, conclusions in (
        ("both-live-original-CLI-tuples", live),
        ("both-already-serialized-complete-lists", persisted),
        ("all-mapping-key-orders-reversed-arrays-preserved",
         {side: outer_reverse_keys(live[side]) for side in ("a", "b")}),
    ):
        positive.append(dict(name=name, **run(module.read, producer, conclusions, accepted)))
    negative = []
    for index, side in enumerate(("a", "b")):
        conclusion = persisted[side]
        for path, value in leaves(conclusion):
            mutation = changed(value)
            report = copy.deepcopy(producer)
            set_leaf(report["complete_readback"][index], path, mutation)
            negative.append(dict(name="complete-leaf:" + side + ":" + repr(path),
                changed_path=list(path), before=value, after=mutation,
                **run(module.read, report, live, rejected, side)))
        for field in conclusion:
            report = copy.deepcopy(producer)
            del report["complete_readback"][index][field]
            negative.append(dict(name="missing-complete-field:" + side + ":" + field,
                changed_path=[field], **run(module.read, report, live, rejected, side)))
        for name in ("extra-complete-field", "extra-nested-proof-field", "appended-session"):
            report = copy.deepcopy(producer)
            target = report["complete_readback"][index]
            if name == "extra-complete-field":
                target["unexpected_fixture_field"] = True
            elif name == "extra-nested-proof-field":
                target["complete_original_build_readback"]["unexpected_fixture_field"] = True
            else:
                target["complete_sessions"].append(dict(unexpected_fixture_session=True))
            negative.append(dict(name=name + ":" + side,
                **run(module.read, report, live, rejected, side)))
        for path in outer_sequences(conclusion):
            report = copy.deepcopy(producer)
            outer_get(report["complete_readback"][index], path).reverse()
            negative.append(dict(name="reordered-complete-sequence:" + side + ":" + repr(path),
                changed_path=list(path), **run(module.read, report, live, rejected, side)))
        if autograd:
            report = copy.deepcopy(producer)
            report["records"][index]["actual"]["qualification_pid"] += 1
            negative.append(dict(name="independent-supervised-PID:" + side,
                complete_conclusions_still_equal=True,
                **run(module.read, report, live, rejected, side)))
    need(len({entry["name"] for entry in negative}) == len(negative)
         and not args.output.exists(), "all outer refusal controls are distinct and stopped before output")
    return dict(profile=profile, reader="tests/" + profile + "/" + filename,
        function="read", complete_reader_source=identity(reader_raw),
        non_native_fixture_only=True, complete_CLI_fixture=cli_fixture,
        complete_original_return_expression=return_source,
        complete_original_return_field_names=fields,
        complete_original_return_expression_fixtures=live,
        complete_serialized_producer_fixture=producer,
        complete_old_direct_comparison_rejections=old_controls,
        complete_positive_controls=positive, complete_negative_controls=negative,
        old_direct_comparison_rejections=len(old_controls),
        positive_count=len(positive), negative_count=len(negative),
        every_complete_return_leaf_mutated_on_both_sides=True,
        every_top_level_return_field_deleted_on_both_sides=True,
        every_nontrivial_fixture_sequence_order_refused_on_both_sides=True,
        original_verify_completed_called=True, full_review_observation_executed=False,
        only_original_final_return_expression_evaluated=True,
        original_read_function_code_used=True,
        original_process_receipt_replaced_by_explicit_non_native_fixture=True,
        actual_native_processes=0, native_or_Torch_application_qualified=False)


def check():
    need(__debug__ and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated checked CPython3.12")
    records, source_bindings, outer_records = [], [], []
    controls_source = HERE / "check.py"
    controls_raw = controls_source.read_bytes()
    for profile, readers, runtime_schema in PROFILES:
        common_path = ROOT / "tests" / profile / "common.py"
        c = load_common(common_path, "proof_boundary_common_" + profile)
        contract, inputs = c.sources()
        current_path = "tools/" + profile + "/package/heptatorch/_tensor_sources/runtime_cli/current.py"
        current = c.module(ROOT / current_path, "proof_boundary_current_" + profile,
                           contract["production_files"][current_path])
        control_raw, fact_a = current.read_file(controls_source)
        common_raw, fact_b = current.read_file(common_path)
        need(control_raw == controls_raw and common_raw == common_path.read_bytes(),
             "the original CLI reads both complete real source fixtures")
        need(type(fact_a["physical"]) is tuple and type(fact_b["physical"]) is tuple
             and len(fact_a["physical"]) == len(fact_b["physical"]) == 7,
             "the unchanged original CLI produces actual seven-field tuples")
        live_proof = dict(schema="non-native-JSON-proof-boundary-fixture.v1",
            image_physical_facts=dict(a=fact_a, b=fact_b),
            complete_ordered_fixture=[1, 2, 3], nested=dict(flag=True))
        persisted_proof = c.decode(c.canonical(live_proof))
        need(type(persisted_proof["image_physical_facts"]["a"]["physical"]) is list
             and persisted_proof != live_proof
             and c.canonical(persisted_proof) == c.canonical(live_proof),
             "the original serializer preserves every value and changes tuple representation")
        row = dict(journal=str(ROOT / "NON_NATIVE_PROOF_BOUNDARY_FIXTURE"),
                   pid=73, side="a", native_exit_code=0)
        runtime = dict(schema=runtime_schema, status="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO",
            child_pid=73, side="a", native_exit_code=0,
            source=contract["source"], native=contract["native"],
            complete_original_build_readback=persisted_proof,
            closed=True, broken_transport=False, pending_release_count=0,
            tracked_public_handles=[], errors=[], numerical_kernels_in_HIA=True,
            Python_numerical_kernels=False, original_session_source_unchanged=True,
            original_input_and_response_body_bytes=1048576,
            original_read_deadline_seconds=120, original_close_deadline_seconds=5,
            explicit_Owner_close_probe_executed=False, full_frontend_qualified=False,
            complete_source_and_image_inputs=[])
        negative_runtime_fields = {
            "schema": runtime_schema + ":changed",
            "status": "OPEN",
            "child_pid": 74,
            "side": "b",
            "native_exit_code": 1,
            "source": dict(contract["source"], bytes=contract["source"]["bytes"] + 1),
            "native": dict(contract["native"], bytes=contract["native"]["bytes"] + 1),
            "closed": False,
            "broken_transport": True,
            "pending_release_count": 1,
            "tracked_public_handles": [1],
            "errors": ["fixture"],
            "numerical_kernels_in_HIA": False,
            "Python_numerical_kernels": True,
            "original_session_source_unchanged": False,
            "original_input_and_response_body_bytes": 1048577,
            "original_read_deadline_seconds": 121,
            "original_close_deadline_seconds": 6,
            "explicit_Owner_close_probe_executed": True,
            "full_frontend_qualified": True,
        }
        for filename, function_name in readers:
            relative = "tests/" + profile + "/" + filename
            module = c.module(ROOT / relative, "proof_boundary_reader_" + profile + "_" + function_name,
                              contract["production_files"][relative])
            original = getattr(module, function_name)
            reader_raw, reader_fact = c.whole(ROOT / relative, contract["production_files"][relative])
            source = reader_raw.decode("utf-8")
            need(source.count(NEW) == 1 and OLD not in source, "exact whole proof comparison")
            old_source = source.replace(NEW, OLD)
            old_namespace = dict(__name__="proof_boundary_old_fixture", __file__=str(ROOT / relative))
            exec(compile(old_source, str(ROOT / relative), "exec", dont_inherit=True, optimize=0),
                 old_namespace)
            old_record = invoke(old_namespace[function_name], c, runtime, live_proof, contract, row,
                                "REJECTED_COMPLETE_BOUNDARY_FIXTURE")
            positive = []
            for label, proof in (
                ("live-original-tuples", live_proof),
                ("already-serialized-lists", persisted_proof),
                ("complete-key-order-changed", dict(reversed(list(live_proof.items())))),
            ):
                positive.append(dict(name=label, **invoke(original, c, runtime, proof, contract, row,
                    "ACCEPTED_COMPLETE_BOUNDARY_FIXTURE")))
            negative = []
            for path, value in leaves(persisted_proof):
                mutated = copy.deepcopy(runtime)
                set_leaf(mutated["complete_original_build_readback"], path, changed(value))
                negative.append(dict(name="proof-leaf:" + repr(path),
                    **invoke(original, c, mutated, live_proof, contract, row,
                        "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            for name in ("extra-proof-field", "missing-proof-field", "reordered-proof-sequence"):
                mutated = copy.deepcopy(runtime)
                proof = mutated["complete_original_build_readback"]
                if name == "extra-proof-field":
                    proof["extra"] = True
                elif name == "missing-proof-field":
                    del proof["schema"]
                else:
                    proof["complete_ordered_fixture"].reverse()
                negative.append(dict(name=name, **invoke(original, c, mutated, live_proof, contract, row,
                    "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            for name, value in negative_runtime_fields.items():
                mutated = copy.deepcopy(runtime)
                mutated[name] = value
                negative.append(dict(name="runtime-field:" + name,
                    **invoke(original, c, mutated, live_proof, contract, row,
                        "REJECTED_COMPLETE_BOUNDARY_FIXTURE")))
            need(len({entry["name"] for entry in negative}) == len(negative),
                 "all distinct original predicate and nested proof controls")
            records.append(dict(profile=profile, reader=relative, function=function_name,
                source=reader_fact, old_direct_comparison=old_record,
                complete_positive_controls=positive, complete_negative_controls=negative,
                positive_count=len(positive), negative_count=len(negative)))
            with tempfile.TemporaryDirectory(prefix="heptatorch-non-native-outer-proof-") as directory:
                outer_records.append(check_outer_reader(module, c, current, contract, reader_raw,
                                                        profile, filename, Path(directory)))
        c.recheck(inputs)
        source_bindings.append(dict(profile=profile, complete_inputs=inputs,
                                    all_complete_sources_rechecked=True))
    need(controls_source.read_bytes() == controls_raw, "complete control source unchanged")
    return dict(schema="heptatorch.public.tensor.JSON-proof-boundary-controls.v1",
        status="PASS_THREE_ORIGINAL_READER_JSON_BOUNDARIES_AND_COMPLETE_REFUSALS",
        actual_CPython_controls_executed=True, control_source=identity(controls_raw),
        original_readers=len(records), old_direct_comparison_rejections=len(records),
        actual_positive_controls=sum(row["positive_count"] for row in records),
        actual_negative_controls=sum(row["negative_count"] for row in records),
        complete_records=records, complete_profile_source_bindings=source_bindings,
        original_outer_readers=len(outer_records),
        outer_old_direct_comparison_rejections=sum(row["old_direct_comparison_rejections"] for row in outer_records),
        actual_outer_positive_controls=sum(row["positive_count"] for row in outer_records),
        actual_outer_negative_controls=sum(row["negative_count"] for row in outer_records),
        complete_outer_report_controls=outer_records,
        actual_native_processes=0, numerical_kernels_executed=False,
        actual_application_archives_received=False, Tensor_or_autograd_application_qualified=False,
        full_PyTorch_rewrite_qualified=False, source_only_fixtures=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = check()
    except BaseException:
        result = dict(status="FAIL_JSON_PROOF_BOUNDARY_CONTROLS", error=traceback.format_exc(),
                      actual_native_processes=0, source_only_fixtures=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n",
                               encoding="utf-8")
        raise
    args.output.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with args.output.open("xb") as stream:
        stream.write(raw)
    need(args.output.read_bytes() == raw, "complete control report readback")
    text = raw.decode("ascii")
    count = (len(text) + 8191) // 8192
    for ordinal in range(count):
        start = ordinal * 8192
        part = text[start:start + 8192]
        print(json.dumps(dict(status="PUBLIC_TENSOR_PROOF_BOUNDARY_REPORT_CHUNK",
            part=ordinal, parts=count, start=start, complete_report=identity(raw),
            part_identity=identity(part.encode("ascii")), text=part),
            sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(dict(status=result["status"], original_readers=result["original_readers"],
        actual_positive_controls=result["actual_positive_controls"],
        actual_negative_controls=result["actual_negative_controls"],
        old_direct_comparison_rejections=result["old_direct_comparison_rejections"],
        original_outer_readers=result["original_outer_readers"],
        outer_old_direct_comparison_rejections=result["outer_old_direct_comparison_rejections"],
        actual_outer_positive_controls=result["actual_outer_positive_controls"],
        actual_outer_negative_controls=result["actual_outer_negative_controls"],
        complete_report=identity(raw), actual_native_processes=0, source_only_fixtures=True),
        sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
