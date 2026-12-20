#!/usr/bin/env python3
"""Compile and join the complete explicit original35 source package; start no runtime."""
import argparse
import ast
import copy
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

NS = "tests/main3908_original35_candidate_v1"
SELF = "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
AUDIT = {"process_starts": 0, "Torch_imports": 0, "network_connections": 0, "FFI_calls": 0}


def need(ok, why):
    if not ok:
        raise ValueError("complete original35 source preflight: " + why)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(rows):
    value = {}
    for key, item in rows:
        need(key not in value, "unique JSON field")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False)
            + "\n").encode("ascii")


def audit(event, arguments):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp",
                 "os.fork", "os.forkpty", "os.exec"):
        AUDIT["process_starts"] += 1
        raise RuntimeError("source preflight forbids child execution")
    if event == "import" and str(arguments[0]).split(".")[0] in ("torch", "numpy"):
        AUDIT["Torch_imports"] += 1
        raise RuntimeError("source preflight forbids Torch/numpy imports")
    if event.startswith("socket."):
        AUDIT["network_connections"] += 1
        raise RuntimeError("source preflight forbids network access")
    if event in ("ctypes.dlopen", "ctypes.call_function"):
        AUDIT["FFI_calls"] += 1
        raise RuntimeError("source preflight forbids foreign runtime calls")


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
             "canonical physical source path")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source entity")
        fields = lambda value: {key: getattr(value, key) for key in FIELDS}
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            raw = stream.read()
            closed = os.fstat(stream.fileno())
        need(fields(before) == fields(opened) == fields(closed) == fields(path.lstat())
             and len(raw) == before.st_size, "source unchanged through complete read")
        pin = identity(raw)
        if expected is not None:
            need(pin["sha256"] == expected if type(expected) is str else
                 pin == {key: expected[key] for key in ("bytes", "sha256")},
                 "whole expected input identity: " + str(path))
        record = {"identity": pin, "physical": fields(before), "mode": stat.S_IMODE(before.st_mode)}
        old = self.rows.setdefault(str(path), record)
        need(old == record, "all repeated reads select the same complete physical source")
        return raw

    def recheck(self):
        for path, row in tuple(self.rows.items()):
            self.bind(Path(path), row["identity"])
        return {name: True for name in self.rows}


def module(path, inputs, name):
    raw = inputs.bind(path)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def source_ranges(raw):
    text = raw.decode("ascii", "strict")
    matches = list(re.finditer(r"^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b", text, re.M))
    return {match.group(1): (match.start(), matches[index + 1].start()
                            if index + 1 < len(matches) else len(text))
            for index, match in enumerate(matches)}


def complete_inverse(original, current, ledger):
    need(identity(original) == ledger["original"] and identity(current) == ledger["current"]
         and len(ledger["complete_edits"]) == 78, "complete original/current coordinator identities")
    text = original.decode("ascii", "strict")
    proof = []
    for ordinal, edit in enumerate(ledger["complete_edits"]):
        need(edit["ordinal"] == ordinal and identity(text.encode("ascii")) == edit["complete_input"],
             "complete edit input")
        before, after = edit["before"], edit["after"]
        need(before != after and before and after, "nonempty exact replacement")
        start, end = source_ranges(text.encode("ascii"))[edit["scope"]] if edit["scope"] else (0, len(text))
        region = text[start:end]
        offsets = [start + match.start() for match in re.finditer(re.escape(before), region)]
        need(len(offsets) == edit["count"] and offsets == edit["original_character_offsets"],
             "complete scoped occurrence ledger")
        changed = text[:start] + region.replace(before, after) + text[end:]
        need(identity(changed.encode("ascii")) == edit["complete_output"], "complete edit output")
        restored = changed
        for index in range(len(offsets) - 1, -1, -1):
            position = offsets[index] + index * (len(after) - len(before))
            need(restored[position:position + len(after)] == after, "exact inverse coordinates")
            restored = restored[:position] + before + restored[position + len(after):]
        need(restored == text, "entire coordinate inverse")
        reverse_start, reverse_end = (source_ranges(changed.encode("ascii"))[edit["scope"]]
                                      if edit["scope"] else (0, len(changed)))
        reverse_region = changed[reverse_start:reverse_end]
        need(reverse_region.count(after) == edit["count"]
             and changed[:reverse_start] + reverse_region.replace(after, before)
                 + changed[reverse_end:] == text, "entire independent scoped inverse")
        proof.append({"ordinal": ordinal, "label": edit["label"], "scope": edit["scope"],
                      "input": edit["complete_input"], "output": edit["complete_output"],
                      "count": edit["count"], "coordinate_inverse": True, "scoped_inverse": True})
        text = changed
    need(text.encode("ascii") == current, "whole forward derivation")
    old_ranges, new_ranges = source_ranges(original), source_ranges(current)
    need(old_ranges.keys() == new_ranges.keys(), "all original complete definitions")
    changed = []
    unchanged = {}
    for name, (a, b) in old_ranges.items():
        c, d = new_ranges[name]
        if original[a:b] == current[c:d]:
            unchanged[name] = identity(original[a:b])
        else:
            changed.append(name)
    need(changed == ["build_binding", "cat_source_binding", "public_f64_view_binding",
                     "runner_command", "qualify_resource7", "main"]
         and len(unchanged) == 17, "only the six explicit coordinator boundaries changed")
    need(unchanged == {row["name"]: {key: row[key] for key in ("bytes", "sha256")}
                       for row in ledger["complete_unchanged_definitions"]},
         "all seventeen complete unchanged definitions")
    return {"complete_edits": proof, "changed_definitions": changed,
            "complete_unchanged_definitions": unchanged,
            "whole_forward_and_two_inverses": True}


def assignment(tree, name):
    rows = [node.value for node in tree.body if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)]
    need(len(rows) == 1, "one complete assignment: " + name)
    return rows[0]


def syntax(node):
    return ast.dump(node, include_attributes=False)


def preserved_obligations(original, current, coordinator, plan):
    a, b = ast.parse(original), ast.parse(current)
    names = ("FORWARD_PROOFS", "WHEEL_PROOF", "GROUPS", "SUITE_TIMEOUT_SECONDS")
    for name in names:
        need(syntax(assignment(a, name)) == syntax(assignment(b, name)),
             "entire original constant: " + name)
        need(getattr(coordinator, name) == ast.literal_eval(assignment(a, name)),
             "actual imported constant matches original syntax: " + name)
    am = next(node for node in a.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    bm = next(node for node in b.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    ar, br = assignment(am, "result"), assignment(bm, "result")
    need(isinstance(ar, ast.Dict) and isinstance(br, ast.Dict)
         and [syntax(key) for key in ar.keys] == [syntax(key) for key in br.keys],
         "complete original main report fields remain in order")
    changed = [ast.literal_eval(key) for key, old, new in zip(ar.keys, ar.values, br.values)
               if syntax(old) != syntax(new)]
    need(changed == ["schema"], "only explicit schema differs in the initial original report")
    need(plan["required_functions"] == 800 and plan["required_units"] == 15
         and plan["required_groups"] == len(coordinator.GROUPS) == 35
         and plan["required_cases"] == sum(plan["required_suites"].values()) == 16365
         and list(plan["required_suites"]) == list(coordinator.GROUPS)
         and plan["required_f64_view_gate"]["cases"] == 1124
         and plan["required_f64_view_gate"]["native_sessions"] == 1175,
         "complete old800 obligations, current35 denominator and separate strict view gate")
    return {"original_groups": list(coordinator.GROUPS),
            "complete_original_comparisons": plan["required_suites"],
            "original_comparisons": 16365, "separate_F64_view_comparisons": 1124,
            "separate_F64_view_sessions": 1175, "complete_preserved_constants": list(names),
            "initial_report_changed_fields": changed, "canonical800_unchanged": True}

def pure_interfaces(repository, coordinator, inputs):
    helpers = (coordinator.public_f64_logical192, coordinator.f64_fixtures,
               coordinator.half_fixtures)
    reader_parameters = {}
    for helper in helpers:
        signature = inspect.signature(helper.reader_cli)
        parameter = signature.parameters.get("candidate_context")
        need(parameter is not None and parameter.kind == inspect.Parameter.KEYWORD_ONLY
             and parameter.default is inspect.Parameter.empty,
             "mandatory explicit candidate context on every reference reader CLI")
        reader_parameters[helper.__name__] = str(signature)
    views = importlib.import_module("main3908_original35_candidate_v1.f64_view")
    need(list(inspect.signature(views.qualify).parameters) ==
         ["report", "repository", "build", "build_sha", "output", "inputs", "candidate_context"],
         "actual seven-argument independent strict F64 view reader")
    C = coordinator._generator.load_common(repository, inputs)
    generator_inputs = C.Inputs(inputs.bind)
    generator_contract = C.contract(repository, generator_inputs)
    disabled = copy.deepcopy(generator_contract)
    disabled["native_execution_enabled"] = False
    disabled["actual_source_qualification"] = None
    try:
        C.actual_source_gate(repository, disabled, generator_inputs)
    except ValueError as error:
        disabled_error = {"type": type(error).__name__, "message": str(error)}
    else:
        raise ValueError("disabled Generator preparation was admitted")
    need("disabled until complete source receipt" in disabled_error["message"],
         "native enablement requires complete actual source reports")
    reader = C.local_module("reader.py", generator_contract["package_inputs"]["reader.py"],
                            generator_inputs, "source_preflight_generator_complete_reader")
    expected = ["report", "repository", "build", "build_sha", "directory", "package", "candidate",
                "original26", "preparation", "stack_build", "candidate_context", "inputs"]
    need(list(inspect.signature(reader.qualify_generator131).parameters) == expected,
         "complete Generator reader API retains all current physical roots")
    need(coordinator._generator.CONTROLLER_TIMEOUT_SECONDS == {"qualify": 600, "custody": 600}
         and coordinator.SUITE_TIMEOUT_SECONDS["generator131"] == 600,
         "original run600 and distinct bounded pure/custody controllers")
    return {"reader_cli_signatures": reader_parameters,
            "strict_F64_view_reader": str(inspect.signature(views.qualify)),
            "Generator_reader_parameters": expected,
            "Generator_pending_gate_rejection": disabled_error,
            "Generator_contract_native_enabled": generator_contract["native_execution_enabled"],
            "Generator_actual_source_qualification_present":
                generator_contract["actual_source_qualification"] is not None,
            "source_and_preparation_execute_in_separate_CPython": True,
            "preparation9_is_not_original11_or_original71": True,
            "preparation_outer_deadline_invented": False}


def argv_routing(repository, output, coordinator, inputs):
    context_path = output / "source-only-argv-context.json"
    context_raw = encoded({"schema": "SOURCE_ONLY_ARGV_FIXTURE_NOT_A_CANDIDATE_ADMISSION",
                          "runtime_qualified": False, "native_executed": False})
    context_path.write_bytes(context_raw)
    need(context_path.read_bytes() == context_raw, "explicit invalid-admission argv fixture")
    inputs.candidate_context = context_path
    build = output / "not-a-native-build"
    build_sha = "0" * 64
    reference_root = output / "not-an-executed-reference"
    generator = object.__new__(coordinator._generator.PreparedGenerator)
    generator.repository, generator.root = repository, output / "separate-generator-output"
    generator.context_path, generator.context = context_path, {"side": "a"}
    generator.stack_build = output / "not-an-executed-stack-build"
    generator.sources = {"candidate": reference_root / "candidate",
                         "original26": reference_root / "original26"}
    generator.inputs = inputs
    generator.torch_python = Path(sys.executable)
    generator.torch_identity = identity(inputs.bind(generator.torch_python.resolve(strict=True)))

    class FixtureArguments:
        def __init__(self):
            self.cache = {"current_generator": generator}

        def legacy(self):
            return None

        def bool27(self):
            return reference_root / "bool27.json"

        def shared(self):
            return reference_root / "shared"

        def reference76(self):
            return reference_root / "original76"

        def f32_reader(self):
            return reference_root / "original-F32-reader"

        def f32_reference(self):
            return reference_root / "original-F32-reference.json"

        def __getattr__(self, name):
            need(name in {"public_f64_logical192", "public_f64_view", "f64_48", "half47",
                          "half_logical", "half_mul", "half_neg", "half_addsub", "wide_neg",
                          "half_div", "public_f64_arithmetic", "typed_relu", "same_f64_arithmetic"},
                 "one explicit source-only fixture argument shape: " + name)
            return lambda: {"root": reference_root / name,
                            "source": reference_root / name / "source",
                            "report": reference_root / name / "report.json",
                            "execution": reference_root / name / "execution"}

    expected_scripts = {
        "bool27": "current_runtime_historical/run.py",
        "integral24": "current_runtime_historical/run.py",
        "original76": "current_runtime_legacy/run.py",
        "sum32": "current_runtime_legacy/sum32.py",
        "sum_f32_17": "sum_f32_review/fusion.py", "current35": "current_runtime35.py",
        "base270": "current_runtime270.py", "live32": "current_runtime_live32.py",
        "logical147": "logical_reductions/qualify.py", "resource7": "current_runtime_resources/qualify.py",
        "asstrided16": "current_runtime_asstrided/qualify.py", "cat4": "current_runtime_cat4/run.py",
        "metadata10": "current_runtime_metadata10/worker.py",
        "public_f64_logical192": "public_f64_logical/qualify736.py",
        "f64_48": "current_runtime_f64_fixtures.py", "half47": "current_runtime_half_fixtures.py",
        "half_logical264": "half_logical/run.py", "half_transactions12": "half_logical/run.py",
    }
    for name in ("numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg",
                 "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit",
                 "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward"):
        expected_scripts[name] = name + "/run.py"
    need(set(expected_scripts) | {"generator131"} == set(coordinator.GROUPS),
         "all thirty-five source-only routes are explicit")
    fixtures = FixtureArguments()
    commands = {}
    for name in coordinator.GROUPS:
        directory = generator.root / "application" if name == "generator131" else output / ("argv-" + name)
        argv = coordinator.runner_command(name, build, build_sha, directory, fixtures, inputs,
                                           Path(sys.executable))
        script = (repository / coordinator._generator.PRIVATE_RUN_PATH if name == "generator131"
                  else repository / NS / expected_scripts[name])
        flags = ["-B"] if name in ("base270", "generator131") else (["-E", "-S", "-B"] if name == "sum_f32_17"
                                                   else ["-I", "-S", "-B"])
        need(argv[:len(flags) + 2] == [sys.executable, *flags, str(script)],
             "actual original interpreter/flags and exact current script: " + name)
        need(argv.count("--candidate-context") == 1
             and argv[argv.index("--candidate-context") + 1] == str(context_path)
             and argv.count("--output") == 1, "one complete context and one output: " + name)
        expected_output = generator.root if name == "generator131" else directory
        need(argv[argv.index("--output") + 1] == str(expected_output),
             "actual distinct phase/root output semantics: " + name)
        if name == "generator131":
            need(argv[argv.index("--phase") + 1] == "run"
                 and argv[argv.index("--side") + 1] == "a", "only actual original Generator run route")
        commands[name] = {"argv": argv, "source": identity(inputs.bind(script)),
                          "process_started": False}
    phases = {}
    for name in ("qualify", "custody"):
        argv = generator.command(name)
        need(argv[:4] == [sys.executable, "-I", "-S", "-B"]
             and argv[argv.index("--phase") + 1] == name
             and argv[argv.index("--output") + 1] == str(generator.root),
             "remaining independent isolated Generator controller argv")
        phases[name] = {"argv": argv,
                        "timeout_seconds": coordinator._generator.CONTROLLER_TIMEOUT_SECONDS[name],
                        "process_started": False}
    return {"complete35_commands": commands, "separate_Generator_phase_commands": phases,
            "fixture_context": identity(context_raw),
            "fixture_status": "ARGUMENT_ROUTING_ONLY_INVALID_NATIVE_ADMISSION",
            "actual_case_or_reference_created": False, "native_processes": 0,
            "Torch_processes": 0, "reference_programs_executed": False}


def private_run_source_controls(repository, coordinator, inputs):
    G = coordinator._generator
    C = G.load_common(repository, inputs)
    scoped = C.Inputs(inputs.bind)
    spec = C.contract(repository, scoped)
    source = C.local_module("source.py", spec["package_inputs"]["source.py"], scoped,
                            "original35_private_run_source_derivation")
    original = inputs.bind(repository / G.NS / "run.py", G.RUN)
    current_path = repository / G.PRIVATE_RUN_PATH
    current = inputs.bind(current_path, G.PRIVATE_RUN)
    ledger = decode(inputs.bind(current_path.with_name("generator-run-edits.json"), G.PRIVATE_RUN_LEDGER))
    derived, proof = source.apply(original, ledger["complete_edits"])
    need(derived == current and proof["complete_coordinate_inverse"] is True
         and len(ledger["complete_edits"]) == 4
         and ledger["original"] == identity(original) and ledger["current"] == identity(current),
         "complete run-only controller source and all four whole inverses")
    old, new = source.complete_functions(original), source.complete_functions(current)
    need(old.keys() == new.keys()
         and [name for name in old if old[name] != new[name]] == ["main"],
         "all original controller phase and oracle run bodies are byte-identical")
    tree = ast.parse(current)
    main_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    guard_nodes = [node for node in main_node.body if isinstance(node, ast.Expr)
                   and isinstance(node.value, ast.Call)
                   and isinstance(node.value.func, ast.Attribute)
                   and isinstance(node.value.func.value, ast.Name)
                   and node.value.func.value.id == "C" and node.value.func.attr == "need"]
    requested = next(node for node in main_node.body if isinstance(node, ast.Assign)
                     and any(isinstance(target, ast.Name) and target.id == "requested_python"
                             for target in node.targets))
    need(len(guard_nodes) == 3, "two leading private guards and the output guard")
    function = ast.FunctionDef(name="guard", args=ast.arguments(posonlyargs=[],
        args=[ast.arg(arg="args"), ast.arg(arg="sys")], vararg=None, kwonlyargs=[],
        kw_defaults=[], kwarg=None, defaults=[]),
        body=[copy.deepcopy(guard_nodes[0]), copy.deepcopy(requested), copy.deepcopy(guard_nodes[1])],
        decorator_list=[], type_params=[])
    program = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    scope = {"C": C, "Path": Path}
    exec(compile(program, str(current_path) + ":EXACT_GUARD_SOURCE_CONTROL", "exec",
                 dont_inherit=True, optimize=0), scope)
    executable = Path(sys.executable).absolute()

    def fixture():
        args = types.SimpleNamespace(phase="run", torch_python=executable)
        runtime = types.SimpleNamespace(implementation=types.SimpleNamespace(name="cpython"),
            executable=str(executable), flags=types.SimpleNamespace(optimize=0, dont_write_bytecode=1,
                                                                   isolated=0, no_site=0))
        return args, runtime
    args, runtime = fixture()
    scope["guard"](args, runtime)
    refusals = {}
    for name in ("wrong_phase", "wrong_implementation", "optimized", "bytecode_enabled",
                 "isolated", "no_site", "relative_requested_path", "wrong_actual_interpreter"):
        args, runtime = fixture()
        if name == "wrong_phase":
            args.phase = "prepare"
        elif name == "wrong_implementation":
            runtime.implementation.name = "pypy"
        elif name == "optimized":
            runtime.flags.optimize = 1
        elif name == "bytecode_enabled":
            runtime.flags.dont_write_bytecode = 0
        elif name == "isolated":
            runtime.flags.isolated = 1
        elif name == "no_site":
            runtime.flags.no_site = 1
        elif name == "relative_requested_path":
            args.torch_python = Path("relative-python")
        else:
            runtime.executable = str(executable.with_name("different-python"))
        try:
            scope["guard"](args, runtime)
        except ValueError as error:
            refusals[name] = {"type": type(error).__name__, "message": str(error)}
        else:
            raise ValueError("actual private-run predicate accepted " + name)
    support = inputs.bind(repository / "tests/pytorch_oracle.py",
        "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae")
    oracle = inputs.bind(repository / "tests/pytorch_cpu_generator_oracle.py",
        "3b9e1c9058776c67c00c4b07610a2a0d377dda16ca4a956d7e66c442bdfd4157")
    checks = assignment(ast.parse(support), "CHECKS")
    need(isinstance(checks, ast.Dict) and len(checks.keys) == 11,
         "all eleven complete original installed-wheel/environment predicates")
    text = oracle.decode("ascii", "strict")
    predicate = "provenance = support['PROVENANCE']; assert provenance['status']=='PASS' and len(provenance['checks'])==11 and all(provenance['checks'].values())"
    need(text.count(predicate) == 1 and text.index(predicate) < text.index("    for name in PLAN:"),
         "the complete original provenance predicate precedes the original native case loop")
    return {"run_controller": identity(current), "original_controller": identity(original),
            "whole_four_edit_derivation": True, "only_changed_definition": "main",
            "all_original_run_phase_bodies_identical": True, "exact_guard_positive": True,
            "exact_guard_refusals": refusals, "guard_fixture_is_not_actual_interpreter_qualification": True,
            "complete_original_Torch_provenance_checks":
                [ast.literal_eval(key) for key in checks.keys],
            "actual_Torch_or_native_executed": False}


def complete_proof_JSON_controls(repository, coordinator, inputs, spec):
    repair = decode(inputs.bind(repository / NS / "coordinator-resource-proof-edits.json"))
    producer_path = repository / repair["path"]
    producer = inputs.bind(producer_path, repair["current"])
    before = repair["complete_before"].encode("ascii")
    need(identity(before) == repair["original"] and len(repair["complete_edits"]) == 1,
         "whole preserved Resource7 beforeimage")
    edit = repair["complete_edits"][0]
    a, b = edit["before"].encode("ascii"), edit["after"].encode("ascii")
    need(before.count(a) == producer.count(b) == 1 and before.replace(a, b, 1) == producer
         and producer.replace(b, a, 1) == before,
         "one complete Resource7 proof serialization edit and inverse")
    outer = inputs.bind(repository / NS / "qualify.py")
    expected = [
        (producer, "_candidate.canonical(proof['complete_candidate_build_admission'])==_candidate.canonical(proofs[0])"),
        (outer, "_candidate.canonical(report['complete_candidate_build_admission']) == _candidate.canonical(current_proofs[0])")]
    programs = []
    for source, expression in expected:
        wanted = syntax(ast.parse(expression, mode="eval").body)
        found = [node for node in ast.walk(ast.parse(source))
                 if isinstance(node, ast.Compare) and syntax(node) == wanted]
        need(len(found) == 1, "the complete actual proof equality at each serialization boundary")
        programs.append(compile(ast.fix_missing_locations(ast.Expression(body=copy.deepcopy(found[0]))),
                                str(producer_path) + ":COMPLETE_VALUE_JSON_CONTROL", "eval"))
    historical_path = "tools/current_runtime/main3908_original35_qualification_v1/source-evidence/public-cli.json"
    raw = inputs.bind(repository / historical_path, spec["package_files"][historical_path])
    serialized = decode(raw)
    fresh = copy.deepcopy(serialized)
    need(set(fresh["image_physical_facts"]) == {"a", "b"}, "both actual historical image facts")
    for side in ("a", "b"):
        row = fresh["image_physical_facts"][side]
        need(type(row["physical"]) is list and len(row["physical"]) == 7
             and all(type(value) is int for value in row["physical"]), "exact original seven integer fields")
        row["physical"] = tuple(row["physical"])
    need(fresh != serialized, "original tuple versus JSON-list failure is retained as the control premise")

    def evaluate(value):
        scope = {"_candidate": coordinator._candidate,
                 "proof": {"complete_candidate_build_admission": value}, "proofs": [fresh],
                 "report": {"complete_candidate_build_admission": value}, "current_proofs": [fresh]}
        return [eval(program, scope) for program in programs]

    need(evaluate(serialized) == [True, True], "both complete-value comparisons preserve all original data")
    rejected = []
    for side in ("a", "b"):
        for index in range(7):
            value = copy.deepcopy(serialized)
            value["image_physical_facts"][side]["physical"][index] += 1
            need(evaluate(value) == [False, False], "changed complete physical field is rejected")
            rejected.append({"side": side, "physical_index": index})
        for key in ("bytes", "sha256"):
            value = copy.deepcopy(serialized)
            item = value["image_physical_facts"][side]["identity"]
            item[key] = item[key] + 1 if key == "bytes" else ("0" if item[key][0] != "0" else "1") + item[key][1:]
            need(evaluate(value) == [False, False], "changed complete image identity is rejected")
            rejected.append({"side": side, "identity_field": key})
    value = copy.deepcopy(serialized)
    value["image_physical_facts"]["a"]["physical"] = list(reversed(value["image_physical_facts"]["a"]["physical"]))
    need(evaluate(value) == [False, False], "physical-array order remains part of the full comparison")
    return {"complete_actual_historical_record": identity(raw),
            "historical_record_is_representation_control_only": True,
            "old_direct_equality_failure_preserved": True, "two_complete_comparisons": True,
            "complete_A_B_field_rejections": rejected, "array_order_rejected": True,
            "fresh_physical_candidate_or_runtime_qualification_claimed": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--canonical-parent", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "actual isolated CPython3.12 with enabled assertions")
    repository, parent = (value.resolve(strict=True) for value in (args.repository, args.canonical_parent))
    output = args.output.resolve()
    need(repository.is_dir() and parent.is_dir()
         and not repository.is_relative_to(parent) and not parent.is_relative_to(repository),
         "two disjoint complete source checkouts")
    need(all(output != value and not output.is_relative_to(value) and not value.is_relative_to(output)
             for value in (repository, parent)), "fresh output separate from both checkouts")
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    report = {"schema": "heptatorch.main3908.original35.complete-source-preflight.v1",
              "status": "RUNNING_SOURCE_PREFLIGHT", "CPython_executed": True,
              "native_executed": False, "Torch_executed": False,
              "reference_programs_executed": False, "archive_decoded": False,
              "original35_complete_numerical_qualification": False,
              "runtime_qualification": "HOLD", "error": None}
    sys.addaudithook(audit)
    try:
        inputs.bind(Path(sys.executable).resolve(strict=True))
        contract_path = repository / NS / "coordinator-contract.json"
        spec = decode(inputs.bind(contract_path, args.contract_sha256))
        need(spec["source_preflight"] == {"path": SELF, "native_enabled": False,
                                          "reference_execution_enabled": False},
             "this complete source preflight is never a native execution gate")
        complete = {**spec["original_files"], **spec["package_files"]}
        need(str(Path(__file__).resolve(strict=True)) == str(repository / SELF)
             and SELF in spec["package_files"], "this actual complete checker is caller-pinned")
        for relative in ("__init__.py", "context.py", "coordinator_package.py"):
            path = NS + "/" + relative
            inputs.bind(repository / path, complete[path])
        sys.path.insert(0, str(repository / "tests"))
        package = importlib.import_module("main3908_original35_candidate_v1.coordinator_package")
        report["complete_source_custody"] = package.bind_all(repository, inputs, args.contract_sha256)
        compiled = {}
        for path, pin in complete.items():
            if path.endswith(".py"):
                raw = inputs.bind(repository / path, pin)
                code = compile(raw, str(repository / path), "exec", dont_inherit=True, optimize=0)
                need(code.co_filename == str(repository / path), "complete compilation source filename")
                compiled[path] = {"identity": identity(raw), "co_filename": code.co_filename,
                                  "complete_compilation": True, "executed_by_compile": False}
        report["compiled_complete_sources"] = compiled
        for relative in ("tests/qualify_current_runtime.py",
                         "validation/current-runtime800/qualification-plan.json",
                         "tools/current_runtime/qualification.py"):
            historical = inputs.bind(parent / relative, complete[relative])
            need(historical == inputs.bind(repository / relative, complete[relative]),
                 "fixed canonical source beforeimage is unchanged in current repository")
        original = inputs.bind(repository / "tests/qualify_current_runtime.py",
                               complete["tests/qualify_current_runtime.py"])
        current = inputs.bind(repository / NS / "qualify.py", complete[NS + "/qualify.py"])
        ledger = decode(inputs.bind(repository / NS / "coordinator-edits.json",
                                    complete[NS + "/coordinator-edits.json"]))
        report["complete_coordinator_derivation"] = complete_inverse(original, current, ledger)
        coordinator = module(repository / NS / "qualify.py", inputs,
                              "main3908_original35_candidate_v1.complete_preflight_coordinator")
        need(coordinator.ROOT == repository and coordinator.CANDIDATE_ROOT == repository / NS,
             "actual coordinator is rooted in this complete current checkout")
        plan = decode(inputs.bind(parent / "validation/current-runtime800/qualification-plan.json"))
        report["complete_original_obligations"] = preserved_obligations(original, current, coordinator, plan)
        report["complete_actual_source_interfaces"] = pure_interfaces(repository, coordinator, inputs)
        report["complete_source_argv_routing"] = argv_routing(repository, output, coordinator, inputs)
        report["private_Generator_run_controls"] = private_run_source_controls(
            repository, coordinator, inputs)
        report["complete_proof_JSON_boundary_controls"] = complete_proof_JSON_controls(
            repository, coordinator, inputs, spec)
        loaded = {}
        for name, value in tuple(sys.modules.items()):
            filename = getattr(value, "__file__", None)
            if type(filename) is str:
                path = Path(filename)
                if path.is_absolute() and path.is_relative_to(repository):
                    relative = path.relative_to(repository).as_posix()
                    need(relative in complete and relative.endswith(".py"),
                         "every actual repository module import belongs to the fixed complete manifest")
                    loaded[name] = {"path": relative,
                                    "identity": identity(inputs.bind(path, complete[relative]))}
        report["complete_loaded_repository_modules"] = loaded
        report["all_input_rechecks"] = inputs.recheck()
        need(all(value == 0 for value in AUDIT.values()), "no process, Torch, connection or FFI activity")
        report.update(status="PASS_MAIN3908_COMPLETE_ORIGINAL35_SOURCE_PREFLIGHT_ONLY",
                      complete_original_groups=35, original_comparison_obligations=16365,
                      separate_F64_view_obligations=1124, separate_F64_view_sessions=1175,
                      all_original_source_bytes_unchanged=True,
                      candidate_provider_and_explicit_context_only=True,
                      original_numeric_and_resource_predicates_preserved=True,
                      canonical800_qualification_transferred=False,
                      Generator_actual_source_and_nine_process_preparation_still_required=True)
    except BaseException:
        report["status"] = "FAIL_COMPLETE_SOURCE_PREFLIGHT"
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        report["audit_counts"] = dict(AUDIT)
        raw = encoded(report)
        destination = output / "report.json"
        destination.write_bytes(raw)
        need(destination.read_bytes() == raw, "whole complete source report artifact-input readback")
        # The full JSON file is retained even if this bounded inline export refuses.
        need(len(raw) <= 1048576, "one unchanged one-MiB complete inline source report")
        print("MAIN3908_ORIGINAL35_COMPLETE_SOURCE_REPORT " +
              json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":")))
        print(json.dumps({"status": report["status"], "complete_report": identity(raw),
                          "runtime_qualified": False, "original35_numerically_complete": False},
                         sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
