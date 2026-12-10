#!/usr/bin/env python3
"""Cold-build exact1027 helper integration and run preserved bounded native tests."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
BUILDER = "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
READER = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
QUALIFIERS = {
    "words": ("qualify_words.py", "8807ec106557ffe28502a8f73d2dc256bdfa80fa3fc3194738ddbfd5f26caabf",
              b"HERE=Path(__file__).resolve().parent\n"),
    "runtime": ("qualify_micro.py", "ff2d2b23fa454625d226495019784d2a48d18e441d11364ec3d3feb071205058",
                b"HERE = Path(__file__).resolve().parent\n"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "fixed full producer/reader source")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "compiler", "linker", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized driver")
    args.output.mkdir(parents=True, exist_ok=False)
    args.output = args.output.resolve(strict=True)
    logs = args.output/"logs"
    logs.mkdir()
    stages = []
    watched = {Path(__file__).resolve(): Path(__file__).read_bytes()}
    started = time.monotonic()
    try:
        project = load(HERE/"project.py", "native_integrated_word_projection")
        watched.update(project.inputs())
        for path, digest in ((RUNTIME/"build.py", BUILDER), (RUNTIME/"unified_cpu/qualify.py", READER)):
            watched[path] = path.read_bytes()
            need(sha(watched[path]) == digest, "complete fixed builder and independent physical reader")
        for name in ("parent_source", "fixed858_source", "compiler", "linker"):
            path = getattr(args, name).resolve(strict=True)
            setattr(args, name, path)
            watched[path] = path.read_bytes()

        def stage(name, arguments, timeout=1800):
            command = [str(item) for item in arguments]
            intent = dict(argv=command, cwd=str(ROOT), timeout_seconds=timeout, started=False)
            save(logs/(name+".intent.json"), intent)
            begin = time.monotonic()
            print(json.dumps(dict(stage=name, status="RUNNING")), flush=True)
            with (logs/(name+".stdout")).open("xb") as out, (logs/(name+".stderr")).open("xb") as err:
                child = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                    stdout=out, stderr=err, timeout=timeout, check=False)
            stdout, stderr = [(logs/(name+suffix)).read_bytes() for suffix in (".stdout", ".stderr")]
            result = dict(intent, started=True, exit_code=child.returncode,
                seconds=time.monotonic()-begin, stdout_EOF=True, stderr_EOF=True,
                stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                stdout_sha256=sha(stdout), stderr_sha256=sha(stderr), timed_out=False)
            save(logs/(name+".process.json"), result)
            stages.append(result)
            need(child.returncode == 0, "actual stage failed: "+name)

        python = [sys.executable, "-I", "-S", "-B"]
        stage("source-projection", [*python, HERE/"project.py",
            "--parent-source", args.parent_source, "--fixed858-source", args.fixed858_source,
            "--output", args.output/"candidate"])
        stage("baseline-partition", [*python, RUNTIME/"partition.py", "--runtime", args.parent_source,
            "--name", "integrated-activations-f32", "--prefix", "activations1027",
            "--output", args.output/"baseline-source"])
        common = load(RUNTIME/"unified_cpu/qualify.py", "integrated_words_physical_build_reader", READER)
        builds = {}
        for role in ("baseline", "candidate-1", "candidate-2"):
            source = args.output/"baseline-source" if role == "baseline" else args.output/"candidate/source"
            directory = args.output/role
            stage("build-"+role, [*python, RUNTIME/"build.py", "--manifest", source/"manifest.json",
                "--source-root", source, "--compiler", args.compiler, "--linker", args.linker,
                "--output", directory])
            built, actual_inputs = common.admit_build(ROOT, directory)
            need(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["functions"] == 1027
                 and built["objects_reused"] is False and built["all_inputs_unchanged"] is True,
                 "independently read complete actual cold build")
            need(built["source_sha256"] == (project.PARENT if role == "baseline" else project.CANDIDATE),
                 "exact parent or candidate source identity")
            for path, raw in actual_inputs.items():
                need(path not in watched or watched[path] == raw, "one identity per physical build input")
                watched[path] = raw
            builds[role] = built
        first, second = builds["candidate-1"], builds["candidate-2"]
        need(first["units"] == second["units"] and first["native_sha256"] == second["native_sha256"],
             "all actual source/object records and native ELF reproduce")
        comparisons = []
        filenames = ["runtime.hepta", "heptatorch"]
        for unit in first["units"]:
            filenames.extend((unit["name"]+".hepta", unit["name"]+".o"))
        for name in filenames:
            left, right = [args.output/role/name for role in ("candidate-1", "candidate-2")]
            raw = left.read_bytes()
            need(raw == right.read_bytes(), "complete cold-build file bytes match")
            a, b = left.stat(), right.stat()
            need((a.st_dev, a.st_ino) != (b.st_dev, b.st_ino), "independent cold-build files")
            comparisons.append(dict(path=name, bytes=len(raw), sha256=sha(raw),
                distinct_physical_files=True, complete_bytes_equal=True))

        # Reuse every original case, request, predicate and resource test.
        # The sole source edit retargets the package-directory constant so the
        # original loaders admit this exact1027 projection through project.py.
        derived = args.output/"derived-qualifiers"
        derived.mkdir()
        derivations = []
        for role, (filename, digest, before) in QUALIFIERS.items():
            origin = RUNTIME/"owner_word_io"/filename
            raw = origin.read_bytes()
            need(sha(raw) == digest and raw.count(before) == 1, "complete pinned original native qualifier")
            after = ("HERE = Path("+repr(str(HERE))+")\n").encode()
            updated = raw.replace(before, after, 1)
            need(updated.replace(after, before, 1) == raw, "whole qualifier inverse")
            path = derived/filename
            path.write_bytes(updated)
            watched[origin], watched[path] = raw, updated
            derivations.append(dict(role=role, original_path=str(origin), original_sha256=digest,
                derived_path=str(path), derived_sha256=sha(updated),
                before=before.decode(), after=after.decode(), sole_change="source_admission_package_directory",
                all_cases_requests_and_assertions_unchanged=True, complete_inverse_verified=True))
        save(args.output/"qualifier-derivation.json", derivations)
        stage("native-helper-differential", [*python, derived/"qualify_words.py",
            "--parent-source", args.parent_source,
            "--candidate-source", args.output/"candidate-1/runtime.hepta",
            "--compiler", args.compiler, "--output", args.output/"helpers"])
        stage("native-runtime-differential", [*python, derived/"qualify_micro.py",
            "--baseline-build", args.output/"baseline", "--candidate-build", args.output/"candidate-1",
            "--output", args.output/"runtime"])
        helpers = json.loads((args.output/"helpers/native-word-differential.json").read_bytes())
        runtime = json.loads((args.output/"runtime/report.json").read_bytes())
        need(helpers["status"] == "PASS_NATIVE_WORD_IO_DIFFERENTIAL" and helpers["cases"] == 22838,
             "entire unchanged native helper differential passed")
        need(runtime["status"] == "PASS_NATIVE_PROTOCOL_OWNER_AND_RESOURCE_DIFFERENTIAL"
             and runtime["source_sha256"] == project.CANDIDATE,
             "complete bounded native protocol/Owner/resource differential passed")
        need(all(path.read_bytes() == raw for path, raw in watched.items()), "all actual inputs unchanged")
        result = dict(schema="heptatorch.integrated-owner-word-io.qualification.v1",
            status="PASS_TWO_COLD_AND_BOUNDED_NATIVE_DIFFERENTIAL", seconds=time.monotonic()-started,
            parent_source_sha256=project.PARENT, source_sha256=project.CANDIDATE,
            baseline_native_sha256=builds["baseline"]["native_sha256"],
            native_sha256=first["native_sha256"], functions=1027, units=len(first["units"]),
            native_helper_cases=helpers["cases"], real_resource_refusals=len(runtime["real_allocation_refusals"]),
            highwater_checkpoints=[row["highwater"] for row in runtime["checkpoints"]],
            complete_cold_comparisons=comparisons,
            build_receipt_sha256={role:sha((args.output/role/"build.json").read_bytes()) for role in builds},
            helper_report_sha256=sha((args.output/"helpers/native-word-differential.json").read_bytes()),
            runtime_report_sha256=sha((args.output/"runtime/report.json").read_bytes()),
            qualifier_derivation_sha256=sha((args.output/"qualifier-derivation.json").read_bytes()),
            input_sha256={str(path):sha(raw) for path,raw in watched.items()},
            all_inputs_unchanged=True, native_executed=True, torch_executed=False,
            complete9672_gate_performed=False, historical_qualification_transferred=False,
            canonical_credit=False, full_pytorch_rewrite_complete=False, processes=stages)
        save(args.output/"report.json", result)
        print(json.dumps({key:result[key] for key in ("status", "source_sha256", "native_sha256",
            "native_helper_cases", "real_resource_refusals")}), flush=True)
    except BaseException:
        save(args.output/"failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
            processes=stages, runtime_qualified=False, full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    main()
