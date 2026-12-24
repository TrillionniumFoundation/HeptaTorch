#!/usr/bin/env python3
"""Apply the original whole Tensor truth repair to an isolated next-stage client14.

SOURCE protocol fixtures only: this entry starts neither HIA nor Torch.
The frozen four-family matrix and its admission protocol remain separate.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/client14_family_identity_v1/truth/"
COMMON = {"path": "continuation/client14_canonical_import_v1/apply_client.py",
          "blob_sha": "8632f679fc6c1bf076ee46461991a76bec541e80", "bytes": 14981,
          "sha256": "175fda69ee0afb80d6c7cefaec13e56edff5e96690ce7fe3851b08327598a311"}


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete truth successor input path")
    raw = path.read_bytes()
    if len(raw) > (1 << 20) or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound complete truth successor input")
    file = root / COMMON["path"]
    body = file.read_bytes()
    expected = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                    blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if any(type(expected[key]) is not type(COMMON[key]) or expected[key] != COMMON[key] for key in expected):
        raise ValueError("whole fixed original custody utility")
    A = types.ModuleType("expanded_truth_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir() and Path.cwd() == root,
           "actual canonical repository cwd")
    custody.read(file, COMMON, 1 << 20)
    value = A.decode(custody.read(path, limit=1 << 20))
    A.need(A.same(A.decode(raw), value) and A.identity(raw)["sha256"] == digest
           and value["schema"] == "heptatorch.i64-expanded-truth-client.input.v1"
           and A.same(value["common"], COMMON), "whole strict caller-bound truth input")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed actual source entry")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value


def read_json(A, custody, root, pin):
    return A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))


def load_fixed(A, custody, root, pin, tag):
    path = A.relative(root, pin["path"])
    return A.load_module(custody.read(path, pin, 1 << 20), path, tag)


def compile_inputs(A, custody, root, I):
    files = I["files"]
    A.need(type(files) is list and files and all(type(row) is dict for row in files),
           "complete fixed runtime source registry")
    paths = [row["path"] for row in files]
    A.need(paths == sorted(set(paths)), "unique ordered complete input paths")
    total, compiled = 0, []
    for pin in files:
        A.need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}
               and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 1 << 20,
               "one typed whole source pin")
        raw = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        total += len(raw)
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    A.need(len(files) == I["complete_input_files"] and len(compiled) == I["complete_python_files"]
           and total == I["full_file_bytes"], "exact whole runtime and compilation census")
    return dict(complete_files=files, compiled_python=compiled, full_file_bytes=total)


def apply_whole_method(A, custody, root, I, before14):
    D = read_json(A, custody, root, I["delta"])
    original = read_json(A, custody, root, I["truth_derivation"])
    original_input = read_json(A, custody, root, I["truth_input"])
    A.need(D["schema"] == "heptatorch.i64-expanded-truth-client.complete-method-transplant.v1"
           and D["target"] == "heptatorch/_tensor.py" and D["literal_occurrences"] == 1
           and A.same(D["metadata_input"], I["metadata_input"])
           and A.same(D["original_truth_input"], I["truth_input"])
           and A.same(D["original_truth_derivation"], I["truth_derivation"])
           and A.same(D["source_before"], I["current_client"]["heptatorch/_tensor.py"])
           and A.same(D["candidate"], I["candidate"])
           and A.same(D["original_truth_source_report"], I["historical_truth_SOURCE"]),
           "exact current stage and complete original truth repair bindings")
    old, new = original["before_method"].encode(), original["after_method"].encode()
    A.need(D["before_method"].encode() == old and D["after_method"].encode() == new,
           "whole original truth method copied without any semantic edit")
    original_before = custody.read(A.relative(root, original_input["baseline_tensor"]["path"]),
                                   original_input["baseline_tensor"], 1 << 20)
    original_after_pin = original_input["client"]["_tensor.py"]
    original_after = custody.read(A.relative(root, original_after_pin["path"]), original_after_pin, 1 << 20)
    A.need(original_before.count(old) == original_after.count(new) == 1
           and original_before.replace(old, new, 1) == original_after
           and original_after.replace(new, old, 1) == original_before,
           "entire historical original truth forward and inverse")
    A.need(type(before14) is dict and len(before14) == 14
           and set(before14) == set(I["current_client"]) == set(D["before"]) == set(D["after"]),
           "complete current fourteen-module baseline")
    for name, raw in before14.items():
        A.need(type(raw) is bytes and A.same(A.identity(raw), D["before"][name])
               and custody.read(A.relative(root, I["current_client"][name]["path"]),
                                I["current_client"][name], 1 << 20) == raw,
               "complete frozen current client source carrier " + name)
    target = D["target"]
    A.need(before14[target].count(old) == 1, "one complete current old truth method")
    after14 = dict(before14)
    after14[target] = before14[target].replace(old, new, 1)
    A.need(after14[target].count(new) == 1
           and after14[target].replace(new, old, 1) == before14[target],
           "entire current Tensor inverse and no other byte changes")
    A.need([name for name in before14 if before14[name] != after14[name]] == [target]
           and A.same({name: A.identity(raw) for name, raw in after14.items()}, D["after"])
           and custody.read(A.relative(root, I["candidate"]["path"]), I["candidate"], 1 << 20)
               == after14[target], "one changed file and thirteen wholly identical files")
    for name, raw in after14.items():
        compile(raw, name, "exec", dont_inherit=True, optimize=0)
    return after14, D


def suite_derivation(A, custody, root, I):
    D = read_json(A, custody, root, I["suite_derivation"])
    old = custody.read(A.relative(root, I["original_truth_suite"]["path"]),
                       I["original_truth_suite"], 1 << 20)
    new = custody.read(A.relative(root, I["current_truth_suite"]["path"]),
                       I["current_truth_suite"], 1 << 20)
    A.need(D["schema"] == "heptatorch.i64-expanded-truth-client.complete-SOURCE-suite-derivation.v1"
           and A.same(D["before"], I["original_truth_suite"])
           and A.same(D["after"], I["current_truth_suite"])
           and D["groups"] == len(D["literals"]) == 3
           and D["SOURCE_fixture_only"] is True, "exact SOURCE-only current protocol adapter")
    current = old
    for edit in D["literals"]:
        a, b = edit["before"].encode(), edit["after"].encode()
        A.need(edit["count"] == 1 and a and b and current.count(a) == 1,
               "one complete original SOURCE-only adapter span")
        current = current.replace(a, b, 1)
    A.need(current == new, "entire current SOURCE suite forward bytes")
    for edit in reversed(D["literals"]):
        a, b = edit["before"].encode(), edit["after"].encode()
        A.need(current.count(b) == 1, "one complete SOURCE-only inverse span")
        current = current.replace(b, a, 1)
    A.need(current == old, "entire original suite inverse without changed cases or expectations")
    def definitions(raw):
        tree = ast.parse(raw)
        result = {}
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                result[node.name] = ast.dump(node, include_attributes=False)
            elif isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, ast.FunctionDef):
                        result[node.name + "." + child.name] = ast.dump(child, include_attributes=False)
        return result
    before, after = definitions(old), definitions(new)
    A.need(set(before) == set(after)
           and [name for name in before if before[name] != after[name]] == [
               "LiteralProtocolFixture.command", "source_cases"],
           "only the SOURCE transport fixture and precise call sequence change")
    return D


def semantic_projection(value):
    return dict(
        cases=[dict(id=row["id"],
                    operations=[dict(operation=op["operation"], result=op["result"])
                                for op in row["operations"]],
                    old_method=row["old_method"], item_behavior=row["item_behavior"],
                    status=row["status"]) for row in value["cases"]],
        negative_protocol_controls=[dict(mode=row["mode"], result=row["result"])
                                    for row in value["negative_protocol_controls"]],
        cases_passed=value["cases_passed"], truth_operations_passed=value["truth_operations_passed"],
        original_mismatches_reproduced=value["original_mismatches_reproduced"],
        derivation=value["derivation"], protocol_fixture_only=value["protocol_fixture_only"],
        native_execution_performed=value["native_execution_performed"])


def run_truth_cases(A, custody, root, I, parent, after14):
    original_input = read_json(A, custody, root, I["truth_input"])
    A.need(A.same(original_input["programs"]["common"], I["truth_common"])
           and A.same(original_input["programs"]["suite"], I["original_truth_suite"])
           and A.same(original_input["derivation"], I["truth_derivation"]),
           "complete original truth input and fixed programs")
    historical = read_json(A, custody, root, I["historical_truth_SOURCE"])
    A.need(historical["schema"] == "heptatorch.tensor-truth-value.source-report.v1"
           and historical["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY"
           and historical["cases_passed"] == 79 and historical["truth_operations_passed"] == 395
           and historical["original_mismatches_reproduced"] == 24
           and len(historical["negative_protocol_controls"]) == 4
           and historical["primary"] is None and historical["retention"] == []
           and historical["native_execution_performed"] is False
           and historical["protocol_fixture_only"] is True
           and historical["full_PyTorch_qualification"] is False
           and A.same(historical["input"]["identity"],
                      {key: I["truth_input"][key] for key in ("blob_sha", "bytes", "sha256")}),
           "complete original actual SOURCE evidence and its exact input; no qualification transfer")
    actual_python = historical["actual_python"]
    A.need(actual_python["implementation"] == "cpython"
           and actual_python["isolated"] == actual_python["no_site"] == 1
           and actual_python["dont_write_bytecode"] is True,
           "original actual isolated interpreter evidence")
    names = ("truth_common", "expanded_truth_original_suite", "expanded_truth_current_suite")
    A.need(all(name not in sys.modules for name in names), "fresh complete truth helper namespaces")
    C = load_fixed(A, custody, root, I["truth_common"], names[0])
    sys.modules[names[0]] = C
    old_state = None
    try:
        fixed_root, checked, own = C.load_inputs(
            root, root / I["truth_input"]["path"], I["truth_input"]["sha256"])
        A.need(fixed_root == root and A.same(checked, original_input),
               "original exact input registry actually reloaded")
        old_suite = C.load_module(names[1], root / I["original_truth_suite"]["path"],
                                  I["original_truth_suite"])
        package, name, old_path = C.load_package(root, original_input)
        old_state = (name, old_path)
        original_result = old_suite.source_cases(root, original_input, package)
        C.unload_package(*old_state)
        old_state = None
        A.need(A.same(original_result, {key: historical[key] for key in original_result}),
               "complete reexecuted original truth observations equal the original actual SOURCE report")
        current_suite = C.load_module(names[2], root / I["current_truth_suite"]["path"],
                                      I["current_truth_suite"])
        suite_inputs = dict(cases=original_input["cases"], derivation=I["delta"],
                            baseline_tensor=I["current_client"]["heptatorch/_tensor.py"],
                            client={"_tensor.py": I["candidate"]})
        with parent.import_client(after14, "/source-only-expanded-truth-client14",
                                  "expanded_current_truth_client") as current:
            current_result = current_suite.source_cases(root, suite_inputs, current)
        A.need(current_result["cases_passed"] == 79
               and current_result["truth_operations_passed"] == 395
               and current_result["original_mismatches_reproduced"] == 24
               and len(current_result["negative_protocol_controls"]) == 4
               and current_result["native_execution_performed"] is False
               and current_result["protocol_fixture_only"] is True,
               "complete actual new-client truth population")
        A.need(A.same(semantic_projection(current_result), semantic_projection(original_result)),
               "all79 original semantic expectations,395operations,24oldmismatches and4refusals unchanged")
        C.stable()
        for path, fact in C.WATCH.items():
            custody.read(Path(path), fact["identity"], 1 << 20)
        result = dict(
            schema="heptatorch.i64-expanded-truth-client.truth-controls.v1",
            status="PASS_COMPLETE_NEW_CLIENT_TRUTH_SOURCE_ONLY",
            original_input=I["truth_input"], original_actual_SOURCE=I["historical_truth_SOURCE"],
            original_actual_evidence_used_only_as_ancestry=True,
            original_suite=I["original_truth_suite"], current_suite=I["current_truth_suite"],
            exact_original_cases=original_input["cases"], complete_original_reexecution=original_result,
            complete_current_reexecution=current_result,
            complete_semantic_observations_equal=True,
            changed_protocol_calls_preserved_in_each_complete_observation=True,
            complete_truth_input_custody=A.decode(A.encode(C.WATCH)),
            actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
            full_PyTorch_qualification=False)
    finally:
        try:
            if old_state is not None:
                C.unload_package(*old_state)
        finally:
            for name in reversed(names):
                sys.modules.pop(name, None)
    A.need(all(name not in sys.modules for name in names), "complete truth helper cleanup")
    result["complete_helper_namespace_cleanup"] = True
    return result


def reexecute_existing_source(A, custody, root, I, before_source, after14):
    metadata_input = read_json(A, custody, root, I["metadata_input"])
    expanded_input = read_json(A, custody, root, metadata_input["parent_input"])
    parent = load_fixed(A, custody, root, expanded_input["parent_controls"],
                        "truth_complete_existing_public_controls")
    inputs = {name: read_json(A, custody, root, pin)
              for name, pin in expanded_input["families"].items()}
    scalar = load_fixed(A, custody, root, inputs["scalar"]["controls"], "truth_scalar_controls")
    pairs = load_fixed(A, custody, root, inputs["scalar"]["tensor_controls"], "truth_pair_controls")
    unary = load_fixed(A, custody, root, inputs["unary"]["controls"], "truth_unary_controls")
    comparison = load_fixed(A, custody, root, inputs["comparison"]["controls"], "truth_comparison_controls")
    metadata = load_fixed(A, custody, root, metadata_input["controls"], "truth_metadata_controls")
    merged = dict(
        legacy_binary=parent.exercise_routes(after14, "truth_final_eight"),
        tensor_pairs=pairs.exercise(parent, after14, "truth_final_pair95", repaired=True),
        scalar=scalar.exercise(parent, after14, "truth_final_scalar302", enabled=True),
        unary=unary.exercise(parent, after14, "truth_final_unary361", candidate=True),
        comparison=comparison.exercise(parent, after14, "truth_final_comparison469"))
    meta = metadata.exercise(parent, after14, "truth_final_metadata214", repaired=True)
    A.need(A.same(merged, before_source["merged_controls"])
           and A.same(meta, before_source["metadata_repair"]["candidate"]),
           "every full original1837 observation reexecuted on the truth successor and equal")
    population = dict(legacy_binary=merged["legacy_binary"]["all_controls"],
                      tensor_pairs=merged["tensor_pairs"]["controls"],
                      scalar=merged["scalar"]["controls"], unary=merged["unary"]["controls"],
                      comparison=merged["comparison"]["all_controls"], metadata=meta["controls"])
    A.need(population == dict(legacy_binary=396, tensor_pairs=95, scalar=302, unary=361,
                              comparison=469, metadata=214) and sum(population.values()) == 1837,
           "exact current complete six-domain SOURCE population")
    return parent, dict(
        schema="heptatorch.i64-expanded-truth-client.existing-source-regression.v1",
        status="PASS_COMPLETE_EXISTING1837_SOURCE_ON_TRUTH_SUCCESSOR",
        merged_controls=merged, complete_metadata_controls=meta, populations=population,
        total=1837, all_complete_observations_equal_predecessor=True,
        all1837_executed_on_current_truth_client=True,
        actual_HIA=False, actual_Torch=False, native_numeric_qualification=False)


def derive_truth_client(A, custody, repository, I, original14, *, progress=None):
    root = Path(repository).absolute()
    A.need(root.resolve(strict=True) == root and Path.cwd() == root,
           "actual complete SOURCE repository cwd")
    census = compile_inputs(A, custody, root, I)
    metadata_input = read_json(A, custody, root, I["metadata_input"])
    A.need(A.same(I["metadata_program"], metadata_input["program"])
           and A.same(I["common"], metadata_input["common"])
           and A.same(I["source_files"], metadata_input["source_files"]),
           "entire fixed predecessor source producer and original source carriers")
    metadata = load_fixed(A, custody, root, I["metadata_program"], "truth_metadata_predecessor")
    before14, before_source, expanded_base = metadata.derive_metadata_client(
        A, custody, root, metadata_input, original14)
    A.need(before_source["schema"] == "heptatorch.i64-expanded-public-client.source-controls.v1"
           and before_source["status"] == "PASS_COMPLETE_EXPANDED_I64_CLIENT_SOURCE_ONLY"
           and before_source["merged_control_total"] == 1623
           and before_source["metadata_source_controls"] == 214
           and before_source["final_source_observation_total"] == 1837,
           "current full SOURCE predecessor really reexecuted")
    if progress is not None:
        progress("predecessor-expanded-source", expanded_base)
        progress("predecessor-metadata-source", before_source)
    after14, delta = apply_whole_method(A, custody, root, I, before14)
    adapter = suite_derivation(A, custody, root, I)
    parent, existing = reexecute_existing_source(A, custody, root, I, before_source, after14)
    if progress is not None:
        progress("existing1837-on-truth-source", existing)
    truth = run_truth_cases(A, custody, root, I, parent, after14)
    if progress is not None:
        progress("truth-source", truth)
    custody.stable()
    source = dict(
        schema="heptatorch.i64-expanded-truth-client.source-controls.v1",
        status="PASS_COMPLETE_EXPANDED_TRUTH_CLIENT_SOURCE_ONLY",
        complete_before14=delta["before"], complete_after14=delta["after"],
        predecessor_input=I["metadata_input"], predecessor_program=I["metadata_program"],
        complete_method_derivation=I["delta"], exact_original_whole_truth_method=True,
        all_other_Tensor_bytes_identical=True, thirteen_whole_modules_identical=True,
        SOURCE_suite_derivation=I["suite_derivation"],
        changed_SOURCE_fixture_definitions=adapter["changed_definitions"],
        all_original_case_bytes_and_semantic_expectations_identical=True,
        complete_existing_SOURCE=existing, complete_truth_SOURCE=truth,
        complete_runtime_source_census=census,
        existing_SOURCE_observations=1837, truth_cases=79, truth_operations=395,
        old_method_mismatches_reproduced=24, truth_negative_controls=4,
        old_actual_SOURCE_is_ancestry_only=True, frozen_four_family_client_not_modified=True,
        qualification_for_old_four_family_admission=False,
        actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    A.need(A.same(A.decode(A.encode(source)), source), "entire JSON-native SOURCE result")
    return after14, source, before_source, expanded_base


def compact(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (sys.implementation.name == "cpython" and __debug__ and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode):
        raise ValueError("actual CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and root != output and root not in output.parents and output not in root.parents,
           "fresh complete SOURCE output outside the fixed checkout")
    output.mkdir(mode=0o700)
    report = dict(
        schema="heptatorch.i64-expanded-truth-client.actual-source.v1",
        status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        current_SOURCE_only=True, primary=None, retention=[],
        complete_completed_stages={})
    def preserve(name, value):
        A.need(name in ("predecessor-expanded-source", "predecessor-metadata-source",
                        "existing1837-on-truth-source", "truth-source")
               and name not in report["complete_completed_stages"], "one complete named SOURCE stage")
        raw = compact(value)
        A.need(len(raw) <= 32 << 20 and A.same(A.decode(raw), value),
               "complete bounded stage report without truncation")
        report["complete_completed_stages"][name] = A.put(output / (name + ".json"), raw)
    failure = None
    try:
        original14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                      for name, pin in I["source_files"].items()}
        after14, source, before_source, expanded_base = derive_truth_client(
            A, custody, root, I, original14, progress=preserve)
        pins = {name: A.put(A.relative(output / "client14", name), raw)
                for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14), "exact complete new client14 output")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in pins.items()}
        A.need(reread == after14, "every complete new module physically read back")
        report.update(status="PASS_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE_ONLY",
                      complete_controls=source, complete_client14=pins,
                      source_producer=I["program"],
                      source_input=dict(path=PREFIX + "input.json",
                                        **custody.files[str(root / PREFIX / "input.json")]["identity"]))
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE",
                      primary=dict(type=type(error).__name__, message=str(error),
                                   traceback=traceback.format_exc()))
    try:
        custody.stable()
        report["complete_input_custody"] = A.decode(A.encode(custody.files))
    except BaseException as error:
        if failure is None:
            failure = error
        report["retention"].append(dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc()))
        report["status"] = "FAIL_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE"
    raw = compact(report)
    A.need(len(raw) <= 64 << 20 and A.same(A.decode(raw), report),
           "entire final report bounded and never truncated")
    pin = A.put(output / "report.json", raw)
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
