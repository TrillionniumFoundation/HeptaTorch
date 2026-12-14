"""Read complete fresh fixed3 custody and all actual outer process streams."""
from pathlib import Path
from support import (OBSERVATIONS_SHA, document, frozen_inventory, identity, need,
                     producer_inventory, read, sha)
from collect import ENVIRONMENT, ENVIRONMENT_SHA, PROBE, SUPERVISOR, SUPERVISOR_SHA, clean_process


def verify(directory):
    directory = Path(directory).resolve(strict=True)
    report = document(read(directory / "report.json"))
    need(report["schema"] == "heptatorch.current-data-alias.reference-custody.v1"
         and report["status"] == "PASS_COMPLETE_PRIVATE_FIXED3_COLLECTION"
         and report["complete_private_custody"] is True and report["fresh_torch_execution"] is True
         and report["all_inputs_unchanged"] is True and report["native_executed"] is False,
         "complete fresh reference collection")
    before = document(read(directory / "installation-before.json"))
    after = document(read(directory / "installation-after.json"))
    need(before == after == report["installation"]
         and before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and before["wheel_members"] == 12567 and before["wheel_member_bytes"] == 751277549,
         "entire matching before/after custody")
    flags = ("complete_wheel_member_bytes_and_modes_verified",
             "original_immutable_member_and_installed_mode_predicates_used",
             "all_regular_files", "all_single_link", "all_private_inodes_unique",
             "public_installation_not_reused")
    need(all(before[name] is True for name in flags), "unchanged full private installation predicates")
    need(before["copied_manifest_sha256"] == report["copied_manifest_identity"]["sha256"],
         "whole independently copied private manifest")
    need(report["external_sources"][ENVIRONMENT]["sha256"] == ENVIRONMENT_SHA
         and report["external_sources"][SUPERVISOR]["sha256"] == SUPERVISOR_SHA,
         "original complete custody reader and process supervisor")
    need(report["source_files"] == producer_inventory(),
         "complete actual reference producers equal the current admitted adapter")
    stage = directory / "producer"
    source_names = {str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file()}
    need(source_names == set(report["source_files"]), "complete staged producer population")
    for name, pin in report["source_files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and identity(stage / name) == pin,
             "all actual staged source bytes: " + name)
    root, prefix, wheel, copied = (Path(report[key]) for key in
                                   ("repository", "prefix", "wheel", "copied_manifest"))
    base = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
            "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", str(prefix / "bin/python3.12"), "-I", "-B"]
    labels = ["installation-before", "private-interpreter", "reference", "installation-after"]
    need([r["stage"] for r in report["processes"]] == labels, "four actual custody processes in order")
    receipts = []
    for label, row in zip(labels, report["processes"]):
        path = directory / "processes" / label / "runner.json"
        need(Path(row["receipt"]) == path and identity(path) == row["receipt_identity"],
             "complete declared actual process receipt")
        receipt = document(read(path))
        clean_process(receipt, path.parent)
        if label.startswith("installation-"):
            tail = [str(root / ENVIRONMENT), "--prefix", str(prefix), "--wheel", str(wheel),
                    "--copied-manifest", str(copied), "--output", str(directory / (label + ".json"))]
            need(document(read(path.parent / "runner.stdout")) == before,
                 "actual custody process stdout matches its complete result")
        elif label == "private-interpreter":
            tail = ["-c", PROBE, str(prefix)]
            probe = document(read(path.parent / "runner.stdout"))
            need(probe["status"] == "PASS_PRIVATE_INTERPRETER"
                 and Path(probe["python"]) == prefix / "bin/python3.12"
                 and Path(probe["prefix"]) == Path(probe["base_prefix"]) == prefix
                 and all(Path(p).is_relative_to(prefix) for p in probe["paths"])
                 and probe["isolated"] is True and probe["no_bytecode"] is True,
                 "actual private interpreter confinement")
        else:
            tail = [str(stage / "reference.py"), "--output", str(directory / "reference")]
            summary = document(read(path.parent / "runner.stdout"))
            need(summary == dict(status="PASS_FRESH_FIXED3_REFERENCE_ONLY", cases=3,
                                 observations_sha256=OBSERVATIONS_SHA), "actual observer stdout")
        need(receipt["argv"] == base + tail, "exact actual pinned reference command")
        receipts.append(dict(stage=label, identity=identity(path), receipt=receipt))
    reference = document(read(directory / "reference/report.json"))
    need(reference == report["reference"]
         and identity(directory / "reference/report.json") == report["reference_report_identity"],
         "whole actual reference report")
    obs = read(directory / "reference/observations.jsonl")
    need(sha(obs) == OBSERVATIONS_SHA and len(obs) == 18082
         and identity(directory / "reference/observations.jsonl") == reference["observations"],
         "all fresh reference bytes equal original fixed3 observation stream")
    need(reference["schema"] == "heptatorch.current-data-alias.reference.v1"
         and reference["status"] == "PASS_FRESH_FIXED3_REFERENCE_ONLY"
         and reference["cases"] == 3 and reference["fresh_torch_execution"] is True
         and reference["torch_version"] == "2.15.0+cpu" and reference["cpu_capability"] == "AVX2"
         and reference["threads"] == 1 and reference["pid"] == receipts[2]["receipt"]["pid"]
         and reference["python"] == str(prefix / "bin/python3.12"),
         "actual original reference interpreter and observer population")
    need(reference["frozen_sources"] == frozen_inventory()
         and reference["cases_sha256"] == "acc2de5c5ad0ea9e044847fad3e4ce81d001fdb7a0f22f1a8a3fe2f09ffe4abd",
         "every original observer source and complete original case corpus")
    need(reference["counts"] == dict(data_aliases=6, fills=12, releases=9,
                                    reference_snapshots=48, reference_fields=672),
         "original fixed3 denominator")
    rows = [document(line) for line in obs.splitlines()]
    need(len(rows) == 3 and [row["spec"]["dtype"] for row in rows] == [5, 6, 4],
         "original complete case order")
    return rows, dict(collection=str(directory), collection_report=identity(directory / "report.json"),
                     reference=reference, installation=before, actual_processes=receipts,
                     fresh_private_torch_executed=True)
