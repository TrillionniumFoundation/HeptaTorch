#!/usr/bin/env python3
"""Cold-build only the pinned standalone native rank-N float-arithmetic1551 profile."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE_SHA256 = "b45f1a6450906aad56fea540fed4116369df2d4ccd37cb2e15b0a76dae0fad87"
PORTABLE = "tools/current_runtime/integrated_is_set_to1317_v1"
SOURCE_PINS = {
    PORTABLE + "/partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    PORTABLE + "/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    PORTABLE + "/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    PORTABLE + "/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
TOOL_PINS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def check(path, digest):
    need(path.is_file() and not path.is_symlink(), "regular input required: " + str(path))
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == digest, "exact source identity: " + str(path))
    return raw


def run_phase(label, script, arguments):
    print("rankn-float-arithmetic: " + label, flush=True)
    result = subprocess.run([sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)],
                            cwd=ROOT, check=False)
    need(result.returncode == 0, label + " failed with status " + str(result.returncode))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--f32-parent", type=Path, help="Entire fixed binary1525 source.")
    parser.add_argument("--f64-parent", type=Path, help="Entire fixed binary1539 source.")
    args = parser.parse_args()
    output = None
    try:
        need(__debug__, "run without Python optimization")
        profile = json.loads(check(HERE / "profile.json", PROFILE_SHA256))
        need(profile["schema"] == "heptatorch.rankn-float-arithmetic.profile.v1", "fixed standalone profile")
        pins = dict(SOURCE_PINS)
        pins["tools/current_runtime/rankn_float_arithmetic_v1/compose.py"] = profile["composer_sha256"]
        check(HERE / "parents.json", profile["parents_sha256"])
        for relative, digest in pins.items():
            check(ROOT / relative, digest)
        need(args.check_only or args.compiler is not None and args.linker is not None,
             "both pinned native tools are required for a cold build")
        tools = {}
        if not args.check_only:
            for role, digest in TOOL_PINS.items():
                path = getattr(args, role).resolve(strict=True)
                check(path, digest)
                need(os.access(path, os.X_OK), "native tool is not executable: " + str(path))
                tools[role] = path
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=False)
        compose_args = ["--output", output / "composed"]
        for dtype in ("f32", "f64"):
            parent = getattr(args, dtype + "_parent")
            if parent is not None:
                compose_args += ["--" + dtype + "-parent", parent.resolve(strict=True)]
        run_phase("compose complete source", HERE / "compose.py", compose_args)
        admission = json.loads((output / "composed/source-admission.json").read_text())
        need(admission["complete_parent_inverse"] is True and admission["complete_secondary_parent_inverse"] is True and admission["functions"] == profile["functions"]
             and admission["source_sha256"] == profile["source_sha256"], "complete frozen source and parent inverse")
        check(output / "composed/aggregate.hepta", profile["source_sha256"])
        portable = ROOT / PORTABLE
        run_phase("partition complete source", portable / "partition_portable.py", [
            "--runtime", output / "composed/aggregate.hepta", "--rng", portable / "rng03.hepta",
            "--owners", portable / "owners.hepta", "--name", profile["name"],
            "--prefix", profile["prefix"], "--output", output / "source"])
        check(output / "source/manifest.json", profile["manifest_sha256"])
        arguments = ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
                     "--output", output / "native"]
        if args.check_only:
            arguments.append("--check-only")
        else:
            arguments += ["--compiler", tools["compiler"], "--linker", tools["linker"]]
        run_phase("source admission" if args.check_only else "cold compile and link", portable / "build_portable.py", arguments)
        report_path = output / "native/build.json"
        report = json.loads(report_path.read_text())
        status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if args.check_only else "PASS_NATIVE_BUILD_ONLY"
        need(report["status"] == status and report["all_inputs_unchanged"] is True
             and report["objects_reused"] is False, "complete source/cold build gate")
        need(report["source_sha256"] == profile["source_sha256"]
             and report["manifest_sha256"] == profile["manifest_sha256"]
             and report["functions"] == profile["functions"] and report["units_planned"] == profile["units"],
             "exact complete standalone profile population")
        if not args.check_only:
            need(report["native_sha256"] == profile["native_sha256"], "cold linked image must reproduce the frozen ELF")
            check(output / "native/heptatorch", profile["native_sha256"])
        for identities in (admission["parent_inputs"], admission["inputs"]):
            for path, identity in identities.items():
                check(Path(path), identity["sha256"])
        for relative, digest in pins.items():
            check(ROOT / relative, digest)
        check(HERE / "profile.json", PROFILE_SHA256)
        print(json.dumps(dict(status=status, source_sha256=profile["source_sha256"],
                              native_sha256=report.get("native_sha256"), functions=profile["functions"],
                              build_report=str(report_path), runtime_qualified=False), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("rankn-float-arithmetic: " + str(error), file=sys.stderr)
        if output is not None and output.exists():
            print("rankn-float-arithmetic: retained incomplete output at " + str(output), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
