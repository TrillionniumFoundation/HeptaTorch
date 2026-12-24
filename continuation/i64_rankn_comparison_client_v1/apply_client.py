#!/usr/bin/env python3
"""Add six exact public I64 comparison routes over the published complete client14."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/i64_rankn_comparison_client_v1/"


def bootstrap(repository, input_path, digest):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if path != root / PREFIX / "input.json":
        raise ValueError("fixed complete input path")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("caller-bound whole input SHA256")
    value = json.loads(raw)
    pin = value["common"]
    file = root / pin["path"]
    body = file.read_bytes()
    expected = dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest(),
                    blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest())
    if {key: pin[key] for key in expected} != expected:
        raise ValueError("whole original public utility identity")
    A = types.ModuleType("fixed_i64_rankn_original_utility")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current repository")
    custody.read(file, pin, 1 << 20)
    A.need(A.same(A.decode(custody.read(path)), value), "strict whole current input")
    A.need(value["schema"] == "heptatorch.i64-rankn-comparison-client.input.v1", "fixed input schema")
    A.need(Path(__file__).absolute() == root / value["program"]["path"], "fixed current program path")
    custody.read(Path(__file__).absolute(), value["program"], 1 << 20)
    return A, custody, root, value


def verify_existing_source_contract(A, custody, repository, pin):
    root = Path(repository).absolute()
    contract = A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))
    A.need(contract["schema"] == "heptatorch.i64-rankn-comparison-client.existing-source-contract.v1"
           and contract["target_source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
           and contract["same_target_and_reference_commit_claimed"] is False,
           "existing source evidence remains separate from actual native/Torch qualification")
    expected = [(name, action) for name, action in (("eq", 1), ("ne", 2), ("lt", 3),
                                                   ("le", 4), ("gt", 5), ("ge", 6))]
    A.need(contract["routes"] == [
        dict(name=name, opcode=153, version=1, action=action, input_dtype=2,
             output_dtype=1, output_width=1, method=name, operator="__" + name + "__")
        for name, action in expected], "exact existing native comparison action table")
    wholes = {}
    pins = [*contract["original_HIA_units"], contract["upstream_kernel"],
            contract["legacy_native_qualifier"], contract["legacy_reference_program"],
            contract["legacy_cases_program"]]
    for source_pin in pins:
        A.need(source_pin["path"] not in wholes, "unique whole original source evidence")
        wholes[source_pin["path"]] = custody.read(A.relative(root, source_pin["path"]),
                                                  source_pin, 1 << 20)
        if source_pin["path"].endswith(".py"):
            compile(wholes[source_pin["path"]], source_pin["path"], "exec", dont_inherit=True, optimize=0)
    facts = []
    A.need(len(contract["original_HIA_bodies"]) == len(contract["upstream_comparison_bodies"]) == 6,
           "six complete original HIA boundary bodies and six upstream comparison kernels")
    for record in [*contract["original_HIA_bodies"], *contract["upstream_comparison_bodies"]]:
        source_pin = record.get("source", contract["upstream_kernel"])
        raw, body, at = wholes[source_pin["path"]], record["body"].encode(), record["offset_bytes"]
        A.need(type(at) is int and at >= 0 and raw[at:at + len(body)] == body
               and raw.count(body) == 1 and A.same(A.identity(body), record["identity"]),
               "complete original comparison boundary source at its exact byte offset")
        facts.append(dict(name=record["name"], source=source_pin, offset_bytes=at,
                          identity=record["identity"]))
    return dict(status="PASS_COMPLETE_EXISTING_COMPARISON_SOURCE_BINDING_ONLY",
                original_sources=pins, complete_function_boundaries=facts,
                original_native_implementation_changed=False,
                target_source_commit=contract["target_source_commit"],
                legacy_reference_build_commit=contract["observed_legacy_reference_build_commit"],
                same_target_and_reference_commit_claimed=False,
                actual_native_qualification=False, actual_Torch_execution=False)


def derive_comparison_client(A, custody, repository, I, before14):
    """Return this exact comparison successor and its complete SOURCE controls."""
    root = Path(repository).absolute()
    delta = A.decode(custody.read(A.relative(root, I["delta"]["path"]), I["delta"], 1 << 20))
    baseline = A.decode(custody.read(A.relative(root, I["parent_input"]["path"]),
                                    I["parent_input"], 1 << 20))
    parent_delta = A.decode(custody.read(A.relative(root, baseline["delta"]["path"]),
                                        baseline["delta"], 1 << 20))
    expected_sources = dict(baseline["source_files"])
    expected_sources["heptatorch/_tensor.py"] = baseline["candidate_tensor"]
    A.need(A.same(expected_sources, I["source_files"])
           and A.same(parent_delta["after"], delta["before"]),
           "exact published rank-N arithmetic fourteen-file baseline")
    A.need(delta["schema"] == "heptatorch.i64-rankn-comparison-client.literal-delta.v1"
           and A.same(delta["parent_input"], I["parent_input"]),
           "fixed comparison complete literal delta and parent")
    A.need(type(before14) is dict and set(before14) == set(delta["before"]) == set(delta["after"])
           and len(before14) == 14, "complete fixed parent fourteen-file client")
    for name, raw in before14.items():
        A.need(type(raw) is bytes and A.same(A.identity(raw), delta["before"][name]),
               "whole original rank-N arithmetic client " + name)
    after14 = dict(before14)
    A.need(type(delta["routes"]) is list and len(delta["routes"]) == 4,
           "four complete current comparison insertion routes")
    for route in delta["routes"]:
        A.need(type(route) is dict and set(route) == {
            "file", "offset_bytes", "before", "after", "before_identity", "after_identity", "count"}
            and route["file"] in after14 and type(route["offset_bytes"]) is int
            and route["offset_bytes"] >= 0 and type(route["count"]) is int and route["count"] == 1
            and type(route["before"]) is str and type(route["after"]) is str,
            "exact typed insertion route")
        name, at = route["file"], route["offset_bytes"]
        old, new = route["before"].encode(), route["after"].encode()
        raw = after14[name]
        A.need(old and new and old != new and A.same(A.identity(raw), route["before_identity"])
               and raw.count(old) == 1 and raw[at:at + len(old)] == old,
               "whole original bytes and exact insertion offset")
        value = raw[:at] + new + raw[at + len(old):]
        A.need(value.count(new) == 1 and value.replace(new, old, 1) == raw
               and A.same(A.identity(value), route["after_identity"]),
               "whole forward and full original inverse bytes")
        after14[name] = value
    A.need(A.same({name: A.identity(raw) for name, raw in after14.items()}, delta["after"]),
           "all final client14 identities")
    changed = [name for name in before14 if before14[name] != after14[name]]
    A.need(changed == ["heptatorch/_tensor.py", "heptatorch/_functional_binary.py", "heptatorch/__init__.py"]
           and set(I["candidate_sources"]) == set(changed),
           "exact three changed files and eleven unchanged original files")
    for name, pin in I["candidate_sources"].items():
        A.need(custody.read(A.relative(root, pin["path"]), pin, 1 << 20) == after14[name],
               "entire current candidate source carrier " + name)
    pp, ap, cp = I["parent_controls"], I["arithmetic_controls"], I["controls"]
    parent = A.load_module(custody.read(A.relative(root, pp["path"]), pp, 1 << 20),
                          A.relative(root, pp["path"]), "fixed_i64_comparison_parent_controls")
    arithmetic = A.load_module(custody.read(A.relative(root, ap["path"]), ap, 1 << 20),
                              A.relative(root, ap["path"]), "fixed_i64_comparison_arithmetic_controls")
    controls = A.load_module(custody.read(A.relative(root, cp["path"]), cp, 1 << 20),
                            A.relative(root, cp["path"]), "fixed_i64_comparison_current_controls")
    existing_source = verify_existing_source_contract(A, custody, root, I["existing_source_contract"])
    source = controls.verify(parent, arithmetic, before14, after14, delta)
    source["complete_existing_source_contract"] = existing_source
    A.need(source["status"] == "PASS_COMPLETE_I64_COMPARISON_CLIENT_SOURCE_ONLY"
           and source["complete_original_eight_operation_SOURCE"]["all_controls"] == 396
           and source["complete_original_rankn_arithmetic_SOURCE"]["controls"] == 101
           and source["current_comparison_SOURCE"]["all_controls"] == 469
           and source["current_comparison_SOURCE"]["successful_routes"] == 138
           and source["current_comparison_SOURCE"]["refusals"] == 258
           and source["all10_mutations_rejected"] is True
           and len(source["rejected_mutations"]) == 10,
           "complete fixed original/current SOURCE populations")
    A.need(A.same(A.decode(A.encode(source)), source), "complete SOURCE result is JSON-native")
    custody.stable()
    return after14, source


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for field in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B required")
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh separate source output directory")
    A.need(root != output and root not in output.parents and output not in root.parents,
           "source output cannot overlap fixed repository")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-rankn-comparison-client.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False,
                  actual_Torch=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False, current_source_only=True)
    failure = None
    try:
        A.need(type(I["source_files"]) is dict and len(I["source_files"]) == 14,
               "exact complete parent source carriers")
        before14 = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                    for name, pin in I["source_files"].items()}
        after14, source = derive_comparison_client(A, custody, root, I, before14)
        output_pins = {name: A.put(A.relative(output / "client14", name), raw)
                       for name, raw in after14.items()}
        A.need(A.inventory(output / "client14") == sorted(after14), "exact emitted complete client14")
        reread = {name: custody.read(A.relative(output / "client14", name), pin, 1 << 20)
                  for name, pin in output_pins.items()}
        A.need(reread == after14, "complete written client source readback")
        custody.stable()
        report.update(status="PASS_ACTUAL_RANKN_I64_COMPARISON_CLIENT_SOURCE_ONLY",
                      complete_controls=source, complete_client14=output_pins,
                      all14_originals_and_candidates_compiled=True,
                      all11_other_files_identical=True, all_original_callables_unchanged=True,
                      existing_Tensor_bool_unchanged=True, existing_identity_hash_preserved=True,
                      native_operation=dict(opcode=153, version=1, actions=[1, 2, 3, 4, 5, 6], output_dtype="Bool"),
                      complete_input_custody=A.decode(A.encode(custody.files)))
    except BaseException as error:
        failure = error
        report.update(status="FAIL_ACTUAL_RANKN_I64_COMPARISON_CLIENT_SOURCE",
                      error=dict(type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc()))
    pin = A.put(output / "report.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
