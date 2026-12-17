#!/usr/bin/env python3
"""Rejoin the fixed original guarded2487 binary artifacts with full source and physical custody."""
import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":34513,"sha256":"5ac48c7a94414bbc412d2b5f73283247cffeee18ecbe1f28eb41f0be3846e90e"}
SOURCE_LEDGER_ID = {"bytes":155923,"sha256":"79af60377820d0a61a36c4e38473b55a4d736dcc201edba17e921d0ef68b5011"}
CURRENT_WORKFLOW = ".github/workflows/hia-scoped-complete2487-binary-pure-join.yml"
CURRENT_WORKFLOW_LEDGER = ".github/workflows/hia-scoped-complete2487-binary-pure-join-edits.json"

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed guarded2487 pure join: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON object key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical


def write_bytes(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_stable(path)[0] == raw, "whole newly retained source or evidence readback")
    return identity(raw)


def save(path, value):
    return write_bytes(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))


def qualified(raw):
    lines = raw.decode("utf-8").splitlines(keepends=True)
    result = {}
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, kinds):
                current = (*prefix, child.name)
                name = ".".join(current)
                need(name not in result, "unique complete qualified source definition")
                first = min([child.lineno] + [item.lineno for item in child.decorator_list])
                result[name] = "".join(lines[first - 1:child.end_lineno]).encode("utf-8")
                visit(child, current)
            else:
                visit(child, prefix)
    visit(ast.parse(raw), ())
    return result


def whole(record, original):
    need(original == record["original_source"].encode("utf-8")
         and identity(original) == record["original"], "whole actual physical before-image")
    need(len(record["edits"]) == len(record["stages"]) > 0, "all complete source transformation stages")
    current, journal, prior = original, [], []
    for edit, stage in zip(record["edits"], record["stages"]):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        count = edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and identity(current) == edit["input"] == stage["input"]
             and current.count(before) == count, "strict complete forward stage")
        prior.append(current)
        offsets, cursor = [], 0
        for _ in range(count):
            at = current.index(before, cursor)
            current = current[:at] + after + current[at + len(before):]
            offsets.append(at)
            journal.append([at, before.decode("utf-8"), after.decode("utf-8")])
            cursor = at + len(after)
        need(offsets == stage["positions"] and identity(current) == edit["output"] == stage["output"],
             "every whole replacement interval and stage output")
    need(journal == record["positions"] and identity(current) == record["derived"],
         "entire derived producer and exact all-position journal")
    positioned, global_inverse = current, current
    for at, before, after in reversed(journal):
        before, after = before.encode("utf-8"), after.encode("utf-8")
        need(positioned[at:at + len(after)] == after, "complete positional inverse context")
        positioned = positioned[:at] + before + positioned[at + len(after):]
    for edit, previous in zip(reversed(record["edits"]), reversed(prior)):
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(global_inverse.count(after) == edit["count"] and identity(global_inverse) == edit["output"],
             "strict complete global inverse multiplicity and output")
        global_inverse = global_inverse.replace(after, before)
        need(global_inverse == previous and identity(global_inverse) == edit["input"],
             "every whole original intermediate producer recovered")
    need(positioned == global_inverse == original, "both whole-source inverses recover the actual parent")
    if "complete_original_qualified_definitions" in record:
        old, new = qualified(original), qualified(current)
        need({name: identity(body) for name, body in old.items()} == record["complete_original_qualified_definitions"],
             "all complete original qualified definitions including nested definitions")
        for name, expected in record["preserved_complete_qualified_definitions"].items():
            need(name in new and old[name] == new[name] and identity(new[name]) == expected,
                 "every protected whole original body: " + name)
    compile(current, record["path"], "exec", dont_inherit=True, optimize=0)
    return current


def unchanged_source(record, original):
    need(record["transformed"] is False
         and original == record["complete_source"].encode("utf-8")
         and identity(original) == record["identity"],
         "the entire actual diagnostic receiver is unchanged, including every byte")
    need({name: identity(body) for name, body in qualified(original).items()}
         == record["complete_qualified_definitions"],
         "all complete diagnostic receiver definitions, including nested definitions")
    compile(original, record["path"], "exec", dont_inherit=True, optimize=0)
    return original

def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", IEEE754_binary64=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise AssertionError(("unknown immutable source constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {name: getattr(code, name) for name in fields}
    for name in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[name] = getattr(code, name).hex()
    result["co_consts"] = [constant(item) for item in code.co_consts]
    need(len(result) == 19, "every declared immutable CodeType field is represented")
    return result


def live_code(module, raw, filename):
    tree = ast.parse(raw, filename=str(filename))
    root = compile(raw, str(filename), "exec", dont_inherit=True, optimize=0)
    constants = {item.co_name: item for item in root.co_consts if isinstance(item, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(isinstance(actual, types.FunctionType), "actual declared function exists")
            expected = code_record(constants[node.name])
            need(code_record(actual.__code__) == expected,
                 "all19 live function fields and typed constants equal the complete producer: " + node.name)
            facts[node.name] = identity(json.dumps(expected, sort_keys=True,
                separators=(",", ":"), allow_nan=False).encode())
        elif isinstance(node, ast.ClassDef):
            current = getattr(module, node.name)
            compiled = {item.co_name: item for item in constants[node.name].co_consts
                        if isinstance(item, types.CodeType)}
            for method in node.body:
                if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                actual = getattr(current, method.name)
                if isinstance(actual, types.MethodType):
                    actual = actual.__func__
                need(isinstance(actual, types.FunctionType), "actual declared method exists")
                expected = code_record(compiled[method.name])
                need(code_record(actual.__code__) == expected,
                     "all19 live method fields and typed constants equal the complete source")
                facts[node.name + "." + method.name] = identity(json.dumps(expected, sort_keys=True,
                    separators=(",", ":"), allow_nan=False).encode())
    need(facts, "nonempty complete live callable census")
    return dict(source=identity(raw), filename=str(filename), callables=facts,
        all19_CodeType_fields_equal=True, all_typed_constant_bits_preserved=True,
        complete_nested_CodeTypes_recursively_compared=True, no_numeric_execution=True)


def instantiate(raw, filename, name):
    specification = importlib.util.spec_from_file_location(name, filename)
    need(specification is not None and specification.loader is not None, "complete physical module origin")
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(filename), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, live_code(module, raw, filename)


def recheck(inputs):
    result = {}
    for path, row in inputs.items():
        raw, physical = read_stable(Path(path), row["identity"])
        need(physical == row["physical"], "same-host complete input custody remains unchanged")
        result[path] = dict(identity=identity(raw), physical=physical)
    need(result == inputs, "every actual current source physical record retained without projection")
    return result


def invoke(module, argv, stdout_path, stderr_path):
    previous = sys.argv
    try:
        sys.argv = [str(module.__file__), *argv]
        with stdout_path.open("x", encoding="utf-8") as out, stderr_path.open("x", encoding="utf-8") as err:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                module.main()
    finally:
        sys.argv = previous
    return dict(stdout=identity(read_stable(stdout_path)[0]), stderr=identity(read_stable(stderr_path)[0]))


def argv(name, value):
    return ["--" + name, str(value)]


def module_contract(modules, sources, filenames, expected_members):
    facts = {name: live_code(modules[name], sources[name], filenames[name])
             for name in ("join", "transport", "diagnostic")}
    need(modules["join"].MEMBERS == expected_members, "only the fixed complete parent.hepta source selection")
    transport = modules["transport"]
    need(transport.ZIP_MEMBERS == {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
         and (transport.MAX_ZIP, transport.MAX_TAR, transport.MAX_MANIFEST) == (32 << 30, 64 << 30, 256 << 20),
         "all original complete ZIP/TAR/metadata bounds and members unchanged")
    return facts


def negative_controls(records, diagnostic_record, originals, modules, sources, filenames, expected_members):
    results = {}
    def reject(label, callback):
        try:
            callback()
        except AssertionError:
            results[label] = True
        else:
            raise AssertionError("required strict source control accepted: " + label)
    for name in ("join", "transport"):
        reject(name + ":different-physical-before", lambda name=name: whole(records[name], originals[name] + b"\n"))
        altered = copy.deepcopy(records[name])
        altered["derived"]["sha256"] = "0" * 64
        reject(name + ":different-whole-target", lambda name=name, altered=altered: whole(altered, originals[name]))
        altered = copy.deepcopy(records[name])
        altered["positions"][0][0] += 1
        reject(name + ":different-whole-position", lambda name=name, altered=altered: whole(altered, originals[name]))
    reject("diagnostic:different-physical-before",
           lambda: unchanged_source(diagnostic_record, originals["diagnostic"] + b"\n"))
    changed_identity = copy.deepcopy(diagnostic_record)
    changed_identity["identity"]["sha256"] = "0" * 64
    reject("diagnostic:different-whole-identity",
           lambda: unchanged_source(changed_identity, originals["diagnostic"]))
    changed_source = copy.deepcopy(diagnostic_record)
    changed_source["complete_source"] += "\n"
    reject("diagnostic:different-whole-source",
           lambda: unchanged_source(changed_source, originals["diagnostic"]))
    actual = modules["join"].MEMBERS["original_source"]
    try:
        modules["join"].MEMBERS["original_source"] = actual.removesuffix("parent.hepta") + "aggregate.hepta"
        reject("join:old-wrong-parent-source", lambda: module_contract(modules, sources, filenames, expected_members))
    finally:
        modules["join"].MEMBERS["original_source"] = actual
    original_code = modules["join"].family.__code__
    replacements = (
        ("filename", original_code.replace(co_filename=original_code.co_filename + ".different")),
        ("qualified-name", original_code.replace(co_qualname=original_code.co_qualname + ".different")),
        ("ordinary-name", original_code.replace(co_name=original_code.co_name + "_different")),
        ("first-line", original_code.replace(co_firstlineno=original_code.co_firstlineno + 1)),
    )
    for label, changed in replacements:
        try:
            modules["join"].family.__code__ = changed
            reject("join:CodeType-" + label, lambda: module_contract(modules, sources, filenames, expected_members))
        finally:
            modules["join"].family.__code__ = original_code
    constants = list(original_code.co_consts)
    for label, old, new in (("compared-files", 138, 139), ("historical-run", 50015490404, 50015490405),
                           ("historical-head", "ee9ad77b43a7da8dfbe8c3a19fd90124adbf45cc", "0" * 40),
                           ("typed-bool-vs-int", True, 1)):
        indexes = [index for index, value in enumerate(constants) if type(value) is type(old) and value == old]
        need(indexes, "the strict actual family CodeType contains the original control constant: " + label)
        altered = list(constants)
        for index in indexes:
            altered[index] = new
        try:
            modules["join"].family.__code__ = original_code.replace(co_consts=tuple(altered))
            reject("join:CodeType-" + label, lambda: module_contract(modules, sources, filenames, expected_members))
        finally:
            modules["join"].family.__code__ = original_code
    need(len(results) == 18 and all(results.values()), "all18 exact physical/source/CodeType controls rejected")
    module_contract(modules, sources, filenames, expected_members)
    return results


def source_proof(output, original_root, stage_receipt):
    need(original_root == original_root.resolve(strict=True)
         and original_root == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True),
         "the actual original checkout remains at the real workflow workspace")
    contract_raw, _ = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.guarded2487.fixed-original-binary-pure-join.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["original_commit"] == "ee9ad77b43a7da8dfbe8c3a19fd90124adbf45cc"
         and contract["original_run"] == 50015490404 and contract["original_attempt"] == 1
         and contract["original_compared_files"] == 138,
         "exact independently retained original failed run and unchanged original predicate")
    need(str(original_root) == contract["original_roots"]["workspace"]
         and str(Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)) == contract["original_roots"]["runner-temp"],
         "actual original absolute roots; no environment translation or path rebasing")
    checkout_path = stage_receipt.with_name("physical-original-checkout.txt")
    checkout_raw, checkout_stat = read_stable(checkout_path)
    need(checkout_raw == (contract["original_commit"] + "\n").encode("ascii"),
         "actual immutable checkout HEAD is the fixed historical source commit")
    stage_raw, stage_stat = read_stable(stage_receipt)
    stage = parse_json(stage_raw)
    need(stage["schema"] == "heptatorch.guarded2487.pure-join-current-source-staging.v1"
         and stage["repository"] == contract["repository"]
         and stage["current_receiving_head"] == os.environ["GITHUB_SHA"]
         and stage["current_receiving_run"] == int(os.environ["GITHUB_RUN_ID"])
         and stage["current_receiving_attempt"] == int(os.environ["GITHUB_RUN_ATTEMPT"])
         and stage["staged_root"] == str(ROOT)
         and stage["source_workspace"] == str(original_root),
         "current source staging and original checkout have explicitly distinct commit provenance")
    ledger_raw, _ = read_stable(HERE / "source-edits.json", SOURCE_LEDGER_ID)
    ledger = parse_json(ledger_raw)
    need(ledger["schema"] == "heptatorch.guarded2487.fixed-original-pure-join.whole-source-inverses.v1"
         and ledger["source_contract"] == identity(contract_raw)
         and set(ledger["records"]) == {"join", "transport"},
         "whole independently fixed source derivation ledger")
    inputs = {str(checkout_path): dict(identity=identity(checkout_raw), physical=checkout_stat),
              str(stage_receipt): dict(identity=identity(stage_raw), physical=stage_stat)}
    expected_current = {name: {key: row[key] for key in ("bytes", "sha256")}
                        for name, row in contract["current_fixed_inputs"].items()}
    expected_current.update({
        (HERE / "source-contract.json").relative_to(ROOT).as_posix(): CONTRACT_ID,
        (HERE / "source-edits.json").relative_to(ROOT).as_posix(): SOURCE_LEDGER_ID})
    own_names = [HERE / "replay.py", HERE / "README.md", ROOT / CURRENT_WORKFLOW, ROOT / CURRENT_WORKFLOW_LEDGER]
    expected_paths = set(expected_current) | {path.relative_to(ROOT).as_posix() for path in own_names}
    need(set(stage["complete_staged_sources"]) == expected_paths, "all and only current complete source copies")
    for relative in sorted(expected_paths):
        path = ROOT / relative
        expected = expected_current.get(relative, stage["complete_staged_sources"][relative]["identity"])
        raw, physical = read_stable(path, expected)
        staged = stage["complete_staged_sources"][relative]
        need(identity(raw) == staged["identity"]
             and staged["original_path"] == str(original_root / relative)
             and staged["staged_path"] == str(path)
             and staged["original_physical_before"] == staged["original_physical_after"]
             and physical == staged["staged_physical"],
             "every entire staged source retains its exact copy inode and seven-field physical custody")
        inputs[str(path)] = dict(identity=identity(raw), physical=physical)
        write_bytes(output / "current-sources" / relative, raw)
    workflow_raw = read_stable(ROOT / CURRENT_WORKFLOW)[0]
    workflow_ledger = parse_json(read_stable(ROOT / CURRENT_WORKFLOW_LEDGER)[0])
    original_workflow_path = original_root / contract["original_workflow"]
    original_workflow_raw, original_workflow_stat = read_stable(original_workflow_path, contract["original_workflow_identity"])
    need(whole(workflow_ledger["record"], original_workflow_raw) == workflow_raw,
         "entire current workflow and exact original workflow are independently reversible")
    workflow = parse_json(workflow_raw)
    need(set(workflow["jobs"]) == {"source", "replay"}
         and workflow["permissions"] == {"contents": "read", "actions": "read"}
         and workflow["jobs"]["source"]["timeout-minutes"] == contract["source_gate_budget_minutes"] == 30
         and workflow["jobs"]["replay"]["timeout-minutes"] == contract["original_join_budget_minutes"] == 360
         and workflow["jobs"]["replay"]["needs"] == "source"
         and workflow["jobs"]["replay"]["if"]
             == "${{ needs.source.result == 'success' && needs.source.outputs.enabled == 'true' }}",
         "independent source gate and full original pure-join budget with explicit closed activation")
    for job in workflow["jobs"].values():
        need(len(job["steps"]) == 9
             and [index for index, step in enumerate(job["steps"]) if step.get("continue-on-error")] == [6, 7]
             and job["steps"][2]["with"]["ref"] == contract["original_commit"]
             and job["steps"][0]["uses"] == job["steps"][2]["uses"]
                 == "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
             and job["steps"][5]["if"] == job["steps"][8]["if"] == "always()",
             "complete current staging, exact original checkout, always archive and strict finalizer")
    gates = [step["run"] for job in workflow["jobs"].values() for step in job["steps"]
             if step.get("name") == "Pin and stage every complete current source"]
    need(gates and all(value == gates[0] for value in gates), "one identical complete current source staging program")
    program = gates[0].split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
    nodes = ast.parse(program).body
    assignments = [node for node in nodes if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "pins" for target in node.targets)]
    need(len(assignments) == 1, "one complete literal current source map")
    workflow_pins = ast.literal_eval(assignments[0].value)
    need(set(workflow_pins) == expected_paths - {CURRENT_WORKFLOW, CURRENT_WORKFLOW_LEDGER},
         "all complete current producer inputs and no implicit substitute")
    for relative, expected in workflow_pins.items():
        need(inputs[str(ROOT / relative)]["identity"] == expected, "whole current module is the actually pinned workflow source")
    write_bytes(output / "original-workflow.yml", original_workflow_raw)
    inputs[str(original_workflow_path)] = dict(identity=identity(original_workflow_raw), physical=original_workflow_stat)
    originals, sources, modules, original_codes, derived_codes, filenames = {}, {}, {}, {}, {}, {}
    for name, record in ledger["records"].items():
        path = original_root / record["parent_path"]
        original, physical = read_stable(path, record["original"])
        originals[name], filenames[name] = original, path
        inputs[str(path)] = dict(identity=identity(original), physical=physical)
        current = whole(record, original)
        sources[name] = current
        write_bytes(output / "source-derivations" / name / "original.py", original)
        write_bytes(output / "source-derivations" / name / "derived.py", current)
        _, original_codes[name] = instantiate(original, path, "guarded2487_pure_join_original_" + name)
        modules[name], derived_codes[name] = instantiate(current, path, "guarded2487_pure_join_derived_" + name)
    diagnostic_record = ledger["complete_unchanged_diagnostic_receiver"]
    diagnostic_path = ROOT / diagnostic_record["path"]
    diagnostic_raw, diagnostic_stat = read_stable(diagnostic_path, diagnostic_record["identity"])
    diagnostic_raw = unchanged_source(diagnostic_record, diagnostic_raw)
    originals["diagnostic"] = sources["diagnostic"] = diagnostic_raw
    filenames["diagnostic"] = diagnostic_path
    inputs[str(diagnostic_path)] = dict(identity=identity(diagnostic_raw), physical=diagnostic_stat)
    write_bytes(output / "source-derivations" / "diagnostic" / "unchanged.py", diagnostic_raw)
    modules["diagnostic"], diagnostic_code = instantiate(
        diagnostic_raw, diagnostic_path, "guarded2487_pure_join_unchanged_diagnostic")
    original_codes["diagnostic"] = derived_codes["diagnostic"] = diagnostic_code
    helpers_path = original_root / ledger["whole_CodeType_helpers"]["path"]
    helpers_raw, helpers_stat = read_stable(helpers_path, ledger["whole_CodeType_helpers"]["identity"])
    helpers = qualified(helpers_raw)
    current_helpers = qualified(read_stable(Path(__file__).resolve(strict=True))[0])
    for name in ("code_record", "live_code"):
        need(helpers[name] == current_helpers[name]
             == ledger["whole_CodeType_helpers"]["complete_definitions"][name].encode("utf-8"),
             "both entire original CodeType helpers are used without changing any field or typed constant")
    inputs[str(helpers_path)] = dict(identity=identity(helpers_raw), physical=helpers_stat)
    original_join, _ = instantiate(originals["join"], filenames["join"], "guarded2487_pure_join_original_member_map")
    expected_members = dict(original_join.MEMBERS)
    expected_members["original_source"] = original_join.PREFIX + "parent/composed/parent.hepta"
    need(set(expected_members) == set(original_join.MEMBERS) and len(expected_members) == 13,
         "all original13 selected complete payload roles retained")
    module_contract(modules, sources, filenames, expected_members)
    controls = negative_controls(ledger["records"], ledger["complete_unchanged_diagnostic_receiver"],
                                 originals, modules, sources, filenames, expected_members)
    checker_path = original_root / contract["original_namespace"] / "check.py"
    checker_raw, checker_stat = read_stable(checker_path,
        {key: contract["original_source_inputs"][checker_path.relative_to(original_root).as_posix()][key]
         for key in ("bytes", "sha256")})
    checker, checker_code = instantiate(checker_raw, checker_path, "guarded2487_pure_join_complete_original_checker")
    preflight = checker.check()
    need(preflight["schema"] == "heptatorch.scoped-complete2487.binary-family-source-preflight.v1"
         and preflight["status"] == "PASS_COMPLETE_SCOPED2487_BINARY_FAMILY_SOURCES_AND_WORKFLOW"
         and preflight["all19_live_CodeType_fields_required"] is True,
         "execute the entire actual original source gate at unchanged original absolute paths")
    inputs[str(checker_path)] = dict(identity=identity(checker_raw), physical=checker_stat)
    for absolute, expected in preflight["sources"].items():
        path = Path(absolute)
        need(path.is_absolute() and path.is_relative_to(original_root), "every original source stays at its actual workspace path")
        raw, physical = read_stable(path, expected)
        inputs[str(path)] = dict(identity=identity(raw), physical=physical)
        target = output / "original-sources" / path.relative_to(original_root)
        if target.exists():
            need(read_stable(target)[0] == raw, "one consistent entire original source snapshot")
        else:
            write_bytes(target, raw)
    original_preflight_identity = save(output / "complete-original-source-preflight.json", preflight)
    recheck(inputs)
    actual_own_code = live_code(sys.modules[__name__], read_stable(Path(__file__).resolve(strict=True))[0],
                               Path(__file__).resolve(strict=True))
    proof = dict(schema="heptatorch.guarded2487.fixed-original-pure-join.source-proof.v1",
        status="PASS_COMPLETE_FIXED_ORIGINAL_PURE_JOIN_SOURCES_AND_NEGATIVE_CONTROLS",
        original_commit=contract["original_commit"], current_receiving_head=os.environ["GITHUB_SHA"],
        current_receiving_run=int(os.environ["GITHUB_RUN_ID"]),
        complete_source_contract=identity(contract_raw), complete_source_ledger=identity(ledger_raw),
        original_complete_source_preflight=original_preflight_identity,
        complete_original_checker_code=checker_code, complete_original_module_codes=original_codes,
        complete_derived_module_codes=derived_codes, actual_current_wrapper_code=actual_own_code,
        complete_current_diagnostic_receiver_unchanged=True, preparation_helpers_not_transplanted=True,
        current_workflow=identity(workflow_raw), original_workflow=identity(original_workflow_raw),
        complete_current_and_original_physical_sources=inputs, complete_staging_receipt=identity(stage_raw),
        negative_controls=controls, original_compared_files=138, original_failure_reclassified=False,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        original_or_current_numeric_qualification_claimed=False)
    save(output / "source-proof.json", proof)
    return contract, proof, dict(modules=modules, sources=sources, filenames=filenames, inputs=inputs,
        expected_members=expected_members, original_preflight=preflight, current_wrapper_code=actual_own_code)


def job_pages(helper, contract, token, run_id, output, maximum):
    first = helper.api_json(contract, "/actions/runs/" + str(run_id) + "/jobs?per_page=100&page=1",
                            token, output / "jobs-1.json")
    need(type(first["total_count"]) is int and 0 < first["total_count"] <= maximum,
         "complete bounded official job population")
    pages = [first]
    for page in range(2, (first["total_count"] + 99) // 100 + 1):
        pages.append(helper.api_json(contract, "/actions/runs/" + str(run_id) +
            "/jobs?per_page=100&page=" + str(page), token, output / ("jobs-" + str(page) + ".json")))
    rows = [row for value in pages for row in value["jobs"]]
    need(all(value["total_count"] == first["total_count"] for value in pages)
         and len(rows) == len({row["id"] for row in rows}) == first["total_count"],
         "every official job page, all unique jobs and exact total")
    return pages, rows


def artifact_metadata(helper, contract, token, expected, run_id, head, destination):
    value = helper.api_json(contract, "/actions/artifacts/" + str(expected["id"]), token, destination)
    need(value["id"] == expected["id"] and value["name"] == expected["name"]
         and value["expired"] is False and value["size_in_bytes"] == expected["zip"]["bytes"]
         and value["digest"] == "sha256:" + expected["zip"]["sha256"]
         and value["workflow_run"]["id"] == run_id and value["workflow_run"]["head_sha"] == head,
         "complete official artifact identity and actual original producer")
    return value


def original_official(helper, contract, token, output):
    output.mkdir()
    run = helper.api_json(contract, "/actions/runs/" + str(contract["original_run"]), token, output / "run.json")
    pages, rows = job_pages(helper, contract, token, contract["original_run"], output, 6)
    need(run["id"] == contract["original_run"] and run["run_attempt"] == contract["original_attempt"]
         and run["head_sha"] == contract["original_commit"] and run["path"] == contract["original_workflow"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the original failed overall workflow is retained as failed")
    projected = []
    for row in rows:
        need(row["run_id"] == contract["original_run"] and row["head_sha"] == contract["original_commit"],
             "every complete original job belongs to the fixed original source run")
        projected.append({key: row[key] for key in ("id", "name", "status", "conclusion")} |
            {"steps": [{key: step[key] for key in ("number", "name", "status", "conclusion")}
                       for step in row["steps"]]})
    need(sorted(projected, key=lambda row: row["id"]) ==
         sorted(contract["original_jobs"], key=lambda row: row["id"])
         and len(rows) == 6 and sum(len(row["steps"]) for row in rows) == 78,
         "all six actual original jobs and all78 original step conclusions are unchanged")
    artifacts = {}
    for dtype, expected in contract["original_pure_artifacts"].items():
        artifacts[dtype] = artifact_metadata(helper, contract, token, expected, contract["original_run"],
            contract["original_commit"], output / (dtype + "-artifact.json"))
    return dict(run=run, job_pages=pages, artifacts=artifacts,
        original_join_job=contract["original_failed_job"], original_failure_reclassified=False)


def activation_contract(contract):
    active = contract["activation"]
    need(type(active) is dict and set(active) == {"enabled", "status", "diagnostic_run",
         "diagnostic_attempt", "diagnostic_head", "diagnostic_receiving_job",
         "diagnostic_expected_job", "complete_actual_diagnostic"},
         "explicit complete fixed activation schema")
    need(active["enabled"] is True
         and active["status"] == "ADMITTED_COMPLETE_ACTUAL_ORIGINAL_DIAGNOSTIC_CONFIRMATION",
         "actual complete original diagnostic must be independently received and fixed before replay")
    for key in ("diagnostic_run", "diagnostic_attempt", "diagnostic_receiving_job"):
        need(type(active[key]) is int and active[key] > 0, "exact actual diagnostic receiving identity")
    need(type(active["diagnostic_head"]) is str and re.fullmatch(r"[0-9a-f]{40}", active["diagnostic_head"]),
         "one immutable actual diagnostic receiving head")
    expected_job = active["diagnostic_expected_job"]
    need(type(expected_job) is dict
         and set(expected_job) == {"id", "name", "status", "conclusion", "steps"}
         and expected_job["id"] == active["diagnostic_receiving_job"]
         and expected_job["name"] == contract["diagnostic_receiving_job_name"]
         and expected_job["status"] == "completed" and expected_job["conclusion"] == "failure"
         and type(expected_job["steps"]) is list and bool(expected_job["steps"])
         and all(type(row) is dict and set(row) == {"number", "name", "status", "conclusion"}
                 for row in expected_job["steps"]),
         "complete actual receiving job and every step retained as failed, not reclassified")
    fact = active["complete_actual_diagnostic"]
    need(type(fact) is dict and set(fact) == {"path", "bytes", "sha256"}
         and type(fact["path"]) is str and type(fact["bytes"]) is int and fact["bytes"] > 0
         and re.fullmatch(r"[0-9a-f]{64}", fact["sha256"]),
         "one pinned complete original derived-diagnostic file")
    path = PurePosixPath(fact["path"])
    need(str(path) == fact["path"] and not path.is_absolute()
         and all(part not in ("", ".", "..") for part in path.parts)
         and contract["current_fixed_inputs"].get(fact["path"]) == fact,
         "the complete received diagnostic is a normal explicitly staged current source input")
    raw, _ = read_stable(ROOT / fact["path"], {key: fact[key] for key in ("bytes", "sha256")})
    expected = parse_json(raw)
    need(expected["schema"] == "heptatorch.guarded2487.original-binary-join-failure-diagnostics.v1"
         and expected["original_source_run"] == contract["original_run"]
         and expected["original_source_job"] == contract["original_failed_job"]
         and expected["original_run_conclusion"] == expected["original_job_conclusion"] == "failure"
         and expected["original_join_compared_files"] == 138
         and expected["original_failure_reclassified"] is False,
         "the complete independently fixed diagnostic describes exactly the unchanged original failure")
    return active


def diagnostic_confirmation(contract, actual_raw, diagnostics, expected_raw):
    active = activation_contract(contract)
    need(actual_raw == expected_raw
         and identity(actual_raw) == {key: active["complete_actual_diagnostic"][key]
                                      for key in ("bytes", "sha256")}
         and diagnostics == parse_json(expected_raw),
         "the entire freshly recomputed diagnostic equals every original received byte and field")
    need(diagnostics["schema"] == "heptatorch.guarded2487.original-binary-join-failure-diagnostics.v1"
         and diagnostics["original_source_run"] == contract["original_run"]
         and diagnostics["original_source_job"] == contract["original_failed_job"]
         and diagnostics["original_run_conclusion"] == diagnostics["original_job_conclusion"] == "failure"
         and diagnostics["original_join_compared_files"] == 138
         and diagnostics["original_failure_reclassified"] is False,
         "the complete actual original failure remains unchanged")
    expected_failed = ["line220_selected_parent_source_identity", "line222_parent_build_source"]
    families = {}
    for dtype in ("int32", "i64"):
        row = diagnostics["complete_family_observations"][dtype]
        need(row["failed_original_admission_field_observations"] == expected_failed
             and all(type(value) is bool and value == (key not in expected_failed)
                     for key, value in row["admission_field_observations"].items())
             and row["original_selected_parent_source"] == contract["original_expected_candidate"]
             and row["parent_candidate_declared_source"] == row["current_candidate_declared_original_source"]
                 == contract["original_expected_parent"]
             and row["parent_build_declared_source_sha256"] == contract["original_expected_parent"]["sha256"]
             and row["original_compared_files"] == row["unchanged_original_expected_compared_files"] == 138,
             "actual whole admission binds both source failures to the selected wrong file; every other original conjunct passes")
        parent = row["original_correct_parent_source_manifest_record"]
        need(row["original_correct_parent_source_member_present"] is True
             and parent["kind"] == "file" and "hardlink_to" not in parent
             and dict(bytes=parent["size"], sha256=parent["sha256"]) == contract["original_expected_parent"]
             and row["correct_parent_source_present_in_join_outer_archive"] is False,
             "the actual successful original pure archive contains the complete correct parent.hepta")
        families[dtype] = {key: row[key] for key in (
            "complete_final", "complete_inspection", "complete_parent_candidate",
            "complete_current_candidate", "complete_admission_JSON_identity",
            "failed_original_admission_field_observations", "original_selected_parent_source",
            "parent_candidate_declared_source", "parent_build_declared_source_sha256",
            "original_correct_parent_source_member", "original_correct_parent_source_manifest_record",
            "original_compared_files")}
    return dict(schema="heptatorch.guarded2487.complete-actual-parent-source-selection-confirmation.v2",
        original_run=contract["original_run"], original_failed_job=contract["original_failed_job"],
        entire_observed_and_recomputed_diagnostic=identity(actual_raw),
        families=families, original_compared_files=138, original_failure_reclassified=False,
        complete_original_member_integers_not_host_reencoded=True,
        current_pure_join_or_native_qualification_claimed=False)


def receive_diagnostic(contract, context, token, output):
    active = activation_contract(contract)
    output.mkdir()
    receiver = context["modules"]["diagnostic"]
    diagnostic_contract, helper, retained = receiver.sources(output)
    need(diagnostic_contract == parse_json(read_stable(ROOT / contract["diagnostic_contract"]["path"])[0])
         and diagnostic_contract["source_run"] == contract["original_run"]
         and diagnostic_contract["source_job"] == contract["original_failed_job"]
         and diagnostic_contract["source_head"] == contract["original_commit"],
         "whole unchanged diagnostic receiver and exact original failed-run contract")
    expected_archive = contract["actual_diagnostic_reception"]["original_failed_artifact"]
    need(diagnostic_contract["artifact_id"] == expected_archive["id"]
         and diagnostic_contract["artifact_name"] == expected_archive["name"]
         and diagnostic_contract["zip"] == expected_archive["zip"]
         and diagnostic_contract["original_tar"] == expected_archive["tar"]
         and diagnostic_contract["max_tar_bytes"] == context["modules"]["transport"].MAX_TAR,
         "same complete original failed archive and unchanged original ZIP/TAR limits")
    helper_proof = helper.source_proof()
    helper_path = ROOT / diagnostic_contract["helper"]["path"]
    helper_code = live_code(helper, read_stable(helper_path)[0], helper_path)
    save(output / "current-helper-source-proof.json", dict(source=helper_proof, actual_code=helper_code))
    observed_dir = output / "official-observed-diagnostic"
    observed_dir.mkdir()
    observed_run = helper.api_json(contract, "/actions/runs/" + str(active["diagnostic_run"])
        + "/attempts/" + str(active["diagnostic_attempt"]), token, observed_dir / "run.json")
    observed_job = helper.api_json(contract, "/actions/jobs/" + str(active["diagnostic_receiving_job"]),
                                   token, observed_dir / "job.json")
    need(observed_run["id"] == active["diagnostic_run"]
         and observed_run["run_attempt"] == active["diagnostic_attempt"]
         and observed_run["head_sha"] == active["diagnostic_head"]
         and observed_run["path"] == contract["diagnostic_workflow"]
         and observed_run["status"] == "completed" and observed_run["conclusion"] == "failure"
         and observed_job["id"] == active["diagnostic_receiving_job"]
         and observed_job["run_id"] == active["diagnostic_run"]
         and observed_job["run_attempt"] == active["diagnostic_attempt"]
         and observed_job["head_sha"] == active["diagnostic_head"],
         "immutable actual diagnostic receiving attempt remains failed")
    observed_core = {key: observed_job[key] for key in ("id", "name", "status", "conclusion")}
    observed_core["steps"] = [{key: row[key] for key in ("number", "name", "status", "conclusion")}
                              for row in observed_job["steps"]]
    need(encoded(observed_core) == encoded(active["diagnostic_expected_job"]),
         "every complete actual diagnostic receiving step outcome retained without reclassification")
    expected_report = active["complete_actual_diagnostic"]
    expected_raw, _ = read_stable(ROOT / expected_report["path"],
                                  {key: expected_report[key] for key in ("bytes", "sha256")})
    write_bytes(output / "complete-independently-received-diagnostic.json", expected_raw)
    official_metadata = receiver.official(diagnostic_contract, helper, token, output)
    zip_path = output / "complete-original-failed-join.zip"
    zip_identity = helper.download(diagnostic_contract, token, zip_path)
    selected, manifest, members, zip_proof = receiver.archive(
        zip_path, diagnostic_contract, helper, output)
    requested = receiver.select_payloads(members, diagnostic_contract)
    whole, copied = receiver.retain_tar(
        zip_path, manifest, members, requested, helper, output)
    need(whole == zip_proof["TAR"] == expected_archive["tar"],
         "entire original failed TAR through every payload, padding, ZIP CRC and EOF")
    zip_proof["complete_TAR_read_pending"] = False
    zip_proof["complete_TAR_read_through_EOF_and_CRC"] = True
    for row in zip_proof["members"]:
        if row["name"] == "native-evidence.tar":
            row.update(identity=whole, complete_EOF_and_CRC=True)
    original_receipt = receiver.validate_native_archive(selected, manifest, members, diagnostic_contract)
    actual = receiver.diagnostics(output, manifest, members, requested, diagnostic_contract)
    diagnostic_path = output / "complete-original-binary-join-diagnostics.json"
    receiver.save(diagnostic_path, actual)
    actual_raw, _ = read_stable(diagnostic_path)
    confirmation = diagnostic_confirmation(contract, actual_raw, actual, expected_raw)
    original_inputs = {}
    for name, row in copied.items():
        path = output / "original-files" / receiver.helper_normalized(name)
        expected = receiver.member_identity(name, members)
        raw, physical = read_stable(path, expected)
        original_inputs[str(path)] = dict(identity=identity(raw), physical=physical)
    for name, expected_bytes in selected.items():
        path = output / "original-archive" / receiver.helper_normalized(name)
        raw, physical = read_stable(path, identity(expected_bytes))
        need(raw == expected_bytes, "each complete original ZIP metadata copy is byte-identical")
        original_inputs[str(path)] = dict(identity=identity(raw), physical=physical)
    expected_extent = contract["actual_diagnostic_reception"]
    need(len(original_inputs) == expected_extent["complete_selected_files"] == 32
         and sum(row["identity"]["bytes"] for row in original_inputs.values())
             == expected_extent["complete_selected_bytes"] == 735486145
         and len(copied) == len(requested) == 29
         and len(diagnostic_contract["report_paths"]) == expected_extent["complete_original_raw_reports"] == 8
         and len(diagnostic_contract["whole_source_paths"]) == expected_extent["complete_original_source_files"] == 21
         and len(selected) == expected_extent["complete_original_ZIP_metadata_files"] == 3,
         "all32 whole actual original files and all735486145 bytes remain retained")
    need(len({(row["physical"]["st_dev"], row["physical"]["st_ino"])
              for row in original_inputs.values()}) == len(original_inputs),
         "each complete current original diagnostic copy has its own actual file inode")
    need(context["modules"]["transport"].digest_file(zip_path) == zip_identity,
         "every original ZIP byte unchanged after full failed-archive inspection")
    save(output / "current-original-diagnostic-physical-before.json", original_inputs)
    save(output / "complete-actual-path-confirmation.json", confirmation)
    current_sources = receiver.source_recheck(retained, output)
    need(recheck(original_inputs) == original_inputs,
         "all complete original diagnostic bytes and physical records stable through confirmation")
    context["diagnostic_inputs"] = original_inputs
    proof = dict(schema="heptatorch.guarded2487.direct-original-diagnostic-readback.v2",
        official_original_failed_run=official_metadata,
        official_observed_diagnostic_run=observed_run, official_observed_diagnostic_job=observed_job,
        whole_original_ZIP=zip_identity, complete_original_archive=zip_proof,
        complete_original_manifest=identity(selected["manifest.json"]),
        complete_original_TAR=whole, complete_original_member_count=len(members),
        complete_original_native_archive_receipt=original_receipt,
        entire_observed_and_recomputed_diagnostic=identity(actual_raw),
        actual_confirmation=confirmation,
        complete_current_diagnostic_sources=current_sources,
        complete_current_original_diagnostic_physical=original_inputs,
        complete_retained_original_files=len(original_inputs),
        complete_retained_original_bytes=sum(row["identity"]["bytes"] for row in original_inputs.values()),
        every_original_TAR_member_read_through_EOF_and_CRC=True,
        every_selected_complete_original_report_and_source_retained=True,
        current_receiver_repeated_full_failed_TAR_read=True,
        parts_preparation_and_packers_called=False,
        original_parts_transport_limits_changed=False,
        complete_original_payload_reception_by_root_claimed=False,
        original_failure_reclassified=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, archived_source_executed=False)
    save(output / "complete-fixed-diagnostic-readback.json", proof)
    zip_path.unlink()
    return helper, proof, original_inputs, actual


def replay_fixed_artifacts(contract, context, helper, diagnostic_proof, diagnostics, token, output):
    historical = original_official(helper, contract, token, output / "official-original-run")
    transport = context["modules"]["transport"]
    diagnostic_contract = parse_json(read_stable(ROOT / contract["diagnostic_contract"]["path"])[0])
    family_root = output / "families"
    family_root.mkdir()
    inspections, current_selected, reports = {}, {}, {}
    for dtype in ("int32", "i64"):
        expected = contract["original_pure_artifacts"][dtype]
        need(0 < expected["zip"]["bytes"] <= transport.MAX_ZIP, "original whole artifact ZIP limit")
        directory = family_root / dtype
        directory.mkdir()
        metadata_path = directory / "official-artifact.json"
        metadata_raw = read_stable(output / "official-original-run" / (dtype + "-artifact.json"))[0]
        write_bytes(metadata_path, metadata_raw)
        zip_path = directory / "complete-original-pure-artifact.zip"
        downloaded = helper.download(dict(contract, artifact_id=expected["id"], zip=expected["zip"]), token, zip_path)
        readback = directory / "readback"
        arguments = (argv("zip", zip_path) + argv("metadata", metadata_path) + argv("output", readback)
            + argv("artifact-id", expected["id"]) + argv("run-id", contract["original_run"])
            + argv("artifact-name", expected["name"]) + argv("head-sha", contract["original_commit"])
            + argv("artifact-sha256", expected["zip"]["sha256"]) + argv("purpose", "join-pure-readback"))
        for name in context["expected_members"].values():
            arguments.extend(argv("select", name))
        streams = invoke(transport, arguments, directory / "transport.stdout", directory / "transport.stderr")
        inspection_path = readback / "restoration.json"
        inspection_raw = read_stable(inspection_path)[0]
        inspection = parse_json(inspection_raw)
        expected_summary = contract["original_family_summaries"][dtype]
        need({key: inspection[key] for key in expected_summary} == expected_summary
             and inspection["complete_artifact"] == downloaded
             and set(inspection["complete_selected_pure_payloads"]) == set(context["expected_members"].values()),
             "whole same original successful pure artifact, exact entire TAR/manifest and all13 required roles")
        actual_stdout = parse_json(read_stable(directory / "transport.stdout")[0])
        need(actual_stdout == expected_summary, "complete actual transport stdout preserves the whole original summary")
        for key, member in context["expected_members"].items():
            row = inspection["complete_selected_pure_payloads"][member]
            path = Path(row["path"])
            need(path == path.resolve(strict=True) and path == readback / "selected" / member,
                 "one exact actual independent current selected file path")
            raw, physical = read_stable(path, {field: row[field] for field in ("bytes", "sha256")})
            current_selected[str(path)] = dict(identity=identity(raw), physical=physical)
            if key in ("final", "candidate", "original_candidate"):
                old_member = diagnostic_contract["families"][dtype]["selected"][key]
                old_raw = read_stable(output / "diagnostic-preparation" / "original-files" / old_member)[0]
                need(raw == old_raw, "entire actual final/candidate report equals the separately fixed failure archive copy")
            if key == "original_source":
                need(identity(raw) == contract["original_expected_parent"],
                     "read every actual parent.hepta byte from its original successful pure artifact")
        need(transport.digest_file(zip_path) == downloaded, "whole downloaded artifact stable after both complete TAR passes")
        reports[dtype] = dict(complete_inspection=identity(inspection_raw), actual_streams=streams,
            complete_original_artifact=downloaded, selected_files=13,
            original_pure_reader_job_was_successful=True, current_native_executed=False)
        inspections[dtype] = inspection_path
        save(directory / "current-complete-inspection-receipt.json", reports[dtype])
        zip_path.unlink()
    need(len(current_selected) == 26 and len({(row["physical"]["st_dev"], row["physical"]["st_ino"])
             for row in current_selected.values()}) == 26,
         "all26 selected whole payloads have distinct actual current file inodes")
    before = recheck(current_selected)
    save(output / "current-selected-physical-before.json", before)
    joined_path = output / "corrected-original-join-body-result.json"
    save(output / "pure-join-attempt.json", dict(
        original_run=contract["original_run"], original_failed_job=contract["original_failed_job"],
        pure_join_invocation_attempted=True, pure_join_completed=False,
        original_failure_reclassified=False, native_executed=False, actual_Torch_executed=False))
    join_streams = invoke(context["modules"]["join"],
        argv("int32-inspection", inspections["int32"]) + argv("i64-inspection", inspections["i64"])
        + argv("output", joined_path), output / "join.stdout", output / "join.stderr")
    joined_raw = read_stable(joined_path)[0]
    joined = parse_json(joined_raw)
    need(joined["schema"] == "heptatorch.scoped-complete2487.binary-complete-two-family-archive-join.v1"
         and joined["status"] == "PASS_COMPLETE_SCOPED2487_INT32_AND_I64_BINARY_FAMILIES_WITH_FULL_PURE_READBACK"
         and joined["source_preflight"] == context["original_preflight"]
         and joined["native_input_pairs"] == joined["fresh_reference_input_pairs"] == 5118
         and joined["binary_matrix_calls"] == 15354
         and joined["actual_native_child_processes"] == 166
         and joined["actual_allocation_failures"] == joined["same_process_recovery_results"] == 6
         and joined["original_source"] == contract["original_expected_parent"]
         and joined["source"] == contract["original_expected_candidate"]
         and joined["native_executed_by_join"] is False
         and joined["actual_Torch_executed_by_join"] is False,
         "the complete original join body passes every original predicate on the actual fixed original image")
    projection = {key: joined[key] for key in ("status", "profile", "functions", "native", "source",
        "native_input_pairs", "binary_matrix_calls", "actual_native_child_processes",
        "actual_allocation_failures", "same_process_recovery_results",
        "native_executed_by_join", "actual_Torch_executed_by_join")}
    need(parse_json(read_stable(output / "join.stdout")[0]) == projection,
         "entire actual original join stdout and retained full result agree")
    after = recheck(current_selected)
    need(before == after, "every actual current selected file and all local physical fields unchanged through pure join")
    save(output / "current-selected-physical-after.json", after)
    current_codes = module_contract(context["modules"], context["sources"], context["filenames"],
                                    context["expected_members"])
    current_sources = recheck(context["inputs"])
    wrapper_path = Path(__file__).resolve(strict=True)
    wrapper_code = live_code(sys.modules[__name__], read_stable(wrapper_path)[0], wrapper_path)
    need(wrapper_code == context["current_wrapper_code"],
         "every actual current wrapper CodeType field and nested constant unchanged through complete pure replay")
    diagnostic_after = recheck(context["diagnostic_inputs"])
    need(diagnostic_after == context["diagnostic_inputs"],
         "all32 complete original diagnostic files and current physical records remain unchanged through pure join")
    save(output / "current-original-diagnostic-physical-after.json", diagnostic_after)
    result = dict(schema="heptatorch.guarded2487.fixed-original-two-family-pure-replay.v1",
        status="PASS_FIXED_ORIGINAL_INT32_AND_I64_COMPLETE_PURE_JOIN",
        original_failed_run=contract["original_run"], original_failed_job=contract["original_failed_job"],
        original_head=contract["original_commit"], original_run_conclusion="failure",
        original_join_job_conclusion="failure", original_failure_reclassified=False,
        current_receiving_run=int(os.environ["GITHUB_RUN_ID"]), current_receiving_head=os.environ["GITHUB_SHA"],
        complete_original_official_provenance=historical,
        complete_actual_diagnostic_confirmation=diagnostic_proof,
        complete_family_transport_receipts=reports, complete_original_join_body_result=identity(joined_raw),
        complete_original_join_stdout=projection, actual_join_streams=join_streams,
        actual_current_selected_physical_before=before, actual_current_selected_physical_after=after,
        historical_producer_and_pure_reader_physical_receipts_are_not_current_receipts=True,
        actual_current_source_physical_after=current_sources, actual_current_derived_CodeTypes=current_codes,
        actual_current_wrapper_CodeTypes=wrapper_code,
        actual_current_original_diagnostic_physical_after=diagnostic_after,
        original_compared_files=138, actual_original_parent_source_selection="parent/composed/parent.hepta",
        exact_original_numeric_and_cold_predicates_unchanged=True,
        complete_original_pure_artifacts_reused_without_native_or_cold_rerun=True,
        current_full_pure_join_executed=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, archived_source_executed=False,
        qualification_scope="the same fixed original guarded2487 binary image and its two complete original family populations",
        other_image_qualification_transferred=False, runtime_qualified=False,
        full_binary_compatibility_contract="HOLD", full_pytorch_rewrite_complete=False)
    save(output / "complete-fixed-original-pure-join.json", result)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "actual unoptimized isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("source", "replay"), required=True)
    parser.add_argument("--original-root", type=Path, required=True)
    parser.add_argument("--stage-receipt", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(),
         "one fresh actual receiver evidence directory below the original runner-temp root")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.guarded2487.fixed-original-pure-join.execution.v1",
        status="FAIL_FIXED_ORIGINAL_PURE_JOIN", mode=args.mode,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_run=50015490404, original_failed_job=154459899529,
        original_failure_reclassified=False, actual_complete_pure_join_executed=False,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    failed = False
    try:
        source_output = output / "source-admission"
        source_output.mkdir()
        report["complete_source_admission_attempted"] = True
        contract, proof, context = source_proof(source_output,
            args.original_root.resolve(strict=True), args.stage_receipt.resolve(strict=True))
        report["complete_source_proof"] = identity(read_stable(source_output / "source-proof.json")[0])
        if args.mode == "source":
            if contract["activation"]["enabled"] is True:
                activation_contract(contract)
            else:
                need(contract["activation"]["enabled"] is False
                     and contract["activation"]["status"] == "HOLD_PENDING_COMPLETE_ACTUAL_ORIGINAL_ADMISSION_CONFIRMATION"
                     and all(contract["activation"][key] is None for key in (
                         "diagnostic_run", "diagnostic_attempt", "diagnostic_head",
                         "diagnostic_receiving_job", "diagnostic_expected_job", "complete_actual_diagnostic")),
                     "the unactivated source gate retains the explicit complete actual diagnostic blocker")
            report.update(status="PASS_COMPLETE_FIXED_ORIGINAL_PURE_JOIN_SOURCE_ONLY",
                actual_complete_source_gate_executed=True,
                activation_enabled=contract["activation"]["enabled"],
                original_numeric_qualification_claimed=False,
                complete_current_sources_after=recheck(context["inputs"]))
            if "GITHUB_OUTPUT" in os.environ:
                with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
                    stream.write("enabled=" + ("true" if contract["activation"]["enabled"] else "false") + "\n")
        else:
            activation_contract(contract)
            token = os.environ.pop("GITHUB_TOKEN")
            report["complete_original_diagnostic_archive_read_attempted"] = True
            helper, diagnostic_proof, received, actual = receive_diagnostic(
                contract, context, token, output / "diagnostic-preparation")
            del received
            report["complete_original_diagnostic_archive_read_completed"] = True
            report["both_original_pure_artifacts_and_join_replay_attempted"] = True
            result = replay_fixed_artifacts(contract, context, helper, diagnostic_proof, actual, token, output)
            del token
            report.update(status=result["status"], actual_complete_pure_join_executed=True,
                complete_pure_join_result=identity(read_stable(output / "complete-fixed-original-pure-join.json")[0]),
                finite_original_image_pure_join_passed=True,
                historical_native_and_reference_execution_not_repeated=True)
        print(json.dumps({key: report[key] for key in ("status", "mode", "original_run", "original_failed_job",
            "original_failure_reclassified", "actual_complete_pure_join_executed",
            "compiler_executed", "native_executed", "actual_Torch_executed")}, sort_keys=True), flush=True)
    except BaseException as error:
        failed = True
        report["failure"] = dict(type=type(error).__name__, message=str(error), complete_traceback=traceback.format_exc())
        raise
    finally:
        try:
            save(output / "execution.json", report)
        except BaseException:
            if not failed:
                raise
            traceback.print_exc(file=sys.stderr)


if __name__ == "__main__":
    main()
