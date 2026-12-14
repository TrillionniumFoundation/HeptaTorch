#!/usr/bin/env python3
"""Cold-build the fixed complete floating/half image from complete HIA."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE_SHA256 = "e2c0deb7286695343de50c1715d00b890a926a265990e606e5bc40430e2b5164"
PORTABLE = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
PINS = {
    "partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
TOOLS = {"compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
         "linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"}


def check(path, digest):
    assert path.is_file() and not path.is_symlink(), str(path)
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest, str(path)
    return raw


def run(path, arguments):
    subprocess.run([sys.executable, "-I", "-S", "-B", str(path), *map(str, arguments)], cwd=ROOT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--copysign", type=Path)
    p.add_argument("--half-compare", type=Path)
    p.add_argument("--half-classify", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--compiler", type=Path)
    p.add_argument("--linker", type=Path)
    p.add_argument("--check-only", action="store_true")
    a = p.parse_args()
    assert __debug__, "assertions enabled"
    profile = json.loads(check(HERE / "profile.json", PROFILE_SHA256))
    check(HERE / "compose.py", profile["composer_sha256"])
    check(HERE / "parents.json", profile["parents_sha256"])
    for name, digest in PINS.items():
        check(PORTABLE / name, digest)
    native_tools = {}
    if not a.check_only:
        assert a.compiler is not None and a.linker is not None, "both native tools required"
        for name, digest in TOOLS.items():
            path = getattr(a, name).resolve(strict=True)
            check(path, digest)
            assert os.access(path, os.X_OK), "executable native tool"
            native_tools[name] = path
    output = a.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    selected = dict(copysign=a.copysign, half_compare=a.half_compare, half_classify=a.half_classify)
    assert all(value is None for value in selected.values()) or all(value is not None for value in selected.values())
    parent_args = [item for name, value in selected.items() if value is not None
                   for item in ("--" + name.replace("_", "-"), value.resolve())]
    run(HERE / "compose.py", ["--output", output / "composed", *parent_args])
    check(output / "composed/aggregate.hepta", profile["source_sha256"])
    admission = json.loads((output / "composed/source-admission.json").read_text())
    assert admission["complete_parent_inverse"] and admission["functions"] == profile["functions"]
    assert set(admission["standalone_inverses"]) == {"copysign", "half_compare", "half_classify"}
    assert all(row["entire_byte_inverse"] for row in admission["standalone_inverses"].values())
    run(PORTABLE / "partition_portable.py", ["--runtime", output / "composed/aggregate.hepta", "--rng", PORTABLE / "rng03.hepta",
        "--owners", PORTABLE / "owners.hepta", "--name", profile["name"], "--prefix", profile["prefix"], "--output", output / "source"])
    check(output / "source/manifest.json", profile["manifest_sha256"])
    arguments = ["--manifest", output / "source/manifest.json", "--source-root", output / "source", "--output", output / "native"]
    arguments += ["--check-only"] if a.check_only else ["--compiler", native_tools["compiler"], "--linker", native_tools["linker"]]
    run(PORTABLE / "build_portable.py", arguments)
    report = json.loads((output / "native/build.json").read_text())
    status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if a.check_only else "PASS_NATIVE_BUILD_ONLY"
    assert report["status"] == status and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
    assert report["functions"] == profile["functions"] and report["units_planned"] == profile["units"]
    if not a.check_only:
        check(output / "native/heptatorch", profile["native_sha256"])
        assert report["native_sha256"] == profile["native_sha256"]
    for identity_set in (admission["inputs"], admission["parent_inputs"]):
        for path, identity in identity_set.items():
            check(Path(path), identity["sha256"])
    check(HERE / "profile.json", PROFILE_SHA256)
    print(json.dumps(dict(status=status, functions=profile["functions"], units=profile["units"],
        source_sha256=profile["source_sha256"], native_sha256=report.get("native_sha256"),
        build_report=str(output / "native/build.json"), runtime_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
