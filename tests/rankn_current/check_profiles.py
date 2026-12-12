#!/usr/bin/env python3
"""Exercise all registered complete source profiles and their dispatch chains.

This is a source/build-entry regression gate. It does not execute a HIA image,
compare numerical results, or replace any runtime qualification.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / "tools/current_runtime/rankn_current/build.py"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
HANDLERS = {
    147: "rankn_command",
    148: "rankn_i64_reduce_command",
    149: "rankn_i64_binary_command",
    150: "rankn_i64_default_command",
    151: "rankn_i64_dim_command",
    152: "rankn_i64_multi_command",
    153: "rankn_i64_compare_command",
    154: "rankn_index_select_command",
    156: "rankn_join_command",
    157: "rankn_i64_unary_command",
    158: "rankn_i64_bitwise_command",
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, document):
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")


def call(output, name, arguments, expected_exit):
    command = [sys.executable, "-I", "-S", "-B", str(BUILDER), *map(str, arguments)]
    process = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    (output / (name + ".stdout")).write_bytes(process.stdout)
    (output / (name + ".stderr")).write_bytes(process.stderr)
    receipt = {"command": command, "exit_code": process.returncode,
               "stdout_sha256": digest(process.stdout), "stderr_sha256": digest(process.stderr),
               "stdout_bytes": len(process.stdout), "stderr_bytes": len(process.stderr)}
    save(output / (name + ".process.json"), receipt)
    need(process.returncode == expected_exit, name + ": unexpected actual process exit")
    return process


def dispatch_chain(source, opcodes):
    need(isinstance(opcodes, list) and len(opcodes) > 0
         and opcodes == sorted(set(opcodes))
         and all(type(opcode) is int and opcode in HANDLERS for opcode in opcodes),
         "one ordered registered opcode set")
    matches = list(FUNCTION.finditer(source))
    bodies = {m[1].decode(): m[0] for m in matches}
    need(len(bodies) == len(matches), "duplicate HIA function")
    name = "command"
    routes = []
    for expected in reversed(opcodes):
        need(name in bodies, "missing reachable dispatcher: " + name)
        body = bodies[name]
        blocks = re.split(rb"(?m)^block ", body)[1:]
        need(len(blocks) == 3, "expected one outer dispatch branch: " + name)
        start = blocks[0]
        read = re.search(rb'  (\w+):u64 = call\(r,rec\) \{"function":"getr"\}', start)
        constant = re.search(rb'  (\w+):u64 = const\(\) \{"value":(\d+)\}', start)
        comparison = re.search(rb'  (\w+):bool = compare.eq\((\w+),(\w+)\)', start)
        branch = re.search(rb'  branch (\w+) (\w+)\(r,o,s,rec,at,floor\) previous\(r,o,s,rec,at,floor\)', start)
        need(read is not None and constant is not None and comparison is not None and branch is not None,
             "incomplete opcode read/compare/branch: " + name)
        need(int(constant[2]) == expected and comparison[2] == read[1]
             and comparison[3] == constant[1] and branch[1] == comparison[1],
             "unreachable or shadowed opcode: " + str(expected))
        need(blocks[1].startswith(branch[2] + b"(") and blocks[2].startswith(b"previous("),
             "dispatch successors disagree with branch")
        selected = re.findall(rb'\{"function":"(\w+)"\}', blocks[1])
        previous = re.findall(rb'\{"function":"(\w+)"\}', blocks[2])
        need(selected == [HANDLERS[expected].encode()] and selected[0].decode() in bodies,
             "wrong or missing opcode handler: " + str(expected))
        need(len(previous) == 1, "one inherited dispatcher is required")
        routes.append({"opcode": expected, "dispatcher": name, "handler": selected[0].decode()})
        name = previous[0].decode()
    need(name == "rankn_previous_command" and name in bodies,
         "complete rank-N chain must retain the original legacy dispatcher")
    return routes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must be enabled")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    listing = call(output, "profiles", ["--list-profiles"], 0)
    registry = json.loads(listing.stdout)
    need(not listing.stderr and registry["native_executed"] is False,
         "profile discovery must not run a native image")
    profiles = registry["profiles"]
    need(registry["default_profile"] in profiles, "default profile is not registered")
    results = {}
    for name, profile in sorted(profiles.items()):
        print("source-profile: " + name, flush=True)
        destination = output / name
        process = call(output, name, ["--profile", name, "--check-only", "--output", destination], 0)
        terminal = json.loads(process.stdout.splitlines()[-1])
        report = json.loads((destination / "native/build.json").read_text())
        source = (destination / "source/runtime.hepta").read_bytes()
        need(not process.stderr and terminal["status"] == report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN",
             "source-only status must remain explicit")
        need(terminal["executable"] is None and terminal["native_sha256"] is None
             and terminal["runtime_qualified"] is False and not (destination / "native/heptatorch").exists(),
             "source-only check must never produce or qualify an executable")
        need(digest(source) == terminal["source_sha256"] == report["source_sha256"] == profile["source_sha256"],
             "complete composed/partitioned source identity")
        need(report["functions"] == profile["functions"] and report["units_planned"] == profile["units"],
             "complete registered function and partition population")
        need(report["objects_reused"] is False and report["all_inputs_unchanged"] is True,
             "source check must cover fresh unchanged inputs")
        results[name] = {"source_sha256": digest(source), "functions": report["functions"],
                         "units": report["units_planned"],
                         "routes": dispatch_chain(source, profile.get("rankn_opcodes",
                             list(range(147, profile["last_rankn_opcode"] + 1))))}

    existing = output / "existing-output"
    existing.mkdir()
    sentinel = existing / "sentinel"
    sentinel.write_bytes(b"existing build output must remain unchanged\n")
    sentinel_before = sentinel.read_bytes()
    call(output, "existing-output-refused", ["--check-only", "--output", existing], 1)
    need(sentinel.read_bytes() == sentinel_before and sorted(p.name for p in existing.iterdir()) == ["sentinel"],
         "refused existing output was modified")

    unknown = output / "unknown-profile-output"
    call(output, "unknown-profile-refused", ["--profile", "not-a-registered-profile", "--check-only",
                                            "--output", unknown], 2)
    need(not unknown.exists(), "unknown profile created output")

    bad_compiler = output / "wrong-compiler"
    marker = output / "wrong-compiler-executed"
    bad_compiler.write_text("#!/bin/sh\nprintf unexpected > " + shlex.quote(str(marker)) + "\n")
    bad_compiler.chmod(0o755)
    rejected = output / "wrong-tool-output"
    call(output, "wrong-tool-refused", ["--compiler", bad_compiler, "--linker", bad_compiler,
                                       "--output", rejected], 1)
    need(not marker.exists() and not rejected.exists(), "unrecognized native tool was invoked or created output")
    result = {"schema": "heptatorch.rankn-profile-source-tests.v1", "status": "PASS_SOURCE_PROFILES_ONLY",
              "default_profile": registry["default_profile"], "profiles": results,
              "negative_controls": ["existing-output", "unknown-profile", "wrong-native-tool"],
              "native_executed": False, "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    save(output / "report.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
