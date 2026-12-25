#!/usr/bin/env python3
"""One ordinary actual pow population on the wholly admitted exact31a CPU environment."""
import argparse
import hashlib
import math
import os
from pathlib import Path
import struct
import sys
import traceback
import types

SUPPORT = {
    "path": "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/support.py",
    "blob_sha": "716e9539168a446bebe24eea08f4ec6932d06938",
    "bytes": 23528,
    "sha256": "1d19299a48a4970c23110f315b2a564495ff7f05815d439af18e032fb23f8882"
}
SNAPSHOT_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
                 "numel", "logical_hex", "physical_hex"}

def load_support(repository):
    path = Path(repository).absolute() / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("complete fixed finite power support")
    module = types.ModuleType("_power_functional_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def construct(A, torch, row):
    def base(desc):
        raw = bytes.fromhex(desc["physical_hex"])
        values = list(struct.unpack("<" + "q" * desc["storage_elements"], raw))
        value = torch.tensor(values, dtype=torch.int64, device="cpu", requires_grad=False)
        A.need(bytes(value.untyped_storage()) == raw, "actual Torch complete backing words")
        return value
    def view(base_value, desc):
        return torch.as_strided(base_value, size=tuple(desc["shape"]),
                                stride=tuple(desc["strides"]), storage_offset=desc["offset"])
    left = view(base(row["left"]), row["left"])
    if row["relation"] == "same-handle":
        A.need(A.same(row["left"], row["right"]), "same-handle exact descriptor")
        right = left
    elif row["relation"] == "shared-storage":
        A.need(row["left"]["physical_hex"] == row["right"]["physical_hex"]
               and row["left"]["storage_elements"] == row["right"]["storage_elements"],
               "shared Storage exact backing bytes")
        right = torch.as_strided(left, size=tuple(row["right"]["shape"]),
                                 stride=tuple(row["right"]["strides"]),
                                 storage_offset=row["right"]["offset"])
    else:
        A.need(row["relation"] == "independent", "one exact relation")
        right = view(base(row["right"]), row["right"])
    same_storage = left.untyped_storage()._cdata == right.untyped_storage()._cdata
    A.need((left is right) is (row["relation"] == "same-handle")
           and same_storage is (row["relation"] != "independent"), "actual Tensor/Storage alias relation")
    relation = dict(relation=row["relation"], same_Tensor=left is right, same_Storage=same_storage,
                    left_Storage=str(left.untyped_storage()._cdata),
                    right_Storage=str(right.untyped_storage()._cdata))
    return left, right, relation


def snapshot(A, torch, value):
    A.need(value.dtype == torch.int64 and value.device.type == "cpu"
           and value.layout == torch.strided and value.requires_grad is False,
           "actual CPU I64 strided no-grad Tensor")
    physical, words = bytes(value.untyped_storage()), value.reshape(-1).tolist()
    A.need(all(type(word) is int and -(1 << 63) <= word < (1 << 63) for word in words),
           "complete signed I64 logical words")
    result = dict(dtype=2, width=8, shape=list(value.shape), strides=list(value.stride()),
                  offset=value.storage_offset(), storage_bytes=value.untyped_storage().nbytes(),
                  numel=value.numel(), logical_hex=b"".join(struct.pack("<q", word) for word in words).hex(),
                  physical_hex=physical.hex())
    A.need(set(result) == SNAPSHOT_KEYS and result["storage_bytes"] == len(physical)
           and len(words) == result["numel"] == math.prod(result["shape"]), "complete nine-field snapshot")
    return result


def main():
    parser = argparse.ArgumentParser()
    for name in ("repository", "input", "input-sha256", "request", "request-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    S = load_support(args.repository)
    A, custody, I, root, bodies, modules, cases = S.bootstrap(
        args.repository, args.input, args.input_sha256, "reference", site=True)
    A.need(root / I["programs"]["reference"]["path"] == Path(__file__).absolute(),
           "actual fixed reference program")
    output = Path(args.output).absolute()
    A.no_links(output)
    A.need(output.is_dir() and A.inventory(output) == [] and Path.cwd() == output
           and not output.is_relative_to(root), "fresh empty outside-repository reference directory")
    request_path = Path(args.request).absolute()
    raw = custody.read(request_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == args.request_sha256, "whole actual reference request")
    request = A.decode(raw)
    A.need(request["schema"] == "heptatorch.i64-tensor-power.reference-request.v1"
           and request["source_commit"] == S.COMMIT and request["build_version"] == I["oracle_build_version"]
           and request["output"] == str(output)
           and request["functional_input"] == dict(path=str(Path(args.input).absolute()),
                                                   **A.identity(custody.read(Path(args.input).absolute())))
           and A.same(request["programs"], I["programs"])
           and A.same(request["cases"], I["cases"]),
           "complete actual request binds fixed cases and programs")
    report = dict(schema="heptatorch.i64-tensor-power.exact-reference.v1",
        status="FAIL_ACTUAL_EXACT31A_POWER37_REFERENCE", complete=False,
        source_commit=S.COMMIT, actual_Torch_executed=False, actual_HIA_execution=False,
        full_PyTorch_qualification=False, native_numeric_qualification=False,
        request=dict(path=str(request_path), **A.identity(raw)),
        functional_input=request["functional_input"], cases=[], case_files=[],
        actual_power_calls=0, primary_failure=None, current_case=None,
        original_source_oracle_admission=request["oracle"],
        process=dict(pid=os.getpid(), ppid=os.getppid(), cwd=str(Path.cwd())),
        python=dict(executable=sys.executable, prefix=sys.prefix, version=sys.version),
        initial_environment=dict(os.environ))
    error = None
    try:
        A.need(sys.executable == request["python"] and sys.prefix == request["installed"]
               and dict(os.environ) == request["environment"], "exact actual installed interpreter/environment")
        installed = Path(request["installed"]).absolute()
        source = Path(request["source"]).absolute()
        A.need(not output.is_relative_to(source), "ordinary oracle execution outside source checkout")
        for entry in sys.path:
            if entry:
                A.need(not Path(entry).resolve().is_relative_to(source), "no checkout module imports")
        O = modules["oracle"]
        report["import_files_before"] = {
            name: O.file_fact(pin["path"], 2 << 30) for name, pin in request["import_files"].items()}
        A.need(A.same(report["import_files_before"], request["import_files"]),
               "all original complete imported module files before Torch")
        report["actual_Torch_executed"] = None
        import torch
        report["actual_Torch_executed"] = True
        report["environment_after_import"] = dict(os.environ)
        version = dict(version=str(torch.__version__), git_version=torch.version.git_version,
                       cuda=torch.version.cuda, hip=torch.version.hip,
                       rocm=getattr(torch.version, "rocm", None), xpu=getattr(torch.version, "xpu", None),
                       debug=bool(torch.version.debug))
        A.need(version == request["version"] and version["git_version"] == S.COMMIT
               and version["version"] == I["oracle_build_version"] and version["debug"] is False
               and all(version[name] is None for name in ("cuda", "hip", "rocm", "xpu"))
               and torch.backends.cuda.is_built() is False and torch.cuda.is_available() is False,
               "exact31a installed Release CPU identity, no alternate wheel")
        for name, path in (("torch_init", Path(torch.__file__).resolve()),
                           ("torch_extension", Path(torch._C.__file__).resolve()),
                           ("torch_version", Path(torch.version.__file__).resolve())):
            A.need(str(path) == request["import_files"][name]["path"]
                   and path.is_relative_to(installed), "actual imported original installed module path")
        report["oracle_version"] = version
        report["torch_config"] = torch.__config__.show()
        report["threads"] = torch.get_num_threads()
        for number, row in enumerate(cases["cases"]):
            left, right, relation = construct(A, torch, row)
            before_left, before_right = snapshot(A, torch, left), snapshot(A, torch, right)
            for side, observed in (("left", before_left), ("right", before_right)):
                A.need(A.same(observed, modules["public_support"].input_metadata(A, row[side])),
                       "complete fixed physical input and actual Torch layout")
            versions = [int(left._version), int(right._version)]
            result = dict(input=row, left=before_left, right=before_right,
                          left_version=versions[0], right_version=versions[1],
                          relation=relation, results=[])
            report["current_case"] = result
            for form in I["forms"]:
                stem = "observations/%03d-%s" % (number, form)
                before = dict(input=row, form=form, left=snapshot(A, torch, left),
                              right=snapshot(A, torch, right), input_versions=[int(left._version), int(right._version)])
                A.put(output / (stem + "-before.json"), A.encode(before))
                observed = dict(action=8, name="pow", form=form, status="entered")
                value = None
                try:
                    report["actual_power_calls"] += 1
                    value = left.pow(right) if form == "method" else (
                        torch.pow(left, right) if form == "function" else left ** right)
                    actual = snapshot(A, torch, value)
                    observed.update(status="success", default=actual, version=int(value._version),
                                    signed_values=S.values(actual),
                                    input_versions_after=[int(left._version), int(right._version)],
                                    inputs_unchanged=(A.same(snapshot(A, torch, left), before_left)
                                        and A.same(snapshot(A, torch, right), before_right)
                                        and [int(left._version), int(right._version)] == versions))
                except BaseException as operation_error:
                    observed.update(status="error", error=dict(type=type(operation_error).__name__,
                        message=str(operation_error), traceback=traceback.format_exc()))
                    if value is not None:
                        try:
                            observed["complete_failed_output"] = dict(
                                dtype=str(value.dtype), width=int(value.element_size()),
                                shape=list(value.shape), strides=list(value.stride()),
                                offset=int(value.storage_offset()), numel=int(value.numel()),
                                version=int(value._version),
                                physical_hex=bytes(value.untyped_storage()).hex())
                        except BaseException as retention:
                            observed["output_retention_error"] = dict(
                                type=type(retention).__name__, message=str(retention))
                    result["results"].append(observed)
                    A.put(output / (stem + "-actual.json"), A.encode(observed))
                    raise
                result["results"].append(observed)
                A.put(output / (stem + "-actual.json"), A.encode(observed))
                A.need(observed["inputs_unchanged"] is True
                       and actual["shape"] == S.broadcast(A, row["left"]["shape"], row["right"]["shape"]),
                       "complete ordinary output broadcast and unchanged versions/inputs")
                del value
            relative = "cases/" + row["id"] + ".json"
            saved_raw = A.encode(result)
            A.put(output / relative, saved_raw)
            report["case_files"].append(dict(path=relative, **A.identity(saved_raw)))
            report["cases"].append(result)
            report["current_case"] = None
            del left, right
        A.need(len(report["cases"]) == 37 and report["actual_power_calls"] == 111,
               "all37 fixed normal cases and111 actual Tensor/Tensor operations")
        report["import_files_after"] = {
            name: O.file_fact(pin["path"], 2 << 30) for name, pin in request["import_files"].items()}
        A.need(A.same(report["import_files_after"], report["import_files_before"]),
               "entire original imported identities unchanged after ordinary calls")
        probe_pin = I["programs"]["private_import_probe"]
        portable_input = A.decode(bodies[I["inputs"]["portable_oracle"]["path"]])
        A.need(A.same(probe_pin, portable_input["producer"]["probe"]),
               "complete private-import probe is the selected original producer probe")
        private_probe = A.load_module(bodies[probe_pin["path"]], root / probe_pin["path"],
                                      "_power_original_private_import_probe")
        report["private_import_probe"] = probe_pin
        imported, synthetic = private_probe.imported_origins(torch, installed, report)
        A.need(report["import_origin_scan_complete"] is True
               and A.same(report["imported_torch_modules"], imported)
               and A.same(report["synthetic_torch_modules"], synthetic),
               "complete actual registered namespaces and all ordinary private import paths")
        report["final_environment"] = dict(os.environ)
        A.need(report["final_environment"] == report["environment_after_import"],
               "complete post-import environment unchanged by ordinary value collection")
        custody.stable()
        report.update(status="PASS_ACTUAL_EXACT31A_POWER37_REFERENCE", complete=True)
    except BaseException as failure:
        error = failure
        report["primary_failure"] = dict(type=type(failure).__name__, message=str(failure),
                                         traceback=traceback.format_exc())
        A.json_report(output / "FAILURE.json", dict(
            primary_failure=report["primary_failure"], current_case=report["current_case"],
            actual_Torch_executed=report["actual_Torch_executed"], complete=False))
    try:
        report["artifacts"] = S.artifacts(A, custody, output)
    except BaseException as retention:
        report["retention_error"] = dict(type=type(retention).__name__, message=str(retention))
        report["status"], report["complete"] = "FAIL_ACTUAL_EXACT31A_POWER37_REFERENCE", False
        if error is None:
            error = retention
    pin = A.json_report(output / "REPORT.json", report)
    print(A.encode(dict(status=report["status"], report=pin,
                        actual_Torch_executed=report["actual_Torch_executed"])).decode(), end="", flush=True)
    return 0 if error is None else 1

if __name__ == "__main__":
    raise SystemExit(main())
