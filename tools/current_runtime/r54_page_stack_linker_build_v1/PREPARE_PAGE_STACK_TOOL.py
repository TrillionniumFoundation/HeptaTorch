#!/usr/bin/env python3
"""Freeze the original four-process linker builder for a page-sized stack.

This prepares source and controls only. It never starts a native or H process.
"""
import ast
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import zlib

HERE = Path(__file__).resolve().parent
BASE = HERE / "stack-original"
CHECKED = Path("/tmp/heptatorch-page-stack-linker-v1")
OUT = Path("/tmp/heptatorch-page-stack-tool-prepared-v1")
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
CONTROLS = H + "/r54-page-stack-linker-controls-v1"
ACTUAL = H + "/r54-page-stack-linker-build-actual-v1"


def need(ok, message):
    if not ok: raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def functions(raw):
    lines = raw.decode().splitlines(keepends=True)
    return {n.name: "".join(lines[n.lineno-1:n.end_lineno]).encode()
            for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}


def derive_build(original, helper):
    need(git(original) == "2f65ab21aaca3910ad96fef103e20afd4fb8036c", "whole original retained-bootstrap builder")
    result, edits = original, []
    def edit(label, before, after):
        nonlocal result
        a, b = before.encode(), after.encode()
        need(result.count(a) == 1, "one entire builder context " + label)
        offset = result.index(a); nxt = result[:offset] + b + result[offset+len(a):]
        edits.append({"purpose": label, "offset": offset, "removed": before, "inserted": after,
                      "before": pin(result), "after": pin(nxt)})
        result = nxt
    edit("describe actual independent target", "Compile the exact old and lookup-hoisted HIA linkers from fixed inputs.",
         "Compile the exact old and page-rounded-stack HIA linkers from fixed inputs.")
    old_pins = original[original.index(b"PINS = {\n"):original.index(b"\nPARENT_SOURCE = ")].decode()
    new_pins = 'PINS = {\n "entropy.hepta":\n    (307121, "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"),\n'
    new_pins += ' "image16_source.py":\n    (4069, "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"),\n'
    new_pins += ' "page_stack_source.py":\n    (' + str(len(helper)) + ', "' + pin(helper)["sha256"] + '"),\n}'
    edit("only this source derivation and original Image16 inputs", old_pins, new_pins)
    edit("current complete source endpoint",
         'CANDIDATE_SOURCE = (307808, "10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c")',
         'CANDIDATE_SOURCE = (309879, "0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0")')
    edit("explicit current report schema", 'schema="heptatorch.linker-lookup-hoist.actual-retained-bootstrap-build.v1"',
         'schema="r54.image16.proved-page-stack.actual-retained-bootstrap-build.v1"')
    edit("initial current failure scope", 'status="FAIL_NEW_NATIVE_LOOKUP_HOIST_BUILD", processes=',
         'status="FAIL_NEW_NATIVE_PAGE_STACK_BUILD", processes=')
    edit("report actual preserved per-child deadline", 'original_30_second_deadline_unchanged=True, application_executed=False,',
         'original_per_tool_deadline_seconds=120, application_executed=False,')
    edit("original entropy input location", 'copied["tools/current_runtime/entropy_linker/source/linker.hepta"].read_bytes()',
         'copied["entropy.hepta"].read_bytes()')
    edit("original Image16 derivation location", 'copied["tools/current_runtime/linker_image16_v1/source.py"]',
         'copied["image16_source.py"]')
    edit("current source derivation location", 'copied["tools/current_runtime/linker_lookup_hoist_v1/source.py"]',
         'copied["page_stack_source.py"]')
    edit("current pure source derivation", 'hoist = load_source(hoist_path, hoist_path.read_bytes(), "new_lookup_hoist_derivation")\n        candidate, candidate_proof = hoist.transform(parent)',
         'hoist = load_source(hoist_path, hoist_path.read_bytes(), "new_proved_page_stack_derivation")\n        candidate, candidate_proof = hoist.derive(parent)')
    edit("exact current source description", 'pinned(candidate, CANDIDATE_SOURCE, "complete lookup-hoisted source")',
         'pinned(candidate, CANDIDATE_SOURCE, "complete proved page-stack source")')
    edit("current complete source proof name", 'audit.output / "lookup-source-admission.json"',
         'audit.output / "page-stack-source-admission.json"')
    edit("current actual successful scope", 'status="PASS_NEW_NATIVE_LOOKUP_HOIST_BUILD",',
         'status="PASS_NEW_NATIVE_PAGE_STACK_BUILD",')
    edit("current final failure scope", 'report["status"] = "FAIL_NEW_NATIVE_LOOKUP_HOIST_BUILD"',
         'report["status"] = "FAIL_NEW_NATIVE_PAGE_STACK_BUILD"')
    inverse = result
    for e in reversed(edits):
        offset, a, b = e["offset"], e["removed"].encode(), e["inserted"].encode()
        need(pin(inverse) == e["after"] and inverse[offset:offset+len(b)] == b, "whole builder inverse endpoint")
        inverse = inverse[:offset] + a + inverse[offset+len(b):]
        need(pin(inverse) == e["before"], "whole builder inverse intermediate")
    need(inverse == original, "entire original retained-bootstrap builder restored")
    old_functions, new_functions = functions(original), functions(result)
    unchanged = [n for n in old_functions if old_functions[n] == new_functions[n]]
    need(unchanged == ["pinned", "load_source", "archive_tools", "request"], "all four original support functions unchanged")
    native_start = b'        products = {}\n'
    native_end = b'        report.update(status='
    a = original[original.index(native_start):original.index(native_end)]
    b = result[result.index(native_start):result.index(native_end)]
    need(a == b, "entire original four-process actual builder loop unchanged")
    return result, {"schema": "r54.page-stack.native-tool-builder.whole-inverse.v1",
        "before": dict(pin(original), whole_utf8=original.decode()),
        "after": dict(pin(result), whole_utf8=result.decode()), "steps": edits,
        "complete_forward_and_reverse_equal": True,
        "original_four_helper_bodies": {n: pin(old_functions[n]) for n in unchanged},
        "entire_original_four_process_block": dict(pin(a), whole_utf8=a.decode()),
        "original_audit_and_bootstrap_modules_unchanged": True,
        "original_per_tool_deadline_seconds": 120,
        "source_only": True, "native_execution": False}


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    helper = (HERE / "PAGE_STACK_LINKER_SOURCE.py").read_bytes()
    original = (BASE / "hoist_build_bootstrap.py").read_bytes()
    build, inverse = derive_build(original, helper)
    files = {
        "BUILD.py": build,
        "audit.py": (BASE / "hoist_audit.py").read_bytes(),
        "bootstrap.py": (BASE / "bootstrap_admission.py").read_bytes(),
        "bootstrap.tar.xz": (CHECKED / "bootstrap.tar.xz").read_bytes(),
        "entropy.hepta": (BASE / "entropy_linker.hepta").read_bytes(),
        "image16_source.py": (BASE / "image16_source.py").read_bytes(),
        "page_stack_source.py": helper,
        "ORIGINAL_BUILD.py": original,
        "BUILD_WHOLE_INVERSE.json": enc(inverse),
        "PAGE_STACK_WHOLE_INVERSE.json": (CHECKED / "COMPLETE_SOURCE_INVERSE.json").read_bytes(),
        "PARENT_SOURCE.hepta": (BASE / "image16_linker.original.hepta").read_bytes(),
        "CANDIDATE_SOURCE.hepta": (CHECKED / "LINKER_PAGE_STACK.hepta").read_bytes(),
    }
    need(git(files["audit.py"]) == "fd3900fc5cb720813a6a9cb440664720c7629c0d" and
         git(files["bootstrap.py"]) == "62f64dfe5965df40f4c2d21fc7744bc3721a8bcc", "original complete process/bootstrap helpers")
    scope = {"__name__": "_page_stack_installer_local_source"}
    exec(compile(helper, "page_stack_source.py", "exec"), scope)
    candidate, proof = scope["derive"](files["PARENT_SOURCE.hepta"])
    need(candidate == files["CANDIDATE_SOURCE.hepta"] and enc(proof) == files["PAGE_STACK_WHOLE_INVERSE.json"],
         "whole local candidate source and exact inverse")
    launch = dict(host="ai395", executable="/usr/bin/python3",
        args=["-I", "-S", "-B", CONTROLS + "/BUILD.py", "--repo", CONTROLS,
              "--bootstrap-capsule", CONTROLS + "/bootstrap.tar.xz", "--output", ACTUAL],
        cwd=H, env={}, stdin="", timeout_seconds=600, memory_max_bytes=4 << 30, nice=19,
        idempotency_key="r54-page-stack-linker-original-and-candidate-build-v1")
    plan = {"schema": "r54.page-stack.linker-build-plan.v1", "control_root": CONTROLS, "actual_root": ACTUAL,
        "build_resources": {"outer_seconds": 600, "memory_max_bytes": 4 << 30, "nice": 19,
                            "new_explicit_outer_envelope": True, "original_per_tool_seconds": 120, "native_children": 4},
        "phases": [
            {"name": "create_only_materialization", "native_children": 0, "resource": {"cpu_seconds": 15, "alarm_seconds": 30, "outer_seconds": 35, "memory_max_bytes": 256 << 20, "nice": 19}},
            {"name": "native_old_and_new_linker_build", "compiler": {"bytes": 729088, "sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},
             "retained_bridge": {"bytes": 421888, "sha256": "caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286"},
             "ordered_children": ["compile-parent", "link-parent", "compile-candidate", "link-candidate"],
             "parent_must_reproduce": {"bytes": 450560, "sha256": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"},
             "candidate_identity": None, "no_application_execution": True},
            {"name": "fresh_application_original65", "ready": False, "source_index": {"bytes": 42021, "sha256": "7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"},
             "compiler_children": 64, "linker_children": 1, "resource": {"outer_seconds": 600, "memory_max_bytes": 4 << 30, "nice": 0},
             "image_bytes_maximum": 16777216, "stack_bytes_maximum": 8388608, "stack_path_bytes_maximum": 8384512, "reserve_bytes": 4096,
             "requires_actual_new_linker_identity_and_explicit_builder_pin_inverse": True},
            {"name": "complete_current_machine_stack_and_original_numerics", "ready": False,
             "requires_new_actual_application_image": True, "old_image_patched_in_place": False,
             "original_cases": 731, "original_comparisons": 2193, "additional_cases": 1068, "additional_comparisons": 3204,
             "original_resource_refusal_test_bytes": 24 << 20, "copy_cases": 112, "fixed_phase64_cases": 208}],
        "compiler_rebuilt": False, "bridge_rebuilt": False, "old_execution_qualification_inherited": False,
        "numerical_qualification": None, "SOURCE_qualification": None}
    files["BUILD_LAUNCH.ready.json"] = enc(launch)
    files["BUILD_PLAN.json"] = enc(plan)
    for name, raw in files.items():
        (OUT/name).write_bytes(raw)
        if name.endswith(".py"): ast.parse(raw, filename=name); compile(raw, name, "exec")
    (OUT/"CHECK_PAGE_STACK_LINKER.py").write_bytes((HERE/"CHECK_PAGE_STACK_LINKER.py").read_bytes())
    (OUT/"LOCAL_SOURCE_CHECKS.json").write_bytes((CHECKED/"LOCAL_CHECKS.json").read_bytes())
    data = {"schema": "r54.page-stack.linker-control-payload.v1",
            "files": {name: dict(pin(raw), encoding="base64" if name.endswith(".xz") else "utf-8",
                content=base64.b64encode(raw).decode() if name.endswith(".xz") else raw.decode()) for name, raw in files.items()}}
    raw = enc(data); compressed = zlib.compress(raw, 9)
    request = {"schema": "r54.page-stack.linker-create-only-installation.v1", "root": CONTROLS,
        "package": {"compressed": pin(compressed), "decoded": pin(raw), "data_base64": base64.b64encode(compressed).decode()},
        "resources": {"cpu_seconds": 15, "alarm_seconds": 30, "outer_seconds": 35, "memory_max_bytes": 256 << 20, "nice": 19}}
    (OUT/"INSTALL_REQUEST.json").write_bytes(enc(request))
    (OUT/"ALL_INSTALLED_FILES.json").write_bytes(enc({name: dict(pin(raw), git_blob=git(raw)) for name, raw in files.items()}))
    print(json.dumps({"status": "PREPARED_NO_NATIVE_EXECUTION", "files": len(files), "bytes": sum(map(len, files.values())),
        "builder": pin(build), "inverse_steps": len(inverse["steps"]), "request": pin(enc(request)),
        "launch": pin(enc(launch)), "root": str(OUT)}, sort_keys=True))


if __name__ == "__main__":
    main()
