#!/usr/bin/env python3
"""Build cumulative rank-N HIA arithmetic, chained-layout AD and CloneBackward.

Source generation uses the existing HIA constructors. All tensor work runs in
the native HIA executable; Python here only composes, partitions and builds it.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
CURRENT = ROOT / "tools/current_runtime"
BASE_SHA256 = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
BASES = {
    "chain2414": {"sha256": "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
                  "functions": 2414,
                  "native_sha256": "862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80"},
}


def identity(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular input required: " + str(path))
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def save(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True, help="new output directory")
    p.add_argument("--base", choices=tuple(BASES), default="chain2414", help="fixed complete chained-autograd base")
    p.add_argument("--parent", type=Path, help="optional exact aggregate of the selected base; otherwise rebuilt")
    p.add_argument("--source-only", action="store_true", help="compose HIA without invoking native tools")
    p.add_argument("--compiler", type=Path)
    p.add_argument("--linker", type=Path, help="fixed 32 MiB request linker")
    p.add_argument("--linker-image16", type=Path, help="fixed image16 linker for chain2414")
    p.add_argument("--timeout", type=int, default=900, help="seconds per build stage")
    a = p.parse_args()
    a.legacy_f64_rounding = True
    if a.timeout <= 0:
        p.error("--timeout must be positive")
    if a.source_only and (a.compiler or a.linker or a.linker_image16):
        p.error("--source-only cannot be combined with native tools")
    if a.base == "common2019" and a.linker_image16:
        p.error("--linker-image16 requires --base chain2414")
    if a.base == "chain2414" and a.source_only and a.parent is None:
        p.error("source-only chain2414 composition requires its exact supplied --parent")
    if not a.source_only:
        if a.base == "common2019" and not (a.compiler and a.linker):
            p.error("common2019 native builds require --compiler and --linker")
        if a.base == "chain2414" and not (a.compiler and a.linker_image16):
            p.error("chain2414 native builds require --compiler and --linker-image16")
        if a.base == "chain2414" and a.parent is None and a.linker is None:
            p.error("chain2414 parent reconstruction also requires --linker")
    if not __debug__:
        p.error("assertions must be enabled")

    base = BASES[a.base]
    parent = a.parent.resolve(strict=True) if a.parent else None
    if parent and identity(parent)["sha256"] != base["sha256"]:
        p.error("--parent must be the complete fixed " + a.base + " aggregate")
    compiler = a.compiler.resolve(strict=True) if a.compiler else None
    linker = a.linker.resolve(strict=True) if a.linker else None
    linker_image16 = a.linker_image16.resolve(strict=True) if a.linker_image16 else None
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "processes").mkdir()
    report = {
        "schema": "heptatorch.rankn-extensions.build.v4",
        "status": "RUNNING",
        "base": a.base, "parent_sha256": base["sha256"], "parent_functions": base["functions"],
        "parent_route": ("provided_exact_" if parent else "reconstructed_") + a.base,
        "requested_features": ["rounding", "join_promotion", "legacy_f64_rounding", "readonly_validation", "arg_reduce", "to_copy", "logical_reduce", "chained_layout", "clone_autograd"],
        "stages": [], "inputs": {}, "native_application_built": False,
        "native_application_executed": False, "torch_executed": False,
        "runtime_qualified": False, "default_runtime_changed": False,
        "full_pytorch_rewrite_complete": False,
    }

    def bind(path):
        path = Path(path).resolve(strict=True)
        record = identity(path)
        old = report["inputs"].setdefault(str(path), record)
        if old != record:
            raise ValueError("build input changed: " + str(path))

    def run(label, script, arguments):
        script = Path(script).resolve(strict=True)
        bind(script)
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        stage = {"name": label, "argv": argv, "timeout_seconds": a.timeout}
        report["stages"].append(stage)
        save(out / "build.json", report)
        directory = out / "processes" / label
        directory.mkdir()
        started = time.monotonic()
        try:
            result = subprocess.run(argv, cwd=ROOT, capture_output=True, timeout=a.timeout)
            stdout, stderr = result.stdout, result.stderr
            stage.update(returncode=result.returncode, timed_out=False, streams_complete=True)
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b"", error.stderr or b""
            stage.update(returncode=None, timed_out=True, streams_complete=False)
        (directory / "stdout.bin").write_bytes(stdout)
        (directory / "stderr.bin").write_bytes(stderr)
        stage.update(elapsed_seconds=time.monotonic() - started,
                     stdout=identity(directory / "stdout.bin"),
                     stderr=identity(directory / "stderr.bin"))
        save(out / "build.json", report)
        if stage["returncode"] != 0:
            sys.stderr.buffer.write(stderr)
            raise RuntimeError("build stage failed: " + label)
        print(label + ": complete", flush=True)

    try:
        bind(Path(__file__))
        if parent is None:
            if a.base == "common2019":
                run("common2019", CURRENT / "source2019_v1/build.py", ["--output", out / "base"])
                parent = out / "base/aggregate.hepta"
            else:
                for path in (compiler, linker, linker_image16):
                    bind(path)
                run("chain2414", CURRENT / "rankn_strided_chained_autograd_fix_v1/build.py", [
                    "--compiler", compiler, "--linker", linker, "--linker-image16", linker_image16,
                    "--output", out / "base", "--timeout", a.timeout])
                parent_report_path = out / "base/report.json"
                bind(parent_report_path)
                previous = json.loads(parent_report_path.read_bytes())
                if not (previous["status"] == "PASS_STRIDED_CHAINED_AUTOGRAD_FIX_PAIRED_COLD_BUILD_ONLY"
                        and previous["functions"] == base["functions"]
                        and previous["source"]["sha256"] == base["sha256"]
                        and previous["native_sha256"] == base["native_sha256"]
                        and previous["all_inputs_unchanged"] and previous["complete_parent_inverse"]
                        and previous["complete_products_identical"]):
                    raise ValueError("original chain2414 paired cold build did not reproduce")
                for label in ("native-first", "native-second"):
                    image = out / "base" / label / "heptatorch"
                    bind(image)
                    if identity(image)["sha256"] != base["native_sha256"]:
                        raise ValueError("chain2414 cold image differs: " + label)
                report["reconstructed_parent_report"] = identity(parent_report_path)
                parent = out / "base/composed/aggregate.hepta"
        bind(parent)
        if (identity(parent)["sha256"] != base["sha256"]
                or len(re.findall(rb"^fn ", parent.read_bytes(), re.M)) != base["functions"]):
            raise ValueError("complete selected base identity or function census differs")
        source = parent
        extensions = [("rounding", "rankn_rounding_v1"), ("join_promotion", "rankn_join_promotion_v1")]
        extensions.extend([("legacy_f64_rounding", "f64_rounding_nan_v1"),
                           ("readonly_validation", "rankn_readonly_validation_v1"),
                           ("arg_reduce", "rankn_arg_reduce_v1"),
                           ("to_copy", "rankn_to_copy_v1"),
                           ("logical_reduce", "rankn_logical_reduce_v1"),
                           ("chained_layout", "rankn_layout_protocol_v2"),
                           ("clone_autograd", "rankn_clone_composed_v1")])
        for label, package in extensions:
            destination = out / label
            composition_args = ["--parent", source, "--expected-parent-sha256", identity(source)["sha256"],
                                "--output", destination]
            if label == "chained_layout":
                composition_args.extend(["--original-parent", parent])
            if label == "clone_autograd":
                composition_args.extend(["--original-parent", out / "to_copy/aggregate.hepta",
                                         "--logical-parent", out / "logical_reduce/aggregate.hepta",
                                         "--layout-original-parent", parent])
            run(label, CURRENT / package / "compose.py", composition_args)
            admission = json.loads((destination / "source-admission.json").read_bytes())
            source = destination / "aggregate.hepta"
            if (identity(source)["sha256"] != admission["source_sha256"]
                    or admission["status"] != ("PASS_COMPLETE_SOURCE_INVERSE_AND_READONLY_CLOSURES"
                        if label == "readonly_validation" else "PASS_COMPLETE_SOURCE_INVERSE")
                    or admission["complete_parent_inverse"] is not True):
                raise ValueError("source differs from its composition record: " + label)
            for path, expected in admission["inputs"].items():
                bind(path)
                if identity(path) != expected:
                    raise ValueError("complete composition input differs: " + path)
            bind(source)
            report[label] = {"source": identity(source),
                             "admission": identity(destination / "source-admission.json")}
        aggregate = out / "aggregate.hepta"
        aggregate.write_bytes(source.read_bytes())
        report.update(source=identity(aggregate),
                      functions=len(re.findall(rb"^fn ", aggregate.read_bytes(), re.M)))
        if report["functions"] != base["functions"] + 92:
            raise ValueError("complete selected extension function census differs")
        if not a.source_only:
            bind(compiler)
            selected_linker = linker_image16 if a.base == "chain2414" else linker
            portable = "linker_image16_v1" if a.base == "chain2414" else "linker_input32_v1"
            bind(selected_linker)
            partition = CURRENT / "integrated_is_set_to1317_v1"
            for name in ("rng03.hepta", "owners.hepta"):
                bind(partition / name)
            run("partition", partition / "partition_portable.py", [
                "--runtime", aggregate, "--rng", partition / "rng03.hepta",
                "--owners", partition / "owners.hepta", "--name", "rankn-extensions-v4",
                "--prefix", "hiaextensions4", "--output", out / "source"])
            run("native", CURRENT / portable / "portable.py", [
                "--manifest", out / "source/manifest.json", "--source-root", out / "source",
                "--compiler", compiler, "--linker", selected_linker, "--output", out / "native"])
            native = json.loads((out / "native/build.json").read_bytes())
            if not (native["status"] == "PASS_NATIVE_BUILD_ONLY"
                    and native["source_sha256"] == report["source"]["sha256"]
                    and native["functions"] == report["functions"]
                    and native["objects_reused"] is False
                    and native["all_inputs_unchanged"] is True):
                raise ValueError("fresh native build does not match composed source")
            if a.base == "chain2414" and not (native["limits"]["image_bytes"] == 16777216
                    and native["linker_image16_derivation"]["complete_original_source_inverse"]):
                raise ValueError("chain2414 must use the complete original image16 portable build gate")
            report.update(native_application_built=True, native=identity(out / "native/heptatorch"),
                          units=native["units_planned"])
        for path, expected in report["inputs"].items():
            if identity(Path(path)) != expected:
                raise ValueError("build input changed: " + path)
        report.update(status="PASS_NATIVE_BUILD_ONLY" if not a.source_only else "PASS_SOURCE_BUILD_ONLY",
                      all_bound_inputs_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_BUILD", error=type(error).__name__ + ": " + str(error))
        raise
    finally:
        save(out / "build.json", report)
    print(json.dumps({key: report[key] for key in ("status", "source", "functions",
                     "native_application_built", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()

