#!/usr/bin/env python3
"""Cold-build the two-function empty-geometry repair over an explicitly bound parent."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PORTABLE = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
PINS = {
    "partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "output", "compiler", "linker"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--parent-sha256", required=True)
    args = parser.parse_args()
    for name, expected in PINS.items():
        if digest(PORTABLE / name) != expected:
            raise ValueError("pinned portable source changed: " + name)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    phases = [
        ("compose", HERE / "compose.py", ["--parent", args.parent.resolve(), "--parent-sha256", args.parent_sha256,
                                          "--output", output / "composed"]),
        ("partition", PORTABLE / "partition_portable.py", ["--runtime", output / "composed/aggregate.hepta",
            "--rng", PORTABLE / "rng03.hepta", "--owners", PORTABLE / "owners.hepta", "--name", "rankn_empty_geometry",
            "--prefix", "emptygeo", "--output", output / "source"]),
        ("cold-build", PORTABLE / "build_portable.py", ["--manifest", output / "source/manifest.json",
            "--source-root", output / "source", "--compiler", args.compiler.resolve(), "--linker", args.linker.resolve(),
            "--output", output / "native"]),
    ]
    for label, program, arguments in phases:
        with (output / (label + ".stdout")).open("xb") as stdout, (output / (label + ".stderr")).open("xb") as stderr:
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(program), *map(str, arguments)],
                                     cwd=ROOT, stdout=stdout, stderr=stderr, check=False)
        print(json.dumps(dict(phase=label, exit_code=process.returncode)), flush=True)
        if process.returncode:
            raise RuntimeError("phase failed; full streams retained: " + str(output / (label + ".stderr")))
    admission = json.loads((output / "composed/source-admission.json").read_text())
    build = json.loads((output / "native/build.json").read_text())
    if not (build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] is True
            and build["objects_reused"] is False and build["source_sha256"] == admission["source_sha256"]
            and build["functions"] == admission["functions"]):
        raise ValueError("complete native source build required")
    report = dict(status="PASS_EMPTY_GEOMETRY_COLD_BUILD", source_sha256=admission["source_sha256"],
                  parent_source_sha256=admission["parent_source_sha256"], native_sha256=build["native_sha256"],
                  functions=build["functions"], objects=len(build["units"]), complete_parent_inverse=True,
                  native_build_report=str(output / "native/build.json"), runtime_qualified=False)
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
