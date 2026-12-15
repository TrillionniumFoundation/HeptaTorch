"""Validate every immutable actual roll observation and retain original versus corrected domain classifications."""
import json
from pathlib import Path


def read(path, recipes, support, load, here, cases):
    collector = load(here.parent / "rankn_roll_v1/reference.py", "roll_actual_reference_custody")
    policy = load(here / "policy.py", "roll_actual_corrected_scope")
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
    predictions, kinds, outcomes, policies = [], [], [], []
    heap_refusals, reclassified = 0, 0
    counts = dict(torch_successes=0, torch_errors=0, supported_successes=0, unrepresentable_successes=0,
                  supported_errors=0, unrepresentable_errors=0)
    for row, actual in zip(recipes, observations):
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
        original_outside = not observed_profile["supported"]
        corrected = policy.classify(row, observed_profile)
        outside = not corrected["supported"]
        policies.append(dict(id=row["id"], original_profile=observed_profile, corrected_profile=corrected,
                             literal_torch_outcome=outcome["status"]))
        if corrected["wrapper_argument_refusal"]:
            support.need(outcome["status"] == "error" and outcome["exception_type"] == "RuntimeError"
                and "SymIntArrayRef expected to contain only concrete integers that are stored inline" in outcome["message"]
                and "heap-allocated concrete SymInt" in outcome["message"],
                "original literal CPU-wrapper refusal validates signed-SymInt admission")
            heap_refusals += 1
        reclassified += int(original_outside and not outside)
        suffix = "successes" if outcome["status"] == "success" else "errors"
        counts["torch_" + suffix] += 1
        counts[("unrepresentable_" if original_outside else "supported_") + suffix] += 1
        if outside:
            prediction = dict(actual, outcome=dict(status="error", exception_type="ImplementationBound"))
            kind = "native_representation"
        else:
            prediction, kind = actual, "actual_torch"
            if outcome["status"] == "success":
                support.need(outcome["result"]["is_view"] is False
                    and outcome["result"]["base_shape"] is None and outcome["result"]["base_strides"] is None
                    and outcome["result"]["version"] == 0, "literal actual result is an independent root with initial Version0")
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
        original_collector_counts=counts, accepted_domain_comparisons=kinds.count("actual_torch"),
        native_representation_refusals=kinds.count("native_representation"),
        actual_heap_symint_argument_refusals=heap_refusals,
        legacy_profile_refusals_reclassified_as_actual_errors=reclassified,
        original_collector_tags_unchanged=True, literal_torch_outcomes_unchanged=True,
        policy_sha256=support.sha((here / "policy.py").read_bytes()),
        classifications_sha256=support.sha(("\n".join(cases.canonical(x) for x in policies) + "\n").encode()))
    support.need(len(recipes) == 4602 and kinds.count("actual_torch") == 4602
        and kinds.count("native_representation") == 0 and heap_refusals == 888 and reclassified == 648
        and counts == dict(torch_successes=2820, torch_errors=1782, supported_successes=2820,
                           supported_errors=1134, unrepresentable_successes=0, unrepresentable_errors=648),
        "fixed full original reference and explicit corrected-scope census")
    return predictions, kinds, outcomes, binding, policies
