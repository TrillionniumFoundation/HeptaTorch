#!/usr/bin/env python3
"""Run unchanged frozen cast observations on one cold-built HIA image.

This is a numerical/API regression runner. Owner-memory readback and whole-wire
replay remain separate qualifications. No Torch or NumPy runs in this process.
"""
import argparse
import ast
import base64
import hashlib
import json
import lzma
import math
import os
from pathlib import Path
import struct
import sys
import time
import traceback
import warnings

REPOSITORY = Path(__file__).resolve().parents[1]
BASIS_PINS = {
    "PLAN.json": (4563016, "2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"),
    "REFERENCE_OBSERVATIONS.json": (93185648, "368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f"),
    "FIXED_REFERENCE_CONTROLLER.py": (11081, "debbc10fe8fa21bb3a2cdedb9408959fed0f787d03455145fb32e15d33a7c0c7"),
    "COMMON.py": (3846, "510deeaaa29d31d510824f4f22d7f09c4353b6f8e6a226b930a2d1332e004286"),
    "NATIVE_CONTROLLER.py": (15065, "deb5d9452aa60dfc306fa128b96f46e481936fec1b5d438183c8a723894f42d3"),
    "STRICT_COMPARER.py": (1881, "e71ee956c56406a0de899a88205994fb5f4a3714ad4c95182e63d96218160976"),
    "REFERENCE_REPORT.json": (10905, "10bf72735330a0df5a92a8545a6962e4f5dd6b10720b8151d9570401a92f2472"),
}
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return {"path": str(path), **pin(raw)}


def restore_basis(output):
    require(not output.exists(), "basis output must be fresh")
    package = REPOSITORY / "tools/current_runtime/highrank_backward_seed_errors_r47_v1"
    index_raw = (package / "records/INDEX.json").read_bytes()
    require(pin(index_raw)["sha256"] == "8ce1000552707ac8bbdb1d6d877ac7bb59d6cd1ceefd69e9342ca483227d300c", "original record index")
    index = json.loads(index_raw)
    payloads = {}
    for name, (size, sha) in BASIS_PINS.items():
        member = index["members"][name]
        chunks = []
        for part in member["parts"]:
            raw = (package / part["name"]).read_bytes()
            require(pin(raw) == part["identity"], "record part: " + part["name"])
            chunks.append(base64.b64decode(raw, validate=False))
        compressed = b"".join(chunks)
        require(pin(compressed) == member["xz"], "compressed member: " + name)
        raw = lzma.decompress(compressed)
        require(pin(raw) == {"bytes": size, "sha256": sha}, "frozen member: " + name)
        payloads[name] = raw
    output.mkdir(parents=True)
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    print(json.dumps({"status": "PASS_BASIS_RESTORE", "files": len(payloads), "basis": str(output)}))


def extract(text, name, kind=ast.FunctionDef):
    nodes = [n for n in ast.parse(text).body if isinstance(n, kind) and n.name == name]
    require(len(nodes) == 1, "unique original definition: " + name)
    node = nodes[0]
    return "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--restore-basis", type=Path)
    parser.add_argument("--basis", type=Path)
    parser.add_argument("--assembly", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--population", choices=("half318", "highrank196", "all3043"))
    parser.add_argument("--client", choices=("matching", "canonical"), default="matching")
    parser.add_argument("--case", type=int, action="append", default=[])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    if args.restore_basis:
        require(not any((args.basis, args.assembly, args.build, args.output, args.population, args.case)), "restore is a separate operation")
        restore_basis(args.restore_basis.resolve())
        return 0
    require(all((args.basis, args.assembly, args.build, args.output, args.population)), "basis/assembly/build/population/output are required")
    basis, assembly, build, output = (p.resolve() for p in (args.basis, args.assembly, args.build, args.output))
    require(not output.exists(), "output must be fresh")
    watched = {}

    def read(path):
        require(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)), "regular input: " + str(path))
        raw = path.read_bytes()
        identity = pin(raw)
        if str(path) in watched:
            require(identity == watched[str(path)], "input changed: " + str(path))
        watched[str(path)] = identity
        return raw

    texts = {}
    for name, (size, sha) in BASIS_PINS.items():
        raw = read(basis / name)
        require(pin(raw) == {"bytes": size, "sha256": sha}, "frozen basis: " + name)
        texts[name] = raw
    reference = json.loads(texts["REFERENCE_REPORT.json"])
    require(reference["status"] == "PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
            and len(reference["eleven_checks"]) == 11 and all(reference["eleven_checks"].values())
            and not reference["native_executed"], "original reference provenance")
    plan = json.loads(texts["PLAN.json"])["cases"]
    expected = json.loads(texts["REFERENCE_OBSERVATIONS.json"])
    require(len(plan) == len(expected) == 3043 and [x["id"] for x in plan]
            == [x["case_id"] for x in expected] == list(range(3043)), "complete original 3043 population")
    selected = [c for c in plan if args.population == "all3043" or
                c["source"] in ("float16", "bfloat16") and ((c["rank"] <= 4) if args.population == "half318" else (c["rank"] > 4))]
    require(len(selected) == {"half318": 318, "highrank196": 196, "all3043": 3043}[args.population], "fixed population size")
    if args.case:
        wanted = set(args.case)
        require(wanted <= {c["id"] for c in selected}, "diagnostic cases must belong to the selected population")
        selected = [c for c in selected if c["id"] in wanted]
    cold = json.loads(read(build / "build.json"))
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["limits"] == LIMITS
            and cold["objects_reused"] is False and cold["all_inputs_unchanged"] is True, "original cold-build contract")
    require(len(cold["units"]) == 64 and len(cold["processes"]) == 65 and cold["processes"][-1]["name"] == "link", "complete cold build")
    require(all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"] == 0 for p in cold["processes"]), "cold child exit and streams")
    source = assembly / "source82/tools/current_runtime/source"
    manifest_raw = read(source / "manifest.json")
    manifest = json.loads(manifest_raw)
    require(pin(manifest_raw)["sha256"] == cold["manifest_sha256"]
            and pin(read(source / manifest["runtime"]["path"]))["sha256"] == cold["source_sha256"] == manifest["runtime"]["sha256"], "cold aggregate and manifest binding")
    require(len(manifest["units"]) == 64, "original unit count")
    for unit, actual in zip(manifest["units"], cold["units"]):
        require(unit["name"] == actual["name"] and pin(read(source / unit["path"]))["sha256"] == unit["sha256"] == actual["source_sha256"], "cold unit binding")
    for group, count in (("source82", 82), ("client14", 14), ("canonical-client14", 14)):
        members = sorted(p for p in (assembly / group).rglob("*") if p.is_file())
        require(len(members) == count, "complete assembly group: " + group)
        for path in members:
            read(path)
    binary = build / "heptatorch"
    image = pin(read(binary))
    require(image == {"bytes": cold["native_bytes"], "sha256": cold["native_sha256"]}, "cold native image")
    read(Path(__file__).resolve())
    output.mkdir(parents=True)
    children, observations, differences, checkpoints, batches = [], [], [], [], []
    counts = {"cases": len(selected), "observed": 0, "matched": 0, "mismatched": 0, "fields": 0, "values": 0, "errors": 0}
    report = {"schema": "heptatorch.frozen-cast-r50.v1", "status": "RUNNING", "population": args.population,
              "full_population": not args.case, "case_ids": [c["id"] for c in selected], "client": args.client,
              "native": {"path": str(binary), **image}, "counts": counts, "batches": batches,
              "reference": pin(texts["REFERENCE_REPORT.json"]), "reference_torch": reference["torch"],
              "numerical_fallback": False, "whole_owner_wire_qualification": False,
              "full_pytorch_rewrite_complete": False, "checkpoint_scope": "completed native frame counts only"}
    started = time.monotonic()

    def audit(event, values):
        if event == "import" and (values[0] in ("torch", "numpy") or str(values[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("external numerical fallback forbidden")
        if event == "subprocess.Popen":
            require(values[0] == str(binary) and list(values[1]) == [str(binary)] and values[2] is None
                    and values[3] == {"PATH": ""} and len(children) < (len(selected) + 127) // 128, "native child identity")
            children.append({"executable": values[0], "argv": list(values[1]), "env": values[3]})
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("extra process or network forbidden")

    sys.addaudithook(audit)
    sys.path.insert(0, str(assembly / ("canonical-client14" if args.client == "canonical" else "client14")))
    import heptatorch as L
    namespace = {"L": L, "struct": struct, "math": math, "warnings": warnings}
    custody = {}
    for name in ("need", "atom", "scalar", "error", "warnrows", "observe"):
        custody[name] = extract(texts["FIXED_REFERENCE_CONTROLLER.py"].decode(), name)
        exec(compile(custody[name], "frozen-reference:" + name, "exec"), namespace)
    custody["diff"] = extract(texts["STRICT_COMPARER.py"].decode(), "diff")
    custody["NativeAPI"] = extract(texts["NATIVE_CONTROLLER.py"].decode(), "NativeAPI", ast.ClassDef)
    for name in ("diff", "NativeAPI"):
        exec(compile(custody[name], "frozen-native:" + name, "exec"), namespace)
    exec(compile(texts["COMMON.py"], str(basis / "COMMON.py"), "exec"), namespace)
    save(output / "ORIGINAL_FUNCTIONS.json", custody)
    api = namespace["NativeAPI"]()
    session = None
    api.checkpoint = lambda case_id, label: checkpoints.append({"case_id": case_id, "label": label, "frame": session.native._completed})
    L.set_warn_always(True)
    require(L.is_warn_always_enabled() is True, "original warning mode")

    def persist():
        report["elapsed_seconds"] = time.monotonic() - started
        report["children"] = children
        report["watched_inputs"] = watched
        report["observations"] = save(output / "OBSERVATIONS.json", observations)
        report["differences"] = save(output / "DIFFERENCES.json", differences)
        report["checkpoints"] = save(output / "CHECKPOINTS.json", checkpoints)
        save(output / "RESULT.json", report)

    try:
        for start in range(0, len(selected), 128):
            held = []
            batch = {"index": len(batches), "first_case": selected[start]["id"], "status": "RUNNING"}
            batches.append(batch)
            session = L.TensorSession(str(binary), expected_sha256=image["sha256"], timeout=30)
            namespace["session"] = session
            wrap = session._wrap

            def traced(response, *, rankn=False):
                tensor = wrap(response, rankn=rankn)
                held.append(tensor)
                return tensor

            session._wrap = traced
            session.tensor(1.0, dtype=L.float32)
            for case in selected[start:start + 128]:
                mark = len(held)
                got = namespace["observe_case"](case, api)
                ds = namespace["diff"](expected[case["id"]], got)
                observations.append(got)
                if ds:
                    differences.append({"case_id": case["id"], "case": case, "fields": ds})
                counts["observed"] += 1
                counts["matched" if not ds else "mismatched"] += 1
                counts["fields"] += len(ds)
                counts["values" if got["kind"] == "value" else "errors"] += 1
                for tensor in reversed(held[mark:]):
                    if not tensor._released:
                        tensor.release()
                session.audit()
                if counts["observed"] % 32 == 0:
                    persist()
                    print(json.dumps({"status": "PROGRESS", "counts": counts}), flush=True)
            for tensor in reversed(held):
                if not tensor._released:
                    tensor.release()
            batch["audit_after_release"] = session.audit()
            batch["frames"] = session.native._completed
            session.close()
            batch["exit_code"] = session.native._process.returncode
            require(batch["exit_code"] == 0 and not session.native.cleanup_errors, "clean native terminal")
            batch["status"] = "PASS_CLEANUP"
            session = None
            persist()
        require(counts["observed"] == len(selected) and len(children) == len(batches), "complete population and child count")
        report["status"] = "PASS" if counts["mismatched"] == 0 else "FAIL_DIFFERENCES"
    except BaseException as error:
        report.update(status="ERROR", error={"type": type(error).__name__, "message": str(error)}, traceback=traceback.format_exc())
    finally:
        if session is not None and not session.closed:
            try:
                session.close()
            except Exception as error:
                report["cleanup_error"] = str(error)
        try:
            for name in list(watched):
                read(Path(name))
            require(not [n for n in sys.modules if n in ("torch", "numpy") or n.startswith(("torch.", "numpy."))], "no numerical fallback")
            report["inputs_unchanged"] = True
        except Exception as error:
            report.update(status="ERROR", integrity_error=str(error))
        persist()
    print(json.dumps({"status": report["status"], "counts": counts, "output": str(output), "error": report.get("error")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
