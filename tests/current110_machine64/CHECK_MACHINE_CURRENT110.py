#!/usr/bin/env python3
"""Pure adapter/algorithm regressions; does not compile, link, or execute an image."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def gitpin(raw):
    return {**pin(raw), "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def whole(path, expected):
    raw = path.read_bytes()
    need(pin(raw) == expected, "whole checker input: " + str(path))
    return raw


def inverse(value, before, after):
    need(value["before"]["whole_utf8"].encode() == before and value["after"]["whole_utf8"].encode() == after,
         "entire original and current inverse bodies")
    need({k: value["before"][k] for k in gitpin(before)} == gitpin(before)
         and {k: value["after"][k] for k in gitpin(after)} == gitpin(after), "inverse full body pins")
    current = before
    for e in value["edits"]:
        need(gitpin(current) == e["input"], "complete inverse input")
        a, b, at = e["before_utf8"].encode(), e["after_utf8"].encode(), e["offset"]
        need(current[at:at + len(a)] == a, "complete forward preimage")
        current = current[:at] + b + current[at + len(a):]
        need(gitpin(current) == e["output"], "complete forward output")
    need(current == after, "entire forward result")
    for e in reversed(value["edits"]):
        a, b, at = e["before_utf8"].encode(), e["after_utf8"].encode(), e["offset"]
        need(gitpin(current) == e["output"] and current[at:at + len(b)] == b, "complete reverse preimage")
        current = current[:at] + a + current[at + len(b):]
        need(gitpin(current) == e["input"], "complete reverse output")
    need(current == before and len(value["edits"]) == 4, "entire four-gap inverse result")


def selected(raw, names, constants=()):
    tree = ast.parse(raw)
    body = []
    for name in constants:
        rows = [n for n in tree.body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name]
        need(len(rows) == 1, "one literal constant " + name)
        ast.literal_eval(rows[0].value)
        body.append(rows[0])
    for name in names:
        rows = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(rows) == 1, "one full function " + name)
        body.append(rows[0])
    m = types.ModuleType("_pure_machine_adapter_under_test")
    m.__dict__.update(ast=ast, hashlib=hashlib, json=json, os=os, Path=Path, stat=stat,
                      struct=struct, sys=sys, types=types)
    exec(compile(ast.Module(body=body, type_ignores=[]), "<exact-pure-machine-functions>", "exec",
                 dont_inherit=True, optimize=0), m.__dict__)
    return m


def elf_fixture(names, calls, imports=()):
    """Synthetic complete nine-section objects used only by the original inspector tests."""
    n = len(names)
    width = (n + 7) // 8
    strings = b"\0" + b"".join(name.encode() + b"\0" for name in names)
    offsets, cursor = [], 1
    for name in names:
        offsets.append(cursor); cursor += len(name) + 1
    text = bytearray()
    records = []
    for i, name in enumerate(names):
        imported = name in imports
        at = len(text)
        code = b"" if imported else bytes.fromhex("55 48 89 e5 48 81 ec") + struct.pack("<I", 608) + bytes.fromhex("48 8b 04 24")
        text.extend(code)
        records.append((i, 0 if imported else at, len(code), 0 if imported else 608,
                        i + 1, int(imported), 0, 0))
    text_at = 640
    sym_at = (text_at + len(text) + 7) & ~7
    sym_len = (n + 1) * 24
    string_at = sym_at + sym_len
    meta_at = (string_at + len(strings) + 7) & ~7
    stack_at = meta_at + 8
    stack_len = 64 + n * 64 + n * width
    raw = bytearray(stack_at + stack_len)
    raw[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<HH", raw, 16, 1, 62)
    struct.pack_into("<Q", raw, 40, 64)
    struct.pack_into("<H", raw, 60, 9)
    for i, at, length in ((1, text_at, len(text)), (2, sym_at, sym_len),
                          (3, string_at, len(strings)), (7, meta_at, 8), (8, stack_at, stack_len)):
        struct.pack_into("<IIQQQQIIQQ", raw, 64 + i * 64, 0, 0, 0, 0, at, length, 0, 0, 0, 0)
    raw[text_at:text_at + len(text)] = text
    raw[string_at:string_at + len(strings)] = strings
    for i, at in enumerate(offsets):
        struct.pack_into("<I", raw, sym_at + (i + 1) * 24, at)
    struct.pack_into("<8Q", raw, stack_at, int.from_bytes(b"HIASTK03", "little"), 0, n, 0, 0, width, 0, 0)
    source = []
    for i, name in enumerate(names):
        struct.pack_into("<8Q", raw, stack_at + 64 + i * 64, *records[i])
        row_at = stack_at + 64 + n * 64 + i * width
        for target in calls.get(name, ()):
            j = names.index(target)
            raw[row_at + j // 8] |= 1 << (j % 8)
        if name in imports:
            source.append("fn " + name + "() -> () effects() external()")
        else:
            source += ["fn " + name + "() -> () effects() entry(b0)", "block b0()"]
            source += ['  _ = call() {"function":"' + target + '"}' for target in calls.get(name, ())]
            source += ["  ret()", "end"]
    return ("\n".join(source) + "\n").encode(), bytes(raw), dict(text=text_at, symbols=sym_at, strings=string_at, stack=stack_at,
                                                               matrix=stack_at + 64 + n * 64)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled checker")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assets", type=Path, default=Path(__file__).absolute().parent)
    parser.add_argument("--output", type=Path)
    a = parser.parse_args()
    root = a.assets
    candidate = whole(root / "MACHINE_CURRENT110.py", {"bytes":42267,"sha256":"0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97"})
    original = whole(root / "ORIGINAL_MACHINE.py", {"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06"})
    compact = whole(root / "COMPACT8_MACHINE.unbound.py", {"bytes":66080,"sha256":"4488f42d43a45b8d8d53ef19c75da165124ae2bffb1c4ec23cabc1732da3a7ad"})
    supervisor = whole(root / "SUPERVISE_CURRENT110.py", {"bytes":21946,"sha256":"45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7"})
    inspector_raw = whole(root / "inspect_stack.py", {"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"})
    for filename, before in (("ORIGINAL_MACHINE_WHOLE_INVERSE.json", original),
                             ("COMPACT8_MACHINE_WHOLE_INVERSE.json", compact)):
        inverse(json.loads((root / filename).read_bytes()), before, candidate)
    blocks = [
  {
    "name": "helpers",
    "start": "def need(",
    "end": "def tool_json(",
    "bytes": 2467,
    "sha256": "2af1a0e96442c55ecb0dab587f1e2b0242cd2b616aff0cbcb1dceda4419a6af3"
  },
  {
    "name": "physical110",
    "start": "    I = parse(read(Q[\"source_index\"]))",
    "end": "    observed = {",
    "bytes": 2331,
    "sha256": "1218bf944f13b7288743e1f97fb599567f16d5a6ca5a34475e85d6bbdf68346c"
  },
  {
    "name": "decode64",
    "start": "    source_root = Path(I[",
    "end": "    proof = {",
    "bytes": 6695,
    "sha256": "69baa22e26167da4fe8cf4afe5721428bc8b3416614bd059c9ebf3b23354beef"
  },
  {
    "name": "tail",
    "start": "try:\n    for row in list(WATCH.values()):",
    "end": "raise SystemExit(",
    "bytes": 962,
    "sha256": "7071ac140c7e4b733657c9f1c245a439593956a85ed8fa1e19b462e3ca9ae625"
  }
]
    block_results = []
    for b in blocks:
        start, end = b["start"].encode(), b["end"].encode()
        position = original.index(start)
        raw = original[position:original.index(end, position)]
        need(pin(raw) == {k: b[k] for k in ("bytes", "sha256")}
             and candidate.count(raw) == compact.count(raw) == 1, "entire preserved block " + b["name"])
        block_results.append({"name": b["name"], **pin(raw)})
    ast.parse(candidate)
    ns = selected(candidate, ("need", "pin", "ident", "unique", "parse", "encode", "document", "clean",
                              "exact_row", "successful_ci65", "checked_children", "checked_build", "audit",
                              "original_header_helper"),
                  ("REPORT_SCHEMA", "ORIGIN", "BUILD_POLICY", "EXPECTED_COUNTS", "EXPECTED_LIMITS"))
    H = ns.original_header_helper(supervisor, root / "SUPERVISE_CURRENT110.py")
    need(callable(H.fresh_image_stack), "exact4475 header helper extracted without running its CLI")
    positives, negatives = [], []
    def good(name, call):
        call(); positives.append(name)
    def bad(name, call):
        try:
            call()
        except (AssertionError, ValueError, KeyError, IndexError, TypeError, struct.error) as e:
            negatives.append({"name": name, "type": type(e).__name__, "message": str(e)})
        else:
            raise AssertionError("negative accepted: " + name)
    true_keys = ("all110_source_pins_verified", "all14_limits_unchanged", "all64_original_source_checks",
                 "all65_products_fully_read", "all65_children_completed", "all28_clients_bound",
                 "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",
                 "complete64_machine_replay_required", "all70_builder_inputs_exactly_bound",
                 "all_canonical_input_versions_unchanged")
    false_keys = ("previous_native_identity_inherited", "native_execution", "torch_execution",
                  "whole_machine_readback", "runtime_qualified", "full_pytorch_rewrite_complete")
    S = {"schema": ns.REPORT_SCHEMA, "status": "PASS_CI_FRESH_ORIGINAL65_BUILD", "error": None,
         "preserved_build_status": "PASS_NATIVE_BUILD_ONLY", "execution_origin": ns.ORIGIN,
         "historical_H_job_completion_claimed": False, "outer_resource_policy": copy.deepcopy(ns.BUILD_POLICY),
         "outer_cgroup_verified_by_this_controller": False, "full_SOURCE_admission": None, "qualification": None}
    S.update({key: True for key in true_keys})
    S.update({key: False for key in false_keys})
    good("exact new CI65 status and scope", lambda: ns.successful_ci65(S))
    for key in true_keys + false_keys:
        value = copy.deepcopy(S); value[key] = not value[key]
        bad("CI65 boolean refusal " + key, lambda v=value: ns.successful_ci65(v))
    for key, replacement in (("schema", "old-H-schema"), ("status", "FAIL_CI_FRESH_ORIGINAL65_BUILD"),
                              ("error", {"message": "failed"}), ("execution_origin", "historical-H"),
                              ("historical_H_job_completion_claimed", True), ("qualification", True),
                              ("full_SOURCE_admission", True), ("outer_cgroup_verified_by_this_controller", True),
                              ("preserved_build_status", "COMPILING")):
        value = copy.deepcopy(S); value[key] = replacement
        bad("CI65 identity refusal " + key, lambda v=value: ns.successful_ci65(v))
    for key, replacement in (("memory_max_bytes", 8589934592), ("timeout_seconds", 1200), ("nice", 19),
                              ("cpu_quota", 1), ("authority", "RLIMIT_AS")):
        value = copy.deepcopy(S); value["outer_resource_policy"][key] = replacement
        bad("CI65 resource refusal " + key, lambda v=value: ns.successful_ci65(v))
    cold = Path("/fixture/new-ci65/cold")
    children = [{"executable": str(cold / "toolchain" / ("stack-module-compiler" if i < 64 else "stack-linker-session")),
                 "argv": [str(cold / "toolchain" / ("stack-module-compiler" if i < 64 else "stack-linker-session"))],
                 "cwd": str(cold), "env": {"PATH": ""}} for i in range(65)]
    good("all65 exact observed launch tuples", lambda: ns.checked_children(children, cold))
    bad("missing65 child", lambda: ns.checked_children(children[:-1], cold))
    bad("extra66 child", lambda: ns.checked_children(children + [children[-1]], cold))
    for key, replacement in (("argv", ["wrong"]), ("executable", "/wrong"), ("cwd", "/wrong"),
                              ("env", {"PATH": "/usr/bin"})):
        value = copy.deepcopy(children); value[32][key] = replacement
        bad("observed child refusal " + key, lambda v=value: ns.checked_children(v, cold))
    value = copy.deepcopy(children); value[0], value[-1] = value[-1], value[0]
    bad("link launched before64 compile", lambda: ns.checked_children(value, cold))
    process = {"started": True, "exit_code": 0, "stdout_EOF": True, "stderr_EOF": True,
               "stderr_bytes": 0}
    J = {"schema": "heptatorch.complete-runtime-build.v1", "status": "PASS_NATIVE_BUILD_ONLY",
         "all_inputs_unchanged": True, "objects_reused": False, "limits": copy.deepcopy(ns.EXPECTED_LIMITS),
         "units": [{"name": "unit" + str(i)} for i in range(64)], "units_planned": 64,
         "processes": [dict(process, name="unit" + str(i) if i < 64 else "link") for i in range(65)],
         "complete_core_bodies_matched": 4470, "functions": 4470, "blocks": 44441,
         "instructions": 210404, "link_exit": 0}
    for key in ("historical_runtime_executed", "result_executable_executed", "torch_executed",
                "runtime_qualified", "full_pytorch_rewrite_complete"):
        J[key] = False
    T = copy.deepcopy(S); T["preserved_original_process_records"] = copy.deepcopy(J["processes"])
    good("original64 units/65 processes and14 limits", lambda: ns.checked_build(J, T, ns.EXPECTED_LIMITS, ns.EXPECTED_COUNTS))
    for key, replacement in (("status", "FAIL"), ("objects_reused", True), ("all_inputs_unchanged", False),
                              ("units_planned", 63), ("complete_core_bodies_matched", 4469),
                              ("functions", 4469), ("blocks", 44440), ("instructions", 210403), ("link_exit", 2)):
        value = copy.deepcopy(J); value[key] = replacement
        bad("whole build refusal " + key, lambda v=value: ns.checked_build(v, T, ns.EXPECTED_LIMITS, ns.EXPECTED_COUNTS))
    for key, replacement in (("image_bytes", 33554432), ("stack_path_bytes", 8384513), ("objects", 63)):
        value = copy.deepcopy(J); value["limits"][key] = replacement
        bad("original14 refusal " + key, lambda v=value: ns.checked_build(v, T, ns.EXPECTED_LIMITS, ns.EXPECTED_COUNTS))
    for key, replacement in (("exit_code", 1), ("exit_code", False), ("stdout_EOF", False),
                              ("stderr_EOF", False), ("stderr_bytes", 1), ("timed_out", True)):
        value = copy.deepcopy(J); value["processes"][27][key] = replacement
        same = copy.deepcopy(T); same["preserved_original_process_records"] = value["processes"]
        bad("actual process refusal " + key + ":" + repr(replacement),
            lambda v=value, t=same: ns.checked_build(v, t, ns.EXPECTED_LIMITS, ns.EXPECTED_COUNTS))
    value = copy.deepcopy(T); value["preserved_original_process_records"][0]["name"] = "changed"
    bad("original process metadata not rewritten", lambda: ns.checked_build(J, value, ns.EXPECTED_LIMITS, ns.EXPECTED_COUNTS))
    good("ordinary JSON document", lambda: ns.document(b'{"n": 1}'))
    bad("duplicate JSON key", lambda: ns.document(b'{"n": 1, "n": 2}'))
    bad("nonfinite JSON", lambda: ns.document(b'{"n": NaN}'))
    bad("nonobject JSON", lambda: ns.document(b'[]'))
    for event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty", "socket.connect",
                  "os.exec", "os.execve", "os.spawn"):
        bad("read-only audit " + event, lambda e=event: ns.audit(e, ()))
    good("ordinary read audit", lambda: ns.audit("open", ("/fixture/read", "r", 0)))
    inspector = types.ModuleType("_whole_original_inspector_test")
    exec(compile(inspector_raw, "<whole-original-inspector>", "exec", dont_inherit=True, optimize=0), inspector.__dict__)
    source, raw, locations = elf_fixture(["step", "leaf"], {"step": ["leaf"]})
    view = inspector.inspect(source, raw)
    expected = {"maximum_path_bytes": 1248, "reserved_helper_and_startup_bytes": 4096,
                "required_stack_bytes": 5344, "sum_all_frames_bytes": 1248,
                "per_function_path_bytes": {"0:0": 1248, "0:1": 624}}
    good("full local call matrix and every longest path", lambda: need(inspector.longest([view]) == expected, "local all paths"))
    imported_source, imported_raw, imported_locations = elf_fixture(["step", "leaf"], {"step": ["leaf"]}, ("leaf",))
    leaf_source, leaf_raw, _ = elf_fixture(["leaf"], {})
    imported_view, leaf_view = inspector.inspect(imported_source, imported_raw), inspector.inspect(leaf_source, leaf_raw)
    cross = inspector.longest([imported_view, leaf_view])
    good("full cross-unit import resolution and every path",
         lambda: need(cross == {**expected, "per_function_path_bytes": {"0:0": 1248, "0:1": 624, "1:0": 624}}, "cross all paths"))
    mutations = [
        ("call matrix", locations["matrix"], bytes([0])),
        ("stack signature", locations["stack"], b"X"),
        ("function population", locations["stack"] + 16, struct.pack("<Q", 3)),
        ("ordinal", locations["stack"] + 64, struct.pack("<Q", 9)),
        ("reserved field", locations["stack"] + 64 + 56, struct.pack("<Q", 1)),
        ("declared frame", locations["stack"] + 64 + 24, struct.pack("<Q", 624)),
        ("machine prologue", locations["text"], b"X"),
        ("zero page subtract", locations["text"] + 7, struct.pack("<I", 0)),
        ("oversized page subtract", locations["text"] + 7, struct.pack("<I", 4097)),
        ("page-touch load", locations["text"] + 11, b"X"),
        ("symbol identity", locations["symbols"] + 24, struct.pack("<I", 6))]
    for name, at, replacement in mutations:
        changed = raw[:at] + replacement + raw[at + len(replacement):]
        bad("original inspector rejects " + name, lambda b=changed: inspector.inspect(source, b))
    at = imported_locations["stack"] + 64 + 64 + 24
    changed = imported_raw[:at] + struct.pack("<Q", 608) + imported_raw[at + 8:]
    bad("imported function must have zero frame", lambda: inspector.inspect(imported_source, changed))
    bad("unresolved cross-unit import", lambda: inspector.longest([imported_view]))
    bad("duplicate provider", lambda: inspector.longest([leaf_view, leaf_view]))
    cyclic = copy.deepcopy(view); cyclic["records"][1]["calls_from_source"] = [0]
    bad("complete call graph cycle", lambda: inspector.longest([cyclic]))
    report = {"schema": "heptatorch.current110.ci-machine64.pure-controls.v1",
              "status": "PASS_PURE_ADAPTER_AND_ORIGINAL_INSPECTOR_CONTROLS",
              "candidate": pin(candidate), "original": pin(original), "compact8": pin(compact),
              "original4_complete_blocks": block_results, "whole_inverses": [4, 4],
              "positives": positives, "negative_controls": negatives,
              "synthetic_elf_objects_only": True, "original_complete_inspector": pin(inspector_raw),
              "original4475_header_function_extracted": True, "original_header_HIA_model_executed": False,
              "actual65_read": False, "actual64_decoded": False, "native_execution": False,
              "H_execution": False, "qualification": None}
    raw_report = encode(report)
    if a.output is not None:
        with a.output.open("xb") as f:
            f.write(raw_report)
    print(json.dumps({"status": report["status"], "positives": len(positives),
                      "negative_controls": len(negatives), "report": pin(raw_report)}, sort_keys=True))


if __name__ == "__main__":
    main()
