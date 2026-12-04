#!/usr/bin/env python3
"""Reproduce all common-image parents and candidates from retained repository inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ARCHIVE_DIRECTORY = "validation/unified-round-arg-20261204"
ARCHIVE_INDEX = "54f5a87d4f215242d07809c12024c82cb0a9334d8a2b1b3198e196a0cdd0476d"
INPUTS = {
    "parent-reference/aggregate.hepta": ("parent848.hepta", 2824316,
        "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157", 0o600),
    "build1/native/toolchain/stack-module-compiler": ("stack-module-compiler", 729088,
        "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f", 0o500),
    "build1/native/toolchain/stack-linker-session": ("generator-session-linker", 450560,
        "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e", 0o500),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_repository(repository, relative):
    path = repository / relative
    if path.is_file():
        if path.is_symlink():
            raise ValueError("repository input must be a regular file")
        return path.read_bytes()
    return subprocess.check_output(["git", "show", "HEAD:" + relative], cwd=repository, timeout=120)


def recover(repository, output):
    output.mkdir(parents=True, exist_ok=False)
    raw = read_repository(repository, ARCHIVE_DIRECTORY + "/archive.json")
    if sha(raw) != ARCHIVE_INDEX:
        raise ValueError("retained source/tool input index differs")
    index = json.loads(raw)
    archive_path = output / "inputs.tar.xz"
    with archive_path.open("xb") as stream:
        for part in index["parts"]:
            data = read_repository(repository, ARCHIVE_DIRECTORY + "/" + part["path"])
            if len(data) != part["bytes"] or sha(data) != part["sha256"]:
                raise ValueError("retained input archive part differs")
            stream.write(data)
    if archive_path.stat().st_size != index["bytes"] or sha(archive_path.read_bytes()) != index["sha256"]:
        raise ValueError("retained input archive differs")
    found = {}
    # Only three explicit, size-bounded regular members are read; no archive
    # paths are extracted into the destination tree.
    with tarfile.open(archive_path, "r|xz") as archive:
        for member in archive:
            if member.name not in INPUTS:
                continue
            destination, size, digest, mode = INPUTS[member.name]
            if member.name in found or not member.isfile() or member.size != size:
                raise ValueError("invalid or duplicate retained input member")
            data = archive.extractfile(member).read(size + 1)
            if len(data) != size or sha(data) != digest:
                raise ValueError("retained input member differs")
            path = output / destination
            path.write_bytes(data)
            path.chmod(mode)
            found[member.name] = {"path": destination, "bytes": size, "sha256": digest, "mode": mode}
    if set(found) != set(INPUTS):
        raise ValueError("a required retained source/tool input is missing")
    receipt = {"schema": "heptatorch.unified-autograd-retained-inputs.v1", "inputs": found,
               "archive_index_sha256": ARCHIVE_INDEX, "archive_sha256": index["sha256"],
               "toolchain_bootstrap_performed": False,
               "native_tools_recovered_at_their_fixed_identities": True,
               "runtime_qualified": False}
    (output / "recovery.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    archive_path.unlink()
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--output", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--profile", choices=("expanded", "fixed"), default="fixed")
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    if a.output == a.repository or a.repository in a.output.parents:
        raise ValueError("preparation output must be outside the source checkout")
    a.output.mkdir(parents=True, exist_ok=False)
    inputs = recover(a.repository, a.output / "inputs")
    compiler = a.output / "inputs/stack-module-compiler"
    linker = a.output / "inputs/generator-session-linker"
    parent = a.output / "inputs/parent848.hepta"
    runtime = a.repository / "tools/current_runtime"
    stages = []

    def execute(label, command):
        stdout_path, stderr_path = a.output / (label + ".stdout"), a.output / (label + ".stderr")
        with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            result = subprocess.run(command, cwd=a.repository, stdout=stdout, stderr=stderr, timeout=600)
        record = {"stage": label, "argv": command, "exit_code": result.returncode,
                  "stdout_EOF": True, "stderr_EOF": True,
                  "stdout_sha256": sha(stdout_path.read_bytes()), "stderr_sha256": sha(stderr_path.read_bytes())}
        stages.append(record)
        (a.output / "processes.json").write_text(json.dumps(stages, indent=2, sort_keys=True) + "\n")
        if result.returncode:
            raise RuntimeError("preparation stage failed: " + label)

    def python(path, *arguments):
        return [sys.executable, "-I", "-S", "-B", str(path), *map(str, arguments)]

    def build(name):
        stage = a.output / name
        execute(name + "-build", python(runtime / "build.py", "--manifest", stage / "source/manifest.json",
                "--source-root", stage / "source", "--compiler", compiler, "--linker", linker,
                "--output", stage / "native"))

    base = a.output / "parent848"
    base.mkdir()
    execute("parent848-partition", python(runtime / "partition.py", "--runtime", parent,
            "--name", "common-848-parent", "--prefix", "parent848", "--output", base / "source"))
    build("parent848")
    execute("parent851-projection", python(runtime / "opt_in_round_rne/project.py", "--parent-source", parent,
            "--output", a.output / "parent851"))
    build("parent851")
    execute("parent854-projection", python(HERE / "compose.py", "--parent-source", parent,
            "--output", a.output / "parent854"))
    build("parent854")
    projector = HERE / ("fixed.py" if a.profile == "fixed" else "expanded.py")
    execute("candidate-projection", python(projector, "--parent-source", parent, "--output", a.output / "candidate",
            "--pre-f64-output", a.output / "pre-f64"))
    build("candidate")
    build("pre-f64")
    execute("second-projection", python(projector, "--parent-source", parent,
            "--output", a.output / "second", "--expected-build", a.output / "candidate/native/build.json"))
    build("second")
    first = json.loads((a.output / "candidate/native/build.json").read_text())
    second = json.loads((a.output / "second/native/build.json").read_text())
    assert first["source_sha256"] == second["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [(u["name"], u["object_sha256"]) for u in second["units"]]
    report = {"schema": "heptatorch.unified-autograd-preparation.v1", "status": "PASS_NATIVE_BUILDS_ONLY",
              "profile": a.profile, "source_sha256": first["source_sha256"], "native_sha256": first["native_sha256"],
              "functions": first["functions"], "units": len(first["units"]), "inputs": inputs,
              "processes": stages, "two_candidate_cold_builds_match": True,
              "all_parent_application_objects_cold_built": True, "runtime_qualified": False}
    (a.output / "preparation.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256", "functions", "units")}, sort_keys=True))


if __name__ == "__main__":
    main()
