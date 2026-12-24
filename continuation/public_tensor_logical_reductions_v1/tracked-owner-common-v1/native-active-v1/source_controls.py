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
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/"
GUARD = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/require_build_source.py","blob_sha":"4931c55bc3546f2ad94303abfbf5fe8a387167c1","bytes":37891,"sha256":"d08eee55a6a3e991df9574c2ddbc5ad52036f47811fa7be9b669d1300621fa46"}''')
EMBEDDED = json.loads(r'''[{"blob_sha":"48ed5baefaea7320bbd446d9c025c1c9c752bfcf","bytes":3782,"sha256":"c7f5f748df860ba18ccf83ae46bab69e599fe6ff9281daa8f702319526249789"},{"blob_sha":"79aea4fd240b5ff76c17bcef3e56d0f68686bf80","bytes":2235,"sha256":"04043468b81da34ca9886e5d2bfe2ca740b7f6cb03ce08de9a4da55560109cba"},{"blob_sha":"2bff7972b7471f7110a629fa0d0c7908038dc82d","bytes":905,"sha256":"4da83d3cfca498f16d0f45f8fe15f2285e56dd9dde9d9e7e609b997b1b534d76"},{"blob_sha":"e186267d9ed27d43f4a4232840c7065fd71f4637","bytes":9708,"sha256":"01ce9abdcb42c30eb07cff976fbb1a0dc56fe9fe3553da21c7acf68002cf777c"}]''')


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


def run(root, fixture_raw, fixture, output, guard):
    need = guard.need
    config_raw, unused = guard.exact(root, guard.FIXED_INPUT)
    config = guard.decode(config_raw)
    need(guard.decode(fixture_raw) == fixture and fixture["dependencies"]["current_build_source_gate"] == GUARD,
         "complete current fixture and actual guard")
    own_pin = fixture["dependencies"]["current_build_source_controls"]
    need(guard.exact(root, own_pin)[0] == Path(__file__).read_bytes(), "entire actual SOURCE controls")
    rows = guard.declared(config, fixture, fixture_raw)
    workflow = root / ".github/workflows/hia-public-logical-tracked-common-native-build.yml"
    workflow_raw, workflow_fact = guard.bounded(workflow, 1 << 20)
    lines = workflow_raw.decode("utf-8").splitlines(keepends=True)
    header = "          " + "python3.12 -I -S -B - <<'PY'\n"
    trailer = "          " + "PY\n"
    embedded, index = [], 0
    while index < len(lines):
        if lines[index] != header:
            index += 1
            continue
        index += 1
        body = []
        while index < len(lines) and lines[index] != trailer:
            need(lines[index].startswith("          "), "complete actual YAML heredoc indentation")
            body.append(lines[index][10:])
            index += 1
        need(index < len(lines) and lines[index] == trailer, "complete actual YAML heredoc end")
        source = "".join(body)
        compile(source, str(workflow) + ":embedded:" + str(len(embedded)), "exec", dont_inherit=True, optimize=0)
        embedded.append(guard.identity(source.encode("utf-8")))
        index += 1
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
    model_ctx = dict(ctx, source_directory=str(current_dir))
    members = dict(common="controls/source-report.json", logical="logical-controls/source-report.json",
                   tracked="logical-controls/tracked-owner-source/source-report.json",
                   readmission="controls/complete-source-readmission.json")
    model_files = [dict(relative=relative, fact=dict(path=str(current_dir / relative), identity=expected))
                   for relative in members.values()]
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
            reports={role:expected for role in members},files=model_files))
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
    return dict(schema="heptatorch.tracked-common.native-entry-source.v1",status=guard.CONTROL_STATUS,
        fixture=guard.identity(fixture_raw),admission_input=guard.FIXED_INPUT,
        complete_fixed_inputs=facts,complete_compiled_Python=compiled,
        complete_fixed_count=len(rows),complete_Python_count=len(compiled),
        whole_current_workflow=workflow_fact,complete_current_embedded_count=4,complete_current_embedded=embedded,
        controls=results,control_count=len(results),all_controls_passed=True,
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
