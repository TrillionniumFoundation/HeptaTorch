#!/usr/bin/env python3
"""Compose, partition and cold-build a pinned complete rank-N HIA runtime."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
CURRENT_PROFILE = "integrated1409"
PROFILES = {
    "join1454": {
        "composer": "tools/current_runtime/rankn_join_v1/compose.py",
        "source_sha256": "e130107549cedb69aae89c352593c15426c8c621bf42cc8506f219abcb28b933",
        "native_sha256": "900ec089c4d1c1e847a24fcfde753c7ed19e209722c08b1f657289ea213f20d8",
        "functions": 1454,
        "units": 28,
        "last_rankn_opcode": 156,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156
        ],
        "name": "rankn-join1454-v1",
        "prefix": "rankn_join1454",
        "composer_sha256": "a8087a83c33dcf4764abd0f66e5454b37ea5852ca28da4fa3706114c121fac85"
    },
    "kernels1466": {
        "composer": "tools/current_runtime/rankn_kernels_v1/compose.py",
        "source_sha256": "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180",
        "native_sha256": "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0",
        "functions": 1466,
        "units": 28,
        "last_rankn_opcode": 158,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156,
            157,
            158
        ],
        "name": "rankn-kernels1466-v1",
        "prefix": "rankn_kernels1466",
        "composer_sha256": "b9c5f07d669a08a235337ec1b7b2db3910fcff35658058a11c5f12ea844d7221"
    },
    "i64_unary1440": {
        "composer": "tools/current_runtime/rankn_i64_unary_v1/compose.py",
        "source_sha256": "4cd967037e59c427952d9fd0120644d0fc3e19a3e2f33126b997a9570a871c25",
        "native_sha256": "71668280df69fe3bb0c9b1408be6db2bce821d514d406c447d5110220fbcf06d",
        "functions": 1440,
        "units": 28,
        "last_rankn_opcode": 157,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            157
        ],
        "name": "rankn-i64-unary1440-v1",
        "prefix": "rankn_i64_unary1440",
        "composer_sha256": "0a4599cc966f5701f47e226f15da1948d98b55cab8c1e48082c8a84817041a2c"
    },
    "i64_bitwise1440": {
        "composer": "tools/current_runtime/rankn_i64_bitwise_v1/compose.py",
        "source_sha256": "e286f33b179e16a626cc10be9b2267070e5006154423bf59ae510a8fd7c22b51",
        "native_sha256": "c9e398936f24edadef2f5bbee9ea9e00ff1f06fac93efd0651eeb7b3d6861fa8",
        "functions": 1440,
        "units": 28,
        "last_rankn_opcode": 158,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            158
        ],
        "name": "rankn-i64-bitwise1440-v1",
        "prefix": "rankn_i64_bitwise1440",
        "composer_sha256": "3dfe69813b8a1299485802538666fd2e35f19ec7745534ee749efb701a6bc241"
    },
    "index_select1434": {
        "composer": "tools/current_runtime/rankn_index_select_v1/compose.py",
        "composer_sha256": "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f",
        "source_sha256": "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7",
        "native_sha256": "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7",
        "functions": 1434,
        "units": 27,
        "last_rankn_opcode": 154,
        "name": "rankn-index-select1434-v1",
        "prefix": "rankn_index_select1434",
    },
    "compare1421": {
        "composer": "tools/current_runtime/rankn_i64_compare_v1/compose.py",
        "composer_sha256": "07815931315a400e27f29db611b8163870e741a3a32a17580fcb15247fb2c541",
        "source_sha256": "62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4",
        "native_sha256": "67dda91667b66ba72a978cd53efe4b65399eb941e884afbd602a5b17ce007867",
        "functions": 1421,
        "units": 27,
        "last_rankn_opcode": 153,
        "name": "rankn-i64-compare1421-v1",
        "prefix": "rankn_i64_compare1421",
    },
    "integrated1409": {
        "composer": "tools/current_runtime/rankn_i64_integrated1409_v1/compose.py",
        "composer_sha256": "4dc2d9f8ca5cbbf3316d3a66057786b8e183eae945b1d4c48a5881933ed93eae",
        "source_sha256": "5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c",
        "native_sha256": "c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5",
        "functions": 1409,
        "units": 27,
        "last_rankn_opcode": 152,
        "name": "rankn-i64-integrated1409-v1",
        "prefix": "rankn_i64_integrated1409",
    },
}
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


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, digest):
    require(path.is_file() and not path.is_symlink(), "regular input file required: " + str(path))
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            "SHA-256 mismatch: " + str(path))


def run_phase(name, script, arguments, root):
    print("rankn-current: " + name, flush=True)
    result = subprocess.run([sys.executable, "-I", "-S", "-B", str(script),
                             *map(str, arguments)], cwd=root, check=False)
    require(result.returncode == 0,
            name + " failed with exit status " + str(result.returncode))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=sorted(PROFILES), default=CURRENT_PROFILE,
                        help="Complete source profile (default: %(default)s).")
    parser.add_argument("--output", type=Path,
                        help="New directory; existing output directories are never reused.")
    parser.add_argument("--list-profiles", action="store_true",
                        help="Print the fixed source/build profiles without reading or creating build output.")
    parser.add_argument("--compiler", type=Path, help="Pinned stack-module-compiler executable.")
    parser.add_argument("--linker", type=Path, help="Pinned stack-linker-session executable.")
    parser.add_argument("--check-only", action="store_true",
                        help="Check complete source and partitions without invoking native tools.")
    parser.add_argument("--repo-root", type=Path, default=ROOT,
                        help="Repository root (normally inferred from this installed script).")
    args = parser.parse_args(argv)
    if args.list_profiles:
        print(json.dumps({"schema": "heptatorch.rankn-build-profiles.v1",
                          "default_profile": CURRENT_PROFILE,
                          "profiles": PROFILES, "native_executed": False}, sort_keys=True))
        return 0
    if args.output is None:
        parser.error("--output is required unless --list-profiles is selected")
    output = None
    try:
        require(not sys.flags.optimize, "run Python without -O or -OO")
        require(args.check_only or (args.compiler is not None and args.linker is not None),
                "a cold build requires both --compiler and --linker; use --check-only for source checks")
        root = args.repo_root.resolve(strict=True)
        profile = PROFILES[args.profile]
        composer = root / profile["composer"]
        pins = dict(SOURCE_PINS)
        pins[profile["composer"]] = profile["composer_sha256"]
        for relative, digest in pins.items():
            check_file(root / relative, digest)
        tools = {}
        if not args.check_only:
            for role in TOOL_PINS:
                path = getattr(args, role).resolve(strict=True)
                check_file(path, TOOL_PINS[role])
                require(os.access(path, os.X_OK), "native tool is not executable: " + str(path))
                tools[role] = path
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=False)
        portable = root / PORTABLE
        run_phase("compose " + args.profile, composer, ["--output", output / "composed"], root)
        admission = json.loads((output / "composed/source-admission.json").read_text())
        require(admission["source_sha256"] == profile["source_sha256"]
                and admission["functions"] == profile["functions"], "unexpected complete composed source")
        check_file(output / "composed/aggregate.hepta", profile["source_sha256"])
        run_phase("partition complete source", portable / "partition_portable.py", [
            "--runtime", output / "composed/aggregate.hepta",
            "--rng", portable / "rng03.hepta", "--owners", portable / "owners.hepta",
            "--name", profile["name"], "--prefix", profile["prefix"],
            "--output", output / "source",
        ], root)
        arguments = ["--manifest", output / "source/manifest.json",
                     "--source-root", output / "source", "--output", output / "native"]
        if args.check_only:
            arguments.append("--check-only")
        else:
            arguments.extend(["--compiler", tools["compiler"], "--linker", tools["linker"]])
        run_phase("check source" if args.check_only else "cold compile and link",
                  portable / "build_portable.py", arguments, root)
        report_path = output / "native/build.json"
        report = json.loads(report_path.read_text())
        expected_status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if args.check_only else "PASS_NATIVE_BUILD_ONLY"
        require(report["status"] == expected_status and report["all_inputs_unchanged"]
                and report["objects_reused"] is False, "incomplete source/build result")
        require(report["source_sha256"] == profile["source_sha256"]
                and report["functions"] == profile["functions"]
                and report["units_planned"] == profile["units"], "unexpected complete build population")
        if not args.check_only:
            require(report["native_sha256"] == profile["native_sha256"], "cold image differs from the selected profile")
            check_file(output / "native/heptatorch", profile["native_sha256"])
        for relative, digest in pins.items():
            check_file(root / relative, digest)
        print(json.dumps({"status": expected_status, "profile": args.profile,
                          "source_sha256": report["source_sha256"],
                          "native_sha256": report.get("native_sha256"),
                          "build_report": str(report_path),
                          "executable": None if args.check_only else str(output / "native/heptatorch"),
                          "runtime_qualified": False}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("rankn-current: " + str(error), file=sys.stderr)
        if output is not None and output.exists():
            print("rankn-current: retained output at " + str(output), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("rankn-current: interrupted; incomplete output has been retained", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
