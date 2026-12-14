#!/usr/bin/env python3
"""Cold-build the fixed combined1877 HIA image with the explicit 32 MiB linker."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE_SHA256 = "31b4678097a2be2c47095c3ad481022ac37e91486017203c9011dd7517538152"
PARTITION = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
BUILDER = ROOT / "tools/current_runtime/linker_input32_v1/portable.py"
PINS = {
    "partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def check(path, digest):
    need(path.is_file() and not path.is_symlink(), "ordinary file: " + str(path))
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == digest, "complete fixed bytes: " + str(path))
    return raw


def run(path, arguments):
    subprocess.run([sys.executable, "-I", "-S", "-B", str(path), *map(str, arguments)],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--float-source", type=Path, required=True)
    parser.add_argument("--closure-source", type=Path)
    parser.add_argument("--base-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    profile = json.loads(check(HERE / "profile.json", PROFILE_SHA256))
    check(HERE / "compose.py", profile["composer_sha256"])
    for name, digest in profile["hia_sources"].items():
        check(HERE / name, digest)
    for name, digest in PINS.items():
        check(PARTITION / name, digest)
    check(BUILDER, BUILDER_SHA256)
    native_tools = {}
    if not args.check_only:
        need(args.compiler is not None and args.linker is not None, "both fixed native tools required")
        for name, digest in TOOLS.items():
            path = getattr(args, name).resolve(strict=True)
            check(path, digest)
            need(os.access(path, os.X_OK), "executable native tool")
            native_tools[name] = path
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    parents = ["--float-source", args.float_source.resolve(strict=True)]
    for name in ("closure_source", "base_source"):
        value = getattr(args, name)
        if value is not None:
            parents.extend(("--" + name.replace("_", "-"), value.resolve(strict=True)))
    run(HERE / "compose.py", parents + ["--output", output / "composed"])
    check(output / "composed/aggregate.hepta", profile["source_sha256"])
    admission = json.loads((output / "composed/source-admission.json").read_text())
    need(admission["complete_parent_inverse"] is True and admission["functions"] == profile["functions"],
         "complete source population and byte inverse")
    for name, parent in profile["parent_sources"].items():
        inverse = admission["standalone_inverses"][name]
        need(inverse["entire_byte_inverse"] is True and inverse["sha256"] == parent["sha256"]
             and inverse["functions"] == parent["functions"], "complete parent inverse: " + name)
    run(PARTITION / "partition_portable.py", [
        "--runtime", output / "composed/aggregate.hepta",
        "--rng", PARTITION / "rng03.hepta", "--owners", PARTITION / "owners.hepta",
        "--name", profile["name"], "--prefix", profile["prefix"], "--output", output / "source",
    ])
    check(output / "source/manifest.json", profile["manifest_sha256"])
    arguments = ["--manifest", output / "source/manifest.json",
                 "--source-root", output / "source", "--output", output / "native"]
    arguments += (["--check-only"] if args.check_only else
                  ["--compiler", native_tools["compiler"], "--linker", native_tools["linker"]])
    run(BUILDER, arguments)
    report = json.loads((output / "native/build.json").read_text())
    status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if args.check_only else "PASS_NATIVE_BUILD_ONLY"
    need(report["status"] == status and report["objects_reused"] is False
         and report["all_inputs_unchanged"] is True, "fresh complete build with unchanged inputs")
    need(report["functions"] == profile["functions"] and report["units_planned"] == profile["units"],
         "complete fixed source and unit populations")
    if not args.check_only:
        check(output / "native/heptatorch", profile["native_sha256"])
        need(report["native_sha256"] == profile["native_sha256"]
             and report["native_bytes"] == profile["native_bytes"], "exact fixed native image")
        need((output / "native/link.request.bin").stat().st_size == profile["link_request_bytes"],
             "entire fixed linker request extent")
    for path, identity in admission["inputs"].items():
        check(Path(path), identity["sha256"])
    check(HERE / "profile.json", PROFILE_SHA256)
    print(json.dumps(dict(status=status, functions=profile["functions"], units=profile["units"],
                          source_sha256=profile["source_sha256"],
                          native_sha256=report.get("native_sha256"),
                          build_report=str(output / "native/build.json"),
                          runtime_qualified=False, full_pytorch_rewrite_complete=False), sort_keys=True))


if __name__ == "__main__":
    main()

