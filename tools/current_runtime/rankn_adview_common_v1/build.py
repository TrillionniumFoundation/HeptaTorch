#!/usr/bin/env python3
"""Cold-build the common typed AD-view image with complete parent custody."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARTITION = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
BUILDER = ROOT / "tools/current_runtime/linker_input32_v1/portable.py"
PINS = {
    PARTITION / "partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    PARTITION / "rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    PARTITION / "owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    BUILDER: "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    ROOT / "tools/stack_budget/inspect_stack.py": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
}


def identity(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("ordinary build input required: " + str(path))
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    inputs = sorted({p for p in HERE.rglob("*")
                     if p.is_file() and p.suffix in (".py", ".hepta", ".json")}
                    | set(PINS) | {PARTITION / "build_portable.py"})
    parent_reader_path = ROOT / "tests/native_extensions_v3/inherited_build.py"
    parent_raw = parent_reader_path.read_bytes()
    if hashlib.sha256(parent_raw).hexdigest() != "fc49213b0dc0283d92d8e1862e13ee36038d78f5779cb0f6b6fe18e0f3561ccd":
        raise ValueError("whole fixed 1952 build and source reader")
    reader = types.ModuleType("adview_original1952_build_reader")
    reader.__file__ = str(parent_reader_path)
    exec(compile(parent_raw, str(parent_reader_path), "exec"), reader.__dict__)
    parent = args.parent.resolve(strict=True)
    if parent.name != "runtime.hepta" or parent.parent.name != "native":
        raise ValueError("complete actual parent native build required")
    parent_binding = reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch")
    if parent_binding["source_sha256"] != "458ba1a03ea22cc7f81da031feb2281f609d61f9054de9238b598521548e7fbb":
        raise ValueError("complete fixed 1952 source")
    inputs.append(parent_reader_path)
    inventory = {str(p): identity(p) for p in inputs}
    for path, digest in PINS.items():
        if inventory[str(path)]["sha256"] != digest:
            raise ValueError("complete pinned build dependency: " + str(path))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)

    def run(program, values):
        subprocess.run([sys.executable, "-I", "-S", "-B", str(program), *map(str, values)],
                       cwd=ROOT, check=True)

    compose_args = ["--parent", args.parent.resolve(strict=True), "--output", output / "composed"]
    run(HERE / "compose.py", compose_args)
    admission = json.loads((output / "composed/source-admission.json").read_text())
    run(PARTITION / "partition_portable.py", [
        "--runtime", output / "composed/aggregate.hepta",
        "--rng", PARTITION / "rng03.hepta", "--owners", PARTITION / "owners.hepta",
        "--name", "common-adview1972-v1", "--prefix", "hiadview211", "--output", output / "source",
    ])
    run(BUILDER, [
        "--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", args.compiler.resolve(strict=True), "--linker", args.linker.resolve(strict=True),
        "--output", output / "native",
    ])
    report = json.loads((output / "native/build.json").read_text())
    if report["status"] != "PASS_NATIVE_BUILD_ONLY" or report["functions"] != admission["functions"]:
        raise ValueError("complete native successor build required")
    if report["objects_reused"] or not report["all_inputs_unchanged"]:
        raise ValueError("all native objects must be freshly compiled from unchanged inputs")
    if inventory != {str(p): identity(p) for p in inputs}:
        raise ValueError("candidate sources changed during build")
    if report["functions"] != 1972 or report["units_planned"] != 36:
        raise ValueError("complete 1972-function, 36-unit successor required")
    if reader.bind_current(parent.parent / "build.json", parent.parent / "heptatorch") != parent_binding:
        raise ValueError("complete actual parent build and source custody changed")
    artifact_reader = reader.load(ROOT / reader.COLD_PAIR, "common_adview_complete_artifacts", reader.COLD_PAIR_SHA)
    artifacts = artifact_reader.bind(output / "native", 1972, "hiadview211")
    result = {
        "schema": "heptatorch.common-adview.cold-build.v1", "status": "PASS_NATIVE_BUILD_ONLY",
        "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
        "functions": report["functions"], "units": report["units_planned"],
        "source_files": inventory, "source_admission": admission,
        "parent_build_directory": str(parent.parent), "parent_binding": parent_binding,
        "complete_native_artifacts": artifacts, "parent_native_acceptance_inherited": False,
        "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    (output / "candidate.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in
                     ("source_files", "source_admission", "parent_binding", "complete_native_artifacts")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
