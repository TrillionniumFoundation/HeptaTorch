#!/usr/bin/env python3
"""Run two cold sign/frac builds and the unchanged four native/Torch observers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
import traceback

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_NATIVE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
SOURCE = "860f17836f8b54522a7f0c5a1677f77998c5bc102b48994241acfaccdc0b68a6"
NATIVE = "7ab7286bb557f281e7cd9bf4c81039e5e6abc3f3f6f6143a4917dc4ec89dba30"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
PINS = {
    "i64_round_family.hepta": "a6f0a792e38426cc81e1f180957a3fd0cacfcdb09370aed7ae222aae664889fe",
    "review_i64_round_family.py": "88f400f149ef214b8da0a8573906f1b9a22c883a63eb7d2d2387f75adc831e66",
    "i64-round-family-source-review.json": "d06b7b3c91827553e425c7b83ae564fdcec2c9717b001b4ab4dd10b8fd69b47f",
    "bool_square_gate.hepta": "eb81445e468928d28f3aba6a15fa20684d7f8bca4d05ad246dd433ee93784ed6",
    "bool_square_layout.hepta": "5d5ece54535fa6b11551964d1fc87c89e4618fb6a30f7411e0d180128fce4631",
    "review_bool_square.py": "6667e5585369cf773660de33ca0336202203f56ca9cfe039537aa180fce77172",
    "bool-square-source-review.json": "8be22405104e19af426586aa331fbdc48a6924b65910db0b1f2056964a7238c4",
    "i64_square_unary.hepta": "9839e3043778e9d7b001117ab6998149eac45394af1996956efb65dc2281c3e4",
    "review_i64_square.py": "325ac2f276742fc310932fa9c07a0e618b69e28c3c0d10a6dd34c592b0a6d680",
    "i64-square-source-review.json": "4473107df2982802e02478fd49b462f21af7ead0c0b34edd6685c9cec37cdb39",
    "i64_abs_unary.hepta": "9d21900323e44994ccd32a7430c9cd256d04f6317a8a71755dcd2d5adbe8db81",
    "review_i64_abs.py": "3fcfee7c923de24d21f156fdecdcb2bef43c25129b285854837022445053c2f2",
    "i64-abs-source-review.json": "aac1fbb9ae474f2463c56bd2af605a2e65264af7aa49fc96b7b795c1a049a83f",
    "review_i64_sign.py": "80e1798a99478123a1b645009e4cb00343c9343a3e1b58c7878e64b6ecfc562d",
    "i64-sign-source-review.json": "2e0fbc26151a020baec7eb8680808e80e9eb15fd0d560cc86e15850f20ee7d94",
    "review_bool_sign_gapped.py": "7e55a6ce5c30cb810f463807ae7777dc6ed1c2bd5c0b4d3c8cff0739a1780717",
    "bool-sign-gapped-source-review.json": "3f75fded9bf8b31828b8a5ea615ba3bcc66d3216655f28594ebe931edc4cff27",
    "review_bool_sign_dense.py": "d69de08bbb17e92eb7c582fbeafa6d8e445c29ab45b76074567e07a539dd830f",
    "bool-sign-dense-source-review.json": "ed4aa62f351b6e098fa57e0b46f18c1a7f947174e55a29b100a60c0c01241aa5",
    "review_bool_sign_canonical.py": "23c7be501bb3a2f6acce188aa32a8138b77bc4d3de7d47147ffcc2e37cf18f88",
    "bool-sign-canonical-source-review.json": "d5b57c04294b974fbf680a6823802137d81fea5b8097de76b0f5746bbd4588c4",
    "review_bool_sign_vector.py": "b548be3d883655a380f110b82dd71ef40b073ac1318c46f35618eacc3e385642",
    "bool-sign-vector-source-review.json": "af927454242ee9efb6e2f8a625576c075fe67cf4575f143467e9c719a061cb80",
    "project.py": "4fc20fc996eb4546cba028b06ec57c98e9c6b3ac891736a217aaca6789965aed",
    "sign_backward.hepta": "487b7baf5090471fa60fb028f2419a08141019622aee173424d5f1cdc509180a",
    "frac_backward.hepta": "65b0f23e397ff5e88205567c2af4c71b171e43133c5554eecdc7ffefa6745ad4",
    "source-contract.json": "aebf2565a609f9c66a1ff6ec938885f92b1e7f00316b884621d19c4348fa3d14",
    "qualify.py": "9eceb158be63b397ab4dfd73102a991211a61eab98fb20945ebc02aab862a30c",
    "retain.py": "7d501cbafe1a7a66b869117df42dd9f09e44031f8ffd96ebc7daba4424846045",
    "mixed.py": "89dbdd668df0fb6b8644beb01c583ff37db19f0549aa9d33c0dc157f09507935",
    "seed_layouts.py": "fa60d818e393c27108a2188fd1c5c904544e62e247493ef0aa4c5c4c7443a1ae",
    "archive_evidence.py": "f8254a6800b374a3dea9a45e7fc83c77803360f70d355cf8af546ed6fe879fbd",
    "bool-sign-offset-source-review.json": "c06eaa2986bd25bf0cd4b8dfdaf49cdba4be31baf25122d711795dc156f59824",
    "review_bool_sign_offset.py": "77834a05ef743a171bcfa7a26eba6740ad10dc2bc99820d0e5a512bca8f2c50c",
    "bool-sign-source-review.json": "70192198c5f83da9a8fd02adcf2adafc79550067ccd69a11f7e936d72e107b3d",
    "review_bool_sign.py": "2bdde25cabd80a6ebaab5b0f1f8a9b72865ed78316f1bec58d2a76d170e88684",
    "independent-source-review.json": "a5c4df6272d69b4dd23dc31abf8fa1f5ea124a46013094e9365b5a3d1d7041b2",
}
ENVIRONMENT = {"ATEN_CPU_CAPABILITY": "avx2", "OMP_NUM_THREADS": "1",
               "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
STAGES = []


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def check_pin(path, expected):
    observed = sha(path)
    if observed != expected:
        raise ValueError("input identity mismatch: " + str(path))
    return observed


def stage(output, name, arguments, required=True):
    command = [str(value) for value in arguments]
    receipt = {"stage": name, "argv": command, "cwd": str(REPOSITORY),
               "environment_overrides": ENVIRONMENT, "started_unix": time.time()}
    stdout = output / "driver" / (name + ".stdout")
    stderr = output / "driver" / (name + ".stderr")
    print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
    began = time.monotonic()
    try:
        with stdout.open("xb") as out, stderr.open("xb") as err:
            completed = subprocess.run(command, cwd=REPOSITORY,
                                       env={**os.environ, **ENVIRONMENT},
                                       stdout=out, stderr=err, check=False)
        receipt["exit_code"] = completed.returncode
    except BaseException as error:
        receipt["exit_code"] = None
        receipt["launch_error"] = repr(error)
        raise
    finally:
        receipt["elapsed_seconds"] = time.monotonic() - began
        receipt["finished_unix"] = time.time()
        for kind, path in (("stdout", stdout), ("stderr", stderr)):
            if path.is_file():
                receipt[kind] = {"path": str(path), "bytes": path.stat().st_size, "sha256": sha(path)}
        STAGES.append(receipt)
        save(output / "driver" / (name + ".json"), receipt)
    passed = receipt["exit_code"] == 0
    print(json.dumps({"stage": name, "status": "EXIT_ZERO" if passed else "FAIL",
                      "exit_code": receipt["exit_code"],
                      "elapsed_seconds": receipt["elapsed_seconds"]}), flush=True)
    if not passed:
        with stderr.open("rb") as stream:
            stream.seek(max(0, stderr.stat().st_size - 8192))
            print(stream.read().decode("utf-8", errors="replace"), file=sys.stderr, flush=True)
        if required:
            raise RuntimeError("stage failed: " + name)
    return passed


def failed_archive(output, prepared):
    """Retain failed execution as failure evidence, never as scoped qualification."""
    files = {}
    for prefix, root in (("execution", output), ("parent858", prepared / "candidate"),
                         ("executed-observers", HERE)):
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("unexpected evidence symlink: " + str(path))
            if path.is_file() and "__pycache__" not in path.parts:
                files[prefix + "/" + path.relative_to(root).as_posix()] = path
    for name in ("stack-module-compiler", "generator-session-linker"):
        path = prepared / "inputs" / name
        if path.is_file():
            files["toolchain/" + name] = path
    archive = output / "failure-evidence.tar.xz"
    members = []
    with tarfile.open(archive, "w:xz", preset=4, dereference=True) as target:
        for name, path in sorted(files.items()):
            if path.is_symlink() or not path.is_file():
                raise ValueError("expected regular failure-archive input: " + str(path))
            info = target.gettarinfo(str(path), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                target.addfile(info, stream)
            members.append({"path": name, "bytes": info.size, "sha256": sha(path)})
    expected = {row["path"]: row for row in members}
    seen = []
    with tarfile.open(archive, "r:xz") as source:
        for member in source:
            assert member.isfile() and member.name in expected
            with source.extractfile(member) as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            row = expected[member.name]
            assert member.size == row["bytes"] and digest == row["sha256"]
            seen.append(member.name)
    assert len(seen) == len(expected) and set(seen) == set(expected)
    record = {"status": "RETAINED_FAILED_EXECUTION", "archive_sha256": sha(archive),
              "archive_bytes": archive.stat().st_size, "members": members,
              "complete_archive_readback_passed": True, "runtime_qualified": False}
    save(output / "failure-archive.json", record)
    return {key: value for key, value in record.items() if key != "members"}


def run(a):
    prepared = a.prepared_runtime
    parent = prepared / "candidate"
    compiler = prepared / "inputs/stack-module-compiler"
    linker = prepared / "inputs/generator-session-linker"
    for name, digest in PINS.items():
        check_pin(HERE / name, digest)
    check_pin(parent / "aggregate.hepta", PARENT)
    check_pin(parent / "native/runtime.hepta", PARENT)
    check_pin(parent / "native/heptatorch", PARENT_NATIVE)
    check_pin(compiler, COMPILER)
    check_pin(linker, LINKER)
    parent_report = json.loads((parent / "native/build.json").read_bytes())
    assert parent_report["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert parent_report["source_sha256"] == PARENT and parent_report["native_sha256"] == PARENT_NATIVE
    review = json.loads((HERE / "i64-round-family-source-review.json").read_bytes())
    assert review["status"] == "PASS_SOURCE_REVIEW" and review["source_sha256"] == SOURCE
    assert review["parent_source_sha256"] == PARENT and not review["native_execution_performed_here"]
    assert review["schema"] == "heptatorch.i64-round-family-source-review.v1"
    assert review["project_sha256"] == PINS["project.py"] and review["qualifier_sha256"] == PINS["qualify.py"]
    assert review["expected_native_sha256"] == NATIVE
    assert review["predecessor_review_sha256"] == PINS["bool-square-source-review.json"]
    previous = json.loads((HERE / "bool-square-source-review.json").read_bytes())
    assert previous["status"] == "PASS_SOURCE_REVIEW"
    assert previous["source_sha256"] == review["predecessor_source_sha256"]
    assert review["blocks_sha256"] == PINS["i64_round_family.hepta"]
    assert review["predecessor_byte_inverse_verified"] is True and review["function_count"] == 860
    assert a.oracle_python.is_file() and a.install_report.is_file()
    watched_paths = [path for path in HERE.iterdir() if path.is_file()]
    watched_paths += [compiler, linker, parent / "aggregate.hepta", parent / "native/runtime.hepta",
                      parent / "native/heptatorch", parent / "native/build.json", a.install_report]
    watched = {str(path): sha(path) for path in watched_paths}
    save(a.output / "driver/input-pins.json", watched)
    save(a.output / "driver/invocation.json", {
        "schema": "heptatorch.sign-frac-ci-invocation.v1", "repository": str(REPOSITORY),
        "prepared_runtime": str(prepared), "oracle_python": str(a.oracle_python),
        "install_report": str(a.install_report), "environment_overrides": ENVIRONMENT,
        "ci_entrypoint_sha256": sha(Path(__file__)), "parent_source_sha256": PARENT,
        "source_sha256": SOURCE, "native_sha256": NATIVE,
        "prior_transient_results_counted_as_current_qualification": False,
    })
    python = [sys.executable, "-I", "-S", "-B"]
    first, second = a.output / "build1", a.output / "build2"
    for number, directory in enumerate((first, second), 1):
        arguments = [*python, HERE / "project.py", "--parent-source", parent / "aggregate.hepta",
                     "--output", directory]
        if number == 2:
            arguments += ["--expected-build", first / "native/build.json"]
        stage(a.output, "project" + str(number), arguments)
        check_pin(directory / "aggregate.hepta", SOURCE)
        stage(a.output, "build" + str(number), [
            *python, REPOSITORY / "tools/current_runtime/build.py",
            "--manifest", directory / "source/manifest.json",
            "--source-root", directory / "source", "--compiler", compiler,
            "--linker", linker, "--output", directory / "native"])
        check_pin(directory / "native/runtime.hepta", SOURCE)
        check_pin(directory / "native/heptatorch", NATIVE)
    builds = [json.loads((directory / "native/build.json").read_bytes()) for directory in (first, second)]
    assert all(item["status"] == "PASS_NATIVE_BUILD_ONLY" and item["functions"] == 860
               and len(item["units"]) == 16 and item["source_sha256"] == SOURCE
               and item["native_sha256"] == NATIVE for item in builds)
    assert [row["object_sha256"] for row in builds[0]["units"]] == [row["object_sha256"] for row in builds[1]["units"]]
    save(a.output / "double-cold-builds.json", {
        "status": "TWO_COLD_BUILDS_MATCH", "functions": 860, "units": 16,
        "source_sha256": SOURCE, "native_sha256": NATIVE, "runtime_qualified": False,
        "all_object_sha256": [row["object_sha256"] for row in builds[0]["units"]],
    })
    results = {}
    for name, script in (("main", "qualify.py"), ("retained", "retain.py"),
                         ("mixed", "mixed.py"), ("seed-layouts", "seed_layouts.py")):
        arguments = [a.oracle_python, "-I", "-B", HERE / script,
                     "--repository", REPOSITORY, "--build", first / "native",
                     "--parent-source", parent / "aggregate.hepta",
                     "--install-report", a.install_report, "--output", a.output / name]
        if name == "main":
            arguments += ["--parent-build", parent / "native"]
        results[name] = stage(a.output, name, arguments, required=False)
    assert all(sha(Path(path)) == digest for path, digest in watched.items()), "execution inputs changed"
    if not all(results.values()):
        raise RuntimeError("observer failure; every observer was attempted: " + json.dumps(results, sort_keys=True))
    recovery = a.output / "recovery"
    recovery.mkdir()
    shutil.copytree(a.output / "driver", recovery / "driver")
    for name in ("recovery-status.json", "independent-source-review.json", "bool-sign-source-review.json", "bool-sign-offset-source-review.json", "bool-sign-vector-source-review.json", "bool-sign-canonical-source-review.json", "bool-sign-dense-source-review.json", "bool-sign-gapped-source-review.json", "i64-sign-source-review.json", "i64-abs-source-review.json", "i64-square-source-review.json", "bool-square-source-review.json", "i64-round-family-source-review.json"):
        shutil.copy2(HERE / name, recovery / name)
    shutil.copy2(a.output / "double-cold-builds.json", recovery / "double-cold-builds.json")
    stage(a.output, "archive", [
        *python, HERE / "archive_evidence.py", "--repository", REPOSITORY,
        "--parent", parent, "--build", first, "--second-build", second,
        "--qualification", a.output / "main", "--retained", a.output / "retained",
        "--mixed", a.output / "mixed", "--seed-layouts", a.output / "seed-layouts",
        "--recovery", recovery, "--independent-review", HERE / "i64-round-family-source-review.json",
        "--output", a.output / "archive"])
    assert all(sha(Path(path)) == digest for path, digest in watched.items()), "archive inputs changed"
    summary = json.loads((a.output / "archive/summary.json").read_bytes())
    assert summary["complete_archive_readback_passed"] and summary["all_original_oracle_checks_passed"]
    return {"schema": "heptatorch.sign-frac-ci.v1", "status": "SCOPED_PASS",
            "source_sha256": SOURCE, "native_sha256": NATIVE, "stages": STAGES,
            "archive": summary, "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    # Keep the supplied venv interpreter path: resolving its symlink bypasses the venv.
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "driver").mkdir()
    try:
        result = run(a)
    except BaseException as error:
        result = {"schema": "heptatorch.sign-frac-ci.v1", "status": "FAIL",
                  "error": str(error), "traceback": traceback.format_exc(), "stages": STAGES,
                  "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
        save(a.output / "failure.json", result)
        try:
            result["failure_archive"] = failed_archive(a.output, a.prepared_runtime)
        except BaseException as archive_error:
            result["archive_failure"] = {"error": str(archive_error), "traceback": traceback.format_exc()}
        save(a.output / "ci.json", result)
        print(json.dumps({"status": "FAIL", "error": str(error),
                          "evidence": str(a.output)}, sort_keys=True), flush=True)
        raise
    save(a.output / "ci.json", result)
    print(json.dumps({"status": result["status"], "source_sha256": SOURCE,
                      "native_sha256": NATIVE, "archive": str(a.output / "archive/evidence.tar.xz"),
                      "summary": str(a.output / "archive/summary.json")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
