#!/usr/bin/env python3
"""Compile the exact old and lookup-hoisted HIA linkers from fixed inputs.

This is a new four-process HIA build. The compiler and bridge are explicit
retained bootstrap inputs; their earlier execution is not a new build here.
"""
import argparse
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback
import types
import zipfile

HERE = Path(__file__).resolve().parent
AUDIT = HERE / "audit.py"
BOOTSTRAP = HERE / "bootstrap.py"
_bs = importlib.util.spec_from_file_location("linker_hoist_pinned_bootstrap", BOOTSTRAP)
_bootstrap = importlib.util.module_from_spec(_bs)
_bs.loader.exec_module(_bootstrap)
_spec = importlib.util.spec_from_file_location("linker_hoist_actual_audit", AUDIT)
_audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_audit)
Audit, need, sha, identity, save, read = (_audit.Audit, _audit.need, _audit.sha,
    _audit.identity, _audit.save, _audit.read)

ARCHIVE = (22513791, "b9a7f0263e77f39b1a1e38128e8207489abfcfe7d07d30c3c28f74c42ccb5642")
COMPILER = (729088, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
BRIDGE = (421888, "caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286")
PARENT = (450560, "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
PINS = {
 "tools/current_runtime/entropy_linker/source/linker.hepta":
    (307121, "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"),
 "tools/current_runtime/linker_image16_v1/source.py":
    (4069, "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"),
 "tools/current_runtime/linker_lookup_hoist_v1/source.py":
    (6732, "71f23bfba177fd75e3b4d75af183f63440f2fd52873fae2f61733768904288e2"),
 "tools/current_runtime/linker_lookup_hoist_v1/basis-f8.hepta":
    (2424, "5268798976b9b968b4424126ed1acc56fd094f15f995bf8bcfa10d404ed1aa8f"),
 "tools/current_runtime/linker_lookup_hoist_v1/hoisted-f8.hepta":
    (3103, "8f38e278cd3f37d7d29ee706c19dfdfd6ecebbdf7d2b6d8f5cd12eac1a8cad5c"),
}
PARENT_SOURCE = (307129, "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c")
CANDIDATE_SOURCE = (307808, "10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c")


def pinned(raw, pin, label):
    need((len(raw), sha(raw)) == pin, "whole fixed " + label)
    return raw


def load_source(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def archive_tools(audit, path):
    raw = pinned(audit.bind(path), ARCHIVE, "completed hosted input ZIP")
    retained = audit.retain("inputs/original-hosted-artifact.zip", raw, 0o400)
    with zipfile.ZipFile(retained) as archive:
        infos = archive.infolist()
        names = {x.filename for x in infos}
        need(len(infos) == len(names) == 582, "entire completed hosted member population")
        ledger = json.loads(archive.read("custody.json"))
        need(set(ledger["files"]) | {"custody.json"} == names
             and len(ledger["files"]) == 581, "whole archived custody namespace")
        inventory = {}
        for info in infos:
            name = PurePosixPath(info.filename)
            mode = info.external_attr >> 16
            need(str(name) == info.filename and not name.is_absolute()
                 and ".." not in name.parts and "\\" not in info.filename
                 and not info.is_dir() and stat.S_ISREG(mode), "canonical regular ZIP member")
            member = archive.read(info)
            fact = dict(**identity(member), mode=stat.S_IMODE(mode))
            need(len(member) == info.file_size, "complete ZIP member CRC and EOF")
            if info.filename != "custody.json":
                expected = ledger["files"][info.filename]
                need(all(fact[k] == expected[k] for k in ("bytes", "sha256", "mode")),
                     "every archived original SHA, size and mode")
            inventory[info.filename] = fact
        compiler = pinned(archive.read("inputs/stack-build/native/stack-module-compiler"),
                          COMPILER, "original HIA compiler")
        bridge = pinned(archive.read("cold-a/processes/04-link-bootstrap/tool"),
                        BRIDGE, "completed HIA bridge")
        need(bridge == archive.read("cold-b/processes/04-link-bootstrap/tool"),
             "whole bridge bytes from both independent completed builds")
        need(compiler == archive.read("cold-a/processes/05-compile-runtime-image16/actual-exe.bin"),
             "compiler is the actual executable of the completed original build")
        need(bridge == archive.read("cold-a/processes/06-link-runtime-image16/actual-exe.bin"),
             "bridge is the actual executable of the completed original build")
    need(audit.bind(path) == raw and retained.read_bytes() == raw, "whole original ZIP unchanged")
    save(audit.output / "input-archive-admission.json", dict(
        schema="heptatorch.linker-lookup-hoist.archived-inputs.v1",
        archive=identity(raw), run_id=50070269056, attempt=1, artifact_id=17126833196,
        complete_members=582, every_member_SHA_mode_CRC_EOF_checked=True,
        original_custody_files=581, inventory=inventory,
        old_physical_execution_not_relabelled=True, native_processes_during_readback=0))
    return (audit.retain("inputs/stack-module-compiler", compiler, 0o700),
            audit.retain("inputs/bootstrap-bridge", bridge, 0o700))


def request(obj):
    return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--bootstrap-capsule", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-native", help="A separately obtained candidate content pin.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled Python")
    audit = Audit(args.output)
    report = dict(schema="heptatorch.linker-lookup-hoist.actual-retained-bootstrap-build.v1",
        status="FAIL_NEW_NATIVE_LOOKUP_HOIST_BUILD", processes=audit.processes, inputs=audit.inputs,
        archived_input_run=50070269056, new_independent_build=True,
        compiler_rebuilt=False, bridge_rebuilt=False, explicit_retained_bootstrap=True,
        original_30_second_deadline_unchanged=True, application_executed=False,
        full_pytorch_rewrite_complete=False)
    failure = None
    try:
        audit.bind(Path(__file__))
        audit.bind(AUDIT)
        audit.bind(BOOTSTRAP)
        repo = args.repo.resolve(strict=True)
        copied = {}
        for relative, pin in PINS.items():
            raw = pinned(audit.bind(repo / relative), pin, relative)
            copied[relative] = audit.retain("sources/" + relative, raw, 0o400)
        compiler, bridge = _bootstrap.tools(audit, args.bootstrap_capsule.resolve(strict=True))
        original = copied["tools/current_runtime/entropy_linker/source/linker.hepta"].read_bytes()
        image_path = copied["tools/current_runtime/linker_image16_v1/source.py"]
        image = load_source(image_path, image_path.read_bytes(), "original_image16_derivation")
        parent, parent_proof = image.transform(original)
        pinned(parent, PARENT_SOURCE, "complete original image16 source")
        hoist_path = copied["tools/current_runtime/linker_lookup_hoist_v1/source.py"]
        hoist = load_source(hoist_path, hoist_path.read_bytes(), "new_lookup_hoist_derivation")
        candidate, candidate_proof = hoist.transform(parent)
        pinned(candidate, CANDIDATE_SOURCE, "complete lookup-hoisted source")
        audit.retain("sources/parent-linker.hepta", parent, 0o400)
        audit.retain("sources/candidate-linker.hepta", candidate, 0o400)
        save(audit.output / "image16-source-admission.json", parent_proof)
        save(audit.output / "lookup-source-admission.json", candidate_proof)
        products = {}
        for name, source in (("parent", parent), ("candidate", candidate)):
            obj, stderr, row = audit.native("compile-" + name, compiler, source, 120)
            need(row["exit_code"] == 0 and not row["timed_out"] and not stderr
                 and obj.startswith(b"\x7fELF"), "actual complete native compilation")
            tool, stderr, row = audit.native("link-" + name, bridge, request(obj), 120)
            need(row["exit_code"] == 0 and not row["timed_out"] and not stderr
                 and tool.startswith(b"\x7fELF"), "actual complete native linking")
            if name == "parent":
                pinned(tool, PARENT, "entire independently reproduced original 63ccc tool")
            else:
                need(sha(tool) != PARENT[1], "new candidate cannot borrow original native pin")
                need(args.expected_native is None or sha(tool) == args.expected_native,
                     "separately locked candidate native identity")
            path = audit.retain(name + "-linker", tool, 0o700)
            products[name] = dict(path=str(path), **identity(tool))
            audit.bind(path, sha(tool))
        report.update(status="PASS_NEW_NATIVE_LOOKUP_HOIST_BUILD",
            parent_source=identity(parent), candidate_source=identity(candidate), products=products,
            parent_native_reproduced_exactly=True, complete_source_inverse=True,
            candidate_identity_locked=args.expected_native is not None,
            all_complete_inputs_unchanged=audit.stable(), actual_native_processes=4,
            benchmark_executed=False, performance_measured=False)
    except BaseException:
        failure = traceback.format_exc()
        report["error"] = failure
    finally:
        try:
            report["all_complete_inputs_unchanged"] = audit.stable()
        except BaseException:
            report["input_stability_error"] = traceback.format_exc()
            failure = failure or report["input_stability_error"]
            report["status"] = "FAIL_NEW_NATIVE_LOOKUP_HOIST_BUILD"
        save(audit.output / "build.json", report)
        custody = audit.custody()
    print(json.dumps(dict(status=report["status"], actual_native_processes=len(audit.processes),
        products=report.get("products"), preserved_files=custody["file_count"],
        full_pytorch_rewrite_complete=False), sort_keys=True))
    if failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
