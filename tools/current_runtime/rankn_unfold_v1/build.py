#!/usr/bin/env python3
"""Compose and cold-build native rank-N unfold227 from a pinned complete parent."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    for name, expected in TOOLS.items():
        if digest(getattr(args, name)) != expected:
            raise ValueError("fixed complete native tool: " + name)
    args.output.mkdir(parents=True, exist_ok=False)
    output = args.output.resolve()
    before = {str(path): digest(path) for path in (args.parent, args.compiler, args.linker,
              HERE / "compose.py", HERE / "kernels.hepta")}

    def run(path, *arguments):
        subprocess.run([sys.executable, "-I", "-S", "-B", str(path), *map(str, arguments)],
                       cwd=ROOT, check=True)

    run(HERE / "compose.py", "--parent", args.parent.resolve(), "--output", output / "composed")
    partition = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
    run(partition / "partition_portable.py", "--runtime", output / "composed/aggregate.hepta",
        "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
        "--name", "rankn-unfold227-v1", "--prefix", "hiaunfold227", "--output", output / "source")
    run(ROOT / "tools/current_runtime/linker_input32_v1/portable.py",
        "--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", args.compiler.resolve(), "--linker", args.linker.resolve(),
        "--output", output / "native")
    admission = json.loads((output / "composed/source-admission.json").read_text())
    build = json.loads((output / "native/build.json").read_text())
    if not (build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == admission["functions"]
            and build["source_sha256"] == admission["source_sha256"]
            and build["objects_reused"] is False and build["all_inputs_unchanged"] is True):
        raise ValueError("complete fresh additive native build required")
    if before != {path: digest(path) for path in before}:
        raise ValueError("whole source/tool inputs changed")
    report = dict(schema="heptatorch.rankn-unfold.cold-build.v1", status="PASS_NATIVE_BUILD_ONLY",
        functions=build["functions"], units=build["units_planned"],
        source_sha256=build["source_sha256"], native_sha256=build["native_sha256"],
        source_admission=admission, actual_build=str(output / "native/build.json"),
        actual_build_sha256=digest(output / "native/build.json"),
        source_and_tools=before, native_toolchain_rebuilt=False,
        runtime_qualified=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256",
          "functions", "units", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
