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

PREFIX = "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/"
NATIVE_PREFIX = "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/"
PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
CASE_PROFILE = "operator-inputs-gc-i64-tensor-power-v1"
COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
REPORT_LIMIT = 64 << 20
PORTABLE_REPORT_LIMIT = 512 << 20
BINDING_SCHEMA = "heptatorch.i64-tensor-power.portable-oracle-binding.v1"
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
    A.need(I["schema"] == "heptatorch.i64-tensor-power.portable-functional-input.v1"
           and I["profile"] == PROFILE and I["source_commit"] == COMMIT
           and I["case_count"] == 37 and I["primary_calls"] == 111
           and I["forms"] == ["method", "function", "operator"]
           and I["overload"] == "pow.Tensor_Tensor" and I["requires_grad"] is False
           and I["dtype"] == "int64" and I["reference_seconds"] == 600
           and I["native_seconds"] == 600 and I["oracle_read_seconds"] == 2400
           and I["profile_read_seconds"] == 600 and I["outer_seconds"] == 7800
           and I["read_seconds"] == 4200,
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
    A.need(own["path"] == (NATIVE_PREFIX if role == "native" else PREFIX)
           + {"runner": "run_functional.py", "reference": "reference_power.py",
              "native": "native_power.py"}[role], "explicit independently owned collector role")
    modules = {}
    for name in ("profile", "oracle", "portable_oracle", "portable_common",
                 "public_support", "observer", "owner_client", "wire", "release",
                 "supervisor", "client_import"):
        p = I["programs"][name]
        modules[name] = A.load_module(bodies[p["path"]], root / p["path"], "_power_" + name)
    portable = A.decode(bodies[I["inputs"]["portable_oracle"]["path"]])
    A.need(portable["schema"] == "heptatorch.portable-frozen-pytorch-source.input.v1"
           and portable["source_commit"] == COMMIT
           and portable["build_version"] == I["oracle_build_version"]
           and portable["consumer_job"] == "portable-pytorch-source-oracle"
           and portable["consumer_scope"] == "heptatorch-portable-pytorch-source"
           and portable["budgets"]["read"] == 2400
           and A.same(portable["programs"]["consumer"], I["programs"]["portable_oracle"])
           and A.same(portable["programs"]["common"], I["programs"]["portable_common"])
           and A.same(portable["producer"]["program"], I["programs"]["oracle"])
           and A.same(portable["producer"]["input"], I["inputs"]["oracle"]),
           "complete original producer and explicit portable consumer remain separate")
    cases = A.decode(bodies[I["cases"]["path"]])
    A.need(cases["schema"] == "heptatorch.i64-tensor-power.ordinary-cases.v1"
           and cases["profile"] == CASE_PROFILE and cases["source_commit"] == COMMIT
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
    A.need(value["schema"] == "heptatorch.integrated-operator-profile.readback.v1"
           and value["profile"] == PROFILE
           and value["status"] == modules["profile"].READ_STATUS
           and A.same(value["source_runtime"], I["source_runtime"])
           and A.same(value["runtime_counts"],
                      dict(functions=4230, blocks=43460, instructions=199786))
           and value["units"] == 53 and value["external_calls"] == 22463
           and value["all44_original_objects_exact_each"] is True
           and value["actual_HIA_compilation"] is True
           and value["all108_tool_processes_stopped"] is True
           and value["all114_product_instances_read"] is True and value["all57_products_equal"] is True,
           "complete integrated source/53 units/44 original objects/two-cold profile; no inherited numeric qualification")
    A.need(A.same({name: pin3(pin) for name, pin in value["complete_client14"].items()},
                  I["client14"]), "all fourteen exact integrated power and Heaviside clients")
    return value

def profile_binding(A, value):
    full = dict(value)
    original = dict(full["full_report"])
    original.pop("value")
    full["full_report"] = original
    A.need(A.same(A.decode(A.encode(full)), full), "stable complete JSON profile binding")
    return full

def oracle_request(A, custody, I, root, modules, binding_path, binding_sha256):
    path = Path(binding_path).absolute()
    A.no_links(path)
    A.need(type(binding_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", binding_sha256),
           "external complete portable binding SHA256")
    raw = custody.read(path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == binding_sha256, "whole caller-fixed portable binding")
    value = A.decode(raw)
    A.need(set(value) == {"schema", "source_commit", "portable_input", "origin",
                         "producer_checkout", "artifact_root", "artifact_archive",
                         "installation_root", "installation_report", "installation_readback"}
           and value["schema"] == BINDING_SCHEMA and value["source_commit"] == COMMIT
           and A.same(value["portable_input"], I["inputs"]["portable_oracle"]),
           "explicit current installation and historical origin parameters")
    for key, limit in (("origin", 64 << 20), ("installation_report", PORTABLE_REPORT_LIMIT),
                       ("installation_readback", PORTABLE_REPORT_LIMIT)):
        pin = value[key]
        A.pin_identity(pin)
        p = Path(pin["path"]).absolute()
        A.no_links(p)
        A.need(str(p) == pin["path"] and p.is_file() and 0 <= pin["bytes"] <= limit,
               "complete externally fixed portable file descriptor: " + key)
    for key in ("producer_checkout", "artifact_root", "artifact_archive", "installation_root"):
        A.need(type(value[key]) is str, "literal current portable path")
        p = Path(value[key]).absolute()
        A.no_links(p)
        A.need(str(p) == value[key] and p.resolve(strict=True) == p
               and (p.is_file() if key == "artifact_archive" else p.is_dir()),
               "actual complete portable path: " + key)
    installed = Path(value["installation_root"])
    A.need(Path(value["installation_report"]["path"]) == installed / "REPORT.json",
           "fixed complete installation report belongs to supplied current scope")
    readback = Path(value["installation_readback"]["path"])
    for parent in (root, installed, Path(value["producer_checkout"]), Path(value["artifact_root"])):
        A.need(not readback.is_relative_to(parent),
               "original portable readback remains outside every verified tree")
    pin = dict(path=str(path), **A.identity(raw))
    return value, pin

def oracle_read(A, I, root, modules, binding_path, binding_sha256):
    custody = A.Custody()
    binding, binding_pin = oracle_request(A, custody, I, root, modules, binding_path, binding_sha256)
    P, C = modules["portable_oracle"], modules["portable_common"]
    ip = I["inputs"]["portable_oracle"]
    spec = A.decode(custody.read(root / ip["path"], ip))
    oracle_root = Path(binding["installation_root"])
    job = C.consumer_context(root, oracle_root, spec, "read")
    saved_pin = binding["installation_readback"]
    saved_raw = custody.read(Path(saved_pin["path"]), saved_pin, PORTABLE_REPORT_LIMIT)
    saved = A.decode(saved_raw)
    result = P.read_installation(
        root, root / ip["path"], ip["sha256"],
        binding["origin"]["path"], binding["origin"]["sha256"],
        binding["producer_checkout"], binding["artifact_root"],
        binding["artifact_archive"], oracle_root)
    A.need(result["schema"] == "heptatorch.portable-frozen-source.stopped.v1"
           and result["status"] == P.READ_PASS
           and result["exact_source_oracle_qualification"] is True
           and result["portable_installed_oracle_qualification"] is True
           and result["actual_Torch_executed"] is True
           and result["actual_CPU_compilation"] is False
           and result["historical_inodes_recreated"] is False
           and result["actual_HIA"] is False
           and result["native_numeric_qualification"] is False
           and result["full_PyTorch_qualification"] is False,
           "only successful complete portable exact31a installation admits a reference")
    A.need(A.same(result, saved), "entire current stopped portable read equals fixed original readback")
    fact = result["original_report"]["fact"]
    A.need(A.same({k: fact[k] for k in ("path", "blob_sha", "bytes", "sha256")},
                  binding["installation_report"])
           and A.same({k: result["complete_origin"][k] for k in ("path", "blob_sha", "bytes", "sha256")},
                      binding["origin"])
           and A.same(result["consumer_context"], job)
           and result["complete_source"]["commit"] == COMMIT,
           "full report, origin and actual consumer context agree with external binding")
    original = result["original_report"]["value"]
    fresh = result["fresh_installation"]["value"]
    version = fresh["identity"]["version"]
    A.need(original["repository"] == str(root) and original["output"] == str(oracle_root)
           and original["producer_checkout"] == binding["producer_checkout"]
           and original["artifact_root"] == binding["artifact_root"]
           and original["artifact_archive"] == binding["artifact_archive"]
           and original["origin_path"] == binding["origin"]["path"]
           and original["origin_sha256"] == binding["origin"]["sha256"]
           and A.same(original["producer_context"], result["producer_context"])
           and fresh["environment"] == str(oracle_root / "work/installed")
           and fresh["python"] == str(oracle_root / "work/installed/bin/python")
           and fresh["actual_fresh_Torch_import"] is True
           and version["git_version"] == COMMIT and version["version"] == I["oracle_build_version"]
           and version["debug"] is False
           and all(version[name] is None for name in ("cuda", "hip", "rocm", "xpu")),
           "real fresh CPU installation, original producer evidence and current execution paths")
    custody.stable()
    return dict(schema="heptatorch.i64-power.portable-oracle-admission.v1",
                binding=dict(pin=binding_pin, value=binding),
                original_complete_readback=dict(pin=saved_pin,
                    physical=custody.files[str(Path(saved_pin["path"]))]),
                portable_readback=result)

def oracle_binding(A, admitted):
    result = admitted["portable_readback"]
    fresh = result["fresh_installation"]
    value = dict(schema="heptatorch.i64-power.portable-oracle-content-binding.v1",
        binding=admitted["binding"], original_complete_readback=admitted["original_complete_readback"],
        consumer_context=result["consumer_context"], producer_context=result["producer_context"],
        complete_origin=result["complete_origin"], complete_source=result["complete_source"],
        complete_built_wheel=result["complete_built_wheel"],
        producer_checkout=result["producer_checkout"],
        complete_original_export=result["complete_original_export"],
        original_report=dict(fact=result["original_report"]["fact"]),
        fresh_installation=dict(fact=fresh["fact"], environment=fresh["value"]["environment"],
                                python=fresh["value"]["python"],
                                version=fresh["value"]["identity"]["version"]),
        complete_processes=[dict(receipt=row["receipt"], streams=row["streams"])
                            for row in result["complete_processes"]],
        exact_source_oracle_qualification=True, portable_installed_oracle_qualification=True,
        historical_inodes_recreated=False, original_context_invoked=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
    A.need(A.same(A.decode(A.encode(value)), value), "stable complete portable content binding")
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
