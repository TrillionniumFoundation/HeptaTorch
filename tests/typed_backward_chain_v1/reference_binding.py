#!/usr/bin/env python3
"""Bind all148 actual backward references and all original private installation custody."""
import json
from pathlib import Path
import support


def expected_reference_counts(reference):
    import cases
    counts=reference["counts"]
    support.need(counts["cases"]==148 and counts["supported"]==132 and counts["unsupported"]==16
        and counts["torch_success"]==146 and counts["torch_errors"]==2
        and counts["fields"]==17*counts["snapshots"],"whole148 literal reference population")
    return counts

def bind(directory):
    directory = Path(directory).resolve(strict=True)
    report = json.loads((directory / "report.json").read_bytes())
    support.need(report["schema"] == "heptatorch.typed-backward221.reference-custody.v1"
                 and report["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
                 and report["wheel_members"] == 12567
                 and report["complete_installation_verified_before_and_after"]
                 and report["fresh_staged_reference_sources_executed"]
                 and report["private_interpreter_executed"], "complete current private reference custody")
    inventory = support.original_inventory()
    expected_sources = {"support.py", "reference.py", "collect.py", "cases.py", "snapshot.py", "recipes.jsonl"}
    support.need(set(report["source_files"]) == expected_sources, "complete original and current producer census")
    files = {"report.json", "installation-before.json", "installation-after.json",
             "reference/report.json", "reference/observations.jsonl"}
    for name, row in report["source_files"].items():
        support.need(support.identity(directory / "producer" / name) == row
                     == support.identity(support.HERE / name), "complete unchanged executed producer: " + name)
        files.add("producer/" + name)
    for name, row in report["coordinator_files"].items():
        support.need(support.identity(Path(name)) == row, "complete original custody coordinator")
    before = json.loads((directory / "installation-before.json").read_bytes())
    after = json.loads((directory / "installation-after.json").read_bytes())
    support.need(before == after and before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                 and before["wheel_members"] == 12567 and report["wheel"] == before["wheel"]
                 and before["installation_files"] == report["installation_files"],
                 "entire before/after installation custody")
    stages = ("installation-before", "private-interpreter", "typed-backward148", "installation-after")
    support.need([row["stage"] for row in report["processes"]] == list(stages),
                 "exact complete reference process sequence")
    prefix = Path(report["private_prefix"])
    verifier_paths = [Path(name) for name in report["coordinator_files"]
                      if name.endswith("/tests/rankn_float_copysign_v1/reference_environment.py")]
    support.need(len(verifier_paths) == 1, "one exact original reference installation verifier")
    verifier = verifier_paths[0]
    support.need(report["coordinator_files"][str(verifier)]["sha256"]
                 == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
                 "fixed unchanged complete installation verifier")
    expected_prefix = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                       "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1",
                       str(prefix / "bin/python3.12"), "-I", "-B"]
    for stage, record in zip(stages, report["processes"]):
        root = directory / "processes" / stage
        support.need(Path(record["receipt"]) == root / "runner.json", "exact retained process receipt")
        receipt = json.loads((root / "runner.json").read_bytes())
        support.need(receipt["argv"][:len(expected_prefix)] == expected_prefix
                     and receipt["started"] and receipt["exit_code"] == 0
                     and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt.get("timed_out") and not receipt.get("execution_error")
                     and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
                     and not receipt["running_descendants_after_cleanup"], "complete clean reference process: " + stage)
        tail = receipt["argv"][len(expected_prefix):]
        if stage.startswith("installation-"):
            support.need(len(tail) == 9 and tail[:5] == [str(verifier), "--prefix", str(prefix),
                         "--wheel", str(prefix / "pytorch-reference-wheel.whl")]
                         and tail[5] == "--copied-manifest"
                         and tail[7:] == ["--output", str(directory / (stage + ".json"))],
                         "exact full verifier request")
            support.need(support.identity(Path(tail[6])) == report["copied_manifest"],
                         "complete actual copied-installation manifest")
            support.need(json.loads((root / "runner.stdout").read_bytes()) == before,
                         "actual verifier stdout equals the complete retained installation receipt")
        elif stage == "typed-backward148":
            support.need(tail == [str(directory / "producer/reference.py"), "--output",
                                  str(directory / "reference")], "exact complete original24 producer request")
            support.need(json.loads((root / "runner.stdout").read_bytes())
                         == dict(status="PASS_REFERENCE_CAPTURE_TYPED_CHAIN",
                                 counts=report["reference"]["counts"]),
                         "actual original24 stdout has the whole observed denominator")
        else:
            code = ("import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
                    "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
                    "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
                    "assert all(pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
                    "print(sys.version)")
            support.need(tail == ["-c", code, str(prefix)], "exact private-interpreter custody request")
        for channel in ("stdout", "stderr"):
            support.need(support.identity(root / ("runner." + channel))
                         == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                         "whole original process stream: " + stage + "/" + channel)
            files.add("processes/" + stage + "/runner." + channel)
        files.add("processes/" + stage + "/runner.json")
    reference = json.loads((directory / "reference/report.json").read_bytes())
    support.need(reference == report["reference"]
                 and reference["schema"] == "heptatorch.typed-backward221.reference.v1"
                 and reference["status"] == "PASS_REFERENCE_CAPTURE_TYPED_CHAIN"
                 and reference["counts"] == expected_reference_counts(reference)
                 and reference["torch_version"] == "2.15.0+cpu"
                 and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                 and reference["actual_tensor_backward"] and reference["actual_leaf_grad_accumulation"]
                 and reference["implementation_labels_never_filter_Torch_calls"], "all148 actual backward observations")
    support.need(support.identity(directory/"reference/observations.jsonl")==reference["observations"]
                 and reference["recipes"]==support.identity(support.HERE/"recipes.jsonl"), "all actual observation and raw input bytes")
    import model
    validation=model.validate((directory/"reference/observations.jsonl").read_bytes(),reference,(support.HERE/"recipes.jsonl").read_bytes())
    actual = set()
    for path in directory.rglob("*"):
        support.need(not path.is_symlink(), "ordinary complete reference evidence")
        if path.is_file():
            actual.add(str(path.relative_to(directory)))
        else:
            support.need(path.is_dir(), "ordinary reference directory")
    support.need(actual == files, "complete reference evidence population with no unexplained files")
    return dict(report=support.identity(directory/"report.json"),counts=reference["counts"],
        original_cases=148,implementation_supported=132,implementation_refusals=16,wheel_members=12567,
        complete_fresh_reference_custody=True,complete_reference_validation=validation,
        files={name:support.identity(directory/name)for name in sorted(files)},
        actual_Torch_backward_and_leaf_grad=True,all_complete_input_images_unchanged=True)

