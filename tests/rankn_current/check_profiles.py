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
import shutil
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
    159: "rankn_views_command",
    160: "rankn_index_views_command",
    161: "rankn_shape_views_command",
    162: "rankn_gather_command",
    163: "rankn_fill_command",
    164: "rankn_f32_binary_command",
    165: "rankn_f64_binary_command",
    166: "rankn_f64_division_command",
    167: "rankn_f32_division_command",
    169: "rankn_f32_unary_command",
    170: "rankn_f64_unary_command",
    171: "rankn_f32_compare_command",
    172: "rankn_f64_compare_command",
    173: "rankn_f32_classify_command",
    174: "rankn_f64_classify_command",
    175: "rankn_f32_copysign_command",
    176: "rankn_f64_copysign_command",
    177: "rankn_f16_compare_command",
    178: "rankn_bf16_compare_command",
    179: "rankn_f16_classify_command",
    180: "rankn_bf16_classify_command",
}


PAIRED_DISPATCH = b'''fn @NAME@(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  f32_opcode:u64 = const() {"value":@FIRST@}
  f32_selected:bool = compare.eq(opcode,f32_opcode)
  branch f32_selected f32(r,o,s,rec,at,floor) f64_gate(r,o,s,rec,at,floor,opcode)
block f32(fr:readbuf,fo:mutbuf,fs:mutbuf,frec:u64,fat:u64,ffloor:u64)
  f32_result:u64 = call(fr,fo,fs,frec,fat,ffloor) {"function":"@FIRST_HANDLER@"}
  ret(f32_result)
block f64_gate(gr:readbuf,go:mutbuf,gs:mutbuf,grec:u64,gat:u64,gfloor:u64,gopcode:u64)
  f64_opcode:u64 = const() {"value":@SECOND@}
  f64_selected:bool = compare.eq(gopcode,f64_opcode)
  branch f64_selected f64(gr,go,gs,grec,gat,gfloor) previous(gr,go,gs,grec,gat,gfloor)
block f64(dr:readbuf,do:mutbuf,ds:mutbuf,drec:u64,dat:u64,dfloor:u64)
  f64_result:u64 = call(dr,do,ds,drec,dat,dfloor) {"function":"@SECOND_HANDLER@"}
  ret(f64_result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  prior:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"@PREVIOUS@"}
  ret(prior)
end
'''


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
    pending = list(reversed(opcodes))
    while pending:
        expected = pending.pop(0)
        need(name in bodies, "missing reachable dispatcher: " + name)
        body = bodies[name]
        blocks = re.split(rb"(?m)^block ", body)[1:]
        if len(blocks) == 5:
            need(expected in (172, 174, 176, 178, 180) and pending and pending[0] == expected - 1,
                 "one explicitly registered paired floating dispatcher")
            first = pending.pop(0)
            calls = re.findall(rb'\{"function":"(\w+)"\}', body)
            need(len(calls) == 4 and calls[0] == b"getr"
                 and calls[1] == HANDLERS[first].encode()
                 and calls[2] == HANDLERS[expected].encode()
                 and all(target.decode() in bodies for target in calls[1:]),
                 "both complete paired handlers and one inherited dispatcher")
            template = PAIRED_DISPATCH
            substitutions = {b"@NAME@": name.encode(), b"@FIRST@": str(first).encode(),
                             b"@SECOND@": str(expected).encode(), b"@PREVIOUS@": calls[-1],
                             b"@FIRST_HANDLER@": calls[1], b"@SECOND_HANDLER@": calls[2]}
            for marker, value in substitutions.items():
                template = template.replace(marker, value)
            need(body == template, "complete paired opcode/branch/argument/return semantics")
            routes.extend({"opcode": opcode, "dispatcher": name, "handler": HANDLERS[opcode]}
                          for opcode in (expected, first))
            name = calls[-1].decode()
            continue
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


def refuse_route_mutations(source, opcodes):
    """The real complete source must reject altered outer and inherited routes."""
    bodies = {match[1].decode(): match[0] for match in FUNCTION.finditer(source)}
    outer = bodies["command"]
    opcode = opcodes[-1]
    mutations = {
        "shadowed-outer-opcode": outer.replace(
            ('{"value":' + str(opcode) + '}').encode(), b'{"value":147}', 1),
        "wrong-outer-handler": outer.replace(
            HANDLERS[opcode].encode(), b"rankn_command", 1),
    }
    previous = re.findall(rb'\{"function":"(\w+)"\}', outer)[-1]
    mutations["skipped-inherited-routes"] = outer.replace(previous, b"rankn_previous_command", 1)
    if len(re.split(rb"(?m)^block ", outer)[1:]) == 5:
        mutations["wrong-first-paired-handler"] = outer.replace(
            HANDLERS[opcode - 1].encode(), b"rankn_command", 1)
        mutations["wrong-forwarded-paired-opcode"] = outer.replace(
            b"floor,opcode)", b"floor,at)", 1)
        mutations["inverted-second-paired-predicate"] = outer.replace(
            b"compare.eq(gopcode,f64_opcode)", b"compare.ne(gopcode,f64_opcode)", 1)
    for name, mutated in mutations.items():
        need(mutated != outer and source.count(outer) == 1, "effective route control: " + name)
        try:
            dispatch_chain(source.replace(outer, mutated, 1), opcodes)
        except ValueError:
            continue
        raise ValueError("altered complete dispatch chain accepted: " + name)
    return list(mutations)


def snapshot_source_gate(output, name, profile, destination, source):
    """Check the new whole-source path without changing older dispatch gates."""
    admission = json.loads((destination / 'composed/source-admission.json').read_bytes())
    need(profile['source_gate'] == 'complete_hia_snapshot_and_original_composer'
         and admission['snapshot_source_rejoined_exactly'] is True
         and admission['original_composer_reexecuted'] is True
         and admission['complete_parent_inverse'] is True
         and admission['whole_native_callgraph_acyclic'] is True
         and admission['all_new_direct_call_arities_verified'] is True,
         'complete frozen source and original composition admission')
    matches = list(FUNCTION.finditer(source))
    need(len(matches) == profile['functions'] and len({m[1] for m in matches}) == len(matches),
         'entire unique native function population')
    altered_root = output / (name + '-altered-source-root')
    relatives = set(profile['source_pins']) | {profile['composer'], profile['profile_file']}
    for filename in admission['inputs']:
        relatives.add(Path(filename).relative_to(ROOT).as_posix())
    for relative in sorted(relatives):
        target = altered_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    snapshot = altered_root / profile['snapshot_directory']
    index = json.loads((snapshot / 'source-index.json').read_bytes())
    candidates = [snapshot / row['path'] for row in index['parts']
                  if b'fn command(' in (snapshot / row['path']).read_bytes()]
    need(len(candidates) == 1, 'one complete dispatch source part')
    target = candidates[0]
    before = target.read_bytes()
    command = next(m[0] for m in FUNCTION.finditer(before) if m[1] == b'command')
    changed = command.replace(b'compare.eq(', b'compare.ne(', 1)
    need(changed != command and before.count(command) == 1, 'effective native dispatch mutation')
    target.write_bytes(before.replace(command, changed, 1))
    rejected_output = output / (name + '-altered-source-output')
    refusal = call(output, name + '-altered-source-refused', [
        '--profile', name, '--check-only', '--repo-root', altered_root,
        '--output', rejected_output], 1)
    need(b'complete source mismatch:' in refusal.stderr
         and not (rejected_output / 'composed').exists()
         and not (rejected_output / 'native').exists(),
         'changed native dispatch must fail before composition or compilation')
    return {'source_gate': profile['source_gate'], 'complete_parent_inverse': True,
            'original_composer_reexecuted': True, 'native_dispatch_mutation_refused': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", help="Check one explicit profile; omit to check every registered profile.")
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
    need(args.profile is None or args.profile in profiles, "selected profile is not registered")
    selected = profiles if args.profile is None else {args.profile: profiles[args.profile]}
    control_profile = registry["default_profile"] if args.profile is None else args.profile
    results = {}
    for name, profile in sorted(selected.items()):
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
                         "units": report["units_planned"]}
        snapshot = profile.get("source_gate") == "complete_hia_snapshot_and_original_composer"
        if snapshot:
            results[name].update(snapshot_source_gate(output, name, profile, destination, source))
        else:
            opcodes = profile.get("rankn_opcodes", list(range(147, profile["last_rankn_opcode"] + 1)))
            results[name]["routes"] = dispatch_chain(source, opcodes)
        if "profile_file" in profile:
            frozen_raw = (ROOT / profile["profile_file"]).read_bytes()
            frozen = json.loads(frozen_raw)
            manifest_raw = (destination / "source/manifest.json").read_bytes()
            need(digest(frozen_raw) == profile["profile_sha256"]
                 and digest(manifest_raw) == profile["manifest_sha256"] == frozen["manifest_sha256"]
                 == report["manifest_sha256"] == terminal["manifest_sha256"],
                 "standalone and unified builders must share the complete partition manifest")
            admission = json.loads((destination / "composed/source-admission.json").read_text())
            for field, expected in profile["admission_required_fields"].items():
                need(type(admission.get(field)) is type(expected) and admission[field] == expected,
                     "full parent admission retained: " + name + ":" + field)
            results[name]["manifest_sha256"] = digest(manifest_raw)
            if not snapshot:
                results[name]["route_controls"] = refuse_route_mutations(source, opcodes)

            altered_root = output / (name + "-altered-profile-root")
            portable = "tools/current_runtime/integrated_is_set_to1317_v1/"
            inputs = [portable + filename for filename in
                      ("partition_portable.py", "build_portable.py", "rng03.hepta", "owners.hepta")]
            inputs += [profile["composer"], profile["profile_file"]]
            for relative in inputs:
                target = altered_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            altered = altered_root / profile["profile_file"]
            altered.write_bytes(frozen_raw + b"\n")
            rejected_output = output / (name + "-altered-profile-output")
            rejection = call(output, name + "-altered-profile-refused", [
                "--profile", name, "--check-only", "--repo-root", altered_root,
                "--output", rejected_output], 1)
            need(b"SHA-256 mismatch:" in rejection.stderr
                 and profile["profile_file"].encode() in rejection.stderr
                 and not rejected_output.exists(), "altered frozen profile was not rejected before composition")
            results[name]["altered_profile_refused"] = True

    existing = output / "existing-output"
    existing.mkdir()
    sentinel = existing / "sentinel"
    sentinel.write_bytes(b"existing build output must remain unchanged\n")
    sentinel_before = sentinel.read_bytes()
    call(output, "existing-output-refused", ["--profile", control_profile, "--check-only", "--output", existing], 1)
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
    call(output, "wrong-tool-refused", ["--profile", control_profile, "--compiler", bad_compiler, "--linker", bad_compiler,
                                       "--output", rejected], 1)
    need(not marker.exists() and not rejected.exists(), "unrecognized native tool was invoked or created output")
    result = {"schema": "heptatorch.rankn-profile-source-tests.v1", "status": "PASS_SOURCE_PROFILES_ONLY",
              "default_profile": registry["default_profile"], "profiles": results,
              "selection": "all" if args.profile is None else args.profile,
              "registered_profiles": len(profiles), "profiles_checked": len(results),
              "negative_controls": ["existing-output", "unknown-profile", "wrong-native-tool"],
              "native_executed": False, "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    save(output / "report.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

