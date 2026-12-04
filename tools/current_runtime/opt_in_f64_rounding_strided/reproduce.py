#!/usr/bin/env python3
"""Cold-build and execute one F64 layout scope with complete raw readback."""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

TOOLCHAIN = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}
ARCHIVER = "9e90e1615636c4b642b859b4895c839ca8904da11a0364cc885770d5ad11c538"
FEATURES = {
    "rounding": {
        "directory": "opt_in_f64_rounding_strided",
        "prefix": "f64roundstrided",
        "pins": {
            "project.py": "3446e6824d160efcb5dc8cfc0c66cf3322ab485d4520c85c0d3856def6158cad",
            "qualify.py": "e34922b10ad783b3d860300f59fdd128b704f5c217c1d9ba8347ecf7e7e1f770",
            "rounding.hepta": "cbbbbf8119b96683be1c5a23296437359fd6b6dbc6ea00197573ccfd7ceb780b",
            "source-contract.json": "66bb37ccb42624b74a6cb2d80b1b2fec3e3bed25527f9ac20d457bcce31d35e9",
        },
        "counts": {"strided_cases": 640, "old_dense_cases": 2380, "controls": 26,
                   "preserved_abs_boundary_cases": 320, "actual_resource_controls": 4},
    },
    "abs": {
        "directory": "opt_in_f64_abs_strided",
        "prefix": "f64absstrided",
        "pins": {
            "project.py": "1b20a1034d7c7f6d5bd548bddbe6c418fd1fafed900717191689da05fb555256",
            "qualify.py": "7ff29667b777ec73c9913af6c1a3888d8b73d7a09c1ea9da8c2387ddce0d4b15",
            "abs.hepta": "62605625d022f98e2411bd0486be3b9494ed33a0e2f109e992856a2b1638906e",
            "source-contract.json": "52498b34aa775025b9cbe9a1871ad06b9786be171860c8407fd79fc263577099",
        },
        "counts": {"strided_cases": 260, "old_dense_cases": 988, "controls": 27,
                   "original_view_boundary_observations": 24, "unchanged_rounding_cases": 640,
                   "actual_resource_controls": 1},
    },
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def command(directory, name, argv, repository, environment):
    record = {"argv": argv, "cwd": str(repository), "started": False}
    save(directory / (name + ".process.json"), record)
    started = time.time()
    with (directory / (name + ".stdout")).open("xb") as stdout, (directory / (name + ".stderr")).open("xb") as stderr:
        process = subprocess.run(argv, cwd=repository, env=environment, stdout=stdout, stderr=stderr)
    record.update(started=True, exit_code=process.returncode, elapsed_seconds=time.time() - started,
                  stdout_EOF=True, stderr_EOF=True,
                  stdout_sha256=sha((directory / (name + ".stdout")).read_bytes()),
                  stderr_sha256=sha((directory / (name + ".stderr")).read_bytes()))
    save(directory / (name + ".process.json"), record)
    if process.returncode:
        raise RuntimeError(name + " failed: " + json.dumps(record, sort_keys=True))
    return record


def single_scope(a):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    control = a.output / "control"
    control.mkdir()
    runtime = a.repository / "tools/current_runtime"
    feature = FEATURES[a.feature]
    directory = runtime / feature["directory"]
    archiver_path = runtime / "opt_in_f64_rounding_strided/archive_evidence.py"
    expected = {str(directory / name): digest for name, digest in feature["pins"].items()}
    expected.update({str(a.compiler): TOOLCHAIN["compiler"], str(a.linker): TOOLCHAIN["linker"],
                     str(archiver_path): ARCHIVER})
    watched = {}
    result = {"schema": "heptatorch.f64-layout-reproduction.v1", "status": "RUNNING",
              "feature": a.feature, "canonical_credit": False, "full_pytorch_completion": False}
    error = None
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    save(control / "request.json", {"argv": sys.argv, "python": sys.executable,
         "arguments": {key: str(value) for key, value in vars(a).items()},
         "oracle_environment": {key: environment[key] for key in
             ("ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")}})
    (control / "reproduce.py").write_bytes(Path(__file__).read_bytes())
    try:
        for path, digest in expected.items():
            assert sha(Path(path).read_bytes()) == digest, path
        watched = {str(path): sha(path.read_bytes()) for path in
                   (Path(__file__), a.parent_source, a.install_report,
                    runtime / "partition.py", runtime / "build.py")}
        watched.update(expected)
        save(control / "input-pins.json", watched)
        projection = module(directory / "project.py", "f64_layout_projection")
        parent = a.parent_source.read_bytes()
        assert (a.parent_build / "runtime.hepta").read_bytes() == parent
        candidate = projection.transform(parent)
        source = projection.source_report(parent, candidate, True)
        assert source["exact_inverse_verified"] and source["all_unrelated_functions_byte_identical"]
        save(control / "source-review.json", source)

        def cold(label):
            work = a.output / label
            work.mkdir()
            (work / "aggregate.hepta").write_bytes(candidate)
            save(work / "projection.json", source)
            commands = (
                ("partition", [sys.executable, "-I", "-S", "-B", str(runtime / "partition.py"),
                 "--runtime", str(work / "aggregate.hepta"), "--name", "native-f64-" + a.feature + "-strided",
                 "--prefix", feature["prefix"], "--output", str(work / "source")]),
                ("build", [sys.executable, "-I", "-S", "-B", str(runtime / "build.py"),
                 "--manifest", str(work / "source/manifest.json"), "--source-root", str(work / "source"),
                 "--compiler", str(a.compiler), "--linker", str(a.linker), "--output", str(work / "native")]),
            )
            for name, argv in commands:
                command(work, name, argv, a.repository, environment)
            build = json.loads((work / "native/build.json").read_bytes())
            assert build["status"] == "PASS_NATIVE_BUILD_ONLY"
            assert build["all_inputs_unchanged"] and not build["objects_reused"]
            assert build["source_sha256"] == source["source_sha256"]
            assert (work / "native/runtime.hepta").read_bytes() == candidate
            assert sha((work / "native/heptatorch").read_bytes()) == build["native_sha256"]
            print(json.dumps({"phase": label, "native_sha256": build["native_sha256"]}), flush=True)
            return build

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            pending = [executor.submit(cold, label) for label in ("cold-a", "cold-b")]
            first, second = [item.result() for item in pending]
        assert first["units"] == second["units"]
        assert (a.output / "cold-a/native/heptatorch").read_bytes() == (a.output / "cold-b/native/heptatorch").read_bytes()
        assert projection.source_report(parent, (a.output / "cold-a/native/runtime.hepta").read_bytes(), True) == source
        cold_receipt = {"status": "PASS_TWO_COLD_BUILDS", "source": source,
                        "native_sha256": first["native_sha256"], "objects_reused": False,
                        "identical_native_bytes": True, "identical_unit_records": True,
                        "compiler_and_linker_processes": len(first["processes"]) + len(second["processes"])}
        save(control / "cold-builds.json", cold_receipt)
        execution = a.output / "execution"
        execution.mkdir()
        argv = [str(a.oracle_python), "-I", "-B", str(directory / "qualify.py"),
                "--repository", str(a.repository), "--build", str(a.output / "cold-a/native"),
                "--parent-build", str(a.parent_build), "--parent-source", str(a.parent_source),
                "--install-report", str(a.install_report), "--output", str(execution / "qualification"),
                "--composed-parent"]
        if a.feature == "abs":
            argv += ["--rebuild", str(a.output / "cold-b/native")]
        command(execution, "qualify", argv, a.repository, environment)
        qualification = json.loads((execution / "qualification/qualification.json").read_bytes())
        assert qualification["status"] == "SCOPED_PASS"
        assert qualification["native_executed"] and qualification["pytorch_executed"]
        assert qualification["source"] == source and qualification["native_sha256"] == first["native_sha256"]
        for key, count in feature["counts"].items():
            assert qualification[key] == count, (key, qualification.get(key))
        result.update(status="SCOPED_PASS", source=source, native_sha256=first["native_sha256"],
                      two_cold_builds_identical=True, counts=feature["counts"],
                      qualification_sha256=sha((execution / "qualification/qualification.json").read_bytes()),
                      native_executed=True, pytorch_executed=True)
    except BaseException as exc:
        error = exc
        result.update(status="FAIL", error=str(exc), traceback=traceback.format_exc())
    finally:
        changed = [path for path, digest in watched.items() if not Path(path).is_file()
                   or sha(Path(path).read_bytes()) != digest]
        result["all_watched_inputs_unchanged"] = not changed
        if changed:
            result.update(status="FAIL", changed_inputs=changed)
            if error is None:
                error = AssertionError("reproduction inputs changed")
        save(control / "reproduction.json", result)
        if sha(archiver_path.read_bytes()) != ARCHIVER:
            raise ValueError("archiver changed; refusing unverified packaging")
        archive = module(archiver_path, "f64_layout_archiver")
        retained = a.output / "archives"
        retained.mkdir()
        directories = [a.output / name for name in ("cold-a", "cold-b", "execution", "control")
                       if (a.output / name).is_dir()]
        rows = [archive.archive(path, retained / (path.name + ".tar.xz")) for path in directories]
        save(retained / "archive.json", {"schema": "heptatorch.f64-layout-archive.v1",
             "status": "PASS_COMPLETE_READBACK", "qualification_status": result["status"],
             "archiver_sha256": ARCHIVER, "archives": rows})
        print(json.dumps({"status": result["status"], "feature": a.feature,
                          "raw_archives": len(rows), "raw_members": sum(len(row["members"]) for row in rows),
                          "archive_bytes": sum(row["bytes"] for row in rows)}, sort_keys=True), flush=True)
    if error is not None:
        raise error


def prepared_scope(a):
    a.output.mkdir(parents=True, exist_ok=False)
    control = a.output / "control"
    control.mkdir()
    prepared = a.prepared_runtime
    tools = {}
    for kind, names in (("compiler", ("stack-module-compiler", "compiler")),
                        ("linker", ("generator-session-linker", "linker"))):
        paths = [prepared / "inputs" / name for name in names]
        matches = [path for path in paths if path.is_file() and sha(path.read_bytes()) == TOOLCHAIN[kind]]
        if not matches:
            raise ValueError("prepared runtime has no pinned " + kind)
        tools[kind] = matches[0]
    parent_source, parent_build = prepared / "candidate/aggregate.hepta", prepared / "candidate/native"
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    result = {"schema": "heptatorch.f64-layout-prepared-reproduction.v1", "status": "RUNNING",
              "canonical_credit": False, "scopes": {}}
    error = None
    (control / "reproduce.py").write_bytes(Path(__file__).read_bytes())
    save(control / "request.json", {"argv": sys.argv, "prepared_runtime": str(prepared),
                                   "include_abs": a.include_abs})
    try:
        for feature in (("rounding", "abs") if a.include_abs else ("rounding",)):
            destination = a.output / feature
            argv = [sys.executable, "-I", "-B", str(Path(__file__).absolute()),
                    "--feature", feature, "--repository", str(a.repository),
                    "--parent-source", str(parent_source), "--parent-build", str(parent_build),
                    "--compiler", str(tools["compiler"]), "--linker", str(tools["linker"]),
                    "--oracle-python", str(a.oracle_python), "--install-report", str(a.install_report),
                    "--output", str(destination)]
            command(control, feature, argv, a.repository, environment)
            actual = json.loads((destination / "control/reproduction.json").read_bytes())
            assert actual["status"] == "SCOPED_PASS"
            result["scopes"][feature] = actual
            parent_source, parent_build = destination / "cold-a/aggregate.hepta", destination / "cold-a/native"
        result["status"] = "SCOPED_PASS"
    except BaseException as exc:
        error = exc
        result.update(status="FAIL", error=str(exc), traceback=traceback.format_exc())
    finally:
        save(control / "reproduction.json", result)
        archiver_path = a.repository / "tools/current_runtime/opt_in_f64_rounding_strided/archive_evidence.py"
        if sha(archiver_path.read_bytes()) != ARCHIVER:
            raise ValueError("archiver changed")
        archive = module(archiver_path, "f64_prepared_archiver")
        retained = a.output / "archives"
        retained.mkdir()
        row = archive.archive(control, retained / "control.tar.xz")
        save(retained / "archive.json", {"status": "PASS_COMPLETE_READBACK", "qualification_status": result["status"],
                                       "archiver_sha256": ARCHIVER, "archives": [row],
                                       "scope_archives": {name: name + "/archives/archive.json" for name in result["scopes"]}})
        print(json.dumps({"status": result["status"], "scopes": list(result["scopes"]),
                          "output": str(a.output)}, sort_keys=True), flush=True)
    if error is not None:
        raise error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    path = lambda value: Path(value).absolute()
    parser.add_argument("--repository", type=path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--prepared-runtime", type=path)
    parser.add_argument("--include-abs", action="store_true")
    parser.add_argument("--feature", choices=tuple(FEATURES))
    for name in ("parent-source", "parent-build", "compiler", "linker"):
        parser.add_argument("--" + name, type=path)
    for name in ("oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=path, required=True)
    a = parser.parse_args()
    if sys.flags.optimize:
        parser.error("assertions must remain enabled")
    separate = ("feature", "parent_source", "parent_build", "compiler", "linker")
    if a.prepared_runtime:
        if any(getattr(a, name) is not None for name in separate):
            parser.error("--prepared-runtime already supplies the parent, compiler and linker")
        prepared_scope(a)
    else:
        if a.include_abs or any(getattr(a, name) is None for name in separate):
            parser.error("use --prepared-runtime [--include-abs] or all single-feature arguments")
        single_scope(a)


if __name__ == "__main__":
    main()
