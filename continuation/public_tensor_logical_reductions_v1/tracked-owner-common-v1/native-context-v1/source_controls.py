#!/usr/bin/env python3
"""Actual isolated SOURCE controls for the separate common build activation."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/"
GUARD = json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/require_build_source.py\",\"blob_sha\":\"c30da1a637633e09536b5c4cbf57f839d71a5810\",\"bytes\":71302,\"sha256\":\"915df93d22404d6d8fd19e7333ea42605477150aa2b389c722786ae1ffcd0291\"}")
EMBEDDED = json.loads("[{\"blob_sha\":\"48ed5baefaea7320bbd446d9c025c1c9c752bfcf\",\"bytes\":3782,\"sha256\":\"c7f5f748df860ba18ccf83ae46bab69e599fe6ff9281daa8f702319526249789\"},{\"blob_sha\":\"79aea4fd240b5ff76c17bcef3e56d0f68686bf80\",\"bytes\":2235,\"sha256\":\"04043468b81da34ca9886e5d2bfe2ca740b7f6cb03ce08de9a4da55560109cba\"},{\"blob_sha\":\"2bff7972b7471f7110a629fa0d0c7908038dc82d\",\"bytes\":905,\"sha256\":\"4da83d3cfca498f16d0f45f8fe15f2285e56dd9dde9d9e7e609b997b1b534d76\"},{\"blob_sha\":\"60b2fe49f85ef36980de869b2decccd4df4aaca0\",\"bytes\":9788,\"sha256\":\"57ff87cbb842f67f8cb1f7f854fad234eda05cd527e9540f1294087cd21dd946\"}]")


def load_guard(root):
    path = root / GUARD["path"]
    raw = path.read_bytes()
    actual = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                  blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
    if actual != {key:GUARD[key] for key in ("blob_sha","bytes","sha256")} or path.resolve(strict=True) != path:
        raise ValueError("complete current build source guard")
    module = types.ModuleType("current_common_activation_source_guard")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def make_source_inventory_fixture(root, directory, guard):
    """Execute the complete original rejection producer in an explicit SOURCE fixture."""
    policy = guard.SOURCE_OUTPUT_POLICY
    guard.need(not directory.exists() and not directory.is_symlink(), "fresh typed inventory SOURCE fixture")
    directory.mkdir()
    for name in policy["scope_roots"]:
        (directory / name).mkdir()
    (directory / "logical-controls/tracked-owner-source").mkdir()
    (directory / "native-entry-source").mkdir()
    (directory / "controls/empty-directory").mkdir()
    producer_raw, unused = guard.exact(root, policy["producer"])
    function_raw = policy["producer_function_complete_source"].encode("utf-8")
    guard.need(guard.identity(function_raw) == policy["producer_function_identity"]
               and producer_raw.count(function_raw) == 1,
               "complete original physical rejection producer function")
    producer = guard.module_from_raw(producer_raw, root / policy["producer"]["path"],
                                     "typed_inventory_actual_original_logical_source")
    frontend_raw, unused = guard.exact(root, policy["frontend"])
    frontend = guard.module_from_raw(frontend_raw, root / policy["frontend"]["path"],
                                     "typed_inventory_actual_original_frontend_source")
    controls = producer.physical_source_controls(directory / "logical-controls", frontend)
    guard.need(controls == guard.source_rejection_controls(directory),
               "actual original producer rejected changed bytes and its exact symlink")
    for name in policy["fixed_root_files"]:
        (directory / name).write_bytes(b"complete explicit typed-inventory SOURCE fixture\n")
    for name in ("controls/source-report.json", "controls/complete-source-readmission.json",
                 "logical-controls/tracked-owner-source/source-report.json"):
        (directory / name).write_bytes(b"{}\n")
    logical = dict(schema=policy["report_schema"], status=policy["report_status"],
                   real_file_source_controls=2, real_file_controls=controls)
    (directory / "logical-controls/source-report.json").write_bytes(
        (json.dumps(logical, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    for index in range(16):
        (directory / ("controls/fixture-%02d.txt" % index)).write_bytes(
            ("complete ordinary fixture %02d\n" % index).encode("ascii"))
    return guard.source_inventory(directory)


def typed_inventory_controls(root, output, guard):
    directory = output / "typed-inventory-controls"
    guard.need(not directory.exists() and not directory.is_symlink(), "fresh whole typed inventory controls")
    directory.mkdir()
    rows = []
    positive_root = directory / "positive"
    positive = make_source_inventory_fixture(root, positive_root, guard)
    guard.source_inventory_value(positive, positive_root)
    rows.append(dict(name=guard.SOURCE_INVENTORY_CONTROL_NAMES[0], status="PASS",
                     actual_original_producer_executed=True, original_rejection_controls=2))
    guard.need(guard.recheck_source_inventory(positive_root, positive) == positive,
               "same original symlink and every complete real output retained")
    rows.append(dict(name=guard.SOURCE_INVENTORY_CONTROL_NAMES[1], status="PASS",
                     regular_files=positive["regular_file_count"], directories=positive["directory_count"],
                     rejected_fixture_nodes=1))
    cases = [
        ("missing-original-rejection-symlink", "missing", "exact original rejection fixture"),
        ("relative-link-text", "relative", "exact original rejected fixture link"),
        ("changed-internal-link-target", "internal", "exact original rejected fixture link"),
        ("dangling-link-target", "dangling", "exact original rejected fixture link"),
        ("unknown-symbolic-link", "extra-link", "unknown special SOURCE node"),
        ("aliased-source-directory", "directory-link", "no aliased SOURCE directory"),
        ("unknown-FIFO-node", "fifo", "unknown special SOURCE node"),
        ("rejection-link-replaced-by-file", "regular-link", "must remain a symlink"),
        ("rejection-link-replaced-by-directory", "directory-in-place", "exact original rejection fixture"),
        ("original-target-bytes-changed", "target-bytes", "rejection fixture target bytes"),
        ("original-target-hardlink", "target-hardlink", "rejection fixture target bytes"),
        ("original-control-name-changed", "report-name", "rejection producer controls"),
        ("original-control-error-changed", "report-error", "rejection producer controls"),
        ("original-target-replaced-by-symlink", "target-link", "unknown special SOURCE node"),
        ("ordinary-file-added-after-admission", "added", "whole current SOURCE topology"),
        ("ordinary-file-removed-after-admission", "removed", "whole current SOURCE topology"),
        ("ordinary-file-replaced-with-same-bytes", "replaced", "whole current SOURCE topology"),
        ("empty-directory-removed-after-admission", "empty-removed", "whole current SOURCE topology"),
        ("symlink-replaced-with-same-target", "link-replaced", "whole current SOURCE topology"),
        ("typed-snapshot-unknown-field", "unknown-field", "typed SOURCE inventory schema"),
    ]
    guard.need([row[0] for row in cases] == guard.SOURCE_INVENTORY_CONTROL_NAMES[2:-1],
               "exact complete typed inventory refusal population")
    for index, (name, kind, label) in enumerate(cases):
        source = directory / ("negative-%02d" % index)
        before = make_source_inventory_fixture(root, source, guard)
        policy = guard.SOURCE_OUTPUT_POLICY
        link, target = source / policy["special_path"], source / policy["target_relative"]
        ordinary = source / "controls/fixture-00.txt"
        after_authorization = kind in ("added", "removed", "replaced", "empty-removed", "link-replaced")
        if kind == "missing":
            link.unlink()
        elif kind in ("relative", "internal", "dangling"):
            link.unlink()
            destination = {"relative": target.name, "internal": str(ordinary),
                           "dangling": str(source / "absent-target")}[kind]
            link.symlink_to(destination)
        elif kind == "extra-link":
            (source / "controls/unbound-link").symlink_to(target)
        elif kind == "directory-link":
            (source / "controls/unbound-directory").symlink_to(source / "logical-controls", target_is_directory=True)
        elif kind == "fifo":
            os.mkfifo(source / "controls/unbound-fifo", 0o600)
        elif kind == "regular-link":
            link.unlink()
            link.write_bytes(policy["target_complete_text"].encode("utf-8"))
        elif kind == "directory-in-place":
            link.unlink()
            link.mkdir()
        elif kind == "target-bytes":
            target.write_bytes(policy["target_complete_text"].encode("utf-8") + b"changed again\n")
        elif kind == "target-hardlink":
            os.link(target, source / "controls/extra-target-link")
        elif kind in ("report-name", "report-error"):
            path = source / "logical-controls/source-report.json"
            value = guard.decode(path.read_bytes())
            if kind == "report-name":
                value["real_file_controls"][1]["name"] = "unbound"
            else:
                value["real_file_controls"][1]["complete_error"]["message"] = "unbound"
            path.write_bytes((json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8"))
        elif kind == "target-link":
            target.unlink()
            target.symlink_to(ordinary)
        elif kind == "added":
            (source / "controls/extra-ordinary.txt").write_bytes(b"added after complete admission\n")
        elif kind == "removed":
            ordinary.unlink()
        elif kind == "replaced":
            raw = ordinary.read_bytes()
            ordinary.rename(directory / ("retained-original-file-%02d" % index))
            ordinary.write_bytes(raw)
        elif kind == "empty-removed":
            (source / "controls/empty-directory").rmdir()
        elif kind == "link-replaced":
            link.rename(directory / ("retained-original-link-%02d" % index))
            link.symlink_to(target)
        elif kind == "unknown-field":
            before = copy.deepcopy(before)
            before["unbound"] = True
        else:
            raise AssertionError("unknown typed inventory test case")
        try:
            if kind == "unknown-field":
                guard.source_inventory_value(before, source)
            elif after_authorization:
                guard.recheck_source_inventory(source, before)
            else:
                guard.source_inventory(source)
        except AssertionError as error:
            guard.need(label in str(error), "specific complete typed inventory refusal " + name)
            rows.append(dict(name=name, status="PASS", expected_refusal=True,
                exception_type=type(error).__name__, complete_error=str(error),
                source_directory=str(source), actual_original_producer_executed=True,
                original_rejection_controls=2))
        else:
            raise AssertionError("changed typed SOURCE output accepted: " + name)
        finally:
            if kind == "fifo":
                controlled = source / "controls/unbound-fifo"
                controlled_fact = guard.source_output_lstat(controlled)
                guard.need((controlled_fact["mode"] & 0o170000) == 0o010000,
                           "exact created FIFO refusal fixture before explicit cleanup")
                controlled.unlink()
                guard.need(not os.path.lexists(controlled), "created FIFO refusal fixture cleanup complete")
                if rows[-1]["name"] == name:
                    rows[-1]["controlled_special_fixture_cleanup"] = dict(
                        path=str(controlled), kind=kind, complete_lstat_before=controlled_fact,
                        removed_after_expected_refusal=True, original_logical_rejection_symlink_removed=False)
    variants = []
    labels = ["typed SOURCE inventory origin", "typed SOURCE inventory origin",
              "original rejection producer controls", "original rejection producer controls",
              "rejected fixture link and complete target bytes", "rejected fixture link and complete target bytes",
              "rejected fixture link and complete target bytes", "original rejection producer controls",
              "original rejection producer controls"]
    for path, label in zip(guard.SOURCE_INVENTORY_TYPE_PATHS, labels):
        changed = guard.decode(json.dumps(positive, sort_keys=True, allow_nan=False).encode("utf-8"))
        parent = changed
        for part in path[:-1]:
            parent = parent[part]
        original = parent[path[-1]]
        guard.need(type(original) is int and float(original) == original,
                   "same numeric value and only exact builtin type changed")
        parent[path[-1]] = float(original)
        try:
            guard.source_inventory_value(changed, positive_root)
        except AssertionError as error:
            guard.need(label in str(error), "exact repeated integer type rejection")
            variants.append(dict(path=list(path), status="PASS", source_type="int", mutant_type="float",
                unchanged_numeric_value=True, complete_error=str(error)))
        else:
            raise AssertionError("same-value integer/float duplicate was accepted")
    guard.need(len(variants) == 9, "every exact repeated integer type refusal")
    rows.append(dict(name=guard.SOURCE_INVENTORY_CONTROL_NAMES[-1], status="PASS",
                     expected_refusal=True, variants=variants, complete_variant_count=9))
    guard.need(len(rows) == 23 and [row["name"] for row in rows] == guard.SOURCE_INVENTORY_CONTROL_NAMES,
               "all23 complete actual typed inventory controls")
    return dict(schema="heptatorch.common-build.typed-source-inventory-controls.v1",
        status="PASS_ACTUAL_TYPED_SOURCE_INVENTORY_CONTROLS_ONLY", controls=rows, control_count=23,
        positive_count=2, rejection_count=21, same_value_integer_type_refusal_count=9, producer=guard.SOURCE_OUTPUT_POLICY["producer"],
        producer_function=guard.SOURCE_OUTPUT_POLICY["producer_function_identity"],
        complete_positive_inventory=positive, original_producer_executions=21,
        actual_original_rejection_controls=42, explicit_SOURCE_fixture_reports_not_actual_pipeline_results=True,
        actual_CPython=True, actual_file_IO=True, actual_native=False, actual_Torch=False,
        native_qualification_granted=False, full_PyTorch_qualification=False)


def complete_workflow_python(workflow, workflow_raw, guard):
    lines = workflow_raw.decode("utf-8").splitlines(keepends=True)
    delimiter_pattern = re.compile(r"<<(-?)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")
    all_python, all_here, index = [], [], 0
    while index < len(lines):
        header = lines[index]
        matches = list(delimiter_pattern.finditer(header))
        if not matches:
            index += 1
            continue
        guard.need(len(matches) == 1 and header.startswith("          "),
                   "one complete current shell heredoc with original YAML indentation")
        match = matches[0]
        delimiter, strip_tabs = match.group(3), match.group(1) == "-"
        shell_header = header[10:]
        is_python = re.search(r"python", shell_header, re.IGNORECASE) is not None or delimiter.startswith("PY")
        ordinal = index + 1
        index += 1
        body = []
        while index < len(lines):
            guard.need(lines[index].startswith("          "), "complete current YAML heredoc indentation")
            line = lines[index][10:]
            effective = line.lstrip("\t") if strip_tabs else line
            if effective.rstrip("\n") == delimiter:
                break
            body.append(effective)
            index += 1
        guard.need(index < len(lines), "complete actual current heredoc delimiter")
        source = "".join(body)
        pin = guard.identity(source.encode("utf-8"))
        all_here.append(dict(header_line=ordinal, delimiter=delimiter, Python=is_python, identity=pin))
        if is_python:
            compile(source, str(workflow) + ":embedded:" + str(ordinal),
                    "exec", dont_inherit=True, optimize=0)
            all_python.append(pin)
        index += 1
    locations = []
    for expected in EMBEDDED:
        matches = [index for index,pin in enumerate(all_python) if guard.source_typed_equal(pin, expected)]
        guard.need(len(matches) == 1, "each of the four entire original Python heredocs occurs exactly once")
        locations.append(matches[0])
    guard.need(locations == sorted(locations), "all four original complete Python bodies retain relative order")
    return all_python, all_here, [all_python[index] for index in locations]


def current_context_binding_controls(root, source, config, guard):
    fields = guard.current_public_context(root)
    value = guard.read_current_context_source(config, root, source)
    rows = [dict(name="complete-actual-stopped31-source-tree",status="PASS",positive=True),
            dict(name="only-fourteen-current-public-fields",status="PASS",positive=True)]
    guard.need(set(fields) == set(config["current_supervised_context"]["context_fields"]),
               "all current public fields are exactly declared")
    def reject(name, action, text):
        try:
            action()
        except (AssertionError, ValueError, TypeError, KeyError) as error:
            guard.need(text in str(error), "exact complete context binding refusal " + name)
            rows.append(dict(name=name,status="PASS",positive=False,exception_type=type(error).__name__,
                             complete_error=str(error)))
        else:
            raise AssertionError("changed complete current context SOURCE accepted: " + name)
    reject("environment-mapping-is-not-a-readonly-request",
           lambda: guard.current_public_context(root,supervised_context=dict(fields)),
           "closed complete context request source pin")
    for key in ("complete_files","complete_directories","controls","positive_controls","rejection_controls",
                "complete_original_supervisor_children","complete_original_validator_children",
                "complete_original_typed_record_refusals"):
        changed = copy.deepcopy(value)
        changed[key] = float(changed[key])
        reject("typed-count-refuses-same-value-float-" + key,
               lambda item=changed: guard.complete_context_source_value(item,config,fields),
               "exact complete stopped context SOURCE count")
    for name, path, replacement, error in (
        ("different-actual-run",("current_public_context","GITHUB_RUN_ID"),"0","readback identity"),
        ("different-source-input-path",("source_input","path"),"unbound-source-input.json","readback identity"),
        ("source-program-same-value-float",("source_program","bytes"),float(value["source_program"]["bytes"]),"readback identity"),
        ("reader-pid-cannot-replace-producer",("new_reader_PID_substituted_for_original_parent",),True,"never grants native"),
        ("source-does-not-grant-native",("native_qualification_granted",),True,"never grants native")):
        changed = copy.deepcopy(value)
        location = changed
        for part in path[:-1]:
            location = location[part]
        location[path[-1]] = replacement
        reject(name,lambda item=changed:guard.complete_context_source_value(item,config,fields),error)
    guard.need(len(rows) == 16 and sum(row["positive"] for row in rows) == 2
               and len({row["name"] for row in rows}) == 16,
               "all separate complete context SOURCE binding controls")
    return value, dict(schema="heptatorch.common-build.complete-context-source-controls.v1",
        status="PASS_COMPLETE_CONTEXT_SOURCE_BINDING_CONTROLS_ONLY",controls=rows,control_count=16,
        positive_count=2,rejection_count=14,actual_CPython=True,actual_file_IO=True,
        actual_native=False,actual_Torch=False,native_qualification_granted=False)


def complete_report_boundary_controls(output, guard):
    """Exercise complete byte reads on synthetic files, separately from numerical evidence."""
    directory = output / "complete-report-boundary"
    guard.need(not directory.exists() and not directory.is_symlink(),
               "fresh full-report boundary SOURCE fixtures")
    directory.mkdir()
    rows = []
    def positive(name, size):
        path = directory / (name + ".bin")
        raw = b"R" * size
        with path.open("xb") as stream:
            guard.need(stream.write(raw) == len(raw), "complete synthetic fixture write")
        body, fact = guard.read_entry_source_report(path)
        guard.need(body == raw and fact["identity"] == guard.identity(raw)
                   and guard.read_entry_source_report(path) == (body, fact),
                   "all complete fixture bytes and physical fields survive repeated reads")
        rows.append(dict(name=name, status="PASS", positive=True,
                         complete_file=fact, complete_bytes=size))
        return path
    def refused(name, action, message):
        try:
            action()
        except AssertionError as error:
            guard.need(message in str(error), "exact full-report boundary refusal")
            rows.append(dict(name=name, status="PASS", positive=False,
                             exception_type=type(error).__name__, complete_error=str(error)))
        else:
            raise AssertionError("full-report boundary accepted " + name)
    positive("small-complete-report", 37)
    observed = positive("observed-complete-report-above-old-limit", 1052768)
    refused("old-limit-refuses-observed-complete-report",
            lambda: guard.bounded(observed, 1 << 20),
            "whole file is inside its original bound")
    positive("exact-two-MiB-complete-report", 2 << 20)
    too_large = directory / "one-byte-over-limit.bin"
    payload = b"X" * ((2 << 20) + 1)
    with too_large.open("xb") as stream:
        guard.need(stream.write(payload) == len(payload), "complete over-limit fixture")
    refused("one-byte-over-limit-refused", lambda: guard.read_entry_source_report(too_large),
            "whole file is inside its original bound")
    alias = directory / "symbolic-link-report"
    alias.symlink_to(observed)
    try:
        refused("symbolic-link-report-refused", lambda: guard.read_entry_source_report(alias),
                "canonical complete regular file")
    finally:
        alias.unlink()
    guard.need([row["name"] for row in rows] == guard.ENTRY_SOURCE_REPORT_CONTROL_NAMES
               and len(rows) == 6 and sum(row["positive"] for row in rows) == 3,
               "all six full-report boundary controls")
    return dict(schema="heptatorch.common-build.entry-report-boundary-controls.v1",
                status="PASS_COMPLETE_ENTRY_REPORT_BOUNDARY_SOURCE_ONLY",
                maximum_bytes=guard.ENTRY_SOURCE_REPORT_LIMIT,
                original_reader_maximum_bytes=1 << 20, original_observed_bytes=1052768,
                controls=rows, control_count=6, positive_count=3, rejection_count=3,
                actual_CPython=True, actual_file_IO=True, synthetic_byte_fixtures_only=True,
                actual_native=False, actual_Torch=False, native_qualification_granted=False)


def run(root, fixture_raw, fixture, output, guard):
    need = guard.need
    config_raw, unused = guard.exact(root, guard.FIXED_INPUT)
    config = guard.decode(config_raw)
    need(guard.decode(fixture_raw) == fixture and fixture["dependencies"]["current_build_source_gate"] == GUARD,
         "complete current fixture and actual guard")
    own_pin = fixture["dependencies"]["current_build_source_controls"]
    need(guard.exact(root, own_pin)[0] == Path(__file__).read_bytes(), "entire actual SOURCE controls")
    rows = guard.declared(config, fixture, fixture_raw)
    workflow = root / config["workflow_path"]
    workflow_raw, workflow_fact = guard.bounded(workflow, 1 << 20)
    all_embedded, all_heredocs, embedded = complete_workflow_python(workflow, workflow_raw, guard)
    need(embedded == EMBEDDED and len(embedded) == 4
         and guard.bounded(workflow,1 << 20) == (workflow_raw,workflow_fact),
         "all four actual complete embedded bodies remain exact original source")
    facts, compiled = [], []
    for path in sorted(rows):
        raw, fact = guard.exact(root, rows[path])
        facts.append(dict(pin=rows[path], fact=fact))
        if path.endswith(".py"):
            compile(raw, path, "exec", dont_inherit=True, optimize=0)
            compiled.append(rows[path])
    results = []
    def pass_case(name, detail=None):
        results.append(dict(name=name, status="PASS", detail=detail))
    def reject(name, action, contains):
        try:
            action()
        except (AssertionError, ValueError, TypeError, KeyError) as error:
            need(contains in str(error), "specific refusal " + name)
            results.append(dict(name=name, status="PASS", expected_refusal=True,
                               exception_type=type(error).__name__, complete_error=str(error)))
        else:
            raise AssertionError("changed current build admission accepted: " + name)
    pass_case("all-four-actual-complete-workflow-embedded-programs-compiled", embedded)
    pass_case("all-current-fixed-inputs-whole-three-identities", len(rows))
    pass_case("all-current-and-original-Python-fully-compiled", len(compiled))
    need(len(config["baseline"]["complete_compiled_sources23"]) == 23
         and all(pin in compiled for pin in config["baseline"]["complete_compiled_sources23"]),
         "all23 original baseline Python sources compiled including full1242869-byte lineage")
    pass_case("all23-original-baseline-Python-whole-compiled", 23)
    env = dict(GITHUB_ACTIONS="true", GITHUB_REPOSITORY=config["repository"], GITHUB_REF=config["branch"],
               GITHUB_WORKFLOW=config["workflow_name"], GITHUB_JOB=config["job"],
               GITHUB_SHA="a"*40, GITHUB_RUN_ID="1", GITHUB_RUN_ATTEMPT="1")
    ctx = guard.pure_context(env, config)
    pass_case("exact-current-job-context-predicate")
    for key in ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW", "GITHUB_JOB",
                "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
        changed = dict(env)
        changed[key] = "invalid"
        reject("current-context-rejects-" + key, lambda value=changed: guard.pure_context(value, config),
               "context")
    pin = dict(config["current_source"]["pipeline_input"])
    guard.strict_pin(pin)
    pass_case("exact-four-field-source-pin")
    variants = [
        ("unknown-field", dict(pin, role="unbound"), "descriptor"),
        ("parent-path", dict(pin, path="../outside.json"), "path"),
        ("absolute-path", dict(pin, path="/outside.json"), "path"),
        ("bool-byte-count", dict(pin, bytes=True), "descriptor"),
        ("bad-Git-sha", dict(pin, blob_sha="z"*40), "descriptor"),
        ("bad-SHA256", dict(pin, sha256="0"*63), "descriptor")]
    for name, value, label in variants:
        reject("source-pin-rejects-" + name, lambda value=value: guard.strict_pin(value), label)
    for key, bad in (("blob_sha", "0"*40), ("bytes", pin["bytes"]+1), ("sha256", "0"*64)):
        changed = dict(pin)
        changed[key] = bad
        reject("complete-real-source-rejects-changed-" + key,
               lambda value=changed: guard.exact(root, value), "three identities")
    for name, data, label in (
            ("duplicate", b'{"x":1,"x":2}', "duplicate"),
            ("nonfinite", b'{"x":NaN}', "non-finite"),
            ("truncated", b'{"x":', "Expecting")):
        reject("strict-original-JSON-rejects-" + name, lambda raw=data: guard.decode(raw), label)
    need(guard.decode(b'{"n":1798067724189788123}')["n"] == 1798067724189788123,
         "all original nanosecond integers remain exact Python integers")
    pass_case("original-large-integer-lexeme-value-preserved")
    chunks = [b"complete ", b"raw body\n"]
    part_pins = [dict(path="parts/"+str(i), **guard.identity(raw)) for i,raw in enumerate(chunks)]
    parts = [dict(ordinal=i, offset=sum(len(x) for x in chunks[:i]), pin=part_pins[i]) for i in range(2)]
    def part_bound(p):
        need(p in part_pins, "specific fixed part identity")
        return chunks[part_pins.index(p)]
    expected = guard.identity(b"".join(chunks))
    need(guard.complete_parts(parts, part_bound, expected, "offset", 2) == b"".join(chunks),
         "exact complete original part assembler")
    pass_case("whole-parts-positive")
    for name, change, label in (
            ("order", list(reversed(parts)), "ordinal"),
            ("missing", parts[:1], "ordered"),
            ("offset", [parts[0], dict(parts[1], offset=0)], "offset")):
        reject("whole-parts-rejects-" + name,
               lambda value=change: guard.complete_parts(value, part_bound, expected, "offset", 2), label)
    wrong = dict(expected, sha256="0"*64)
    reject("whole-parts-rejects-aggregate-identity",
           lambda: guard.complete_parts(parts, part_bound, wrong, "offset", 2), "whole identities")
    current_dir = output / "model-current-source"
    inventory_model = make_source_inventory_fixture(root, current_dir, guard)
    model_ctx = dict(ctx, source_directory=str(current_dir))
    members = dict(common="controls/source-report.json", logical="logical-controls/source-report.json",
                   tracked="logical-controls/tracked-owner-source/source-report.json",
                   readmission="controls/complete-source-readmission.json")
    model_files = inventory_model["regular_files"]
    model_file_map = {row["relative"]: row["fact"] for row in model_files}
    model = dict(schema="heptatorch.tracked-common.current-build-source-authorization.v1",
        status=guard.AUTH_STATUS, context=model_ctx, admission_input=guard.FIXED_INPUT,
        fixture=guard.identity(fixture_raw), source_prerequisite_met=True, build_tools_permission_only=True,
        native_application_executed=False, native_qualification_granted=False,
        numeric_qualification=False, full_PyTorch_qualification=False, primary_present=False,
        complete_retention_errors=[], complete_inputs_unchanged=True,
        fixed_inputs=[dict(pin=rows[path]) for path in sorted(rows)], fixed_count=len(rows),
        historical=dict(gate=config["complete_prior_actual_SOURCE_gate"], complete_checks=16894,
            targeted_refusals=30, archived_reports_used_as_same_job_results=False,
            reports=[dict(role=row["role"],identity=row["identity"],parts=row["expected_parts"])
                     for row in config["prior_report_expected"]],
            complete_review=config["prior_gate_expected"]["complete_semantic_review_identity"],
            numerical_qualification_granted=False),
        fresh=dict(complete_inputs=767,complete_Python=300,logical_inputs=679,tracked_inputs=144,
            readmission_inputs=426,independently_recomputed_readmission=True,
            current_native_application_admitted=False,current_Runtime_and_qualifier_remain_HELD=True,
            reports={role:model_file_map[relative]["identity"] for role,relative in members.items()},
            files=model_files,typed_output_inventory=inventory_model))
    guard.authorization_value(model, config, fixture_raw, model_ctx, rows)
    pass_case("complete-authorization-structure-positive-with-explicit-model")
    for key, bad in (("status","FAIL"),("context",{}),("source_prerequisite_met",False),
                     ("build_tools_permission_only",False),("native_application_executed",True),
                     ("native_qualification_granted",True),("numeric_qualification",True),
                     ("full_PyTorch_qualification",True),("primary_present",True),
                     ("complete_retention_errors",[dict(error="retention")]),("fixture",{})):
        changed = copy.deepcopy(model)
        changed[key] = bad
        reject("authorization-rejects-" + key,
               lambda value=changed: guard.authorization_value(value, config, fixture_raw, model_ctx, rows),
               "authorization")
    for key, bad in (("complete_inputs",766),("complete_Python",299),("logical_inputs",678),
                     ("tracked_inputs",143),("readmission_inputs",425),
                     ("independently_recomputed_readmission",False),
                     ("current_native_application_admitted",True),
                     ("current_Runtime_and_qualifier_remain_HELD",False)):
        changed = copy.deepcopy(model)
        changed["fresh"][key] = bad
        reject("fresh-authorization-rejects-" + key,
               lambda value=changed: guard.authorization_value(value, config, fixture_raw, model_ctx, rows),
               "fresh source authorization")
    changed = copy.deepcopy(model)
    changed["historical"]["archived_reports_used_as_same_job_results"] = True
    reject("archive-cannot-substitute-for-same-job-SOURCE",
           lambda: guard.authorization_value(changed, config, fixture_raw, model_ctx, rows), "distinct")
    changed_pin = copy.deepcopy(model)
    changed_pin["fixed_inputs"].pop()
    reject("authorization-rejects-missing-current-fixed-file",
           lambda: guard.authorization_value(changed_pin, config, fixture_raw, model_ctx, rows), "exact current")
    changed_path = copy.deepcopy(model)
    changed_path["fresh"]["files"][0]["relative"] = "../outside.json"
    reject("authorization-rejects-current-output-path-escape",
           lambda: guard.authorization_value(changed_path, config, fixture_raw, model_ctx, rows), "output path")
    changed_role = copy.deepcopy(model)
    changed_role["fresh"]["reports"]["common"] = dict(expected, sha256="0"*64)
    reject("authorization-rejects-current-report-role-identity",
           lambda: guard.authorization_value(changed_role, config, fixture_raw, model_ctx, rows), "report identities")
    build_pin = fixture["programs"]["build"]
    build = guard.module_from_raw(guard.exact(root, build_pin)[0], root/build_pin["path"], "common_build_unarmed_controls")
    class Untouched:
        def __getattribute__(self, name):
            raise AssertionError("unarmed build touched an argument before authorization")
    untouched = Untouched()
    need(build.BUILD_AUTHORIZATION is None, "new build starts without authority")
    reject("unarmed-native-helper-before-files-or-process",
           lambda: build.native(untouched,untouched,untouched,untouched,untouched,untouched),
           "SOURCE authorization required")
    reject("unarmed-candidate-admission-before-source-files",
           lambda: build.admit_candidate(untouched,untouched,untouched,untouched,untouched,untouched),
           "SOURCE authorization required")
    for value in ({}, dict(status=guard.AUTH_STATUS), dict(status=guard.AUTH_STATUS,
                  same_job_SOURCE_rechecked=False, build_tools_permission_only=True),
                  dict(status=guard.AUTH_STATUS,same_job_SOURCE_rechecked=True,
                       build_tools_permission_only=True,native_application_executed=True)):
        build.BUILD_AUTHORIZATION = value
        reject("incomplete-build-authorization-" + str(len(results)), build.require_build_authorization,
               "SOURCE authorization required")
    build.BUILD_AUTHORIZATION = None
    disposable = output/"physical-control.bin"
    disposable.write_bytes(b"first complete body")
    unused, before = guard.physical(disposable)
    disposable.write_bytes(b"second complete body")
    unused, after = guard.physical(disposable)
    need(before != after and before["identity"] != after["identity"], "whole changed physical file cannot be its original receipt")
    pass_case("changed-whole-physical-file-receipt")
    alias = output/"physical-alias.bin"
    alias.symlink_to(disposable.name)
    reject("physical-reader-rejects-alias", lambda: guard.physical(alias), "canonical")
    for row in facts:
        need(guard.exact(root,row["pin"])[1] == row["fact"], "all whole SOURCE control inputs unchanged")
    need(len(results) == 64 and len({row["name"] for row in results}) == len(results),
         "all distinct current build SOURCE controls retained")
    report_boundary = complete_report_boundary_controls(output, guard)
    typed_controls = typed_inventory_controls(root, output, guard)
    source = Path(os.environ["HIA_COMMON_SOURCE_DIR"])
    need(output == source / "native-entry-source", "exact current common entry SOURCE directory")
    context_readback, context_controls = current_context_binding_controls(root, source, config, guard)
    context_readback_fact = guard.save(source / config["current_supervised_context"]["entry_readback_relative"],
                                      context_readback)
    return dict(schema="heptatorch.tracked-common.native-entry-source.v1",status=guard.CONTROL_STATUS,
        fixture=guard.identity(fixture_raw),admission_input=guard.FIXED_INPUT,
        complete_fixed_inputs=facts,complete_compiled_Python=compiled,
        complete_fixed_count=len(rows),complete_Python_count=len(compiled),
        whole_current_workflow=workflow_fact,complete_current_embedded_count=len(all_embedded),
        complete_current_embedded=all_embedded,complete_current_heredocs=all_heredocs,
        complete_original_embedded_count=4,complete_original_embedded=embedded,
        complete_supervised_context_source_readback=context_readback_fact,
        complete_context_source_controls=context_controls,
        controls=results,control_count=len(results),all_controls_passed=True,
        complete_report_boundary_controls=report_boundary,
        typed_inventory_controls=typed_controls, original64_controls_unchanged_in_population=True,
        actual_CPython=True,actual_file_IO=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        full_PyTorch_qualification=False,native_qualification_granted=False,
        old_HELD_source_files_changed=False,complete_inputs_unchanged=True,
        native_processes_started=0,entry_argument_accesses_before_refusal=0)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--fixture-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    root=Path.cwd().resolve(strict=True)
    guard=load_guard(root)
    guard.need(__debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
               and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
               "isolated CPython3.12 SOURCE execution")
    output=args.output.absolute()
    guard.need(output.parent.resolve(strict=True)==output.parent and not output.exists()
               and not output.is_symlink(),"fresh complete SOURCE-control output")
    output.mkdir()
    report=dict(schema="heptatorch.tracked-common.native-entry-source.v1",status="FAIL",
                actual_CPython=True,actual_native=False,actual_HIA_compiler=False,actual_Torch=False)
    primary=None
    try:
        raw,unused=guard.bounded(root/PREFIX/"fixture-input.json",1<<20)
        guard.need(guard.identity(raw)["sha256"]==args.fixture_sha256,"whole caller current fixture")
        report=run(root,raw,guard.decode(raw),output,guard)
    except BaseException as error:
        primary=error
        report["complete_primary"]=guard.error_record(error)
        raise
    finally:
        try:
            fact=guard.save(output/"report.json",report)
        except BaseException as secondary:
            if primary is not None:
                primary.add_note("whole current entry SOURCE report retention failed: "+repr(secondary))
                raise primary from secondary
            raise
    print(json.dumps(dict(status=report["status"],controls=report["control_count"],
                          complete_report=fact,actual_native=False),sort_keys=True))


if __name__=="__main__":
    main()
