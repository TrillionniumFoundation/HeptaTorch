"""Admission of separately collected actual Torch observations; no Torch execution."""
import json
from pathlib import Path


def read(path, recipes, analytic, support, load, here, cases):
    collector = load(here / "reference.py", "unfold_actual_reference_reader")
    report = json.loads((path / "report.json").read_text())
    raw = (path / "cases.jsonl").read_bytes()
    support.need(report["status"] == "PASS_ACTUAL_TORCH_UNFOLD_REFERENCE" and report["torch_executed"]
                 and not report["native_executed"] and report["cases"] == len(recipes)
                 and report["population_sha256"] == cases.digest(recipes)
                 and report["cases_sha256"] == support.sha(raw), "complete actual reference population")
    support.need(report["process"]["torch_version"] == collector.custody.VERSION
                 and report["process"]["torch_git"] == collector.custody.GIT
                 and report["wheel_before"] == report["wheel_after"] == collector.custody.WHEEL
                 and report["immutable_installed_members"] == 12567, "exact observed Torch environment")
    support.need(report["sources_before"] == report["sources_after"] == collector.source_identities(),
                 "complete original reference producer unchanged")
    expected_artifacts = {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"}
    support.need(set(report["artifacts"]) == expected_artifacts, "complete custody artifact inventory")
    for name, recorded in report["artifacts"].items():
        support.need(Path(name).name == name and collector.identity(path / name) == recorded,
                     "complete original custody artifact: " + name)
    before = json.loads((path / "installed-before.json").read_text())
    after = json.loads((path / "installed-after.json").read_text())
    support.need(before == after and before["count"] == len(before["members"]) == 12567,
                 "all immutable installed members recorded before and after")
    anchor = json.loads((collector.ROOT / "compatibility/pytorch-official-wheel-members.json").read_text())
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    original_members = {name: {key: item[key] for key in ("bytes", "sha256")}
                        for name, item in anchor["members"].items()
                        if item["kind"] == "file" and name != rewritten}
    support.need(before["members"] == original_members, "entire recorded package equals the pinned original wheel")
    library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
    support.need(all(library in (path / name).read_text() for name in ("maps-before.txt", "maps-after.txt")),
                 "actual pinned CPU library mapping before and after")
    observations = [json.loads(line) for line in raw.splitlines()]
    support.need(len(observations) == len(recipes), "one observation per original frozen recipe")
    predictions, kinds, outcomes = [], [], []
    for row, actual, rule in zip(recipes, observations, analytic):
        support.need(all(actual[key] == value for key, value in row.items()), "entire original input recipe")
        support.need(actual["input_after"] == actual["input_before"], "actual reference input unchanged")
        source = row["input"]
        support.need(all(actual["input_before"][key] == source[key] for key in (
            "dtype", "shape", "strides", "offset", "physical_hex"))
            and actual["input_before"]["logical_hex"] == cases.logical(source).hex(),
            "actual original source geometry and complete raw bytes")
        status = actual["outcome"]["status"]
        outside = rule["outcome"].get("exception_type") == "ImplementationBound"
        if status == "success":
            observed_profile = collector.profile(actual["outcome"]["result"])
            support.need(actual["native_profile"] == observed_profile, "actual output metadata classification")
            outside |= not observed_profile["supported"]
        else:
            support.need(status == "error" and actual["native_profile"]["supported"] is None,
                         "literal original upstream error")
        if outside:
            # Keep the actual Torch status in outcomes. Native representability
            # is a separate gate, including when the actual Torch call succeeded.
            prediction = dict(actual, outcome=dict(status="error", exception_type="ImplementationBound"))
            kind = "native_representation"
        else:
            prediction, kind = actual, "actual_torch"
        predictions.append(prediction)
        kinds.append(kind)
        outcomes.append(status)
    binding = dict(report_sha256=support.sha((path / "report.json").read_bytes()),
                   cases_sha256=support.sha(raw), torch_successes=outcomes.count("success"),
                   torch_errors=outcomes.count("error"), accepted_domain_comparisons=kinds.count("actual_torch"),
                   native_representation_refusals=kinds.count("native_representation"))
    return predictions, kinds, outcomes, binding
