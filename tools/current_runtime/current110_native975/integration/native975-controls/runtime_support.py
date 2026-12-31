"""Closed original inputs and explicit additive comparison namespaces."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def producer_inputs(strict):
    fixed_raw = strict.read(HERE / "PRODUCER_BINDING.json")
    fixed = json.loads(fixed_raw)
    strict.need(set(fixed) == {"schema", "root", "repository", "report", "files", "bundle", "transport"}
                and fixed["schema"] == "r54.logical-not.native-fixed-reference-producers.v1",
                "closed original reference producer binding")
    root = Path(fixed["root"])
    strict.need(root.is_absolute() and root.resolve(strict=True) == root
                and fixed["repository"] == str(root / "repository"), "original physical reference producer root")
    report_raw = strict.read(fixed["report"]["path"], fixed["report"])
    report = json.loads(report_raw)
    strict.need(fixed["report"]["path"] == str(root / "MATERIALIZATION_REPORT.json")
                and report["status"] == "PASS_COMPLETE_LOGICAL_NOT_REFERENCE_INPUTS_AND_AST_ONLY"
                and report["files"] == fixed["files"] and len(fixed["files"]) == 92,
                "actual complete installation and all92 exact source files")
    strict.need(report["complete_source_files"] == 85 and len(report["python_AST_and_compile"]) == 71
                and report["original_files"] == 67 and report["original_unchanged_files"] == 65
                and report["original_files_with_whole_inverse"] == 2
                and report["whole_inverse_relations"] == 8,
                "complete original source population and explicit prior whole inverses")
    strict.need(report["original_cases"] == report["original_calls"] == 731
                and report["added_cases"] == report["added_calls"] == 244
                and report["original_gradient_cases"] == 93
                and report["Torch_executed"] is False and report["native_executed"] is False
                and report["reference_qualification"] is None and report["native_qualification"] is None,
                "installation does not confer reference or native qualification")
    observed = {fixed["report"]["path"]: strict.pin(report_raw)}
    for name, row in sorted(fixed["files"].items()):
        strict.need(row["path"] == str(root / name) and not Path(name).is_absolute()
                    and ".." not in Path(name).parts, "each original producer remains at its actual installation path")
        observed[row["path"]] = strict.pin(strict.read(row["path"], row))
    strict.need(report["original_bundle"] == fixed["bundle"]
                and report["original_transport"] == fixed["transport"], "complete original installation payload identities")
    for key in ("bundle", "transport"):
        row = fixed[key]
        observed[row["path"]] = strict.pin(strict.read(row["path"], row))
    strict.need(strict.read(HERE / "PRODUCER_BINDING.json") == fixed_raw
                and strict.read(fixed["report"]["path"], fixed["report"]) == report_raw,
                "entire original producer declaration and installation record remain unchanged")
    return observed


def load(repository=None):
    strict = module(HERE / "adapters.py", "logical_not_explicit_byte_adapters")
    fixed = json.loads(strict.read(HERE / "PRODUCER_BINDING.json"))
    repository = Path(fixed["repository"]) if repository is None else Path(repository).resolve(strict=True)
    producers = module(HERE / "fixtures.py", "logical_not_complete_fixed_inputs")
    manifest = json.loads(strict.read(HERE / "ORIGINAL_INPUTS.json"))
    strict.need(manifest == {name[len("repository/"):]: {k: row[k] for k in ("bytes", "sha256")}
        for name, row in fixed["files"].items() if name.startswith("repository/")}
        and len(manifest) == 85, "all85 original reference repository files")
    cases = producers.prepare(repository)
    scopes = strict.prepare(repository, cases, manifest)
    return repository, strict, cases, scopes, manifest


def final_read(repository, strict, manifest, before):
    strict.need(strict.source_inputs(repository, manifest) == before,
                "complete original helper inputs unchanged after actual execution")
