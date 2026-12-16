"""Pure reference custody and complete independent arithmetic validation."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location("reduction_reference_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


inputs, arithmetic = module("cases"), module("arithmetic")


def need(ok, why):
    if not ok:
        raise AssertionError(why)


def fact(path):
    path = Path(path)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return dict(bytes=path.stat().st_size, sha256=digest.hexdigest())


def read(directory):
    directory = Path(directory).resolve(strict=True)
    expected_files = {"observations.jsonl", "unsupported.json", "maps-before.txt", "maps-after.txt",
                "report.json", "process.json", "process.stdout", "process.stderr"}
    need({p.name for p in directory.iterdir()} == expected_files
         and all(p.is_file() and not p.is_symlink() for p in directory.iterdir()), "complete original reference file census")
    report = json.loads((directory / "report.json").read_text())
    receipt = json.loads((directory / "process.json").read_text())
    stdout, stderr = (directory / "process.stdout").read_bytes(), (directory / "process.stderr").read_bytes()
    need(report["status"] == "PASS_RANKN_INT32_REDUCTION_ACTUAL_TORCH_REFERENCE"
         and [report[k] for k in ("cases", "reduction_calls", "successes", "empty_axis_errors",
                                 "invalid_axis_errors", "unsupported_overloads")] == [3086, 325275, 321811, 3464, 2060, 39],
         "full actual Torch call populations")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"].upper() == "AVX2" and not report["native_executed"]
         and not report["model_execution_used"], "fixed private CPU oracle identity")
    need(receipt["started"] and receipt["exit_code"] == 0 and receipt["pid"] == report["process_id"]
         and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"]
         and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
         and not receipt.get("timed_out") and not receipt.get("running_descendants_after_cleanup")
         and receipt["stdout_bytes"] == len(stdout) and receipt["stderr_bytes"] == len(stderr) == 0
         and receipt["stdout_sha256"] == hashlib.sha256(stdout).hexdigest()
         and receipt["stderr_sha256"] == hashlib.sha256(stderr).hexdigest()
         and json.loads(stdout.splitlines()[-1]) == report, "entire original successful process and streams")
    python = Path(report["executable"]).resolve(strict=True)
    expected_argv = [str(python), "-I", "-B", str(HERE / "reference.py"),
                     "--output", str(directory), "--lock", report["lock"]]
    need(receipt["argv"] == expected_argv and report["argv"] == expected_argv[3:]
         and report["lock_held"] is True and report["executable_identity"] == fact(python),
         "actual private executable, argv and lock custody")
    need(report["sources"] == {name: fact(HERE / name) for name in (
        "base_cases.py", "dim_cases.py", "multi_cases.py", "cases.py", "reference.py")}, "whole actual reference producers")
    need(report["package_files_before"] == report["package_files_after"]
         and len(report["package_files_before"]) == 3, "complete loaded package file identities before and after")
    prefix = python.parent.parent
    for path, identity in report["package_files_before"].items():
        target = Path(path).resolve(strict=True)
        need(target.is_relative_to(prefix) and fact(target) == identity, "private loaded package file unchanged")
        if target.suffix == ".so":
            need(all(path in (directory / name).read_text() for name in ("maps-before.txt", "maps-after.txt")),
                 "actual native Torch shared library mapped in reference process")
    need(report["observations"] == fact(directory / "observations.jsonl")
         and report["unsupported"] == fact(directory / "unsupported.json"), "complete retained observations")
    with (directory / "observations.jsonl").open() as stream:
        rows = [json.loads(line) for line in stream]
    recipes = inputs.cases()
    need([row["input"] for row in rows] == recipes and report["cases_sha256"] == inputs.digest(recipes),
         "every original geometry and Int32 physical recipe in its original order")
    oracle, success, empty, invalid = {}, 0, 0, 0
    keys = ("action", "name", "dims", "keepdim", "dtype")
    for row in rows:
        source, recipe = row["source"], row["input"]
        need(row["readonly_operand"] and source["shape"] == recipe["shape"] and source["strides"] == recipe["strides"]
             and source["offset"] == recipe["offset"] and source["numel"] == math.prod(recipe["shape"])
             and source["physical_hex"] == recipe["physical_hex"]
             and source["storage_bytes"] == recipe["storage_elements"] * 4
             and source["logical_hex"] == arithmetic.logical(recipe).hex()
             and source["dtype"] == "torch.int32" and source["width"] == 4
             and source["version"] == 0 and not source["requires_grad"], "full actual input layout and Storage")
        for kind, expected in (("reductions", inputs.requests(recipe)), ("invalid_axes", inputs.invalid_requests(recipe))):
            need([{k: item[k] for k in keys} for item in row[kind]] == expected, "complete request order: " + kind)
            for request in row[kind]:
                try:
                    calculated = arithmetic.reduce(recipe, request)
                except arithmetic.Refusal as refusal:
                    need(refusal.status == 2 and request["status"] == "error"
                         and request["exception_type"] in ("RuntimeError", "IndexError"), "actual empty/axis exception")
                    if kind == "reductions":
                        empty += 1
                    else:
                        invalid += 1
                else:
                    need(kind == "reductions" and request["status"] == "success"
                         and request["result"] == calculated, "all actual Torch bytes, output dtype, shape and strides")
                    key = inputs.oracle_key(recipe, request)
                    if key in oracle:
                        need(oracle[key] == request["result"], "same physical input/request has one actual outcome")
                    oracle[key] = request["result"]
                    success += 1
    overloads = json.loads((directory / "unsupported.json").read_text())
    need([{key: item[key] for key in ("input_id", "request")} for item in overloads] == inputs.unsupported_requests()
         and all(item["status"] == "error" and item["exception_type"] == "TypeError" for item in overloads),
         "all 39 actual rejected Torch overloads")
    need((success, empty, invalid) == (321811, 3464, 2060), "complete independently validated fresh matrix")
    return rows, report, oracle, dict(
        files={name: fact(directory / name) for name in sorted(expected_files)}, process=receipt,
        unsupported_overloads=overloads, full_matrix_validated=True, native_executed=False)
