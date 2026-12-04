#!/usr/bin/env python3
"""Reconstruct the exact PR117 spatial inputs from the frozen 775-function source.

Each historical projector and resulting aggregate is pinned. Optional native
builds reproduce the bias-first, slow-route, and spatial/FMA parent executables
and compare every original object pin. This does not run a Torch qualification.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
BASE = "0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43"
# name, parent, projector, projector digest, aggregate digest
STEPS = (
    ("avg", "base", "opt_in_adaptive_avg_pool2d/project_pool.py",
     "77fb78ed5ff024a3b2d08eb2e850f4d3f69e577b1b8c849bac29138345662e3d",
     "0439b0afaece473530051c168f179ecc8b27c6954a00df1071517d4ec73a39bf"),
    ("conv", "avg", "opt_in_conv2d/project_conv.py",
     "38e7ae42ea2041d4856e6c260e4524177cb4f64b67b7a59ad649cfa8bca74cff",
     "115d01ac9377070f6841d619c1d9adf4a52cba809f676eb8b1522adefe88fcf1"),
    ("bias", "conv", "opt_in_conv2d_bias/project_bias.py",
     "f64fac31dfe1a0b65c5084676be9bef67651120014c1a486c4df60552f377863",
     "96ccc2c837b25a07acb2b66b089d4f55889c40a84c50dbf765eb887f6da9aee2"),
    ("bias-first", "bias", "opt_in_conv2d_bias_first/project.py",
     "2c27c7acec98af83f5ce1e2660ce1fd7eac519ba35a9d83ea2133cc9adaff349",
     "318508540c44cdc60c18cb3a876c13b06a6cb60a34153ad4be621e1a964df4f8"),
    ("route", "bias-first", "opt_in_conv2d_cpu_route/project.py",
     "6bd571f396f6ce0cfeb9765548844e3d306f44a3ae91ddce8e06de41bdb17287",
     "4cd14a332afc3cad5c67f9f12412591985021fa51af84836a558242e4339f8db"),
    ("n3", "route", "opt_in_conv2d_cpu_route_n3/project.py",
     "d22a91b798677684d406f50cb5f2e376337dc8155a12f6e0ce0e8ce23fe0ace0",
     "bf90089e0cbd96f05852b6ba8488b5f3416156298822609d65bc6a4df1fbd79f"),
    ("slow", "n3", "opt_in_conv2d_cpu_route_slow_only/project.py",
     "50352294d03c9138e2fb07f2240d5c4f584c434c00dca6fad5b672e4b910f960",
     "07eab895d403e780eb52737720c36f6fd8bd7e2bb5ee7db1e9f64087c4d89084"),
    ("fma", "slow", "opt_in_conv2d_cpu_fma/project.py",
     "521f90bc043123c7f9dda5c202d910fc4078f792ab121a5f709698c13e534e1b",
     "139eff54155623e29b8ad31f8d13167d66e1b607acf60cd6db39290c9fdd71b3"),
    ("spatial-ad", "bias-first", "opt_in_spatial_ad/project.py",
     "5fb15ea0a77c698d0dadcf54145857e5715e257994063dc11857871f31689c1e",
     "f58637bb9eda972f9a335c26f286538211390ea8b09a63eaf66c2e508e48f91e"),
    ("combined", "fma", "opt_in_conv2d_spatial_fma/project.py",
     "42d8c442f3b8eff21ec8155fcf0f33e92eb22898d79212ab52be05fb25b9a783",
     "623ca42c070698c0d9271302e88d56bdd359e45765b02d315ecd145aef23a62d"),
)
BUILD_TOOLS = {
    "partition.py": "72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4",
    "build.py": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d",
    "source/units/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "source/units/owners.hepta": "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86",
}
# aggregate, prefix, profile name, original receipt, receipt digest
BUILDS = (
    ("bias-first", "biasfirst", "narrow-conv-bias-first",
     "opt_in_conv2d_bias_first/build-receipt.json",
     "b717f70850b8ee4bab29a213a3dcf5a82f06976dd9f3e06b25b360df02b3737e"),
    ("slow", "bslow", "narrow-conv-bias-cpu-route-slow-only",
     "opt_in_conv2d_cpu_route_slow_only/build-receipt.json",
     "0ab200fbf1e5988bd68e2369d86ae76db2f84bc1d7886b7dc63754a4a3c779c3"),
    ("combined", "spatialfma", "narrow-conv-spatial-ad-with-fma",
     "opt_in_conv2d_spatial_fma/build-receipt.json",
     "67c316ab8b8332eb28e5c5b0fb310664c8748ccb05f43171dec67f66fb687cb0"),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True, help="New directory; never overwrite a prior run.")
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--compiler", type=Path, help="With --linker, build all three exact reference executables.")
    p.add_argument("--linker", type=Path)
    a = p.parse_args()
    require(bool(a.compiler) == bool(a.linker), "--compiler and --linker must be supplied together")
    runtime = a.runtime_tools.resolve(strict=True)
    base = a.base_source.resolve(strict=True)
    out = a.output.resolve()
    inputs = {}

    def bind(path, expected=None):
        path = path.resolve(strict=True)
        require(path.is_file(), "regular input file required: " + str(path))
        raw = path.read_bytes()
        digest = sha(raw)
        require(expected is None or digest == expected, "input SHA-256 mismatch: " + str(path))
        require(str(path) not in inputs or inputs[str(path)] == digest, "input changed: " + str(path))
        inputs[str(path)] = digest
        return raw

    bind(Path(__file__))
    bind(base, BASE)
    for _, _, relative, pin, _ in STEPS:
        bind(runtime / relative, pin)
    # Projectors load sibling HIA and Python files. Record that complete local
    # input surface, then require it to remain unchanged through the final build.
    for directory in sorted({(runtime / row[2]).parent for row in STEPS}):
        for path in sorted(directory.iterdir()):
            if path.suffix in {".py", ".hepta"}:
                bind(path)
    if a.compiler:
        for relative, pin in BUILD_TOOLS.items():
            bind(runtime / relative, pin)
        for _, _, _, relative, pin in BUILDS:
            bind(runtime / relative, pin)
        bind(a.compiler, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
        bind(a.linker, "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
    out.mkdir(parents=True, exist_ok=False)
    (out / "logs").mkdir()
    report = dict(schema="heptatorch.exact-spatial-input-rebuild.v1", status="RUNNING",
                  base_source_sha256=BASE, source_projects=[], native_builds=[],
                  runtime_executed=False, runtime_qualified=False, full_pytorch_qualification=False)

    def save():
        (out / "rebuild.json").write_bytes(json_bytes(report))

    def run(label, command):
        with (out / "logs" / (label + ".stdout")).open("xb") as stdout, \
                (out / "logs" / (label + ".stderr")).open("xb") as stderr:
            result = subprocess.run([str(x) for x in command], stdout=stdout, stderr=stderr,
                                    timeout=600, check=False)
        require(result.returncode == 0, label + " failed; inspect retained logs")

    try:
        paths = {"base": base}
        for name, parent, relative, pin, expected in STEPS:
            target = out / (name + ".hepta")
            command = [sys.executable, "-I", "-B", runtime / relative,
                       "--parent", paths[parent], "--output", target]
            if name == "combined":
                command.extend(["--spatial", paths["spatial-ad"], "--common", paths["bias-first"]])
            run("project-" + name, command)
            raw = bind(target, expected)
            paths[name] = target
            report["source_projects"].append(dict(name=name, parent=parent, projector=relative,
                projector_sha256=pin, source_sha256=sha(raw), output=target.name, exit_code=0))
            save()
        if a.compiler:
            for name, prefix, profile, relative, pin in BUILDS:
                source = out / (name + "-source")
                built = out / (name + "-build")
                run("partition-" + name, [sys.executable, "-I", "-B", runtime / "partition.py",
                    "--runtime", paths[name], "--name", profile, "--prefix", prefix, "--output", source])
                run("build-" + name, [sys.executable, "-I", "-B", runtime / "build.py",
                    "--manifest", source / "manifest.json", "--source-root", source,
                    "--compiler", a.compiler.resolve(), "--linker", a.linker.resolve(), "--output", built])
                expected = json.loads(bind(runtime / relative, pin))
                actual = json.loads((built / "build.json").read_bytes())
                require(actual["status"] == "PASS_NATIVE_BUILD_ONLY" and actual["link_exit"] == 0,
                        "native build did not complete: " + name)
                for key in ("source_sha256", "native_sha256", "compiler_sha256", "linker_sha256", "functions"):
                    require(actual[key] == expected[key], "original " + key + " mismatch: " + name)
                if "manifest_sha256" in expected:
                    require(actual["manifest_sha256"] == expected["manifest_sha256"],
                            "original manifest mismatch: " + name)
                old_units = expected.get("units", expected.get("object_pins"))
                require(len(actual["units"]) == len(old_units), "original unit count mismatch: " + name)
                for observed, old in zip(actual["units"], old_units):
                    require(all(observed.get(k) == v for k, v in old.items()),
                            "original source/object pin mismatch: " + name + "/" + old["name"])
                report["native_builds"].append(dict(name=name, original_receipt=relative,
                    original_receipt_sha256=pin, build_report_sha256=sha((built / "build.json").read_bytes()),
                    native_sha256=actual["native_sha256"], source_sha256=actual["source_sha256"],
                    objects_checked=len(old_units), all_original_unit_fields_equal=True,
                    binary=str((built / "heptatorch").relative_to(out))))
                save()
        for path, digest in inputs.items():
            require(sha(Path(path).read_bytes()) == digest, "input changed during reconstruction: " + path)
        report.update(status="PASS_NATIVE_BUILD_ONLY" if a.compiler else "SOURCE_CHECKED_NATIVE_NOT_RUN",
                      input_sha256=inputs, all_inputs_unchanged=True, compiler_executed=bool(a.compiler))
        save()
        print(json.dumps({k: report[k] for k in ("status", "runtime_executed", "runtime_qualified")}
                         | {"source_projects": len(report["source_projects"]),
                            "native_builds": len(report["native_builds"]), "output": str(out)}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error), input_sha256=inputs)
        save()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
