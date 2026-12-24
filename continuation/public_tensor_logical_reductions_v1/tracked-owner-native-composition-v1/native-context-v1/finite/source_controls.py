#!/usr/bin/env python3
"""Execute all55 original finite SOURCE controls and current finite-interface controls.

All actual numeric globals remain unadmitted. The explicit composition is a
checked expectation only; a separate whole same-job SOURCE/build gate must
succeed before the finite driver can bind it and run original native children.
"""
import argparse
import ast
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
SOURCE_LIMIT = 1024 * 1024
PIN_FIELDS = {"path","blob_sha","bytes","sha256"}
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/source_controls.py"
SCHEMA = "heptatorch.public-logical.current-finite-collector-source-input.v1"
STATUS = "PASS_ACTUAL_CPYTHON_CURRENT_LOGICAL_COLLECTOR_SOURCE_ONLY"
PHYSICAL = {"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"}
ORIGINAL_SOURCE = {"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/source_controls.py","blob_sha":"3b8bfe4db34a5c6d8d0acba2470a5b2a5b54b2a8","bytes":31824,"sha256":"41e0458f8a4d6cc8729f570efb9b52528907b86dbd530c0fd44e6f0c3d627e85"}
ORIGINAL_INPUT = {"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/source-input.json","blob_sha":"d35c48df285ae7826b48cde0b21e6009e73450b0","bytes":392483,"sha256":"4c98fdfb20b231168fac5987e8b66b106246b4f8fddc17491f94d36d837d730d"}

ORIGINAL_RETURN_BOUNDARY = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/original_source_boundary.py","blob_sha":"2ca04096f6767f679b78dabef690013b14102a25","bytes":11864,"sha256":"082a3e3fc02f7961ba50dc946f51f7d6023348ef4a5bf573f81330542d5eb037"}''')
ORIGINAL_RETURN_PARSER = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/public-parser-inputs.json","blob_sha":"23ed5d2353b80f80351b9ffed846397bbdd5a1a3","bytes":40262,"sha256":"2e933610aa5da1ed90d6b5a35e4cbf31cc89b87081c1ce9e90d7be2c87ad12c0"}''')

def need(value, message):
    if not value:
        raise ValueError("predicate extension SOURCE: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON " + value)))


def whole(path, *, limit=SOURCE_LIMIT):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "bounded ordinary complete file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened physical identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "complete stable file read")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(final, key) for key in FIELDS})


def error_record(error):
    return dict(type_module=type(error).__module__, type=type(error).__name__,
                message=str(error), notes=list(getattr(error, "__notes__", [])),
                traceback="".join(traceback.format_exception(error)))


def replay(before, after, edits, count):
    need(type(edits) is list and len(edits) == count, "closed literal edit population")
    current = before
    for edit in edits:
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(type(at) is int and at >= 0 and old != new and current.count(old) == 1
             and current[at:at + len(old)] == old, "one complete forward literal")
        current = current[:at] + new + current[at + len(old):]
    need(current == after, "complete forward endpoint")
    for edit in reversed(edits):
        old, new, at = edit["before"].encode("utf-8"), edit["after"].encode("utf-8"), edit["offset_bytes"]
        need(current.count(new) == 1 and current[at:at + len(new)] == new, "one complete inverse literal")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete inverse restores every parent byte")


def definitions(raw):
    lines, result, current_class, counts = raw.decode("utf-8").split("\n"), [], None, {}
    for index, line in enumerate(lines):
        if re.match(r"^class ", line):
            current_class = re.match(r"^class (\w+)", line).group(1)
        elif re.match(r"^\S", line) and not line.startswith("@") and not line.startswith("class "):
            current_class = None
        top = re.match(r"^def (\w+)\(", line)
        method = re.match(r"^    def (\w+)\(", line) if current_class else None
        if not top and not method:
            continue
        indent = "    " if method else ""
        name = (current_class + "." if method else "") + (method or top).group(1)
        start = index
        while start > 0 and lines[start - 1].startswith(indent + "@"):
            start -= 1
        end = index + 1
        while end < len(lines) and not re.match("^" + indent + r"(?:def |class |@)", lines[end]):
            if indent and re.match(r"^[^\s#]", lines[end]) and lines[end].strip():
                break
            end += 1
        occurrence = counts.get(name, 0)
        counts[name] = occurrence + 1
        body = ("\n".join(lines[start:end]) + ("\n" if end < len(lines) else "")).encode("utf-8")
        result.append(dict(name=name, occurrence=occurrence, source=body))
    return result



def source_module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result


def reject(action, *, message=None, kinds=(ValueError,)):
    try:
        action()
    except kinds as error:
        need(message is None or message in str(error), "specific intended SOURCE refusal")
        return dict(rejected=True,complete_error=error_record(error))
    raise ValueError("expected SOURCE rejection did not occur")



def replay_literal_groups(original, before, after, edits, expected_groups):
    """Translate exact old/new/count groups into the unchanged original replay API."""
    need(type(before) is bytes and type(after) is bytes and before and after
         and type(expected_groups) is int and expected_groups > 0
         and type(edits) is list and len(edits) == expected_groups,
         "complete literal group endpoints and exact group population")
    current, translated = before, []
    for edit in edits:
        need(type(edit) is dict and set(edit) == {"old", "new", "count"}
             and type(edit["old"]) is str and type(edit["new"]) is str
             and edit["old"] and edit["new"] and edit["old"] != edit["new"]
             and type(edit["count"]) is int and edit["count"] > 0,
             "exact complete nonempty literal group schema and integer count")
        old, new = edit["old"].encode("utf-8"), edit["new"].encode("utf-8")
        need(current.count(old) == edit["count"], "every declared forward literal occurrence")
        following = current.replace(old, new)
        need(following.count(new) == edit["count"], "every declared inverse literal occurrence")
        translated.append(dict(before=current.decode("utf-8", "strict"),
                               after=following.decode("utf-8", "strict"), offset_bytes=0))
        current = following
    need(current == after, "complete grouped forward endpoint")
    inverse = after
    for edit in reversed(edits):
        old, new = edit["old"].encode("utf-8"), edit["new"].encode("utf-8")
        need(inverse.count(new) == edit["count"], "complete reversed literal group count")
        inverse = inverse.replace(new, old)
    need(inverse == before, "complete grouped inverse restores every original byte")
    original.replay(before, after, translated, expected_groups)


def verify_current_driver(read, proof, original):
    need(proof["schema"] == "heptatorch.public-logical.current-finite-driver-derivation.v1"
         and proof["all_original_suites_and_comparators_unmodified"] is True
         and proof["default_ADMITTED_COMPOSITION"] is None
         and proof["original600_seconds_count_before"] == proof["original600_seconds_count_after"] == 5,
         "whole current driver derivation and all original budgets")
    before, after = read(proof["before"]), read(proof["after"])
    need(type(proof["complete_literal_group_count"]) is int
         and proof["complete_literal_group_count"] == len(proof["edits"]) == 11,
         "all four original and seven complete context successor literal routes")
    replay_literal_groups(original, before, after, proof["edits"], 11)
    old, new = original.definitions(before), original.definitions(after)
    for row in proof["protected_complete_definitions"]:
        body = row["complete_body"].encode("utf-8")
        need(identity(body) == wanted(row)
             and any(part["name"] == row["name"] and part["occurrence"] == row["occurrence"]
                     and part["source"] == body for part in old)
             and any(part["name"] == row["name"] and part["occurrence"] == row["occurrence"]
                     and part["source"] == body for part in new),
             "all entire original f58 protected function occurrences")
    for row in proof["protected_complete_regions"]:
        body = row["complete_body"].encode("utf-8")
        need(identity(body) == wanted(row) and before.count(body) == after.count(body) == 1,
             "entire original supervision, comparator and exceptional cleanup tail")
    need(len(proof["protected_complete_definitions"]) == 18
         and len(proof["protected_complete_regions"]) == 2,
         "all18 original function bodies and both complete exceptional tails")
    return dict(before=proof["before"], after=proof["after"], complete_forward_inverse=True,
                original_functions=18, complete_exceptional_tails=2, original_timeout_seconds=600)


def verify_numeric_route(read, route):
    need(route["schema"] == "heptatorch.public-logical.current-finite-numeric-fixture-route.v1"
         and route["original_ordered_file_prefix_retained"] is True
         and route["numerical_qualification_granted"] is False,
         "complete explicit current numeric fixture derivation")
    before, after = read(route["before"]), read(route["after"])
    original = decode(before)
    current = copy.deepcopy(original)
    need(list(current) == route["before_key_order"], "whole exact original fixture key order")
    for change in route["changes"]:
        key = change["field"]
        need((key in current) is change["before_present"]
             and (not change["before_present"] or current[key] == change["before"]),
             "whole original numeric field")
        if change["after_present"]:
            current[key] = copy.deepcopy(change["after"])
        else:
            del current[key]
    need(current["files"] == original["files"], "all original ordered numeric inputs")
    current["files"] += copy.deepcopy(route["appended_files"])
    need(set(current) == set(route["after_key_order"]), "closed current numeric fields")
    current = {key: current[key] for key in route["after_key_order"]}
    def encoded(value):
        return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    need(encoded(current) == after and current["files"][:len(original["files"])] == original["files"],
         "whole current numeric forward bytes and unchanged input prefix")
    current["files"] = copy.deepcopy(original["files"])
    for change in reversed(route["changes"]):
        key = change["field"]
        need((key in current) is change["after_present"]
             and (not change["after_present"] or current[key] == change["after"]),
             "whole current numeric inverse field")
        if change["before_present"]:
            current[key] = copy.deepcopy(change["before"])
        else:
            del current[key]
    need(set(current) == set(route["before_key_order"]), "all restored numeric fields")
    current = {key: current[key] for key in route["before_key_order"]}
    need(encoded(current) == before, "whole original numeric inverse bytes")
    return dict(before=route["before"], after=route["after"], complete_forward_inverse=True,
                retained_original_files=len(original["files"]), appended_files=len(route["appended_files"]))


def actual_argument_contract(raw, driver, flow, root, output):
    tree = ast.parse(raw)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main"]
    need(len(functions) == 1, "one complete actual current CLI function")
    node = copy.deepcopy(functions[0])
    body = []
    for statement in node.body:
        if isinstance(statement, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "args"
                                                     for target in statement.targets):
            break
        body.append(statement)
    need(len(body) == 3, "entire original parser setup and subparser construction")
    node.name = "source_current_parser"
    node.body = body + [ast.Return(value=ast.Name(id="parser", ctx=ast.Load()))]
    namespace = dict(driver.__dict__)
    unit = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    exec(compile(unit, driver.__file__, "exec", dont_inherit=True, optimize=0), namespace)
    parser = namespace["source_current_parser"]()
    shared = ["--repository", str(root), "--fixture-sha256", "a"*64,
              "--operation", "any", "--family", "logical147", "--output", str(output/"qualification"),
              "--native-execution-input-sha256", "b"*64, "--active-native-sha256", "c"*64,
              "--native-repository", str(output/"native"), "--build", str(output/"native-build"),
              "--source", str(output/"source"), "--base-source", str(output/"base"),
              "--original-native", str(output/"original-native.json")]
    full = ["collect", *shared, "--python", str(output/"reference-python"),
            "--source-report", str(output/"source-preflight/source-report.json"),
            "--source-input-sha256", "d"*64, "--admission-source-report", str(output/"canonical.json"),
            "--dtype-a", str(output/"dtype-a"), "--dtype-b", str(output/"dtype-b"),
            "--dtype-package", str(output/"dtype-package"),
            "--installation", str(output/"dtype-installation.json"),
            "--qualification", str(output/"dtype-qualification.json")]
    args = parser.parse_args(full)
    need(args.dtype_installation == output/"dtype-installation.json"
         and args.dtype_qualification == output/"dtype-qualification.json"
         and not hasattr(args, "installation") and not hasattr(args, "qualification"),
         "the two original CLI names bind the actual unchanged dtype callee names")
    for name in ("native_repository", "build", "source", "base_source", "original_native",
                 "dtype_a", "dtype_b", "dtype_package", "dtype_installation", "dtype_qualification"):
        need(type(getattr(args, name)) is type(Path("/")), "all explicit native/dtype parser paths")
    rejection_rows = []
    for name in ("--native-repository", "--source", "--base-source", "--original-native",
                 "--active-native-sha256", "--native-execution-input-sha256", "--build"):
        omitted = full[:]
        index = omitted.index(name)
        del omitted[index:index+2]
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            try:
                parser.parse_args(omitted)
            except SystemExit as error:
                need(error.code == 2, "missing actual required argument fails closed")
            else:
                raise ValueError("missing current CLI argument was accepted")
        rejection_rows.append(dict(argument=name, exit_code=2, complete_stderr=stderr.getvalue()))
    collect = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "collect"][0]
    assignments = [node for node in ast.walk(collect) if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "argv" for target in node.targets)]
    suffixes = [node for node in ast.walk(collect) if isinstance(node, ast.If)
                and isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name)
                and node.test.left.id == "side"]
    need(len(assignments) == len(suffixes) == 1, "one complete actual all-child argv and cold suffix")
    bridge_arguments = [node for node in ast.walk(collect) if isinstance(node, ast.AugAssign)
        and isinstance(node.target, ast.Name) and node.target.id == "argv"
        and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
        and isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == "context_flow"
        and node.value.func.attr == "context_arguments"]
    need(len(bridge_arguments) == 1, "one complete actual original-child context argument extension")
    rows = []
    for name, backend, side in (("torch","torch",None),("native-a","native","a"),("native-b","native","b")):
        flags = ["-I","-B"] if backend == "torch" else ["-I","-S","-B"]
        values = dict(args=args, root=root, script=Path(driver.__file__), backend=backend,
            side=side, child_out=output/name, executable=output/(backend+"-python"), flags=flags,
            copy_fact=dict(path=str(output/"manifest.json"), identity=dict(sha256="e"*64)),
            context_flow=flow,
            CURRENT_CONTEXT_PROOF=dict(shared=dict(record=dict(pin=dict(
                path=str(output/"current-context/record.json"), sha256="f"*64)))),
            CURRENT_CONTEXT=dict(supervised_context=dict(
                path=str(output/"current-context/request.json"), sha256="a"*64)))
        part = ast.fix_missing_locations(ast.Module(
            body=[copy.deepcopy(assignments[0]), copy.deepcopy(suffixes[0]),
                  copy.deepcopy(bridge_arguments[0])], type_ignores=[]))
        exec(compile(part, driver.__file__, "exec", dont_inherit=True, optimize=0), values)
        argv = values["argv"]
        child = parser.parse_args(argv[argv.index("child"):])
        need(child.backend == backend and child.side == side
             and child.native_execution_input_sha256 == args.native_execution_input_sha256
             and child.active_native_sha256 == args.active_native_sha256,
             "all three actual child argv bind the exact current context")
        for field in ("native_repository", "build", "source", "base_source", "original_native"):
            need(getattr(child, field) == getattr(args, field), "every actual child native path " + field)
        template = flow.child_template_argv(args, root, Path(driver.__file__),
            values["executable"], flags, backend, side, values["child_out"], values["copy_fact"])
        template += flow.context_arguments(values["CURRENT_CONTEXT_PROOF"]["shared"]["record"]["pin"],
                                           values["CURRENT_CONTEXT"]["supervised_context"])
        need(argv == template and child.parent_context_record == output/"current-context/record.json"
             and child.parent_context_record_sha256 == "f"*64
             and child.parent_context_request == output/"current-context/request.json"
             and child.parent_context_request_sha256 == "a"*64,
             "both entire original argv producers and all four actual context arguments agree")
        context_refusals = []
        for option in ("--parent-context-record", "--parent-context-record-sha256",
                       "--parent-context-request", "--parent-context-request-sha256"):
            omitted = argv[argv.index("child"):]
            index = omitted.index(option)
            del omitted[index:index+2]
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                try:
                    parser.parse_args(omitted)
                except SystemExit as error:
                    need(error.code == 2, "missing required actual child context argument fails closed")
                else:
                    raise ValueError("missing original child context argument accepted")
            context_refusals.append(dict(argument=option, exit_code=2, complete_stderr=stderr.getvalue()))
        rows.append(dict(name=name, complete_actual_argv=argv, flags=flags,
                         complete_parent_template_equal=True,
                         rejected_missing_context_arguments=context_refusals,
                         controlled_arguments_only=True, child_executed=False))
    return (dict(actual_complete_parser_AST_executed=True, dtype_destinations=[
            "dtype_installation","dtype_qualification"], rejected_missing_arguments=rejection_rows),
            dict(actual_complete_child_argv_AST_executed=True, complete_children=rows,
                 original_reference_flags_retained=True, child_seconds=600, child_executed=False))


def run(root, I, input_pin, output):
    root, output = Path(root).absolute(), Path(output).absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "actual isolated CPython3.12 -I -S -B")
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and output.resolve() == output and not output.is_relative_to(root)
         and not output.exists() and not output.is_symlink(), "fresh separate actual current SOURCE output")
    output.mkdir(parents=True, exist_ok=False)
    base_raw, unused = whole(root/PHYSICAL["path"])
    need(identity(base_raw) == wanted(PHYSICAL), "entire original public physical reader")
    base = source_module(base_raw, root/PHYSICAL["path"], "current_finite_original_physical")
    inputs = base.Inputs()
    report = dict(schema="heptatorch.public-logical.current-finite-collector-source.v1",
        status="ENTERED", fixture=input_pin, actual_CPython=True, source_only=True,
        composition_is_HELD=True, complete_admitted_composition=None,
        complete_expected_current_composition=None, current_native_context_executed=False,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        Runtime_constructed=False, Tensor_constructed=False, Owner_constructed=False,
        source_predictions_used_as_oracle=False, numerical_qualification_claimed=False,
        old_ATen_qualification_transferred=False, full_domain_qualification=False,
        controls=[], compiled=[], complete_retention_errors=[])
    primary, original_fact = None, None
    def passed(name, detail):
        report["controls"].append(dict(name=name, status="PASS", native_execution=False, detail=detail))
    try:
        need(I["schema"] == SCHEMA and I["status"] == "PENDING_ACTUAL_CURRENT_FINITE_SOURCE"
             and I["admitted_composition"] is None and I["current_native_context_executed"] is False
             and I["child_timeout_seconds"] == 600 and I["native_children_per_family"] == 2
             and I["reference_children_per_family"] == 1
             and I["original_source_program"] == ORIGINAL_SOURCE and I["original_source_input"] == ORIGINAL_INPUT,
             "distinct exact current SOURCE scope and original complete SOURCE invocation")
        registry = {pin["path"]:pin for pin in I["files"]}
        need(len(registry) == len(I["files"]) == I["complete_file_count"]
             and registry[SELF_PATH] == I["programs"]["source_controls"]
             and Path(__file__).absolute() == root/SELF_PATH
             and registry[PHYSICAL["path"]] == PHYSICAL,
             "entire fixed current SOURCE registry and actual program")
        def read(pin):
            need(type(pin) is dict and set(pin) == PIN_FIELDS and registry.get(pin["path"]) == pin,
                 "one complete declared current fixed input")
            part = PurePosixPath(pin["path"])
            need(not part.is_absolute() and str(part) == pin["path"]
                 and ".." not in part.parts and "\\" not in pin["path"], "canonical full input path")
            data = inputs.read(root/pin["path"], pin)
            need(identity(data) == wanted(pin), "all three complete input identities")
            return data
        input_raw = inputs.read(root/input_pin["path"], input_pin)
        need(identity(input_raw) == wanted(input_pin) and decode(input_raw) == I,
             "entire current SOURCE declaration")
        for pin in I["files"]:
            data = read(pin)
            if pin["path"].endswith(".py"):
                compile(data, pin["path"], "exec", dont_inherit=True, optimize=0)
                report["compiled"].append(pin)
        report["complete_inputs_before"] = copy.deepcopy(inputs.rows)
        report["complete_file_count"] = len(I["files"])
        report["complete_python_count"] = len(report["compiled"])
        need(report["complete_python_count"] == I["complete_python_count"], "all current Python bodies compile")
        original = source_module(read(ORIGINAL_SOURCE), root/ORIGINAL_SOURCE["path"],
                                 "whole_original_f58_source_controls")
        old_input = decode(read(ORIGINAL_INPUT))
        old_report = original.run(root, old_input, ORIGINAL_INPUT, output/"original-f58")
        old_raw, original_fact = base.whole(output/"original-f58/source-report.json")
        boundary = source_module(read(ORIGINAL_RETURN_BOUNDARY), root/ORIGINAL_RETURN_BOUNDARY["path"],
                                 "complete_original55_return_json_boundary")
        parser_value = decode(read(ORIGINAL_RETURN_PARSER))
        original_return = old_report
        old_report, boundary_proof, boundary_controls = boundary.source_boundary_controls(
            base, old_input, original_return, old_raw, parser_value)
        need(decode(old_raw) == old_report
             and old_report["status"] == "PASS_ACTUAL_CPYTHON_LOGICAL_COLLECTOR_SOURCE_ONLY"
             and old_report["passed_controls"] == len(old_report["controls"]) == 55
             and [row["name"] for row in old_report["controls"]] == old_input["control_names"]
             and all(row["status"] == "PASS" for row in old_report["controls"])
             and old_report["fixture"] == ORIGINAL_INPUT and old_report["primary_present"] is False
             and old_report["complete_retention_errors"] == []
             and old_report["composition_is_HELD"] is True
             and old_report["complete_admitted_composition"] is None,
             "all55 original actual SOURCE controls and complete original report retained separately")
        report["complete_original55_report"] = dict(fact=original_fact, value=old_report)
        report["complete_original55_return_json_boundary"] = boundary_proof
        report["controls"] = copy.deepcopy(old_report["controls"])
        S = decode(read(I["canonical_fixture"]))
        verifier = source_module(read(S["programs"]["package_verifier"]),
            root/S["programs"]["package_verifier"]["path"], "current_complete_canonical_source_verifier")
        relation, original_runtime, current_runtime = verifier.verify(S, read)
        need(current_runtime == read(S["programs"]["runtime_candidate"])
             and original_runtime == read(S["runtime_base"])
             and S["admitted_composition"] is None and S["native_execution_enabled"] is False,
             "entire final canonical source relation without activating native")
        activation = source_module(read(I["activation_guard"]), root/I["activation_guard"]["path"],
                                   "current_finite_source_actual_shape_boundary")
        binding = source_module(read(I["programs"]["binding_contract"]),
                                root/I["programs"]["binding_contract"]["path"], "current_original_finite_binding")
        expected = activation.current_composition(S, I["canonical_fixture"], binding)
        need(expected == I["expected_current_composition"] and binding.ADMITTED_COMPOSITION is None,
             "whole explicit future composition is only an expectation in SOURCE")
        report["complete_expected_current_composition"] = expected
        passed("current-canonical-default-composition",
               dict(fixture=I["canonical_fixture"], complete_relation=relation,
                    expected_composition=expected, native_context_executed=False, qualification_transferred=False))
        proof = decode(read(I["driver_derivation"]))
        driver_proof = verify_current_driver(read, proof, original)
        need(proof["after"] == I["programs"]["driver"], "one exact current driver proof")
        passed("current-driver-complete-forward-inverse", driver_proof)
        helper_reads = []
        for row in I["original_seven_helpers"]:
            helper_reads.append(dict(role=row["role"], pin=row["pin"], identity=identity(read(row["pin"]))))
        need(len(helper_reads) == 7 and len({row["role"] for row in helper_reads}) == 7,
             "all seven entire original finite helper sources retained")
        old_programs = old_input["programs"]
        for role in ("case_contract", "suite", "native_adapter", "stopped_output_verifier",
                     "binding_contract", "emit_outputs"):
            need(I["programs"][role] == old_programs[role], "complete unchanged actual finite helper " + role)
        passed("current-seven-original-helpers", dict(original_helpers=helper_reads,
               actual_execution_helpers_unchanged=6, original_driver_retained_as_ancestry=True))
        route_manifest = decode(read(I["fixture_derivations"]))
        need(route_manifest["schema"] == "heptatorch.public-logical.current-finite-fixture-routes.v1"
             and list(route_manifest["routes"]) == list(I["numeric_fixtures"]) == list(I["plans"]),
             "all eight exact ordered operation and family routes")
        report["numeric_fixtures"] = {}
        sums = dict(calls=0, reference=0, cold=0, native=0, torch=0)
        for key, plan_pin in I["plans"].items():
            current_plan = read(plan_pin)
            old_plan_pin = old_input["plans"][key]
            need(current_plan == read(old_plan_pin) and wanted(plan_pin) == wanted(old_plan_pin),
                 "every original finite plan is completely unchanged")
            plan = decode(current_plan)
            fixture_pin = I["numeric_fixtures"][key]
            fixture = decode(read(fixture_pin))
            route = decode(read(route_manifest["routes"][key]))
            need(route["before"] == old_input["numeric_fixtures"][key] and route["after"] == fixture_pin,
                 "one exact original-to-current numeric fixture route")
            route_proof = verify_numeric_route(read, route)
            need(fixture["schema"] == "heptatorch.public-logical.finite-native-input.v1"
                 and fixture["status"] == "PENDING_ACTUAL_COMPOSED_FINITE_NATIVE_AND_TORCH"
                 and fixture["composition"] == expected and fixture["public_source_fixture"] == I["canonical_fixture"]
                 and fixture["plan"] == plan_pin and fixture["operation"] == plan["operation"]
                 and fixture["family"] == plan["family"] and fixture["child_timeout_seconds"] == 600
                 and fixture["native_children"] == plan["native_children"] == 2
                 and fixture["reference_children"] == plan["reference_children"] == 1
                 and fixture["paired_cases_per_child"] == plan["paired_case_count"]
                 and fixture["native_reference_comparisons"] == plan["native_reference_comparisons"]
                 and fixture["native_cold_consistency_checks"] == plan["native_cold_consistency_checks"]
                 and plan["whole_public_refusal_owner_equality_required"] is True
                 and plan["tracked_refusal_rows_may_not_be_omitted"] is True,
                 "all original finite populations and strict whole tracked refusal scope")
            for name in ("candidate", "component", "runtime_loading_component", "common_build_fixture",
                         "source_construction", "union_source_inputs", "complete_core_unit_inputs",
                         "owner_source", "owner_component", "profile_contract", "public_contract",
                         "values_source", "public_binding", "native_observer", "original_journal",
                         "fixed_reference", "private_boundary", "original_roles", "logical_frontend_component",
                         "tracked_metadata_source"):
                need(fixture[name] == S[name], "whole original consumer field join " + name)
            for role in ("runtime_candidate", "qualifier", "package_verifier", "initializer",
                         "stage_package", "bind_public_package", "logical_reductions"):
                need(fixture["programs"][role] == S["programs"][role], "whole original consumer program join")
            need(fixture["programs"]["driver"] == I["programs"]["driver"], "current actual numeric driver")
            for pin in fixture["files"]:
                read(pin)
            for flag in ("actual_native", "actual_Torch", "actual_HIA_compiler", "actual_CPython",
                         "numerical_qualification_claimed", "old_image_qualification_transferred",
                         "old_ATen_qualification_transferred", "original485_qualification_transferred",
                         "full_domain_qualification", "canonical_installation_modified"):
                need(fixture[flag] is False, "no stored numeric qualification " + flag)
            sums["calls"] += plan["paired_case_count"]
            sums["reference"] += plan["native_reference_comparisons"]
            sums["cold"] += plan["native_cold_consistency_checks"]
            sums["native"] += plan["native_children"]
            sums["torch"] += plan["reference_children"]
            report["numeric_fixtures"][key] = fixture_pin
            passed("current-numeric-"+key.replace("/", "-"),
                   dict(whole_plan=plan_pin, identical_original_plan=old_plan_pin,
                        complete_fixture_route=route_proof, expected_composition_only=True))
        need(sums == dict(calls=840, reference=1680, cold=840, native=16, torch=8),
             "all original1680 reference and840 cold comparisons remain required")
        report["complete_original_finite_counts"] = sums
        driver = source_module(read(I["programs"]["driver"]), root/I["programs"]["driver"]["path"],
                               "current_finite_default_unadmitted_driver")
        refusals = []
        for name, call in (("admitted", lambda: driver.admitted()),
                           ("load", lambda: driver.load(None, None)),
                           ("child", lambda: driver.child(None)),
                           ("collect", lambda: driver.collect(None))):
            refusals.append(dict(name=name, error=reject(call)))
        need(driver.ADMITTED_COMPOSITION is driver.SOURCE is driver.CURRENT_CONTEXT is
             driver.CURRENT_PREREQUISITE is driver.CURRENT_CONTEXT_PROOF is None,
             "all current native globals remain actually unadmitted")
        passed("current-finite-default-admission-refusals", dict(complete_calls=refusals, native_context_executed=False))
        for row in activation.source_shape_controls():
            passed(row["name"], row)
        flow = source_module(read(I["programs"]["context_flow"]), root/I["programs"]["context_flow"]["path"],
                             "complete_actual_finite_context_argv_source")
        need(driver.CURRENT_CONTEXT_FLOW == I["programs"]["context_flow"],
             "entire actual finite process-context helper")
        parser_proof, argv_proof = actual_argument_contract(read(I["programs"]["driver"]), driver, flow, root, output)
        passed("current-finite-explicit-argument-contract", parser_proof)
        passed("current-finite-actual-child-argv-contract", argv_proof)
        report["controls"].extend(copy.deepcopy(boundary_controls))
        report["original55_boundary_control_count"] = len(boundary_controls)
        names = [row["name"] for row in report["controls"]]
        need(names == I["control_names"] and len(names) == len(set(names)) == I["control_count"] == 91,
             "all55 original,26 current and10 exact actual-return boundary SOURCE controls")
        report["passed_controls"] = len(names)
        report["complete_new_program_routes"] = driver_proof
        report["complete_original_plan_sources"] = old_input["original_case_sources"]
        need(base.whole(output/"original-f58/source-report.json") == (old_raw, original_fact),
             "complete original55 SOURCE report remains unchanged")
        report["status"] = STATUS
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_CURRENT_LOGICAL_COLLECTOR_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            report["complete_original_inputs_after"] = inputs.recheck()
            need(report.get("complete_inputs_before") == report["complete_original_inputs_after"],
                 "all whole current input identities and physical facts unchanged")
            report["all_complete_inputs_unchanged"] = True
        except BaseException as error:
            report["complete_retention_errors"].append(error_record(error))
            report["status"] = "FAIL_CURRENT_LOGICAL_COLLECTOR_SOURCE"
            if primary is None:
                primary = error
            else:
                primary.add_note("complete input retention also failed: "+repr(error))
        report["primary_present"] = primary is not None
        try:
            need(len(base.encode(report)) <= 16777216, "entire current SOURCE report within16MiB local bound")
            fact = base.write(output/"source-report.json", report)
            saved, actual = base.whole(output/"source-report.json")
            need(actual == fact and saved == base.encode(report) and decode(saved) == report,
                 "entire final current SOURCE report, exact JSON-native values")
            gate = dict(schema="heptatorch.public-logical.current-finite-source-gate.v1",
                status=report["status"], source_input=input_pin, complete_report=fact,
                passed_controls=report.get("passed_controls", 0), control_names=[row["name"] for row in report["controls"]],
                complete_file_count=report.get("complete_file_count"), complete_python_count=report.get("complete_python_count"),
                source_only=True, composition_is_HELD=True, current_native_context_executed=False,
                actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                primary_present=report["primary_present"], complete_retention_errors=report["complete_retention_errors"],
                old_ATen_qualification_transferred=False, full_domain_qualification=False)
            gate_fact = base.write(output/"source-gate.json", gate)
            need(base.whole(output/"source-gate.json")[1] == gate_fact, "whole stopped current finite gate")
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete current SOURCE report retention also failed: "+repr(error))
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], source_only=True, composition_is_HELD=True,
                          passed_controls=report["passed_controls"], actual_native=False,
                          actual_Torch=False), sort_keys=True), flush=True)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    root, path = args.repository.absolute(), args.input.absolute()
    need(path == root/(str(Path(SELF_PATH).parent)+"/source-input.json"),
         "one exact current finite SOURCE input path")
    raw, unused = whole(path)
    pin = dict(path=path.relative_to(root).as_posix(), **identity(raw))
    need(pin["sha256"] == args.input_sha256, "whole caller-bound SOURCE declaration")
    return run(root, decode(raw), pin, args.output)


if __name__ == "__main__":
    main()
