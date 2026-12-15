"""Read complete fresh actual-Torch optimizer records without running Torch."""
from gate_support import HERE, ROOT, WHEEL, ANCHOR_SHA, TORCH_VERSION, TORCH_GIT, identity, need


def read(inputs, root, manifest, specification):
    report = inputs.json(root / "report.json")
    need(report["schema"] == "heptatorch.unified-owned-sgd.actual-reference.v1"
         and report["status"] == "PASS_ACTUAL_TORCH_ORIGINAL24_AND_LONG5_REFERENCE"
         and report["actual_torch_executed"] is True and report["native_executed"] is False
         and report["original_private_collector_executed"] is False
         and report["complete_private_reference_custody"] is False,
         "actual finite optimizer reference, without original-private-custody claim")
    need((report["original_cases"], report["long_schedules"], report["long_steps"]) == (24, 5, 288)
         and report["torch_version"] == TORCH_VERSION and report["torch_git"] == TORCH_GIT
         and report["cpu_capability"] == "AVX2" and report["wheel"] == WHEEL,
         "fixed actual Torch identity and whole recipe denominator")
    need(report["frozen_sources"] == manifest["files"]
         and report["source_manifest"] == identity(inputs.read(HERE / "source-manifest.json"))
         and report["producer"] == identity(inputs.read(HERE / "reference.py"))
         and report["support"] == identity(inputs.read(HERE / "gate_support.py")),
         "whole unchanged reference producer and original observer bodies")
    receipt = inputs.json(root / "capture-process.json")
    need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
         and not receipt["timed_out"] and receipt["argv"] == report["process"]["argv"]
         and receipt["producer"] == report["producer"], "actual reference child and original argv through EOF")
    for stream in ("stdout", "stderr"):
        need(identity(inputs.read(root / ("capture." + stream))) == receipt[stream], "complete reference " + stream)
    anchor = inputs.json(ROOT / "compatibility/pytorch-official-wheel-members.json", ANCHOR_SHA)
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: {key: pin[key] for key in ("bytes", "sha256")}
                for name, pin in anchor["members"].items() if pin["kind"] == "file" and name != rewritten}
    before = inputs.json(root / "installed-before.json")
    after = inputs.json(root / "installed-after.json")
    need(before == after and before["count"] == len(before["members"]) == len(expected) == 12567
         and before["members"] == expected and report["immutable_members_before_after_equal"],
         "every immutable installed member equals the pinned official wheel before/after")
    original = inputs.json(root / "original24.json", report["observations"]["original24.json"])
    schedules = inputs.json(root / "schedule5.json", report["observations"]["schedule5.json"])
    need(original["status"] == schedules["status"] == "OBSERVED"
         and original["actual_torch_executed"] and schedules["actual_torch_executed"], "actual complete observations")
    rows = original["rows"]
    recipes = specification["independent_groups"]["original_schedule5"]["schedules"]
    need(len(rows) == 24 and [row["case"] for row in rows] ==
         specification["independent_groups"]["original_owned_sgd16"]["original_all_case_names"]
         and all(row["status"] == "OBSERVED" for row in rows), "all original24 actual rows in fixed order")
    need(len(schedules["rows"]) == len(recipes) == 5, "all five actual trajectories")
    for recipe, row in zip(recipes, schedules["rows"]):
        need(row["status"] == "OBSERVED" and row["case"] == recipe["case"] and row["recipe"] == recipe
             and len(row["steps"]) == recipe["steps"]
             and all(step["step"] == i and step["status"] == "OBSERVED" for i, step in enumerate(row["steps"], 1)),
             "unchanged recipe and every actual original update")
    return rows, schedules["rows"], dict(report=identity(inputs.read(root / "report.json")),
        observations=report["observations"], original_cases=24, long_schedules=5, long_steps=288,
        actual_torch_executed=True, immutable_members_before_after_equal=True,
        complete_private_reference_custody=False, original_private_collector_executed=False)
