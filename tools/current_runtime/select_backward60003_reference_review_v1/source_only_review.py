#!/usr/bin/env python3
"""Validate prepared sources and retained data without running Torch or original HIA."""
import ast
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE / "package/repository"
PACKAGE = "tests/rankn_select_backward60003_v2_reference"
CI = "tools/ci/select_backward60003_reference_v1"
CHECK = HERE / "evidence/source-only"


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def reader_delta():
    a = HERE.parent / "native_select_backward60003_v2"
    b = HERE.parent / "native_select_backward60003_v2a"
    old = (a / "qualification/support.py").read_text()
    new = (b / "qualification/support.py").read_text()
    assert old.replace("85c49816366c4353b6cfd6d8d69ecfb8cd497f5e0b9161abbd8acbdc524dbedc",
                       "3f9c03901f9d09f099ab96f89d70a764be20b07e0e48b1964b501db618508af5") == new
    old = (a / "source/artifacts42.py").read_text()
    new = (b / "source/artifacts42.py").read_text()
    for left, right in (
        ("680604a0e47279930ca48deeea0145b3e2eebc05460ed803f20756bfba017753", "2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a"),
        ("7218616", "7221013"),
        ("9f93f36345550ea968454c1a9e52807e40ab28978b4d6d43ca7053c6f5b0741d", "e86eda2b04fa1056d3b73662f804fd9cde8d2d0633049ab5eb8fb831f6911f44"),
    ):
        old = old.replace(left, right)
    assert old == new
    permitted = {
        "source/execution-sources.json": [("package", "artifacts42.py", "sha256")],
        "source/profile.json": [("package", "artifacts42.py", "sha256")],
        "qualification/source-lock.json": [
            ("qualification", "support.py", "sha256"),
            ("source_package", "artifacts42.py", "sha256"),
            ("source_package", "execution-sources.json", "sha256"),
            ("source_package", "profile.json", "sha256"),
        ],
    }
    for relative, keys in permitted.items():
        old = json.loads((a / relative).read_text())
        new = json.loads((b / relative).read_text())
        changed = copy.deepcopy(new)
        for route in keys:
            x, y = old, changed
            for key in route[:-1]:
                x, y = x[key], y[key]
            assert x[route[-1]] != y[route[-1]]
            y[route[-1]] = x[route[-1]]
        assert changed == old
    prior = json.loads((HERE / "evidence/v2-v2a-byte-comparison.json").read_text())
    assert prior["compared_paths"] == 52 and len(prior["unchanged_paths"]) == 47
    return dict(compared_files=52, changed_reader_pin_files=5, identical_files=47,
                all_HIA_byte_identical=True, only_explicit_identity_constants_and_manifest_pins_changed=True)


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert "torch" not in sys.modules
    pins = json.loads((HERE / "evidence/prepared-contract-pins.json").read_text())
    verify = load(ROOT / CI / "verify.py", "select_new_ci_source_reader")
    contract, facts, bodies = verify.sources(ROOT, pins["ci_source_lock"]["sha256"])
    parsed = []
    for path, raw in sorted(bodies.items()):
        if path.endswith(".py"):
            ast.parse(raw, filename=path)
            parsed.append(path)
        if path.endswith(".json"):
            verify.document(raw)
    s = load(ROOT / PACKAGE / "support.py", "select_source_only_io")
    cases = load(ROOT / PACKAGE / "cases.py", "select_source_only_cases")
    public = load(ROOT / PACKAGE / "public_arguments.py", "select_source_only_public_arguments")
    numeric = load(ROOT / PACKAGE / "numeric.py", "select_source_only_numeric")
    admission = load(ROOT / PACKAGE / "native_admission.py", "select_source_only_retained_native")
    inp = s.Inputs()
    rows, frames, admitted = admission.admit(CHECK / "production-originals", inp, s, cases)
    expected = cases.cases()
    assert len(expected) == 72 and cases.digest(expected) == "c1ddb519623ab073d01c3b41fb5c8f26de3175312b50c204a0b1baa7963446fa"
    assert (ROOT / PACKAGE / "cases.py").read_bytes() == (HERE.parent / "native_select_backward60003_v2a/qualification/cases.py").read_bytes()
    coverage = public.coverage(expected)
    assert coverage["public_argument_observations"] == 1272
    assert coverage["shared_error_observations"] == 1128 and coverage["rank65_domain_observations"] == 144
    assert coverage["transport_only_refusals_retained"] == 576
    for index, sample in enumerate(expected):
        old = {x["name"]: x for x in cases.refusals(sample)}
        for test in public.recipes(sample):
            original = old[test["name"]]
            assert test["native_status"] == original["status"]
            assert test["arguments"] == {k: original[k] for k in ("input_sizes", "dim", "index")}
            for order in range(2):
                observed = frames[2 * index + order]["refuse-" + test["name"]]
                assert observed["observed_status"] == test["native_status"]
                assert observed["complete_owner_unchanged"] is True
    stage = CHECK / "reference-repository"
    staging = json.loads(inp.read(stage / "prepared-reference.json"))
    assert staging["status"] == "PASS_EXACT_REFERENCE_SOURCES_ONLY"
    assert staging["source_lock_sha256"] == pins["reference_source_lock"]["sha256"]
    assert len(staging["installed"]) == 18
    for relative, expected_pin in staging["installed"].items():
        raw = inp.read(stage / relative, expected_pin)
        assert raw == (ROOT / relative).read_bytes()
    for dtype, bits, expected_value in (
        ("torch.bool", "80", True), ("torch.int64", "ffffffffffffffff", -1),
        ("torch.float32", "0000803f", 1.0), ("torch.float64", "000000000000f03f", 1.0),
        ("torch.float16", "003c", 1.0), ("torch.bfloat16", "803f", 1.0),
    ):
        assert numeric.value(dtype, bytes.fromhex(bits)) == expected_value
    def number_snapshot(raw):
        return dict(dtype="torch.float32", width=4, numel=1, logical_hex=raw)
    zero = numeric.compare(number_snapshot("00000080"), number_snapshot("00000000"))
    assert zero["numeric_equal"] == 1 and zero["bitwise_equal"] == 0 and zero["signed_zero_bit_differences"] == 1
    nan = numeric.compare(number_snapshot("0100c07f"), number_snapshot("0200c07f"))
    assert nan["numeric_equal"] == 1 and nan["bitwise_equal"] == 0 and nan["nan_pairs"] == 1
    mismatch = numeric.compare(number_snapshot("0000803f"), number_snapshot("00000040"))
    assert mismatch["numeric_equal"] == 0 and len(mismatch["differences"]) == 1
    inp.recheck()
    delta = reader_delta()
    assert "torch" not in sys.modules
    result = dict(schema="heptatorch.select60003.prepared-source-only-review.v1",
        status="PASS_PREPARED_SOURCES_AND_RETAINED_BYTES_ONLY", argv=sys.argv, orig_argv=sys.orig_argv,
        exact_ci_sources=len(contract["files"]), total_bound_sources=len(facts), Python_AST=parsed,
        source_contract_pins=pins, reader_identity_change=delta, retained_native_admission=admitted,
        staged_reference_files=18, staged_reference_report=fact((stage / "prepared-reference.json").read_bytes()),
        restored_original_report=fact((CHECK / "production-restore.json").read_bytes()),
        fixed_plan_sha256=cases.digest(expected), recipes=72, release_orders=2,
        planned_snapshots=1152, planned_fields=19584, public_argument_coverage=coverage,
        numeric_decoder_checks=dict(dtypes=6, signed_zero_bytes_preserved=True,
            NaN_payload_bytes_preserved=True, ordinary_numeric_mismatch_detected=True,
            scope="stdlib decoder checks only; no Torch observation or native comparison"),
        native_executed=False, Torch_executed=False, original_process_rerun=False,
        original_pure_process_rerun=False, official_reference=None, strict_reference_comparison=None,
        full_declaration_qualified=False, automatic_AD_qualified=False, combined2352_qualified=False,
        all_current_sources=facts)
    target = CHECK / "review.json"
    with target.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "exact_ci_sources", "total_bound_sources",
        "staged_reference_files", "recipes", "planned_fields", "official_reference", "strict_reference_comparison")}, sort_keys=True))


if __name__ == "__main__":
    main()
