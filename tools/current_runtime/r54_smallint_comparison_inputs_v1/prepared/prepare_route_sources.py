"""Freeze all source-only inputs without starting native or importing Torch."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO = BASE / "repository"
HERE = REPO / "tests/r54_smallint_classify_v1"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
TARGET = H + "/r54-smallint-classify-comparison-controls-v1"


def enc(v):
    return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    for path in (HERE / "routes").iterdir():
        if path.is_file():
            (HERE / path.name).write_bytes(path.read_bytes())
    routes = (HERE / "COMPLETE_ROUTE_RELATIONS.json").read_bytes()
    (HERE / "producer-derivations.json").write_bytes(routes)
    original = json.loads((HERE / "ORIGINAL_INPUTS.json").read_bytes())
    for name, wanted in original.items():
        assert pin((REPO / name).read_bytes()) == wanted
    producers = module(HERE / "fixtures.py", "smallint_freeze_fixed_plan")
    cases = producers.prepare(REPO)
    assert enc(cases.plan) == (HERE / "FIXED_PLAN.json").read_bytes()
    typed = REPO / "tests/rankn_typed_classify_v1"
    previous = json.loads((typed / "inputs-lock.json").read_bytes())
    inherited = {name: row["sha256"] for name, row in original.items()}
    for name in ("fixtures.py", "installation.py", "installation_readback.py",
                 "supervise_reference.py", "producer-derivations.json", "COMPLETE_ROUTE_RELATIONS.json"):
        inherited[str((HERE / name).relative_to(REPO))] = pin((HERE / name).read_bytes())["sha256"]
    lock = {"schema": "heptatorch.r54.smallint-classify.input-lock.v1",
            "actions": previous["actions"], "cases": 1068, "calls": 3204,
            "success_calls": 3204, "error_calls": 0,
            "cases_source_sha256": pin((HERE / "cases.py").read_bytes())["sha256"],
            "cases_sha256": cases.plan["added_sha256"], "inherited_sources": inherited,
            "immutable_installation_check": previous["immutable_installation_check"],
            "new_actual_Torch_classification_capture_required": True,
            "original_population_retained_by_separate_gate": True,
            "separate_original_cases": 731, "separate_original_calls": 2193,
            "additive_integer_noad_cases": 1068, "additive_gradient_cases": 0}
    (HERE / "inputs-lock.json").write_bytes(enc(lock))
    current = json.loads((BASE.parent / "smallint-supervised65-v1/local-current-tree/COMPOSITION_INDEX.json").read_bytes())
    supervised_raw = (BASE / "ACTUAL_SUPERVISED65_REPORT.json").read_bytes()
    supervised = json.loads(supervised_raw)
    assert pin(supervised_raw) == {"bytes": 158690, "sha256": "6b609cada815f7e3414d382fe0fd92dd05422ddf7a6989144c19e033e423b723"}
    supervised_row = {"path": H + "/r54-smallint-classify-supervised65-actual-v1/REPORT.json", **pin(supervised_raw)}
    expected = {"schema": "heptatorch.r54.smallint-classify.expected-source.v1",
        "files": current["files"], "limits": current["limits"],
        "runtime": current["files"]["source82/tools/current_runtime/source/runtime.hepta"],
        "actual_supervised_report": supervised_row,
        "source_qualification": None, "native_qualification": None}
    assert len(expected["files"]) == 110 and len(expected["limits"]) == 14
    assert expected["runtime"] == {"bytes": 15713879,
        "sha256": "ecd27caeb78ff2d87198bbc2a28cb4e9c0cb7e0a2e8953ca56624b4b7d3cebb3"}
    (HERE / "EXPECTED_SOURCE.json").write_bytes(enc(expected))
    selected = {name: row for name, row in original.items()}
    selected["compatibility/pytorch-official-wheel-members.json"] = pin(
        (REPO / "compatibility/pytorch-official-wheel-members.json").read_bytes())
    new_names = ["adapters.py", "fixtures.py", "runtime_support.py", "current_build.py", "native_compare.py",
        "reference.py", "reference_readback.py", "cases.py", "installation.py", "installation_readback.py",
        "collect_reference.py", "supervise_reference.py", "additional_resources_body.py", "additional_protocol_body.py",
        "COMPLETE_ROUTE_RELATIONS.json", "producer-derivations.json", "COMPLETE_ADAPTER_RELATIONS.json",
        "ORIGINAL_INPUTS.json", "FIXED_PLAN.json", "inputs-lock.json", "EXPECTED_SOURCE.json"]
    for name in new_names:
        selected[str((HERE / name).relative_to(REPO))] = pin((HERE / name).read_bytes())
    manifest = {"schema": "heptatorch.r54.smallint-classify.comparison-source-inputs.v1",
        "files": selected, "qualification": None}
    manifest_raw = enc(manifest)
    (HERE / "COMPLETE_SOURCE_INPUTS.json").write_bytes(manifest_raw)
    q = {"schema": "heptatorch.r54.smallint-classify.native-request.v1", "ready": False,
        "source_manifest": {"path": TARGET + "/repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json",
                            **pin(manifest_raw)},
        "cold": {"candidate": H + "/r54-smallint-classify-source-v1/candidate",
            "source_index": {"path": H + "/r54-smallint-classify-source-v1/COMPOSITION_INDEX.json",
                              **pin((BASE.parent / "smallint-supervised65-v1/local-current-tree/COMPOSITION_INDEX.json").read_bytes())},
            "build_report": supervised["build"], "native": supervised["native"],
            "supervised_report": supervised_row},
        "legacy_reference": None, "added_reference": None,
        "output": H + "/r54-smallint-classify-comparison-actual-v1"}
    (BASE / "NATIVE_REQUEST.unbound.json").write_bytes(enc(q))
    references = []
    for name, directory, count, calls in (
        ("original731", "rankn_typed_classify_v1", 731, 2193),
        ("additional1068", "r54_smallint_classify_v1", 1068, 3204),
    ):
        entry = "tests/" + directory + "/supervise_reference.py"
        references.append({"role": name, "ready": False,
            "entry": {"path": TARGET + "/repository/" + entry, **pin((REPO / entry).read_bytes())},
            "python": None, "wheel": None, "pip_install": None,
            "output": H + "/r54-smallint-classify-reference-" + name + "-v1",
            "process_output": H + "/r54-smallint-classify-reference-" + name + "-process-v1",
            "original_inner_timeout_seconds": 600,
            "original_supervisor_timeout_seconds": 610,
            "original_output_cap_bytes": 12 << 20,
            "original_free_floor_bytes": 384 << 20,
            "original_MemAvailable_floor_bytes": 2 << 30,
            "cases": count, "calls": calls, "external_host_launch": None})
    (BASE / "REFERENCE_REQUESTS.unbound.json").write_bytes(enc({
        "schema": "heptatorch.r54.smallint-classify.reference-requests.v1", "roles": references,
        "fixed_Torch_version": "2.15.0+cpu",
        "fixed_Torch_git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        "fixed_wheel": {"bytes": 209530490, "sha256": "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"},
        "actual_reference_qualification": None}))
    syntax = []
    for name in sorted(selected):
        if name.endswith(".py"):
            raw = (REPO / name).read_bytes()
            ast.parse(raw, filename=name); compile(raw, name, "exec")
            syntax.append({"path": name, **pin(raw)})
    before = (HERE / "ORIGINAL_INPUTS.json").read_bytes()
    runtime = module(HERE / "runtime_support.py", "smallint_validate_complete_runtime")
    repository, strict, values, scopes, originals = runtime.load()
    assert cases.plan == values.plan and strict.source_inputs(repository, originals) == original
    compare = module(HERE / "native_compare.py", "smallint_validate_native_driver")
    controls, control_relations = compare.derived_controls(scopes.original_controls, scopes, values, strict)
    assert set(controls) == {"controls", "resources"}
    reader = module(HERE / "reference_readback.py", "smallint_validate_additive_reader")
    reference = module(HERE / "reference.py", "smallint_validate_additive_reference")
    assert reader.cases.cases() == values.added and reference.main.__code__.co_name == "main"
    assert (HERE / "ORIGINAL_INPUTS.json").read_bytes() == before
    out = {"schema": "heptatorch.r54.smallint-classify.route-preparation.v1",
        "status": "PASS_COMPLETE_STATIC_ROUTE_PREPARATION_ONLY", "original_files": len(original),
        "complete_source_inputs": len(selected), "syntax": syntax, "plan": cases.plan,
        "complete_source_bytes": sum(row["bytes"] for row in selected.values()),
        "control_relations": control_relations, "route_relations": len(json.loads(routes)),
        "original_731_main_source_unchanged": True,
        "original_731_reference_main_unchanged": True,
        "native_request": pin(enc(q)), "native_request_ready": False,
        "actual_native_executed": False, "Torch_imported": False,
        "source_qualification": None, "native_qualification": None,
        "reference_qualification": None, "full_acceptance_qualification": None}
    assert "torch" not in __import__("sys").modules
    (BASE / "STATIC_PREPARATION_REPORT.json").write_bytes(enc(out))
    print(json.dumps({k: out[k] for k in ("status", "original_files", "complete_source_inputs", "complete_source_bytes", "route_relations")}, sort_keys=True))


if __name__ == "__main__":
    main()
