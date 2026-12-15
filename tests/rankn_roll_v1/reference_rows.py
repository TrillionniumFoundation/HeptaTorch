"""Read original actual Torch roll observations without executing Torch."""
import json
from pathlib import Path


def read(path, recipes, analytic, support, load, here, cases):
    collector = load(here / "reference.py", "roll_actual_reference_custody")
    report = json.loads((path / "report.json").read_text())
    raw = (path / "cases.jsonl").read_bytes()
    support.need(report["status"] == "PASS_ACTUAL_TORCH_ROLL_REFERENCE" and report["torch_executed"] is True
        and report["native_executed"] is False and report["cases"] == report["planned_cases"] == len(recipes)
        and report["population_sha256"] == cases.digest(recipes)
        and report["cases_sha256"] == support.sha(raw)
        and report["observations"] == collector.identity(path / "cases.jsonl"), "complete actual frozen reference population")
    support.need(report["process"]["torch_version"] == collector.custody.VERSION
        and report["process"]["torch_git"] == collector.custody.GIT
        and report["wheel_before"] == report["wheel_after"] == collector.custody.WHEEL
        and report["immutable_installed_members"] == 12567, "exact original reference environment")
    support.need(report["sources_before"] == report["sources_after"] == collector.source_identities(),
        "every complete reference producer source unchanged")
    artifacts = {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"}
    support.need(set(report["artifacts"]) == artifacts, "whole original custody artifact set")
    for name, recorded in report["artifacts"].items():
        support.need(Path(name).name == name and collector.identity(path / name) == recorded,
            "complete original custody artifact: " + name)
    before = json.loads((path / "installed-before.json").read_text())
    after = json.loads((path / "installed-after.json").read_text())
    support.need(before == after and before["count"] == len(before["members"]) == 12567,
        "all immutable installed files observed before and after")
    anchor = json.loads((collector.ROOT / "compatibility/pytorch-official-wheel-members.json").read_text())
    replaced = anchor["captured_core_members"]["original-wheel-RECORD"]
    expected_members = {name: {k: record[k] for k in ("bytes", "sha256")}
        for name, record in anchor["members"].items() if record["kind"] == "file" and name != replaced}
    support.need(before["members"] == expected_members, "every immutable installed byte equals original official wheel")
    library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
    support.need(all(library in (path / name).read_text() for name in ("maps-before.txt", "maps-after.txt")),
        "actual pinned libtorch CPU mappings")
    observations = [json.loads(line) for line in raw.splitlines()]
    support.need(len(observations) == len(recipes), "one original observation per frozen input")
    predictions, kinds, outcomes = [], [], []
    counts = dict(torch_successes=0, torch_errors=0, supported_successes=0, unrepresentable_successes=0,
                  supported_errors=0, unrepresentable_errors=0)
    for row, actual, rule in zip(recipes, observations, analytic):
        support.need(all(actual[key] == value for key, value in row.items()), "whole original recipe and input order")
        support.need(actual["input_before"] == actual["input_after"], "actual source unchanged by roll")
        source = row["input"]
        support.need(all(actual["input_before"][key] == source[key] for key in
            ("dtype", "shape", "strides", "offset", "physical_hex")) and
            actual["input_before"]["logical_hex"] == cases.logical(source).hex(),
            "entire original input geometry and physical/logical bytes")
        outcome = actual["outcome"]
        support.need(outcome["status"] in ("success", "error"), "literal upstream status")
        observed_profile = collector.profile(row, outcome.get("result") if outcome["status"] == "success" else None)
        support.need(actual["native_profile"] == observed_profile, "native scope classification independent of upstream outcome")
        outside = not observed_profile["supported"]
        support.need(outside == (rule["outcome"].get("exception_type") == "ImplementationBound"),
            "native domain classification agrees without substituting an analytic Tensor result")
        suffix = "successes" if outcome["status"] == "success" else "errors"
        counts["torch_" + suffix] += 1
        counts[("unrepresentable_" if outside else "supported_") + suffix] += 1
        if outside:
            prediction = dict(actual, outcome=dict(status="error", exception_type="ImplementationBound"))
            kind = "native_representation"
        else:
            prediction, kind = actual, "actual_torch"
            if outcome["status"] == "success":
                support.need(outcome["result"]["storage_independent"] is True
                    and outcome["result"]["version_independent"] is True
                    and actual["input_mutation"]["value"] == actual["output_mutation"]["value"] == 9
                    and actual["lifetime"]["executed"] is True,
                    "actual accepted-domain copy mutation and lifetime were observed")
        predictions.append(prediction)
        kinds.append(kind)
        outcomes.append(outcome["status"])
    support.need(report["counts"] == counts, "whole original actual-outcome and native-profile census")
    binding = dict(report_sha256=support.sha((path / "report.json").read_bytes()), cases_sha256=support.sha(raw),
        counts=counts, accepted_domain_comparisons=kinds.count("actual_torch"),
        native_representation_refusals=kinds.count("native_representation"))
    return predictions, kinds, outcomes, binding
