#!/usr/bin/env python3
"""Counterexamples for the new identity boundary; frozen runtime predicates remain intact."""
import copy
import json
from pathlib import Path


def need(value, message):
    if not value:
        raise ValueError("actual-builder source controls: " + message)


def rejected(label, function, expected, results):
    try:
        function()
    except ValueError as error:
        need(expected in str(error), "the intended predicate must reject " + label + ": " + str(error))
        results.append(dict(label=label, exception="ValueError", reason=str(error), rejected=True))
    else:
        raise AssertionError("identity mutation survived: " + label)


def source_cases(project, derivation, rewrite, before, original, destination):
    """Twelve separate source/provenance changes, each bound to a concrete predicate."""
    results = []
    old_qualification = before["candidate/" + project.QUALIFICATION]
    old_f64 = before["candidate/" + project.F64_FIXTURE]
    old_builder = derivation["builder"]["before_complete_text"].encode()
    new_builder = derivation["builder"]["after_complete_text"].encode()
    q, stage = project.qualification(old_qualification, old_builder, new_builder, derivation, rewrite)
    f, fs = project.f64_fixture(old_f64, derivation, rewrite)
    positive = project.metadata(before, q, stage, f, fs, original, destination)

    rejected("changed_whole_reader_origin", lambda: project.qualification(old_qualification + b"\n",
        old_builder, new_builder, derivation, rewrite), "three actual fixed original modules", results)
    rejected("changed_whole_actual_builder", lambda: project.qualification(old_qualification,
        old_builder, new_builder + b"\n", derivation, rewrite), "three actual fixed original modules", results)
    bad = copy.deepcopy(derivation)
    bad["builder"]["edits"][1]["after"] += " "
    rejected("incorrect_complete_builder_inverse", lambda: project.qualification(old_qualification,
        old_builder, new_builder, bad, rewrite), "whole forward module", results)
    bad = copy.deepcopy(derivation)
    bad["qualification_stage"]["changed_definitions"].append("require")
    rejected("invented_reader_function_change", lambda: project.qualification(old_qualification,
        old_builder, new_builder, bad, rewrite), "whole original reader and all three exact edits", results)
    bad = copy.deepcopy(derivation)
    bad["f64_fixture_stage"]["changed_definitions"] = ["bind_shared_admission"]
    rejected("invented_F64_function_change", lambda: project.f64_fixture(old_f64, bad, rewrite),
        "all complete F64 functions", results)

    def changed_json(name, update):
        result = dict(before)
        value = json.loads(result[name])
        update(value)
        result[name] = project.encoded(value)
        return result

    def metadata_case(label, name, update, message):
        changed = changed_json(name, update)
        rejected(label, lambda: project.metadata(changed, q, stage, f, fs, original, destination), message, results)

    metadata_case("changed_actual_source_identity", "preparation.json",
        lambda x: x.__setitem__("source_sha256", "0" * 64), "actual complete206 predecessor")
    metadata_case("omitted_original_source", "preparation.json",
        lambda x: x["original_files_sha256"].pop(next(iter(x["original_files_sha256"]))), "all three exact original")
    metadata_case("stale_F64_shared_reader_dependency", "preparation.json",
        lambda x: x["derived_files_sha256"].__setitem__(project.F64_FIXTURE, "0" * 64), "all three exact original")
    metadata_case("invented_native_qualification", "preparation.json",
        lambda x: x.__setitem__("native_execution_performed", True), "source preparation has no inherited")
    metadata_case("changed_original_F64_denominator", "preparation.json",
        lambda x: x.__setitem__("additional_f64_cases", 1123), "numerical denominators")
    metadata_case("wrong_predeclared_actual_builder", project.CURRENT + "run-config.json",
        lambda x: x["component_admission_inputs"].__setitem__(project.BUILDER, project.OLD_BUILDER_SHA),
        "genuine original repository and already-declared actual builder")
    bad = changed_json("fixture-inputs.json", lambda x: x["files"].pop(next(iter(x["files"]))))
    base = json.loads(bad["preparation.json"])
    base["fixture_preparation_sha256"] = project.sha(bad["fixture-inputs.json"])
    bad["preparation.json"] = project.encoded(base)
    rejected("omitted_fixed_validation_file", lambda: project.metadata(bad, q, stage, f, fs, original, destination),
        "complete unchanged validation denominator", results)
    need(len(results) == 12 and all(row["rejected"] for row in results), "all twelve source counterexamples")
    return positive, results


def run(project, derivation, rewrite, before, replacements, reader, cold, bind, original, destination):
    positive, results = source_cases(project, derivation, rewrite, before, original, destination)
    need(positive == replacements, "the positive nine complete files are identical to the physical preparation")
    directory = Path(cold["directory"]).resolve()
    build_path = directory / "build.json"
    built = json.loads(bind(build_path, cold["build_sha256"]))
    producer = project.BUILDER
    need(producer in built["inputs"], "the actual report contains the actual complete producer")
    physical = []

    def control(label, change, message):
        altered = copy.deepcopy(built)
        change(altered)
        raw = project.encoded(altered)
        digest = project.sha(raw)

        def substituted(path, expected=None):
            if Path(path) == build_path:
                need(expected == digest, "counterexample report is itself completely pinned")
                return raw
            return bind(path, expected)

        rejected(label, lambda: reader.admit_build(directory, substituted, digest), message, physical)

    control("producer_input_absent", lambda x: x["inputs"].pop(producer), "build did not use the current builder")

    def old_basename(x):
        row = x["inputs"].pop(producer)
        x["inputs"][str(original / "candidate/tools/current_runtime/build.py")] = row

    control("old_basename_cannot_substitute_actual_path", old_basename, "build did not use the current builder")
    control("actual_producer_wrong_sha", lambda x: x["inputs"][producer].__setitem__("sha256", "0" * 64),
            "build did not use the current builder")
    control("actual_producer_wrong_bytes", lambda x: x["inputs"][producer].__setitem__("bytes", x["inputs"][producer]["bytes"] + 1),
            "build did not use the current builder")
    control("reused_objects_remain_forbidden", lambda x: x.__setitem__("objects_reused", True),
            "cold-build provenance or scope changed")

    def old_owner(x):
        rows = [row for row in x["units"] if row["name"] == "owners"]
        need(len(rows) == 1, "one complete owners unit")
        rows[0]["source_sha256"] = project.OLD_OWNER

    control("historical_owners_cannot_replace_actual_source", old_owner, "unit source or compiler result changed: owners")
    control("missing_original_compiler_EOF", lambda x: x["processes"][0].__setitem__("stdout_EOF", False),
            "incomplete native tool execution")
    control("changed_original_link_request_bytes", lambda x: x["processes"][-1].__setitem__("input_bytes", x["processes"][-1]["input_bytes"] + 1),
            "native linker input/output mismatch")
    need(len(physical) == 8 and all(row["rejected"] for row in physical), "all eight complete reader counterexamples")
    return dict(status="PASS_EXPLICIT_SOURCE_AND_ACTUAL_BUILD_READER_COUNTEREXAMPLES_ONLY",
                source_refusals=12, actual_report_reader_refusals=8, total_refusals=20,
                source_results=results, reader_results=physical, physical_builds_modified=False,
                counterexamples_are_in_memory_bound_report_values=True,
                compiler_executed=False, native_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False)
