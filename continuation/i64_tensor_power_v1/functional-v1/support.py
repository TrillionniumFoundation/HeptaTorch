#!/usr/bin/env python3
"""Shared whole-file binding for the finite exact-source I64 Tensor/Tensor power collector."""
import contextlib
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import struct
import sys
import time
import types

PREFIX = "continuation/i64_tensor_power_v1/functional-v1/"
PROFILE = "operator-inputs-gc-i64-tensor-power-v1"
COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
REPORT_LIMIT = 64 << 20
UTILITY = {
    "path": "continuation/public_heaviside_i64_v1/apply_client.py",
    "blob_sha": "1452edb24d63ff07afc7d3bce3c0616a6f0a91ad",
    "bytes": 19278,
    "sha256": "fa0ad6349ebebb50e853cb7403b7957c790eff8d2e1ffe0b30750b65c371ff89"
}

def utility(repository):
    root = Path(repository).absolute()
    path = root / UTILITY["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: UTILITY[key] for key in actual}:
        raise ValueError("complete fixed original physical-custody utility")
    module = types.ModuleType("_i64_power_functional_utilities")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def pin3(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}

def bootstrap(repository, input_path, input_sha256, role, *, site=False):
    A = utility(repository)
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and input_path == root / PREFIX / "functional-input.json",
           "exact repository and independent finite input")
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__ and bool(sys.flags.no_site) is (not site)
           and sys.platform == "linux" and os.uname().machine == "x86_64",
           "actual CPython3.12 isolated Linux x86-64 flags")
    custody = A.Custody()
    custody.read(root / UTILITY["path"], UTILITY)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "whole caller-bound input SHA256")
    I = A.decode(raw)
    A.need(I["schema"] == "heptatorch.i64-tensor-power.functional-input.v1"
           and I["profile"] == PROFILE and I["source_commit"] == COMMIT
           and I["case_count"] == 37 and I["primary_calls"] == 111
           and I["forms"] == ["method", "function", "operator"]
           and I["overload"] == "pow.Tensor_Tensor" and I["requires_grad"] is False
           and I["dtype"] == "int64" and I["reference_seconds"] == 600
           and I["native_seconds"] == 600 and I["oracle_read_seconds"] == 1200
           and I["profile_read_seconds"] == 600 and I["outer_seconds"] == 5400
           and I["read_seconds"] == 3600,
           "complete finite ordinary-value contract")
    pins = I["files"]
    A.need(type(pins) is list and [p["path"] for p in pins] == sorted({p["path"] for p in pins})
           and len(pins) == I["file_count"]
           and sum(p["bytes"] for p in pins) == I["full_file_bytes"]
           and sum(p["path"].endswith(".py") for p in pins) == I["python_count"],
           "whole sorted runtime dependency census")
    bodies = {}
    for p in pins:
        body = custody.read(A.relative(root, p["path"]), p, max(32 << 20, p["bytes"]))
        bodies[p["path"]] = body
        if p["path"].endswith(".py"):
            compile(body, str(root / p["path"]), "exec", dont_inherit=True, optimize=0)
    for p in [*I["programs"].values(), *I["inputs"].values(), I["cases"]]:
        A.need(p["path"] in bodies and A.same(A.identity(bodies[p["path"]]), pin3(p)),
               "every fixed role belongs to the complete physical closure")
    A.need(A.same(I["programs"]["utility"], UTILITY), "original utility is unchanged")
    own = I["programs"][role]
    A.need(own["path"] == PREFIX + {"runner": "run_functional.py", "reference": "reference_power.py",
                                  "native": "native_power.py"}[role],
           "explicit collector role")
    modules = {}
    for name in ("profile", "oracle", "public_support", "observer", "owner_client",
                 "wire", "release", "supervisor", "client_import"):
        p = I["programs"][name]
        modules[name] = A.load_module(bodies[p["path"]], root / p["path"], "_power_" + name)
    cases = A.decode(bodies[I["cases"]["path"]])
    A.need(cases["schema"] == "heptatorch.i64-tensor-power.ordinary-cases.v1"
           and cases["profile"] == PROFILE and cases["source_commit"] == COMMIT
           and cases["forms"] == I["forms"] and cases["case_count"] == 37
           and cases["primary_calls"] == 111 and len(cases["cases"]) == 37
           and len({row["id"] for row in cases["cases"]}) == 37
           and cases["expected_refusals"] == 0 and cases["scalar_grid_values"] == 437,
           "all37 fixed ordinary recipes and111 actual calls")
    for row, geometry in zip(cases["cases"], cases["ordinary_result_shapes"]):
        A.need(row["actions"] == [8] and row["expected_error"] is None
               and row["relation"] in ("independent", "same-handle", "shared-storage"),
               "only successful Tensor/Tensor no-grad I64 recipes")
        for side in ("left", "right"):
            modules["public_support"].input_metadata(A, row[side])
        shape = broadcast(A, row["left"]["shape"], row["right"]["shape"])
        A.need(geometry == dict(id=row["id"], shape=shape), "complete ordinary broadcast geometry")
    A.need(len(cases["ordinary_result_shapes"]) == 37, "every fixed result geometry present")
    return A, custody, I, root, bodies, modules, cases

def broadcast(A, left, right):
    n = max(len(left), len(right))
    l, r = [1] * (n - len(left)) + left, [1] * (n - len(right)) + right
    result = []
    for a, b in zip(l, r):
        A.need(a == b or a == 1 or b == 1, "ordinary broadcast-compatible operands")
        result.append(b if a == 1 else a)
    return result

def values(metadata):
    raw = bytes.fromhex(metadata["logical_hex"])
    return [str(value[0]) for value in struct.iter_unpack("<q", raw)]

def routes(case):
    return [dict(family="power", case_id=case["id"], action=8, name="pow",
                 opcode=150, method=form) for form in ("method", "function", "operator")]

def profile_read(A, I, root, modules, profile_root):
    p = I["inputs"]["profile"]
    value = modules["profile"].read_profile(
        root, root / p["path"], p["sha256"], Path(profile_root).absolute(), profile=PROFILE)
    A.need(value["profile"] == PROFILE
           and value["status"] == modules["profile"].READ_STATUS
           and A.same(value["source_runtime"], I["source_runtime"])
           and value["actual_HIA_compilation"] is True
           and value["all108_tool_processes_stopped"] is True
           and value["all114_product_instances_read"] is True and value["all57_products_equal"] is True,
           "new power producer and complete two-cold profile, no inherited image qualification")
    A.need(A.same({name: pin3(pin) for name, pin in value["complete_client14"].items()},
                  I["client14"]), "all fourteen exact power clients")
    return value

def profile_binding(A, value):
    full = dict(value)
    original = dict(full["full_report"])
    original.pop("value")
    full["full_report"] = original
    A.need(A.same(A.decode(A.encode(full)), full), "stable complete JSON profile binding")
    return full

def oracle_read(A, I, root, modules, oracle_root):
    O = modules["oracle"]
    op = I["inputs"]["oracle"]
    value, input_pin, facts = O.bind(root, root / op["path"], op["sha256"])
    result = O.read_complete(root, value, input_pin, facts, Path(oracle_root).absolute())
    A.need(result["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"
           and result["exact_source_oracle_qualification"] is True
           and result["actual_Torch_executed"] is True and result["identity"]["git_version"] == COMMIT
           and result["source"]["commit"] == COMMIT
           and result["identity"]["version"] == I["oracle_build_version"]
           and all(result["identity"][name] is None for name in ("cuda", "hip", "rocm", "xpu")),
           "whole exact31a source/submodules/build/wheel/installed identity admission")
    expected_job = O.context(root, Path(oracle_root).absolute(), "read")
    A.need(expected_job["GITHUB_JOB"] == "frozen-pytorch-cpu-canonical",
           "actual original source-oracle job, never a fabricated environment")
    return result

def oracle_binding(A, result):
    value = dict(result)
    original = result["original_report"]
    value["original_report"] = dict(fact=original["fact"])
    A.need(A.same(A.decode(A.encode(value)), value), "stable whole-source oracle binding")
    return value

def inspect_reference(A, custody, I, root, modules, cases, request_path, output):
    request_raw = custody.read(request_path, limit=1 << 20)
    request = A.decode(request_raw)
    request_pin = dict(path=str(request_path), **A.identity(request_raw))
    raw = custody.read(output / "REPORT.json", limit=REPORT_LIMIT)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.i64-tensor-power.exact-reference.v1"
           and report["status"] == "PASS_ACTUAL_EXACT31A_POWER37_REFERENCE"
           and report["actual_Torch_executed"] is True and report["actual_HIA_execution"] is False
           and report["complete"] is True and report["source_commit"] == COMMIT
           and report["oracle_version"]["git_version"] == COMMIT
           and report["oracle_version"]["version"] == I["oracle_build_version"]
           and A.same(report["request"], request_pin)
           and A.same(report["functional_input"], request["functional_input"]),
           "whole actual37 reference report and exact31a identity")
    A.need(report["initial_environment"] == request["environment"]
           and report["final_environment"] == report["environment_after_import"]
           and report["process"]["cwd"] == str(output)
           and report["python"]["executable"] == request["python"]
           and report["python"]["prefix"] == request["installed"],
           "actual reference child interpreter, cwd and complete environment")
    for name, pin in request["import_files"].items():
        A.need(A.same(report["import_files_before"][name], pin)
               and A.same(report["import_files_after"][name], pin), "whole original imported Torch identity")
        actual = modules["oracle"].file_fact(pin["path"], 2 << 30)
        A.need(A.same(actual, pin), "whole stopped original installed import file")
    artifacts = report["artifacts"]
    A.need([p["path"] for p in artifacts] == sorted({p["path"] for p in artifacts})
           and A.inventory(output) == sorted(["REPORT.json"] + [p["path"] for p in artifacts]),
           "complete exact reference output tree")
    raw_files = {}
    for pin in artifacts:
        raw_files[pin["path"]] = custody.read(A.relative(output, pin["path"]), pin, REPORT_LIMIT)
    A.need(len(report["cases"]) == 37 and len(report["case_files"]) == 37
           and report["actual_power_calls"] == 111, "all37 complete cases and111 real Torch calls")
    for index, (declared, row, case_pin) in enumerate(zip(cases["cases"], report["cases"], report["case_files"])):
        A.need(A.same(row["input"], declared) and case_pin["path"] == "cases/" + declared["id"] + ".json"
               and A.same(A.decode(raw_files[case_pin["path"]]), row)
               and case_pin in artifacts, "every complete original reference case")
        for side in ("left", "right"):
            expected = modules["public_support"].input_metadata(A, declared[side])
            A.need(A.same(row[side], expected)
                   and type(row[side + "_version"]) is int and row[side + "_version"] >= 0,
                   "all original reference input bytes, layout and version")
        A.need([r["form"] for r in row["results"]] == I["forms"], "all three public reference forms")
        for observation in row["results"]:
            A.need(observation["status"] == "success" and observation["action"] == 8
                   and observation["name"] == "pow", "original successful Tensor/Tensor observation")
            metadata = observation["default"]
            modules["public_support"].metadata_contract(A, metadata)
            A.need(metadata["shape"] == broadcast(A, declared["left"]["shape"], declared["right"]["shape"])
                   and observation["signed_values"] == values(metadata)
                   and type(observation["version"]) is int and observation["version"] >= 0
                   and observation["input_versions_after"] == [row["left_version"], row["right_version"]]
                   and observation["inputs_unchanged"] is True,
                   "whole reference output/values/layout/version and unchanged inputs")
            stem = "observations/%03d-%s" % (index, observation["form"])
            before = A.decode(raw_files[stem + "-before.json"])
            saved = A.decode(raw_files[stem + "-actual.json"])
            A.need(A.same(saved, observation) and A.same(before["input"], declared)
                   and before["form"] == observation["form"]
                   and A.same(before["left"], row["left"]) and A.same(before["right"], row["right"])
                   and before["input_versions"] == [row["left_version"], row["right_version"]],
                   "complete before-call and actual original reference files")
    return dict(report=report, report_pin=dict(path=str(output / "REPORT.json"), **A.identity(raw)),
                request=request, request_pin=request_pin, files=artifacts)

def artifacts(A, custody, output, exclude=("REPORT.json",)):
    result = []
    for name in A.inventory(output):
        if name in exclude:
            continue
        raw = custody.read(A.relative(output, name), limit=REPORT_LIMIT)
        result.append(dict(path=name, **A.identity(raw)))
    return result

@contextlib.contextmanager
def deadline(seconds, label):
    previous = signal.getsignal(signal.SIGALRM)
    timer = signal.getitimer(signal.ITIMER_REAL)
    if timer[1] != 0:
        raise ValueError("finite collector never inherits a repeating alarm")
    started = time.monotonic()
    active = min(float(seconds), timer[0]) if timer[0] > 0 else float(seconds)
    expired = [False]
    def stop(signum, frame):
        expired[0] = True
        raise TimeoutError(label + " exceeded its fixed deadline")
    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, active)
    failed = False
    try:
        yield
    except BaseException:
        failed = True
        raise
    finally:
        elapsed = time.monotonic() - started
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        remaining = max(0.0, timer[0] - elapsed) if timer[0] > 0 else 0.0
        if remaining > 0:
            signal.setitimer(signal.ITIMER_REAL, remaining)
        if not failed and (expired[0] or elapsed >= active):
            raise TimeoutError(label + " exceeded its fixed deadline")
