#!/usr/bin/env python3
"""Cold-build the raw-Bool rank-N flip successor using the pinned native HIA tools."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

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
    if path.is_symlink() or not path.is_file():
        raise ValueError("ordinary build input required: " + str(path))
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    selected = [Path(__file__).resolve(), *sorted(HERE.rglob("*.hepta")), HERE / "compose.py",
                *PINS, PARTITION / "build_portable.py"]
    selected += [args.parent.resolve(strict=True),args.compiler.resolve(strict=True),args.linker.resolve(strict=True)]
    if args.baseline is not None:
        selected.append(args.baseline.resolve(strict=True))
    inventory = {str(p): identity(p) for p in selected}
    for path, digest in PINS.items():
        if inventory[str(path)]["sha256"] != digest:
            raise ValueError("fixed entire build dependency: " + str(path))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    def run(program, values):
        subprocess.run([sys.executable, "-I", "-S", "-B", str(program), *map(str, values)], cwd=ROOT, check=True)
    compose_args = ["--parent",args.parent.resolve(strict=True),"--output",output/"composed"]
    if args.baseline is not None:
        compose_args += ["--baseline",args.baseline.resolve(strict=True)]
    run(HERE/"compose.py",compose_args)
    admission = json.loads((output / "composed/source-admission.json").read_text())
    run(PARTITION / "partition_portable.py", ["--runtime", output / "composed/aggregate.hepta",
        "--rng", PARTITION / "rng03.hepta", "--owners", PARTITION / "owners.hepta",
        "--name", "rankn-flip-rawbool-v2", "--prefix", "hiarawflip", "--output", output / "source"])
    run(BUILDER, ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
        "--compiler", args.compiler.resolve(strict=True), "--linker", args.linker.resolve(strict=True),
        "--output", output / "native"])
    report = json.loads((output / "native/build.json").read_text())
    if report["status"] != "PASS_NATIVE_BUILD_ONLY" or report["functions"] != admission["functions"]:
        raise ValueError("complete fresh native candidate build required")
    if report["objects_reused"] or not report["all_inputs_unchanged"]:
        raise ValueError("fresh unchanged complete inputs required")
    if inventory != {str(p): identity(p) for p in selected}:
        raise ValueError("candidate build source changed")
    result = dict(schema="heptatorch.rankn-flip-rawbool.cold-build.v2", status="PASS_NATIVE_BUILD_ONLY",
        source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
        functions=report["functions"], units=report["units_planned"], source_files=inventory,
        source_admission_sha256=hashlib.sha256((output / "composed/source-admission.json").read_bytes()).hexdigest(),
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    (output / "candidate.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k != "source_files"}, sort_keys=True))


if __name__ == "__main__":
    main()
