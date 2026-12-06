#!/usr/bin/env python3
"""Build and qualify the explicit strided F64 quiet image without changing preserve CI."""
import argparse
import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def final_payload(raw):
    p = 0
    while p < len(raw):
        assert p + 16 <= len(raw)
        magic, size = struct.unpack_from("<8sQ", raw, p)
        assert magic == b"HTOWNS01" and 32 <= size <= 1 << 20
        p += 16 + size
        assert p <= len(raw)
    assert p == len(raw) and p > 0 and size >= 192
    return raw[p - 192:p]


def run(a, driver, report):
    core, probe = module("project"), module("oracle_probe")
    runtime = HERE.parent
    prepared = a.prepared_runtime
    tools = {}
    for kind, names in (("compiler", ("stack-module-compiler", "compiler")),
                        ("linker", ("generator-session-linker", "linker"))):
        choices = [prepared / "inputs" / name for name in names]
        tools[kind] = next(path for path in choices if path.is_file() and
                           driver.sha(path.read_bytes()) == driver.TOOLCHAIN[kind])
    for name, digest in driver.FEATURES["rounding"]["pins"].items():
        assert driver.sha((HERE / name).read_bytes()) == digest, name
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", MKL_NUM_THREADS="1",
                       OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    python = [sys.executable, "-I", "-S", "-B"]
    oracle = [str(a.oracle_python), "-I", "-B"]

    def command(directory, label, argv, env=environment):
        return driver.command(directory, label, argv, a.repository, env)

    def read(path):
        return json.loads(path.read_bytes())

    def observed(mode):
        label = "probe-" + mode
        env = dict(environment, MKL_CBWR=mode)
        command(a.output, label, [*oracle, str(HERE / "oracle_probe.py")], env)
        return read(a.output / (label + ".stdout"))

    probes = {name: observed(name) for name in ("COMPATIBLE", "AVX2")}
    report["probes"] = probes
    if probes["COMPATIBLE"]["detected"] != "preserve":
        raise ValueError("the strict negative control requires the observed preserve oracle")
    if probes["AVX2"]["detected"] not in ("quiet", "preserve"):
        raise ValueError("unrecognized locked oracle bits; refusing to qualify")
    parent = prepared / "candidate/aggregate.hepta"
    raw_parent = parent.read_bytes()
    assert driver.sha(raw_parent) == core.QUIET_INPUTS["parent"]
    assert (prepared / "candidate/native/runtime.hepta").read_bytes() == raw_parent
    source = a.output / "preserve-strided.hepta"
    source.write_bytes(core.transform(raw_parent))
    assert driver.sha(source.read_bytes()) == core.QUIET_INPUTS["strided"]

    def build(role, build_id):
        directory = a.output / (role + "-" + build_id)
        logs = a.output / (directory.name + "-driver")
        logs.mkdir()
        command(logs, "project", [*python, str(HERE / "project.py"), "--parent-source",
                                  str(parent if role == "parent" else source),
                                  "--numeric-profile", "quiet", "--quiet-recovery-role", role,
                                  "--output", str(directory)])
        command(logs, "build", [*python, str(runtime / "build.py"),
                                "--manifest", str(directory / "source/manifest.json"),
                                "--source-root", str(directory / "source"),
                                "--compiler", str(tools["compiler"]), "--linker", str(tools["linker"]),
                                "--output", str(directory / "native")])
        return directory

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        pending = {(role, tag): executor.submit(build, role, tag)
                   for role in ("parent", "strided") for tag in ("a", "b")}
        builds = {key: value.result() for key, value in pending.items()}
    pairs = {}
    for role in ("parent", "strided"):
        a1, a2 = (builds[role, tag] / "native" for tag in ("a", "b"))
        r1, r2 = (read(path / "build.json") for path in (a1, a2))
        assert r1["status"] == r2["status"] == "PASS_NATIVE_BUILD_ONLY"
        assert not r1["objects_reused"] and not r2["objects_reused"]
        assert r1["units"] == r2["units"] and len(r1["units"]) == 16
        for unit in r1["units"]:
            path = unit["name"] + ".o"
            assert (a1 / path).read_bytes() == (a2 / path).read_bytes()
        image = (a1 / "heptatorch").read_bytes()
        assert image == (a2 / "heptatorch").read_bytes()
        assert driver.sha(image) == r1["native_sha256"] == r2["native_sha256"]
        pairs[role] = {"source_sha256": r1["source_sha256"], "native_sha256": r1["native_sha256"],
                       "same_cold_objects": 16}
    report["build_pairs"] = pairs

    def qualify(mode, reason):
        directory = a.output / reason
        parent_path = builds["parent", "a"]
        argv = [*oracle, str(HERE / "qualify.py"), "--repository", str(a.repository),
                "--build", str(builds["strided", "a"] / "native"), "--parent-build", str(parent_path / "native"),
                "--parent-source", str(parent_path / "aggregate.hepta"),
                "--install-report", str(a.install_report), "--output", str(directory),
                "--composed-parent", "--numeric-profile", "quiet"]
        env = dict(environment, MKL_CBWR=mode)
        if reason == "negative":
            try:
                command(a.output, reason, argv, env)
            except RuntimeError:
                assert read(a.output / "negative.process.json")["exit_code"] == 1
            else:
                raise ValueError("the wrong-profile oracle was accepted")
        else:
            command(a.output, reason, argv, env)
        return directory, read(directory / "qualification.json")

    path, negative = qualify("COMPATIBLE", "negative")
    assert negative["status"] == "FAIL" and negative["error"] == "(4, 'logical words')"
    operation = read(path / "oracle-current-operation.json")
    assert (operation["index"], operation["operation"]) == (4, "trunc")
    assert driver.sha((path / "oracle-words/004-trunc.logical.bin").read_bytes()) == probe.PRESERVE
    assert driver.sha(final_payload((path / "strided/responses.frames.bin").read_bytes())) == probe.QUIET
    report["strict_negative_passed"] = True

    if probes["AVX2"]["detected"] == "preserve":
        report["status"] = "NOT_QUALIFIED_HOST_ORACLE_PRESERVES_BITS"
        return
    _, positive = qualify("AVX2", "positive")
    assert positive["status"] == "SCOPED_PASS" and positive["source"]["numeric_profile"] == "quiet"
    assert positive["native_executed"] and positive["pytorch_executed"] and not positive["canonical_credit"]
    assert positive["native_sha256"] == pairs["strided"]["native_sha256"]
    for key, expected in driver.FEATURES["rounding"]["counts"].items():
        assert positive[key] == expected, key
    report["frames"] = positive["frames"]
    report["status"] = "SCOPED_QUIET_PASS"
    report["quiet_positive_qualified"] = True


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository", type=Path, default=HERE.parents[2])
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        p.add_argument("--" + name, type=lambda text: Path(text).absolute(), required=True)
    a = p.parse_args()
    if sys.flags.optimize:
        p.error("assertions must remain enabled")
    a.repository = a.repository.absolute()
    a.output.mkdir(parents=True, exist_ok=False)
    driver = module("reproduce")
    result = {"schema": "heptatorch.f64-oracle-profile-recovery.v1", "quiet_positive_qualified": False,
              "strict_negative_passed": False, "canonical_credit": False}
    try:
        run(a, driver, result)
    except BaseException as error:
        result.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        driver.save(a.output / "profile-recovery.json", result)
        print(json.dumps({k: result[k] for k in ("status", "quiet_positive_qualified", "strict_negative_passed")}),
              flush=True)


if __name__ == "__main__":
    main()
