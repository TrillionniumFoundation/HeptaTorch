#!/usr/bin/env python3
"""Actual168 dtype-only public calls; exact fixed reference, wire and complete Owner replay."""
import argparse
import contextlib
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types
import zlib

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/dtype/"
FIXED = {
    "utilities": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/apply_repair.py",
        "blob_sha": "76045fb963d3a133a2174e4708dc5fe2e53624f8",
        "bytes": 39144,
        "sha256": "eb48cb372fdd15328de6d7eb66c46a49feb90e13d7e6b9f6981ac43bd47627f7"
    },
    "core_input": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/input.json",
        "blob_sha": "459524f14b1990f97de1dcc1428c41c322a345f5",
        "bytes": 50250,
        "sha256": "62ee605117d35361338b75d1820f5f593c7dd7a36af0114e2338c0bccaccc53d"
    },
    "source_controls": {
        "path": "continuation/bool_clone_canonical_successor_v1/source_controls.py",
        "blob_sha": "a2232f5eff92fbde1cce153406a4f619b7b47a3b",
        "bytes": 13846,
        "sha256": "13df1b9c17ec1d34d16e988d7f66357c1056102b73ffd6a9e5862337a88c9a3d"
    },
    "cases": {
        "path": "continuation/bool_clone_raw_preservation_v1/cases.py",
        "blob_sha": "faef0b90c4e8ea4200e7d1af35dadb29f02ed330",
        "bytes": 8373,
        "sha256": "8d1fc673e10915bca905af453047c8b6d96163ceeff306b965601c09e55bbd04"
    },
    "reference": {
        "path": "continuation/bool_clone_canonical_successor_v1/reference_clone.py",
        "blob_sha": "868c8c0c027327f93abbbcdfaace8eb106e1d883",
        "bytes": 51711,
        "sha256": "835eefd4f8ca502d15eb8e8a1609bce91b4b1fabe4c025ae984d8c0f59f0ef76"
    },
    "reference_input": {
        "path": "continuation/bool_clone_canonical_successor_v1/clone-reference-input.json",
        "blob_sha": "4b7e93dddb2522981ef6a3aa5ab4afc8cebdc410",
        "bytes": 7484,
        "sha256": "a01e3d193491f66f2cd0e686ad716fbc9ed8d51a48c6814b29d98657d9a747c2"
    },
    "public_support": {
        "path": "continuation/i64_public_client_v1/native_public_worker.py",
        "blob_sha": "2b375441f22c3449ac2974d8ca4d0eddd7bed6a8",
        "bytes": 60959,
        "sha256": "00c85fa39d2822730ccfd2830b21437820e375177fa72281d84d2917dbcb85a3"
    },
    "client_import": {
        "path": "continuation/client14_canonical_import_v1/source_controls.py",
        "blob_sha": "23b4d3f74af733b532ef3af165b53b3fb39f3a9d",
        "bytes": 23993,
        "sha256": "5b72f8db46bc8dd4f3c6c58e0021bb0b83f27e894023f1b3aac5ac58427f442c"
    },
    "owner_client": {
        "path": "tests/differentiable_view_native_review/owner_client.py",
        "blob_sha": "be3c2f608bea3971be3e0bd72a1322f5f64f2106",
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "observer": {
        "path": "tests/rankn_tensor/observer.py",
        "blob_sha": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e",
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "wire": {
        "path": "tests/differentiable_view_native_review/protocol.py",
        "blob_sha": "89bae4e52991554e40824eb4abdafe2f6f9a29b7",
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "encoder": {
        "path": "continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/client14/heptatorch/_native.py",
        "blob_sha": "bd3466576dd1a9c21560a59b6b921038dee86747",
        "bytes": 18703,
        "sha256": "ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"
    },
    "direct_worker": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/direct/native_clone.py",
        "blob_sha": "20cc53e35a409385c7a35c523a454b323e72f13a",
        "bytes": 50416,
        "sha256": "de9cdf64bf2cf4be278aa8e157216acbbe88b62eba638033150e6106f27b34d7"
    },
    "direct_input": {
        "path": "continuation/dtype_metadata_readonly_owner_v1/direct/native-input.json",
        "blob_sha": "a70e95093303c6e3e9808663fbdae699ecffa35c",
        "bytes": 4380,
        "sha256": "be086fdec2fc53d6c749ddcdf6dec200703d66ef6337c18cc5deb9adb9e3b96f"
    },
    "public_apply": {
        "path": "continuation/bool_clone_rankn_public_v1/apply_client.py",
        "blob_sha": "4d27731682976fe472d8b5783d17c5dabfab3134",
        "bytes": 9541,
        "sha256": "1f2ff2498200f7e698840586e1273b4c9a92375cee80db34822c994d7395575a"
    },
    "public_input": {
        "path": "continuation/bool_clone_rankn_public_v1/input.json",
        "blob_sha": "238ddd2e0457d8c270bdd85664ff458ccad58e24",
        "bytes": 7133,
        "sha256": "b070e2fd3a3342c480430ee1d570c8468d7e14af3b414bef708e5f4e16763928"
    },
    "dtype_apply": {
        "path": "continuation/dtype_to_public_v1/apply_client.py",
        "blob_sha": "5994536900966940949919f9e7c28a839263f01d",
        "bytes": 12859,
        "sha256": "ec36a92a98da53432ae58aad322cdd4cb5daecafeeaa3ada9b2140fbc8dbe73f"
    },
    "dtype_input": {
        "path": "continuation/dtype_to_public_v1/input.json",
        "blob_sha": "ecc28f0147587633488a77ee1c8528f6b059850c",
        "bytes": 4079,
        "sha256": "d958dd78c5e0449b1642f1b7113cb0246b4d5983768bb461d302d9d6d4436057"
    },
    "dtype_cases": {
        "path": "continuation/dtype_preserve_layout_reference_v1/cases.py",
        "blob_sha": "09d67c01a92240bb0e10ab4a80c26a7c7dcd6242",
        "bytes": 14291,
        "sha256": "fc4bc8e73fccda63074ecaae607c3c31086a05c279f4e2df93345606833b4d68"
    },
    "dtype_reference": {
        "path": "continuation/dtype_preserve_layout_reference_v1/reference_to.py",
        "blob_sha": "1d783d44b8c572e6e0b16aa17b6865fe0f60324d",
        "bytes": 58657,
        "sha256": "c9cae032891cfdd9539edbaafd7ddb96f6a2fe4ef48916cdc8ae08971ae4249e"
    },
    "dtype_reference_input": {
        "path": "continuation/dtype_preserve_layout_reference_v1/dtype-reference-input.json",
        "blob_sha": "528a8cc6ed6d1351897ddca9d466043fad95ac7b",
        "bytes": 10227,
        "sha256": "65a608109e4974e82e201d011ebb2051d897ea54d06fe784c2b069107bcfbb89"
    },
    "kernel_contract": {
        "path": "continuation/dtype_to_public_v1/original-hia-contract.json",
        "blob_sha": "7f8fc2093d9d7cde5d5816f5f75ee4b24a3c7ebe",
        "bytes": 63856,
        "sha256": "f4490ef910750f160c2336efca922cba8654c37a1b2224e147b991068991277c"
    },
    "shared_admission": {
        "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/admission.py",
        "blob_sha": "ea922a9501f36c11ebb6dd97db4db0e3e707feb9",
        "bytes": 53158,
        "sha256": "11236d7bc5f5e43097943efc93cc6a2f85b15d226ffba94b0ae439212b2c9b9c"
    },
    "shared_input": {
        "path": "continuation/current_operator_inputs_union_v1/empty-page-saved-native-admission-v1/input.json",
        "blob_sha": "db835c1d53bbc307af428e53227f6ba52f65a374",
        "bytes": 101642,
        "sha256": "6d1d1240fa12147e4a5b4a65b478e7adc4ab903eda3133beea7fac207eb1d7bb"
    }
}
SELECTED_IDS = ["dtype-float32-scalar-to-float32","dtype-float32-scalar-to-bool","dtype-float32-scalar-to-int64","dtype-float32-scalar-to-float64","dtype-float32-boundaries-to-float32","dtype-float32-boundaries-to-bool","dtype-float32-boundaries-to-int64","dtype-float32-boundaries-to-float64","dtype-float32-permuted-to-float32","dtype-float32-permuted-to-bool","dtype-float32-permuted-to-int64","dtype-float32-permuted-to-float64","dtype-float32-gapped-to-float32","dtype-float32-gapped-to-bool","dtype-float32-gapped-to-int64","dtype-float32-gapped-to-float64","dtype-float32-broadcast-to-float32","dtype-float32-broadcast-to-bool","dtype-float32-broadcast-to-int64","dtype-float32-broadcast-to-float64","dtype-float32-overlap-to-float32","dtype-float32-overlap-to-bool","dtype-float32-overlap-to-int64","dtype-float32-overlap-to-float64","dtype-float32-rank5-to-float32","dtype-float32-rank5-to-bool","dtype-float32-rank5-to-int64","dtype-float32-rank5-to-float64","dtype-float32-rank64-large-strides-to-float32","dtype-float32-rank64-large-strides-to-bool","dtype-float32-rank64-large-strides-to-int64","dtype-float32-rank64-large-strides-to-float64","dtype-float32-empty-to-float32","dtype-float32-empty-to-bool","dtype-float32-empty-to-int64","dtype-float32-empty-to-float64","dtype-float32-empty-overhang-to-float32","dtype-float32-empty-overhang-to-bool","dtype-float32-empty-overhang-to-int64","dtype-float32-empty-overhang-to-float64","dtype-bool-scalar-to-float32","dtype-bool-scalar-to-bool","dtype-bool-scalar-to-int64","dtype-bool-scalar-to-float64","dtype-bool-boundaries-to-float32","dtype-bool-boundaries-to-bool","dtype-bool-boundaries-to-int64","dtype-bool-boundaries-to-float64","dtype-bool-permuted-to-float32","dtype-bool-permuted-to-bool","dtype-bool-permuted-to-int64","dtype-bool-permuted-to-float64","dtype-bool-gapped-to-float32","dtype-bool-gapped-to-bool","dtype-bool-gapped-to-int64","dtype-bool-gapped-to-float64","dtype-bool-broadcast-to-float32","dtype-bool-broadcast-to-bool","dtype-bool-broadcast-to-int64","dtype-bool-broadcast-to-float64","dtype-bool-overlap-to-float32","dtype-bool-overlap-to-bool","dtype-bool-overlap-to-int64","dtype-bool-overlap-to-float64","dtype-bool-rank5-to-float32","dtype-bool-rank5-to-bool","dtype-bool-rank5-to-int64","dtype-bool-rank5-to-float64","dtype-bool-rank64-large-strides-to-float32","dtype-bool-rank64-large-strides-to-bool","dtype-bool-rank64-large-strides-to-int64","dtype-bool-rank64-large-strides-to-float64","dtype-bool-empty-to-float32","dtype-bool-empty-to-bool","dtype-bool-empty-to-int64","dtype-bool-empty-to-float64","dtype-bool-empty-overhang-to-float32","dtype-bool-empty-overhang-to-bool","dtype-bool-empty-overhang-to-int64","dtype-bool-empty-overhang-to-float64","dtype-int64-scalar-to-float32","dtype-int64-scalar-to-bool","dtype-int64-scalar-to-int64","dtype-int64-scalar-to-float64","dtype-int64-boundaries-to-float32","dtype-int64-boundaries-to-bool","dtype-int64-boundaries-to-int64","dtype-int64-boundaries-to-float64","dtype-int64-permuted-to-float32","dtype-int64-permuted-to-bool","dtype-int64-permuted-to-int64","dtype-int64-permuted-to-float64","dtype-int64-gapped-to-float32","dtype-int64-gapped-to-bool","dtype-int64-gapped-to-int64","dtype-int64-gapped-to-float64","dtype-int64-broadcast-to-float32","dtype-int64-broadcast-to-bool","dtype-int64-broadcast-to-int64","dtype-int64-broadcast-to-float64","dtype-int64-overlap-to-float32","dtype-int64-overlap-to-bool","dtype-int64-overlap-to-int64","dtype-int64-overlap-to-float64","dtype-int64-rank5-to-float32","dtype-int64-rank5-to-bool","dtype-int64-rank5-to-int64","dtype-int64-rank5-to-float64","dtype-int64-rank64-large-strides-to-float32","dtype-int64-rank64-large-strides-to-bool","dtype-int64-rank64-large-strides-to-int64","dtype-int64-rank64-large-strides-to-float64","dtype-int64-empty-to-float32","dtype-int64-empty-to-bool","dtype-int64-empty-to-int64","dtype-int64-empty-to-float64","dtype-int64-empty-overhang-to-float32","dtype-int64-empty-overhang-to-bool","dtype-int64-empty-overhang-to-int64","dtype-int64-empty-overhang-to-float64","dtype-float64-scalar-to-float32","dtype-float64-scalar-to-bool","dtype-float64-scalar-to-int64","dtype-float64-scalar-to-float64","dtype-float64-boundaries-to-float32","dtype-float64-boundaries-to-bool","dtype-float64-boundaries-to-int64","dtype-float64-boundaries-to-float64","dtype-float64-permuted-to-float32","dtype-float64-permuted-to-bool","dtype-float64-permuted-to-int64","dtype-float64-permuted-to-float64","dtype-float64-gapped-to-float32","dtype-float64-gapped-to-bool","dtype-float64-gapped-to-int64","dtype-float64-gapped-to-float64","dtype-float64-broadcast-to-float32","dtype-float64-broadcast-to-bool","dtype-float64-broadcast-to-int64","dtype-float64-broadcast-to-float64","dtype-float64-overlap-to-float32","dtype-float64-overlap-to-bool","dtype-float64-overlap-to-int64","dtype-float64-overlap-to-float64","dtype-float64-rank5-to-float32","dtype-float64-rank5-to-bool","dtype-float64-rank5-to-int64","dtype-float64-rank5-to-float64","dtype-float64-rank64-large-strides-to-float32","dtype-float64-rank64-large-strides-to-bool","dtype-float64-rank64-large-strides-to-int64","dtype-float64-rank64-large-strides-to-float64","dtype-float64-empty-to-float32","dtype-float64-empty-to-bool","dtype-float64-empty-to-int64","dtype-float64-empty-to-float64","dtype-float64-empty-overhang-to-float32","dtype-float64-empty-overhang-to-bool","dtype-float64-empty-overhang-to-int64","dtype-float64-empty-overhang-to-float64","dtype-float32-outside-i64-domain-to-float32","dtype-float32-outside-i64-domain-to-bool","dtype-float32-outside-i64-domain-to-int64","dtype-float32-outside-i64-domain-to-float64","dtype-float64-outside-i64-domain-to-float32","dtype-float64-outside-i64-domain-to-bool","dtype-float64-outside-i64-domain-to-int64","dtype-float64-outside-i64-domain-to-float64"]
ROUTES = ("positional", "keyword", "convenience")
COUNTS = {"cases":168,"identity_calls":42,"cross_dtype_calls":126,"portable_numeric_domain_calls":166,"unqualified_float_to_i64_calls":2,"declared_calls":925,"actual_frames":926,"owner_observations":1851}
SCHEMA = "heptatorch.dtype-to.public.native-input.v1"
REPORT_SCHEMA = "heptatorch.dtype-to.public.actual-native.v1"
STATUS = "PASS_ACTUAL_DTYPE168_PUBLIC_VALUES_AND_IDENTITY_OWNERS"
READ_STATUS = "PASS_COMPLETE_STOPPED_DTYPE168_PUBLIC_READBACK"


def bootstrap(repository, input_path, input_sha256):
    root, ip = Path(repository).absolute(), Path(input_path).absolute()
    path = root / FIXED["utilities"]["path"]
    raw = path.read_bytes()
    found = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                 bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if found != {key: FIXED["utilities"][key] for key in found}:
        raise ValueError("complete original utility identity")
    A = types.ModuleType("dtype_to_fixed_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0, "actual original CPython3.12 -I -S -B")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and ip == root / PREFIX / "native-input.json", "exact checkout cwd and input")
    custody = A.Custody()
    custody.read(path, FIXED["utilities"], 1 << 20)
    raw = custody.read(ip, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound input")
    I = A.decode(raw)
    A.need(set(I) == {"schema", "programs", "fixed", "selected_ids", "routes", "counts",
                      "cold_binary_derivation_proved_here", "full_PyTorch_qualification"}
           and I["schema"] == SCHEMA and A.same(I["fixed"], FIXED)
           and A.same(I["selected_ids"], SELECTED_IDS) and I["routes"] == list(ROUTES)
           and A.same(I["counts"], COUNTS) and set(I["programs"]) == {"worker"}
           and I["cold_binary_derivation_proved_here"] is False
           and I["full_PyTorch_qualification"] is False, "complete finite public native input")
    own = I["programs"]["worker"]
    A.need(Path(__file__).absolute() == root / own["path"], "executing fixed complete worker")
    custody.read(root / own["path"], own, 1 << 20)
    modules = {}
    for role, pin in FIXED.items():
        body = custody.read(root / pin["path"], pin, 1 << 20)
        if pin["path"].endswith(".py"):
            modules[role] = A.load_module(body, root / pin["path"], "dtype_to_fixed_" + role)
    D = modules["direct_worker"]
    direct_input = A.decode(custody.read(root / FIXED["direct_input"]["path"], FIXED["direct_input"]))
    A.need(A.same(D.FIXED, {key: FIXED[key] for key in D.FIXED})
           and A.same(direct_input["fixed"], D.FIXED)
           and A.same(direct_input["programs"]["worker"], FIXED["direct_worker"])
           and A.same(direct_input["counts"], D.COUNTS)
           and D.COUNTS["cases"] == 24 and D.COUNTS["actual_frames"] == 182,
           "complete frozen direct185 worker and all24 reference contracts retained")
    return A, custody, I, root, modules


def selected_cases(A, modules, family=None):
    complete = modules["dtype_cases"].cases()
    A.need(len(complete) == 168 and [row["id"] for row in complete] == SELECTED_IDS
           and sum(row["target_dtype"] == row["input"]["dtype"] for row in complete) == 42
           and sum(not row["portable_numeric_domain"] for row in complete) == 2,
           "complete168 fixed source/target/route plans")
    for row in complete:
        modules["dtype_cases"].validate_plan(row)
    if family is None:
        return complete
    A.need(type(family["cases"]) is list and len(family["cases"]) == 168
           and [row["input"] for row in family["cases"]] == complete,
           "all168 complete actual dtype reference rows in the original order")
    return family["cases"]


def read_client(A, custody, modules, root, admission):
    A.need(type(admission) is dict and set(admission) == {"path", "pin"},
           "explicit whole actual public SOURCE admission")
    path = Path(admission["path"]).absolute()
    A.need(str(path) == admission["path"] and path.name == "REPORT.json",
           "absolute actual public SOURCE report")
    raw = custody.read(path, admission["pin"], 64 << 20)
    report = A.decode(raw)
    input_pin = FIXED["dtype_input"]
    body = custody.read(root / input_pin["path"], input_pin, 1 << 20)
    public_input = A.decode(body)
    final14, rebuilt = modules["dtype_apply"].derive_client14(root, public_input)
    A.need(A.same({key: value for key, value in report.items()
                   if key not in {"complete_client14", "input", "execution"}}, rebuilt)
           and report["status"] == "PASS_ACTUAL_DTYPE_TO_PUBLIC_SOURCE_ONLY"
           and report["actual_CPython_SOURCE"] is True
           and report["complete_controls"]["whole_observation_total"] == 1337
           and report["complete_controls"]["dtype_observations"] == 558
           and report["complete_controls"]["all_ten_mutations_rejected"] is True
           and report["complete_original_clone_source"]["complete_controls"]["whole_observation_total"] == 502
           and report["complete_original_clone_source"]["complete_controls"]["all_seven_mutations_rejected"] is True,
           "all1337 dtype SOURCE observations and original7 plus new10 mutations reconstructed")
    A.need(A.same(report["input"], dict(path=str(root / input_pin["path"]), **A.identity(body))),
           "complete fixed public SOURCE input")
    execution = report["execution"]
    expected_argv = [str(root / FIXED["dtype_apply"]["path"]), "--repository", str(root),
                     "--input", str(root / input_pin["path"]), "--input-sha256", input_pin["sha256"],
                     "--output", str(path.parent)]
    A.need(set(execution) == {"python", "argv", "pid"} and execution["argv"] == expected_argv
           and type(execution["pid"]) is int and execution["pid"] > 0
           and type(execution["python"]) is str and execution["python"].startswith("3.12."),
           "original actual public SOURCE producer argv and process")
    files = report["complete_input_files"]
    A.need(type(files) is dict and A.same(files, rebuilt["complete_input_files"]) and len(final14) == 14,
           "entire original complete dtype source input roster")
    selected = {str(path), str(root / input_pin["path"])}
    for name, pin in files.items():
        A.need(name == pin["path"], "exact source input path")
        custody.read(root / name, pin, 1 << 20)
        selected.add(str(root / name))
    client_root = path.parent / "client14"
    complete14 = report["complete_client14"]
    A.need(set(complete14) == set(final14)
           and A.inventory(path.parent) == sorted(["REPORT.json"] + ["client14/" + name for name in final14]),
           "exact complete15 SOURCE output inventory")
    for name, raw14 in final14.items():
        pin = complete14[name]
        expected = client_root / name
        A.need(pin["path"] == str(expected)
               and custody.read(expected, pin, 1 << 20) == raw14
               and A.same(A.identity(raw14), report["complete_after14"][name]),
               "complete actual emitted final14 bound to the exact dtype-only candidate")
        selected.add(str(expected))
    custody.stable()
    return dict(report=dict(path=str(path), pin=admission["pin"], value=report),
                complete_source_reconstruction=rebuilt,
                selected_input_custody={name: custody.files[name] for name in sorted(selected)},
                client_root=str(client_root)), final14


def read_dtype_reference(A, custody, modules, root, reference_directory):
    pin = FIXED["dtype_reference_input"]
    R = modules["dtype_reference"]
    result = R.read_complete_reference(root, root / pin["path"], pin["sha256"],
                                      Path(reference_directory).absolute())
    A.need(result["status"] == "PASS_COMPLETE_STOPPED_DTYPE168_TORCH_REFERENCE_ONLY",
           "entire one-child actual dtype reference reconstructed")
    family = result["complete_family_file"]["value"]
    A.need(family["status"] == "PASS_FIXED_TORCH_DTYPE168_REFERENCE_OBSERVATIONS"
           and family["declared_cases"] == family["observed_actions"] == 168
           and family["same_dtype_identity_cases"] == 42 and family["cross_dtype_cases"] == 126
           and family["portable_numeric_domain_cases"] == 166
           and family["unqualified_float_to_i64_cases"] == 2
           and family["cases_source"] == FIXED["dtype_cases"]
           and family["Torch_executed"] is True and family["native_HIA_executed"] is False,
           "all actual dtype values and explicit qualification domain")
    for name, fact in result["complete_input_custody"].items():
        custody.read(Path(name), fact["identity"], max(64 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[name], fact), "complete reference physical inputs unchanged")
    custody.stable()
    return result


def bind_current_cast_functions(A, custody, modules, root, source):
    pin = FIXED["kernel_contract"]
    kernel_path = A.relative(root, pin["path"])
    kernel = A.decode(custody.read(kernel_path, pin, 1 << 20))
    current = source["report"]["value"]
    A.need(kernel["command"]["opcode"] == 60018 and kernel["command"]["version"] == 1
           and kernel["command"]["action"] == 1 and kernel["command"]["new_public_mode"] == 0
           and kernel["command"]["public_cross_cast_dtypes"] == [0, 1, 2, 4],
           "original exact dtype command; no extension of the public dtype surface")
    ownership_pin = kernel["original_source_ownership"]
    ownership_path = A.relative(root, ownership_pin["path"])
    proof = A.decode(custody.read(ownership_path, ownership_pin, 1 << 20))
    ownership = proof["ownership"]
    A.need(type(ownership) is dict and len(ownership) == 4211
           and A.same(current["original_function_ownership"], ownership),
           "all4211 current function owners match the complete fixed original ownership")
    candidate = Path(current["candidate"]).absolute()
    A.need(str(candidate) == current["candidate"], "absolute admitted current candidate root")
    manifest_name = "tools/current_runtime/source/manifest.json"
    manifest_path = A.relative(candidate, manifest_name)
    manifest_pin = current["after_source70"][manifest_name]
    manifest_raw = custody.read(manifest_path, manifest_pin, 1 << 20)
    manifest = A.decode(manifest_raw)
    entries = manifest["units"]
    A.need(type(entries) is list and len(entries) == 52
           and all(type(row["name"]) is str and row["name"].isascii()
                   and row["name"].isidentifier()
                   and row["path"] == "units/" + row["name"] + ".hepta" for row in entries)
           and len({row["name"] for row in entries}) == 52,
           "complete fixed52 manifest has exact canonical unit paths and unique owners")
    by_owner = {row["name"]: row for row in entries}
    selected = {str(kernel_path), str(ownership_path), str(manifest_path)}
    facts = []
    for item in kernel["functions"]:
        owner = ownership[item["name"]]
        A.need(type(owner) is str and owner in by_owner,
               "the original function owner is a complete current manifest member")
        name = "tools/current_runtime/source/" + by_owner[owner]["path"]
        expected = current["after_source70"][name]
        A.need(by_owner[owner]["sha256"] == expected["sha256"]
               and A.same(current["complete52_unit_facts"][owner]["identity"], expected),
               "current manifest, full source roster and whole-unit fact agree exactly")
        original_path = A.relative(root, item["unit"]["path"])
        original = custody.read(original_path, item["unit"], 1 << 20)
        path = A.relative(candidate, name)
        raw = custody.read(path, expected, 1 << 20)
        body = item["body"].encode("utf-8")
        header = ("hia-asm.v1 hepta.hia.program.v8 " + owner + "\n").encode("ascii")
        offset = item["utf8_offset"]
        A.need(type(offset) is int and offset >= 0 and original.startswith(header)
               and raw.startswith(header) and body.startswith(("fn " + item["name"] + "(").encode("ascii"))
               and original.count(body) == 1 and original.find(body) == offset
               and original[offset:offset + len(body)] == body
               and raw.count(body) == 1 and A.same(A.identity(body), {
                   key: item[key] for key in ("blob_sha", "bytes", "sha256")}),
               "each complete original cast body and offset bind to its exact original and current owner unit")
        selected.update((str(original_path), str(path)))
        facts.append(dict(name=item["name"], owner_unit=owner, current_member=name,
                          original_unit=dict(path=str(original_path), **A.identity(original)),
                          original_function_offset=offset,
                          current_unit=dict(path=str(path), **A.identity(raw)),
                          current_function_offset=raw.find(body), complete_function=A.identity(body)))
    A.need(len(facts) == 20 and len({row["name"] for row in facts}) == 20,
           "all20 complete original cast/admission/layout functions bound to the native candidate")
    A.need(all(path in custody.files for path in selected), "complete selected original/current cast custody")
    return dict(contract=pin, ownership_source=ownership_pin,
                current_manifest=dict(path=str(manifest_path), **A.identity(manifest_raw)),
                current_functions=facts,
                selected_input_custody={path: custody.files[path] for path in sorted(selected)},
                HIA_functions_changed_here=False)


def cast_unit_binding_source_controls(A, custody, modules, root):
    """Exercise the same whole-unit binder with complete fixed bytes and a virtual candidate tree."""
    fixtures = {
        "manifest": {"path": "continuation/dtype_metadata_readonly_owner_v1/after/manifest.json",
                     "blob_sha": "729e91f977339abbe51072a77d8e5cb2be2747ba", "bytes": 10052,
                     "sha256": "712a11212ebb981cd0221d19cbe21128badcaf7e4ef6baffa7bdae2143f3d28a"},
        "scan3920v1_08": {
            "path": "continuation/bool_clone_canonical_successor_v1/source70/tools/current_runtime/source/units/scan3920v1_08.hepta",
            "blob_sha": "d81c2aa42b95369aa7a812d2c30e6d4d40972c07", "bytes": 468017,
            "sha256": "c6c979f8a9eca09a191c58a609f8bee84ea39531756713e633a5a22754a2fb48"}}
    kernel = A.decode(custody.read(A.relative(root, FIXED["kernel_contract"]["path"]),
                                  FIXED["kernel_contract"], 1 << 20))
    proof_pin = kernel["original_source_ownership"]
    ownership = A.decode(custody.read(A.relative(root, proof_pin["path"]), proof_pin, 1 << 20))["ownership"]
    fixed_bytes = {key: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                   for key, pin in fixtures.items()}
    manifest = A.decode(fixed_bytes["manifest"])
    candidate = root / ".dtype-cast-unit-SOURCE-virtual-candidate"
    member_prefix = "tools/current_runtime/source/"
    manifest_member = member_prefix + "manifest.json"
    virtual = {str(candidate / manifest_member): fixed_bytes["manifest"]}
    after = {manifest_member: A.identity(fixed_bytes["manifest"])}
    unit_facts = {}
    for item in kernel["functions"]:
        owner = ownership[item["name"]]
        original = custody.read(A.relative(root, item["unit"]["path"]), item["unit"], 1 << 20)
        raw = fixed_bytes["scan3920v1_08"] if owner == "scan3920v1_08" else original
        member = member_prefix + "units/" + owner + ".hepta"
        pin = A.identity(raw)
        A.need(all(row["sha256"] == pin["sha256"] for row in manifest["units"] if row["name"] == owner)
               and sum(row["name"] == owner for row in manifest["units"]) == 1,
               "complete frozen metadata manifest admits each exact SOURCE fixture unit")
        virtual[str(candidate / member)] = raw
        after[member] = pin
        unit_facts[owner] = dict(identity=pin)
    current = dict(candidate=str(candidate), after_source70=after,
                   original_function_ownership=ownership, complete52_unit_facts=unit_facts)

    class MemoryCustody:
        def __init__(self, files):
            self.raw_files = files
            self.files = {}
        def read(self, path, expected=None, limit=32 << 20):
            name = str(path)
            if name not in self.raw_files:
                raw = custody.read(path, expected, limit)
                self.files[name] = custody.files[name]
                return raw
            raw = self.raw_files[name]
            A.need(type(raw) is bytes and len(raw) <= limit, "complete bounded SOURCE fixture file")
            actual = A.identity(raw)
            if expected is not None:
                A.need(type(expected) is dict and type(expected["bytes"]) is int
                       and all(type(expected[key]) is type(actual[key]) and expected[key] == actual[key]
                               for key in ("blob_sha", "bytes", "sha256")),
                       "complete SOURCE fixture identity")
            self.files[name] = dict(path=name, identity=actual, synthetic_SOURCE_fixture=True)
            return raw

    result = bind_current_cast_functions(A, MemoryCustody(virtual), modules, root,
                                         dict(report=dict(value=current)))
    A.need(len(result["current_functions"]) == 20
           and len({row["owner_unit"] for row in result["current_functions"]}) == 6,
           "all20 complete cast functions and six exact owner modules pass the production binder")
    selected = next(row for row in kernel["functions"] if row["name"] == "rankn_index_select_admit")
    A.need("/source70/" not in selected["unit"]["path"],
           "the actual failed alternate original carrier is present without inventing a prefix")
    try:
        selected["unit"]["path"].split("/source70/", 1)[1]
    except IndexError as error:
        historical = dict(error_type=type(error).__name__, error_message=str(error),
                          original_function=selected["name"], original_unit=selected["unit"])
    else:
        raise ValueError("the retained original failed path expression unexpectedly accepted")
    observations = [dict(control="complete20-six-owner-positive", kind="positive",
                         expected_rejection=False, complete_binding=result)]
    selected_owner = ownership[selected["name"]]
    selected_member = member_prefix + "units/" + selected_owner + ".hepta"
    selected_path = str(candidate / selected_member)
    manifest_path = str(candidate / manifest_member)
    for label in ("owner-mismatch", "duplicate-manifest-owner", "noncanonical-manifest-member",
                  "manifest-sha-mismatch", "unit-fact-mismatch", "changed-original-carrier",
                  "missing-current-function", "duplicate-current-function", "wrong-current-unit-header"):
        changed = A.decode(A.encode(current))
        files = dict(virtual)
        m = A.decode(files[manifest_path])
        entry = next(row for row in m["units"] if row["name"] == selected_owner)
        if label == "owner-mismatch":
            changed["original_function_ownership"][selected["name"]] = "scan3920v1_23"
        elif label == "duplicate-manifest-owner":
            m["units"][-1] = dict(entry)
        elif label == "noncanonical-manifest-member":
            entry["path"] = "unbound/" + selected_owner + ".hepta"
        elif label == "manifest-sha-mismatch":
            entry["sha256"] = "0" * 64
        elif label == "unit-fact-mismatch":
            changed["complete52_unit_facts"][selected_owner]["identity"]["sha256"] = "0" * 64
        elif label == "changed-original-carrier":
            original_path = A.relative(root, selected["unit"]["path"])
            files[str(original_path)] = custody.read(original_path, selected["unit"], 1 << 20) + b"\n"
        else:
            body = selected["body"].encode("utf-8")
            raw = files[selected_path]
            A.need(raw.count(body) == 1, "one complete live SOURCE mutation target")
            if label == "missing-current-function":
                raw = raw.replace(body, b"")
            elif label == "duplicate-current-function":
                raw += body
            else:
                old_header = ("hia-asm.v1 hepta.hia.program.v8 " + selected_owner + "\n").encode("ascii")
                A.need(raw.startswith(old_header), "exact SOURCE unit header mutation")
                raw = b"hia-asm.v1 hepta.hia.program.v8 wrong_owner\n" + raw[len(old_header):]
            files[selected_path] = raw
            changed["after_source70"][selected_member] = A.identity(raw)
            changed["complete52_unit_facts"][selected_owner]["identity"] = A.identity(raw)
            entry["sha256"] = A.identity(raw)["sha256"]
        files[manifest_path] = A.encode(m)
        changed["after_source70"][manifest_member] = A.identity(files[manifest_path])
        try:
            bind_current_cast_functions(A, MemoryCustody(files), modules, root,
                                        dict(report=dict(value=changed)))
        except (ValueError, KeyError, TypeError) as error:
            observations.append(dict(control=label, kind="negative", expected_rejection=True,
                                     error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("complete cast-unit provenance mutation accepted: " + label)
    A.need(len(observations) == 10 and len({row["control"] for row in observations}) == 10,
           "one complete positive and nine exact source-to-unit provenance refusals")
    return dict(schema="heptatorch.dtype-cast-unit-binding.source-controls.v1",
                status="PASS_COMPLETE_CAST_UNIT_BINDING_SOURCE_ONLY",
                controls=observations, total=10, positive=1, negative=9,
                historical_original_path_failure=historical,
                complete_original_functions=20, complete_owner_units=6,
                candidate_tree_is_virtual_SOURCE_fixture=True, actual_CPython_SOURCE=True,
                actual_HIA=False, actual_Torch=False, actual_Owner_observed=False,
                native_numeric_qualification=False)


def bind_union_cast_functions(A, custody, modules, root, shared):
    pin = FIXED["kernel_contract"]
    kernel_path = A.relative(root, pin["path"])
    kernel = A.decode(custody.read(kernel_path, pin, 1 << 20))
    original_source = shared["original_source_report"]
    current = shared["experimental_source_report"]
    hia = shared["selected_evidence"]["final-hia-source.json"]
    A.need(current["parent_source"] == shared["original_source_root"]
           and original_source["candidate"] == shared["original_source_root"]
           and A.same(current["parent_source71"], original_source["complete_final_source71"])
           and current["candidate_source"] == shared["source_root"]
           and A.same(current["after_source71"], shared["value"]["complete_final_source71"])
           and current["complete_structural_comparison"]["changed_functions"] == ["ua2019_entry"]
           and current["complete_structural_comparison"]["unchanged_functions"] == 4229
           and current["complete_structural_comparison"]["unchanged_unit_count"] == 52
           and shared["value"]["original_external_source_call_sites"] == 22398
           and shared["value"]["external_source_call_sites"] == 22463,
           "exact original acb9 cast ownership proof and separate complete GC775 source projection")
    A.need(kernel["command"]["opcode"] == 60018 and kernel["command"]["version"] == 1
           and kernel["command"]["action"] == 1 and kernel["command"]["new_public_mode"] == 0
           and kernel["command"]["public_cross_cast_dtypes"] == [0, 1, 2, 4],
           "original exact dtype command; no extension of the public dtype surface")
    ownership_pin = kernel["original_source_ownership"]
    ownership_path = A.relative(root, ownership_pin["path"])
    proof = A.decode(custody.read(ownership_path, ownership_pin, 1 << 20))
    ownership = proof["ownership"]
    BI_pin = shared["producer_input"]["parents"]["inputs"]["input"]
    BI_path = A.relative(root, BI_pin["path"])
    BI = A.decode(custody.read(BI_path, BI_pin, 1 << 20))
    packet_pin = BI["function_packet"]
    packet_path = A.relative(root, packet_pin["path"])
    packet = A.decode(custody.read(packet_path, packet_pin, 1 << 20))
    final_ownership = hia["complete4230_function_ownership"]
    A.need(type(ownership) is dict and len(ownership) == 4211
           and A.same(hia["complete_original4211_owner_map"], ownership)
           and type(final_ownership) is dict and len(final_ownership) == 4230
           and A.same(final_ownership, packet["complete_function_ownership"])
           and all(final_ownership[name] == owner for name, owner in ownership.items())
           and set(final_ownership) - set(ownership) == {row["name"] for row in packet["new_functions"]}
           and len(packet["new_functions"]) == 19,
           "all4211 original owners unchanged and only the exact19 declared new owners")
    candidate = Path(current["candidate_source"]).absolute()
    A.need(str(candidate) == current["candidate_source"], "absolute admitted current candidate root")
    manifest_name = "tools/current_runtime/source/manifest.json"
    manifest_path = A.relative(candidate, manifest_name)
    manifest_pin = current["after_source71"][manifest_name]
    manifest_raw = custody.read(manifest_path, manifest_pin, 1 << 20)
    manifest = A.decode(manifest_raw)
    entries = manifest["units"]
    A.need(type(entries) is list and len(entries) == 53
           and all(type(row["name"]) is str and row["name"].isascii()
                   and row["name"].isidentifier()
                   and row["path"] == "units/" + row["name"] + ".hepta" for row in entries)
           and len({row["name"] for row in entries}) == 53,
           "complete fixed53 manifest has exact canonical unit paths and unique owners")
    by_owner = {row["name"]: row for row in entries}
    selected = {str(kernel_path), str(ownership_path), str(manifest_path), str(BI_path), str(packet_path)}
    facts = []
    for item in kernel["functions"]:
        owner = ownership[item["name"]]
        A.need(type(owner) is str and owner in by_owner,
               "the original function owner is a complete current manifest member")
        name = "tools/current_runtime/source/" + by_owner[owner]["path"]
        expected = current["after_source71"][name]
        A.need(by_owner[owner]["sha256"] == expected["sha256"]
               and A.same(hia["complete53_units"][owner]["identity"], expected)
               and A.same(original_source["complete_final_source71"][name], expected),
               "current manifest, full source roster and whole-unit fact agree exactly")
        original_path = A.relative(root, item["unit"]["path"])
        original = custody.read(original_path, item["unit"], 1 << 20)
        path = A.relative(candidate, name)
        raw = custody.read(path, expected, 1 << 20)
        body = item["body"].encode("utf-8")
        header = ("hia-asm.v1 hepta.hia.program.v8 " + owner + "\n").encode("ascii")
        offset = item["utf8_offset"]
        A.need(type(offset) is int and offset >= 0 and original.startswith(header)
               and raw.startswith(header) and body.startswith(("fn " + item["name"] + "(").encode("ascii"))
               and original.count(body) == 1 and original.find(body) == offset
               and original[offset:offset + len(body)] == body
               and raw.count(body) == 1 and A.same(A.identity(body), {
                   key: item[key] for key in ("blob_sha", "bytes", "sha256")}),
               "each complete original cast body and offset bind to its exact original and current owner unit")
        selected.update((str(original_path), str(path)))
        facts.append(dict(name=item["name"], owner_unit=owner, current_member=name,
                          original_unit=dict(path=str(original_path), **A.identity(original)),
                          original_function_offset=offset,
                          current_unit=dict(path=str(path), **A.identity(raw)),
                          current_function_offset=raw.find(body), complete_function=A.identity(body)))
    A.need(len(facts) == 20 and len({row["name"] for row in facts}) == 20,
           "all20 complete original cast/admission/layout functions bound to the native candidate")
    A.need(all(path in custody.files for path in selected), "complete selected original/current cast custody")
    return dict(contract=pin, ownership_source=ownership_pin,
                original_acb9_source_report=shared["value"]["original_source_report"],
                current_GC_source_report=shared["experimental_source_pin"],
                exact_new19_owner_packet=packet_pin, complete_current_owner_count=4230,
                current_manifest=dict(path=str(manifest_path), **A.identity(manifest_raw)),
                current_functions=facts,
                selected_input_custody={path: custody.files[path] for path in sorted(selected)},
                HIA_functions_changed_here=False)


def read_union_client(A, custody, modules, root, shared):
    """Rebuild original dtype14, then the two complete later client deltas, without old report relabeling."""
    public_pin = FIXED["dtype_input"]
    public_input = A.decode(custody.read(root / public_pin["path"], public_pin, 1 << 20))
    dtype14, original = modules["dtype_apply"].derive_client14(root, public_input)
    A.need(original["status"] == "PASS_ACTUAL_DTYPE_TO_PUBLIC_SOURCE_ONLY"
           and original["actual_CPython_SOURCE"] is True
           and original["complete_controls"]["whole_observation_total"] == 1337
           and original["complete_controls"]["dtype_observations"] == 558
           and original["complete_controls"]["all_ten_mutations_rejected"] is True
           and original["complete_original_clone_source"]["complete_controls"]["whole_observation_total"] == 502
           and original["complete_original_clone_source"]["complete_controls"]["all_seven_mutations_rejected"] is True,
           "original complete1337 and all7+10 mutation gates actually recomputed")
    UI_pin = shared["producer_input"]["parents"]["operator"]["input"]
    UI = A.decode(custody.read(root / UI_pin["path"], UI_pin, 1 << 20))
    rows = [row for row in UI["client_stages"] if row["kind"] == "backward_none"]
    A.need(len(rows) == 1 and rows[0]["literal_groups"] == 2,
           "one original whole two-edit None successor after dtype")
    none_pin = rows[0]["pin"]
    none = A.decode(custody.read(root / none_pin["path"], none_pin, 1 << 20))
    OI_pin = shared["producer_input"]["parents"]["ordered_client"]["input"]
    OI = A.decode(custody.read(root / OI_pin["path"], OI_pin, 1 << 20))
    ordered_pin = OI["client_delta"]
    ordered = A.decode(custody.read(root / ordered_pin["path"], ordered_pin, 1 << 20))
    A.need(A.same({name: A.identity(raw) for name, raw in dtype14.items()}, none["before14"])
           and A.same(none["after14"], UI["final_client14"])
           and len(none["edits"]) == 2 and len(ordered["edits"]) == 4,
           "whole dtype→None→inputs/ordered client chain, no line or method-name shortcut")
    before = dtype14["heptatorch/_tensor.py"]
    current = before
    normalized = [dict(old=row["before"], new=row["after"], count=row["occurrences"])
                  for row in none["edits"]] + ordered["edits"]
    for row in normalized:
        a, b, n = row["old"].encode(), row["new"].encode(), row["count"]
        A.need(type(n) is int and n > 0 and a and b and a != b
               and current.count(a) == n, "exact complete declared forward client literal")
        current = current.replace(a, b)
    reverse = current
    for row in reversed(normalized):
        a, b, n = row["old"].encode(), row["new"].encode(), row["count"]
        A.need(reverse.count(b) == n, "exact complete inverse client literal")
        reverse = reverse.replace(b, a)
    A.need(reverse == before, "entire final Tensor inverse to the original dtype Tensor")
    expected = dict(dtype14)
    expected["heptatorch/_tensor.py"] = current
    A.need(A.same({name: A.identity(raw) for name, raw in expected.items()}, OI["expected_client14"])
           and A.same(OI["expected_client14"], shared["final_client14"]),
           "all final9bf14 complete identities from both independent producer chains")
    client_root = Path(shared["client_root"])
    final14 = {name: custody.read(A.relative(client_root, name), pin, 1 << 20)
               for name, pin in shared["final_client14"].items()}
    A.need(A.inventory(client_root) == sorted(expected)
           and all(final14[name] == expected[name] for name in expected),
           "entire actual final14 files equal reconstructed whole bytes")
    result = shared["selected_evidence"]["final-client-source.json"]
    A.need(A.same(result["complete_final14"], shared["final_client14"])
           and result["whole_observation_populations"] ==
               dict(four_family_and_metadata=1837, dtype=558, clone=277,
                    retained_None=108, inputs=64, ordered_targets=12),
           "all applicable original public controls bound to the actual final14")
    report_pin = shared["original_source_report"]["complete_evidence_reports"]["final-client-source.json"]["pin"]
    selected = {str(root / public_pin["path"]), str(root / UI_pin["path"]),
                str(root / OI_pin["path"]), str(root / none_pin["path"]),
                str(root / ordered_pin["path"]), report_pin["path"]}
    for name, pin in original["complete_input_files"].items():
        A.need(name == pin["path"], "literal complete original dtype input")
        custody.read(root / name, pin, 1 << 20)
        selected.add(str(root / name))
    selected.update(str(A.relative(client_root, name)) for name in final14)
    A.need(all(name in custody.files for name in selected), "all whole selected new client evidence")
    reconstruction = dict(original_complete_dtype_source=original,
        original_None_delta=none_pin, original_inputs_ordered_delta=ordered_pin,
        complete_six_literal_forward_inverse=True,
        complete_final14=shared["final_client14"],
        complete_same_job_final_client_source=report_pin,
        actual_native_numeric_qualification=False)
    custody.stable()
    return dict(report=dict(path=report_pin["path"],
                    pin={key: report_pin[key] for key in ("blob_sha", "bytes", "sha256")}, value=result),
                complete_source_reconstruction=reconstruction,
                selected_input_custody={name: custody.files[name] for name in sorted(selected)},
                client_root=str(client_root)), final14


def prepare(A, custody, I, root, modules, invocation, *, producer_context="child"):
    A.need(type(invocation) is dict and set(invocation) == {
        "schema", "binary", "source_admission", "client_admission", "reference_directory"}
        and invocation["schema"] == "heptatorch.dtype-to.public.native-invocation.v1",
        "complete explicit public dtype invocation")
    pin = invocation["binary"]
    A.need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
           and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 64 << 20,
           "entire explicit fixed native executable")
    binary = Path(pin["path"]).absolute()
    A.need(str(binary) == pin["path"], "absolute native executable")
    custody.read(binary, pin, 64 << 20)
    A.need(A.same(invocation["source_admission"], invocation["client_admission"]),
           "one shared unified producer admission binds both current HIA and final client")
    A.need(type(producer_context) is str and producer_context in ("child", "parent"),
           "explicit child or original-public-parent producer read role")
    consume = (modules["shared_admission"].consume if producer_context == "child"
               else modules["shared_admission"].consume_parent)
    shared = consume(A, custody, root, FIXED["shared_input"],
        invocation["source_admission"], binary,
        {key: pin[key] for key in ("blob_sha", "bytes", "sha256")})
    original_report = shared["value"]["original_source_report"]
    source = dict(report=dict(path=original_report["path"],
                      pin={key: original_report[key] for key in ("blob_sha", "bytes", "sha256")},
                      value=shared["original_source_report"]),
                  complete_source_reconstruction=shared["value"],
                  complete_source_input_custody=shared["selected_input_custody"],
                  complete_experimental_SOURCE=dict(
                      report=shared["experimental_source_pin"],
                      value=shared["experimental_source_report"]))
    client, final14 = read_union_client(A, custody, modules, root, shared)
    original14 = final14
    reference = read_dtype_reference(A, custody, modules, root, invocation["reference_directory"])
    current_cast = bind_union_cast_functions(A, custody, modules, root, shared)
    family = reference["complete_family_file"]["value"]
    selected_cases(A, modules, family)
    own_input = root / PREFIX / "native-input.json"
    raw_input = custody.read(own_input, limit=1 << 20)
    A.need(A.same(A.decode(raw_input), I), "complete active native input reread")
    own_program = root / I["programs"]["worker"]["path"]
    A.need(own_program == Path(__file__).absolute(), "active whole public native worker")
    custody.read(own_program, I["programs"]["worker"], 1 << 20)
    selected = {str(own_input), str(own_program), str(binary), source["report"]["path"],
                shared["experimental_source_pin"]["path"]}
    for fixed in FIXED.values():
        custody.read(root / fixed["path"], fixed, 1 << 20)
        selected.add(str(root / fixed["path"]))
    selected.update(str(Path(source["report"]["value"]["client14"]) / name) for name in original14)
    selected.update(current_cast["selected_input_custody"])
    selected.update(reference["complete_input_custody"])
    selected.update(client["selected_input_custody"])
    A.need(all(name in custody.files for name in selected), "all exact public gate input files")
    facts = {name: custody.files[name] for name in sorted(selected)}
    for name, fact in source["complete_source_input_custody"].items():
        A.need(name not in facts or A.same(facts[name], fact), "identical shared core input physical custody")
        facts[name] = fact
    binding = dict(native_program=I["programs"]["worker"], fixed=FIXED, selected_ids=SELECTED_IDS,
        routes=list(ROUTES), counts=COUNTS, complete_core_SOURCE=source["report"]["pin"],
        complete_core_reconstruction=A.identity(A.encode(source["complete_source_reconstruction"])),
        complete_experimental_core_SOURCE=shared["experimental_source_pin"],
        complete_experimental_core_input=shared["value"]["experimental_SOURCE_input"],
        complete_public_SOURCE=client["report"]["pin"],
        complete_public_reconstruction=A.identity(A.encode(client["complete_source_reconstruction"])),
        complete_client14={name: A.identity(raw) for name, raw in final14.items()},
        complete_reference_readback=A.identity(A.encode(reference)),
        complete_actual168_reference=reference["complete_family_file"]["pin"],
        complete_current_cast_functions=current_cast,
        cold_binary_derivation_proved_here=False, public_input_creation_qualified=False,
        full_PyTorch_qualification=False)
    custody.stable()
    return binary, pin, source, client, final14, family, binding, facts

def exercise(A, modules, run, family):
    D, M = modules["direct_worker"], modules["dtype_cases"]
    rows = selected_cases(A, modules, family)
    completed, identity_owner_differences = [], []
    for observed in rows:
        plan, expected = observed["input"], observed["result"]["default"]
        row, target = plan["input"], plan["target_dtype"]
        name, first = plan["id"], len(run.records)
        D.all_released(A, run.last_memory)
        replies = run.perform(name + "-fixture-create",
            lambda: run.session.native.request([M.wire_create(row, run.native_module.Payload)]), 1)
        response = D.one(A, list(replies), 147, payload=b"")
        source = run.session._wrap(response, rankn=True)
        A.need(type(source) is run.package.Tensor and source._session is run.session
               and source._rankn is True and source._released is False,
               "real147 fixture wrapped without public-creation qualification")
        original = D.tensor_snapshot(A, modules, run.last_memory, source._handle)
        A.need(A.same(original["metadata"], observed["source"]),
               "all complete actual dtype input bytes equal the fixed reference: " + name)
        start, owner_before = len(run.records), run.last_owner
        dtype = getattr(run.package, M.DTYPE_NAMES[target])
        if plan["route"] == "positional":
            operation = lambda: source.to(dtype)
        elif plan["route"] == "keyword":
            operation = lambda: source.to(dtype=dtype)
        else:
            A.need(plan["route"] == "convenience", "one fixed public dtype call form")
            operation = getattr(source, M.METHODS[target])
        same_dtype = row["dtype"] == target
        result = run.perform(name + "-public-" + plan["route"], operation, 2 if same_dtype else 3)
        owner_after = run.last_owner
        A.need(type(result) is run.package.Tensor and result._session is run.session
               and result._released is False and result._rankn is True,
               "actual live public Tensor on the same HIA session")
        actual = D.tensor_snapshot(A, modules, run.last_memory, result._handle)
        D.unchanged(A, modules, run.last_memory, original)
        if same_dtype:
            A.need(result is source and result._handle == source._handle
                   and A.same(actual, original),
                   "same dtype is exactly the same Python/HIA Tensor,Storage,Version and every owned byte: " + name)
        else:
            before, after = original["identities"], actual["identities"]
            A.need(result is not source and after["token"] != before["token"]
                   and after["storage"] != before["storage"]
                   and after["version_handle"] != before["version_handle"],
                   "cross-dtype result has independent Tensor/Storage/Version: " + name)
        actual_geometry = {key: value for key, value in actual["metadata"].items()
                           if key not in ("logical_hex", "physical_hex")}
        A.need(A.same(actual_geometry, M.expected_output_geometry(plan)),
               "all actual dtype/layout/offset/storage fields match the declared conversion: " + name)
        values_equal = A.same(actual["metadata"], expected)
        if plan["portable_numeric_domain"]:
            A.need(values_equal, "all nine actual finite-domain dtype result fields match actual Torch: " + name)
        public_records = run.records[start:]
        commands = [(147, 1, 2, source._handle), (96, source._handle, 6)]
        if not same_dtype:
            commands.append(M.canonical_command(source._handle, target))
        A.need(len(public_records) == len(commands)
               and all(record["application_body_hex"] == run.native_module.encode_packet([command]).hex()
                       for record, command in zip(public_records, commands)),
               "whole metadata/physical-inspection then optional exact60018 command; no fallback or retry")
        owner_keys = ("pointer", "length", "live", "raw")
        command_kinds = ["rankn_metadata147_v1_action2", "physical_inspection96_query6"]
        if not same_dtype:
            command_kinds.append("dtype_conversion60018_v1_action1")
        dispatch = []
        for command_kind, record in zip(command_kinds, public_records):
            before_owner, after_owner = record["owner_before"], record["owner_after"]
            dispatch.append(dict(command_kind=command_kind,
                frame_start=record["frame_start"], frame_end=record["frame_end"],
                complete_application_body_hex=record["application_body_hex"],
                complete_Owner_before=before_owner, complete_Owner_after=after_owner,
                complete_Owner_preserved=A.same(
                    {key: before_owner[key] for key in owner_keys},
                    {key: after_owner[key] for key in owner_keys}),
                is_conversion_dispatch=command_kind == "dtype_conversion60018_v1_action1"))
        owner_preserved = A.same({key: owner_before[key] for key in owner_keys},
                                 {key: owner_after[key] for key in owner_keys})
        if same_dtype and not owner_preserved:
            identity_owner_differences.append(dict(case_id=name,
                complete_before=owner_before, complete_after=owner_after,
                complete_dispatch=dispatch, conversion_kernel_dispatched=False,
                cause_not_inferred_from_public_method_name=True,
                original_readonly_13_96q0_98_qualification_reused=False))
        if not same_dtype:
            released = run.perform(name + "-release-result", result.release, 1)
            A.need(released is None and result._released is True,
                   "actual converted result released independently")
            D.unchanged(A, modules, run.last_memory, original)
        A.need(run.last_memory.live_tensor_count() == 1,
               "only the original fixture remains before final release")
        released = run.perform(name + "-release-source", source.release, 1)
        A.need(released is None and source._released is True, "actual source release")
        D.all_released(A, run.last_memory)
        completed.append(dict(input=plan, actual_input=original, actual_result=actual,
            complete_reference=expected, reference_actual_result=observed["result"],
            same_dtype_python_identity=same_dtype, same_dtype_complete_Owner_preserved=owner_preserved if same_dtype else None,
            complete_Owner_before=owner_before, complete_Owner_after=owner_after,
            complete_public_dispatch=dispatch, conversion_kernel_dispatched=not same_dtype,
            observer_reads_issue_application_commands=False,
            portable_numeric_domain=plan["portable_numeric_domain"],
            actual_result_equal_reference=values_equal,
            numeric_status="MATCH_FIXED_REFERENCE" if plan["portable_numeric_domain"]
                           else "OBSERVED_WITHOUT_PORTABLE_FLOAT_TO_I64_QUALIFICATION",
            out_of_domain_numeric_qualification=False,
            record_first=first, record_public_first=start, record_public_end=start + len(commands),
            record_end=len(run.records), full_input_owned_regions_unchanged=True,
            converted_result_released=not same_dtype, source_released=True,
            all_tensor_and_geometry_owners_released=True,
            original147_fixture_creation_is_not_public_qualification=True))
    final = run.perform("final-audit", lambda: run.session.native.request([(53,)]), 1)
    D.one(A, list(final), 53, value=1, payload=b"")
    D.all_released(A, run.last_memory)
    A.need(len(completed) == 168 and len(run.records) == COUNTS["declared_calls"]
           and sum(row["same_dtype_python_identity"] for row in completed) == 42
           and sum(not row["portable_numeric_domain"] for row in completed) == 2,
           "all168 public dtype calls and complete925 application-frame schedule")
    return dict(selected_ids=SELECTED_IDS, routes=list(ROUTES), cases=completed, counts=COUNTS,
        final_owner=run.last_owner, actual_reference_source_case_count=168,
        actual_public_dtype_calls=168, finite_domain_matches=166, unqualified_float_to_i64_observations=2,
        same_dtype_python_identities=42, same_dtype_Owner_differences=identity_owner_differences,
        all_same_dtype_complete_Owners_preserved=not identity_owner_differences,
        original147_fixture_creation_is_not_public_qualification=True,
        complete_native_values_observed=True, all_actual_inputs_match_full_reference=True,
        full_PyTorch_qualification=False)


class Live:
    def __init__(self, A, custody, modules, package, binary, binary_pin, output):
        self.A, self.modules, self.package = A, modules, package
        self.native_module = sys.modules[package.__name__ + "._native"]
        A.need(package.is_grad_enabled() is True, "original default transport gradient mode")
        self.actual = modules["public_support"].PublicRun(A, custody, modules, package, binary, binary_pin, output)
        self.session, self.records = self.actual.session, []
        self.label, self.within = None, 0
        try:
            self.initial_memory, self.initial_owner = self.actual.owner("initial-after-settings")
            self.last_memory, self.last_owner = self.initial_memory, self.initial_owner
            A.need(self.session.native._attempted == self.session.native._completed == 1,
                   "one original real TensorSession settings frame")
            modules["direct_worker"].all_released(A, self.initial_memory)
            self.original_request = self.session.native.request
            self.session.native.request = self.recording_request
        except BaseException as error:
            try:
                self.session.close()
            except BaseException as closing:
                error.add_note("original native close failure: " + type(closing).__name__ + ": " + str(closing))
            raise

    def recording_request(self, commands):
        A, N = self.A, self.native_module
        A.need(self.label is not None and type(commands) in (list, tuple),
               "every actual request belongs to one declared public operation")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        body = N.encode_packet(commands)
        unused, before = self.actual.owner(label + "-before")
        started = self.session.native._attempted
        rows, status, error_value, failure = [], 0, None, None
        try:
            rows = list(self.original_request(commands))
        except BaseException as error:
            failure = error
            if type(error) is N.NativeError:
                status = error.status
                error_value = dict(type=type(error).__name__, message=str(error), status=status)
            else:
                status = None
                error_value = dict(type=type(error).__name__, message=str(error))
        self.last_memory, self.last_owner = self.actual.owner(label + "-after")
        ended = self.session.native._completed
        self.records.append(dict(label=label, frame_start=started, frame_end=ended,
            status=status, application_body_hex=body.hex(),
            rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
            error=error_value, owner_before=before, owner_after=self.last_owner))
        if failure is not None:
            raise failure
        A.need(status == 0 and ended == started + 1 and self.session.native._attempted == ended,
               "one real successful frame with no retry or unobserved mode frames")
        return rows

    def perform(self, label, operation, expected_frames):
        self.A.need(self.label is None and type(label) is str and label,
                    "one nonrecursive public operation")
        start = len(self.records)
        self.label, self.within = label, 0
        try:
            result = operation()
        finally:
            self.label = None
        self.A.need(self.within == expected_frames and len(self.records) == start + expected_frames,
                    "exact real frame extent of original public callable")
        return result

    def close(self):
        self.session.close()

    @property
    def owners(self):
        return self.actual.owner_records


class Replay:
    """Consume complete retained original replies and Owners; start no process."""
    def __init__(self, A, modules, package, binary, binary_pin, output, records, owners, read_owner):
        self.A, self.modules, self.package = A, modules, package
        self.native_module = sys.modules[package.__name__ + "._native"]
        self.saved_records, self.saved_owners, self.read_owner = records, owners, read_owner
        self.records, self.owner_index, self.label, self.within = [], 0, None, 0
        A.need(package.is_grad_enabled() is True, "original default mode in stopped replay")
        outer = self

        class ReplayNative:
            def __init__(self, selected_binary, **options):
                A.need(selected_binary == binary and options == dict(timeout=120,
                    expected_sha256=binary_pin["sha256"], trace_directory=output / "transport"),
                    "original TensorSession arguments retained in stopped replay")
                self._attempted, self._completed, self.closed = 0, 0, False

            def request(self, commands):
                if self._completed == 0:
                    A.need(self._attempted == 0 and outer.native_module.encode_packet(commands)
                           == outer.native_module.encode_packet([(60082, 0, 1)]),
                           "original initialization already bound to first retained frame")
                    self._attempted = self._completed = 1
                    return [outer.native_module.Response(60082, 2, b"")]
                return outer.recording_request(commands)

            def command(self, opcode, *fields):
                return self.request([(opcode, *fields)])[0]

            def close(self):
                self.closed = True

        tensor_module = sys.modules[package.__name__ + "._tensor"]
        original_constructor = tensor_module.NativeSession
        tensor_module.NativeSession = ReplayNative
        try:
            self.session = package.TensorSession(binary, timeout=120,
                expected_sha256=binary_pin["sha256"], trace_directory=output / "transport")
        finally:
            tensor_module.NativeSession = original_constructor
        self.initial_memory, self.initial_owner = self.owner("initial-after-settings")
        self.last_memory, self.last_owner = self.initial_memory, self.initial_owner
        modules["direct_worker"].all_released(A, self.initial_memory)

    def owner(self, label):
        self.A.need(self.owner_index < len(self.saved_owners), "complete actual Owner observation retained")
        item = self.saved_owners[self.owner_index]
        self.owner_index += 1
        self.A.need(item["label"] == label, "exact retained Owner observation order")
        return self.read_owner(item), item

    def recording_request(self, commands):
        A, N = self.A, self.native_module
        A.need(self.label is not None and type(commands) in (list, tuple)
               and len(self.records) < len(self.saved_records), "one planned stopped request")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        old = self.saved_records[len(self.records)]
        A.need(type(old) is dict and set(old) == {"label", "frame_start", "frame_end",
            "status", "application_body_hex", "rows", "error", "owner_before", "owner_after"},
            "exact complete original frame observation schema")
        unused, before = self.owner(label + "-before")
        self.last_memory, self.last_owner = self.owner(label + "-after")
        rows = [N.Response(row["opcode"], row["value"], bytes.fromhex(row["payload_hex"]))
                for row in old["rows"]]
        started = self.session.native._attempted
        self.session.native._attempted = self.session.native._completed = started + 1
        wanted = dict(label=label, frame_start=started, frame_end=started + 1, status=0,
            application_body_hex=N.encode_packet(commands).hex(),
            rows=[dict(opcode=row.opcode, value=row.value, payload_hex=row.payload.hex()) for row in rows],
            error=None, owner_before=before, owner_after=self.last_owner)
        A.need(A.same(old, wanted), "every whole original frame regenerated through the real public client")
        self.records.append(wanted)
        return rows

    def perform(self, label, operation, expected_frames):
        self.A.need(self.label is None and type(label) is str and label,
                    "one nonrecursive stopped public operation")
        start = len(self.records)
        self.label, self.within = label, 0
        try:
            result = operation()
        finally:
            self.label = None
        self.A.need(self.within == expected_frames and len(self.records) == start + expected_frames,
                    "exact stopped frame extent of original public callable")
        return result

    def close(self):
        self.session.close()

    def finish(self):
        self.A.need(len(self.records) == len(self.saved_records) == COUNTS["declared_calls"]
                    and self.owner_index == len(self.saved_owners) == COUNTS["owner_observations"]
                    and self.session.native._attempted == self.session.native._completed == COUNTS["actual_frames"]
                    and self.session.closed is True,
                    "all925 original calls,1851 Owners and original926 complete frames consumed after stop")


def parse_application_request(A, body):
    A.need(type(body) is bytes and 96 <= len(body) <= 1 << 20, "one complete bounded application body")
    marker, count, length, reserved = struct.unpack_from("<8s3Q", body)
    A.need(count == 1 and length == len(body), "exact single-command whole body")
    command = list(struct.unpack_from("<8Q", body, 32))
    if marker == b"HTORCH03":
        A.need(reserved == 0 and command[0] in (60082, 147, 60018, 53),
               "only the declared ordinary fixture dtype-conversion release and audit profile")
    else:
        A.need(marker == b"HTINSP01" and reserved == 1 and len(body) == 96
               and command[0] == 96 and command[2:] == [6, 0, 0, 0, 0, 0]
               and command[1] >> 32 and (command[1] >> 24 & 255) == 1
               and command[1] & 0xffffff, "one exact complete physical96/query6 inspection")
    return command

def verify_transport(A, modules, raw_files, binary_pin, records, native_module):
    P, wire = modules["public_support"], modules["wire"]
    requests = P.parse_envelopes(A, raw_files["transport/requests.frames.bin"], b"HTOWNR01")
    responses = P.parse_envelopes(A, raw_files["transport/responses.frames.bin"], b"HTOWNS01")
    journal = raw_files["transport/frames.jsonl"]
    A.need(journal.endswith(b"\n"), "complete terminal journal newline")
    events = [A.decode(line) for line in journal.splitlines()]
    A.need(len(requests) == len(responses) == len(events) == COUNTS["actual_frames"]
           and len(records) + 1 == len(events), "all42 frames with one original initialization")
    summary = A.decode(raw_files["transport/transport.json"])
    A.need(summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events)
           and type(summary["pid"]) is int and summary["pid"] > 0,
           "complete actual process stop, clean EOF, exit0 and no request retry")
    for key in ("binary_before", "binary_after"):
        A.need(A.same(summary[key], {name: binary_pin[name] for name in ("bytes", "sha256")}),
               "entire caller-pinned executable before and after actual process")
    for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
        identity = A.identity(raw_files["transport/" + name])
        A.need(A.same(summary[name], {key: identity[key] for key in ("bytes", "sha256")}),
               "all complete retained transport identities")
    for key, name in (("stderr", "stderr.bin"), ("stdout_after_responses", "stdout-after-responses.bin")):
        A.need(raw_files["transport/" + name] == b"" and A.same(summary[key], {
            "bytes": 0, "sha256": hashlib.sha256(b"").hexdigest()}), "both complete terminal streams empty")
    decoded = []
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        expected_body = (native_module.encode_packet([(60082, 0, 1)]) if number == 1
                         else bytes.fromhex(records[number - 2]["application_body_hex"]))
        A.need(body == expected_body, "whole literal application request exactly retained")
        command = parse_application_request(A, body)
        status, values = wire.parse(response["body"])
        rows = [dict(opcode=value["opcode"], value=value["value"], payload_hex=value["payload"].hex())
                for value in values]
        A.need(type(event) is dict and set(event) == {"frame", "request", "response", "status"}
               and type(event["frame"]) is int and event["frame"] == number
               and type(event["status"]) is int and event["status"] == status,
               "whole actual transport journal event")
        for key, envelope in (("request", request["raw"]), ("response", response["raw"])):
            identity = A.identity(envelope)
            A.need(A.same(event[key], {name: identity[name] for name in ("bytes", "sha256")}),
                   "entire actual request/response envelope equals recorded journal")
        if number == 1:
            A.need(status == 0 and rows == [dict(opcode=60082, value=2, payload_hex="")],
                   "original settings acknowledgement")
        else:
            record = records[number - 2]
            A.need(type(record["frame_start"]) is int and record["frame_start"] == number - 1
                   and type(record["frame_end"]) is int and record["frame_end"] == number
                   and type(record["status"]) is int and record["status"] == status
                   and A.same(rows, record["rows"]), "all actual call records exactly cover every subsequent frame")
        A.need(type(status) is int and status == 0 and len(rows) == 1
               and rows[0]["opcode"] == command[0],
               "every actual successful response belongs to its complete declared command")
        decoded.append(dict(frame=number, command=command, status=status, rows=rows,
                            request=A.identity(request["raw"]), response=A.identity(response["raw"])))
    A.need(sum(row["command"][0] == 60082 for row in decoded) == 1
           and sum(row["command"][0] == 60018 for row in decoded) == 126
           and sum(row["command"][0] == 147 for row in decoded) == 630
           and sum(row["command"][0] == 96 for row in decoded) == 168
           and sum(row["command"][0] == 53 for row in decoded) == 1,
           "one settings,630 fixture/metadata/release,168 inspections,126 conversions and one audit")
    return dict(transport=summary, full_frames=decoded, counts=COUNTS,
                complete_transport_replayed=True, automatic_request_retry=False)


def owner_reader(A, custody, modules, output, owners, artifacts):
    A.need(type(owners) is list and len(owners) == COUNTS["owner_observations"], "all1851 original Owner observations")
    by_path = {row["path"]: row for row in artifacts}
    A.need(len(by_path) == len(artifacts), "distinct complete artifact names")
    expected_paths = set()
    shared_carriers = {}
    for item in owners:
        A.need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
               and type(item["label"]) is str and item["label"]
               and type(item["pointer"]) is str and str(int(item["pointer"])) == item["pointer"]
               and 0 < int(item["pointer"]) < 1 << 64 and type(item["live"]) is int and item["live"] == 1
               and type(item["length"]) is int and 0 < item["length"] == item["raw"]["bytes"] <= 64 << 20,
               "every complete original Owner pointer/length/live identity")
        name = item["compressed"]["path"]
        A.need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
               and name in by_path and A.same(item["compressed"], by_path[name]),
               "every entire Owner has exactly its retained compressed carrier")
        descriptor = dict(raw=item["raw"], compressed=item["compressed"], length=item["length"])
        if name in shared_carriers:
            A.need(A.same(shared_carriers[name], descriptor),
                   "one retained carrier always has the same complete raw/compressed identity and length")
        else:
            shared_carriers[name] = descriptor
        expected_paths.add(name)
    A.need(expected_paths == {name for name in by_path if name.startswith("owners/")},
           "all original Owner carriers are in the full observation roster")
    cache = {}
    def read(item):
        name = item["compressed"]["path"]
        if name not in cache:
            compressed = custody.read(A.relative(output, name), item["compressed"], 64 << 20)
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, (64 << 20) + 1)
            A.need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                   and len(raw) == item["length"] and A.same(A.identity(raw), item["raw"]),
                   "one complete gzip/CRC and exact entire original Owner bytes")
            cache.clear()
            cache[name] = modules["observer"].Memory(raw)
        return cache[name]
    return read



def run_public_dtype(A, custody, I, root, modules, invocation, output):
    binary, binary_pin, source, client, raw14, family, binding, facts = prepare(
        A, custody, I, root, modules, invocation)
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink(),
           "fresh external native output")
    for area in (root, Path(invocation["reference_directory"]).absolute(),
                 Path(source["report"]["value"]["candidate"]),
                 Path(source["report"]["value"]["client14"]), Path(client["report"]["path"]).parent):
        A.need(output != area and not output.is_relative_to(area) and not area.is_relative_to(output),
               "native evidence cannot overlap complete fixed source or reference inputs")
    output.mkdir(mode=0o700)
    report = dict(schema=REPORT_SCHEMA, status="ENTERED_ONCE", invocation=invocation,
        binding=binding, selected_input_custody=facts, observations=None, artifacts=[],
        transport_replay=None, primary_failure=None, retention_failures=[],
        actual_HIA_execution=None, actual_Torch_executed_by_this_worker=False,
        complete_actual168_Torch_observations_read=True, stopped_readback_completed=False,
        finite_defined_dtype_numeric_qualification=False,
        public_input_creation_qualified=False, cold_binary_derivation_proved_here=False,
        full_PyTorch_qualification=False)
    run = primary = execution = None
    with modules["client_import"].import_client(
            raw14, Path(client["client_root"]), "dtype_to_public_actual_client") as package:
        try:
            run = Live(A, custody, modules, package, binary, binary_pin, output)
            report["actual_HIA_execution"] = True
            execution = exercise(A, modules, run, family)
        except BaseException as error:
            primary = error
            report["primary_failure"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
        finally:
            if run is not None:
                try:
                    run.close()
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                             traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
            try:
                observations = dict(schema="heptatorch.dtype-to.public.native-observations.v1",
                    initial_owner=None if run is None else run.initial_owner,
                    owners=[] if run is None else run.owners, records=[] if run is None else run.records,
                    complete_execution=execution)
                raw = A.encode(observations)
                A.put(output / "observations.json", raw)
                report["observations"] = dict(path="observations.json", **A.identity(raw))
                pins, raw_files = modules["direct_worker"].collect_artifacts(A, custody, modules, output)
                report["artifacts"] = pins
                if primary is None:
                    N = sys.modules[package.__name__ + "._native"]
                    report["transport_replay"] = verify_transport(
                        A, modules, raw_files, binary_pin, observations["records"], N)
                    read_owner = owner_reader(A, custody, modules, output, observations["owners"], pins)
                    replay = Replay(A, modules, package, binary, binary_pin, output,
                                    observations["records"], observations["owners"], read_owner)
                    rebuilt = exercise(A, modules, replay, family)
                    replay.close()
                    replay.finish()
                    A.need(A.same(rebuilt, execution)
                           and A.same(replay.initial_owner, observations["initial_owner"]),
                           "all168 real public calls and whole Owners replay through unchanged client after stop")
                    report["stopped_readback_completed"] = True
                    A.need(execution["all_same_dtype_complete_Owners_preserved"],
                           "same-dtype metadata command sequence changed the complete Owner; conversion not dispatched; all168 observations retained")
                    report["finite_defined_dtype_numeric_qualification"] = True
                custody.stable()
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
            report["status"] = STATUS if primary is None else "FAIL_ACTUAL_DTYPE168_PUBLIC_PRESERVED"
            A.put_complete_report(output / "REPORT.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_public_dtype(A, custody, I, root, modules, invocation, output)


def read_public_dtype(A, custody, I, root, modules, invocation, output, *, producer_context="child"):
    """Read all retained originals after stop; replay client code without starting a process."""
    binary, binary_pin, source, client, raw14, family, binding, facts = prepare(
        A, custody, I, root, modules, invocation, producer_context=producer_context)
    output = Path(output).absolute()
    report_raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == REPORT_SCHEMA and report["status"] == STATUS
           and A.same(report["invocation"], invocation) and A.same(report["binding"], binding)
           and A.same(report["selected_input_custody"], facts)
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["actual_HIA_execution"] is True
           and report["actual_Torch_executed_by_this_worker"] is False
           and report["complete_actual168_Torch_observations_read"] is True
           and report["stopped_readback_completed"] is True
           and report["finite_defined_dtype_numeric_qualification"] is True
           and report["public_input_creation_qualified"] is False
           and report["cold_binary_derivation_proved_here"] is False
           and report["full_PyTorch_qualification"] is False,
           "complete successful finite real public report and unchanged original input facts")
    artifacts = report["artifacts"]
    A.need(type(artifacts) is list and len({row["path"] for row in artifacts}) == len(artifacts)
           and A.inventory(output) == sorted(["REPORT.json"] + [row["path"] for row in artifacts]),
           "complete exact stopped public artifact inventory")
    raw_files = {}
    for pin in artifacts:
        raw = custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
        if not pin["path"].startswith("owners/"):
            raw_files[pin["path"]] = raw
    op = report["observations"]
    A.need(op["path"] == "observations.json"
           and A.same({key: op[key] for key in ("blob_sha", "bytes", "sha256")},
                      A.identity(raw_files["observations.json"])), "complete actual observation file")
    observations = A.decode(raw_files["observations.json"])
    A.need(set(observations) == {"schema", "initial_owner", "owners", "records", "complete_execution"}
           and observations["schema"] == "heptatorch.dtype-to.public.native-observations.v1"
           and type(observations["records"]) is list
           and len(observations["records"]) == COUNTS["declared_calls"],
           "complete original real public observation schema")
    read_owner = owner_reader(A, custody, modules, output, observations["owners"], artifacts)
    with modules["client_import"].import_client(
            raw14, Path(client["client_root"]), "dtype_to_public_stopped_client") as package:
        N = sys.modules[package.__name__ + "._native"]
        transport = verify_transport(A, modules, raw_files, binary_pin, observations["records"], N)
        A.need(A.same(transport, report["transport_replay"]), "all stopped complete transport facts rebuilt")
        replay = Replay(A, modules, package, binary, binary_pin, output,
                        observations["records"], observations["owners"], read_owner)
        execution = exercise(A, modules, replay, family)
        replay.close()
        replay.finish()
        A.need(A.same(execution, observations["complete_execution"])
               and A.same(replay.initial_owner, observations["initial_owner"]),
               "all168 calls,926 whole frames and1851 Owners rederived from actual originals")
        A.need(execution["all_same_dtype_complete_Owners_preserved"] is True,
               "all42 same-dtype complete Owners independently rechecked after stop")
    custody.stable()
    return dict(schema="heptatorch.dtype-to.public.complete-stopped-readback.v1",
        status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **A.identity(report_raw), value=report),
        complete_execution=execution, complete_transport=transport, complete_artifacts=artifacts,
        selected_original_inputs=report["selected_input_custody"],
        full_reference_case_count=168, finite_defined_dtype_numeric_qualification=True,
        actual_HIA_rerun=False, actual_Torch_rerun=False,
        public_input_creation_qualified=False, cold_binary_derivation_proved_here=False,
        full_PyTorch_qualification=False)


def owner_roster_source_controls(A, custody, modules, root):
    """Exercise complete carrier-alias metadata checks without reading any native bytes."""
    raw_identity = dict(blob_sha="0" * 40, bytes=1, sha256="0" * 64)
    compressed = dict(path="owners/" + raw_identity["sha256"] + ".bin.gz",
                      blob_sha="1" * 40, bytes=1, sha256="1" * 64)
    owners = [dict(label="source-roster-" + str(number), pointer=str(number + 1), length=1, live=1,
                   raw=dict(raw_identity), compressed=dict(compressed))
              for number in range(COUNTS["owner_observations"])]
    reader = owner_reader(A, custody, modules, root / PREFIX / "UNUSED_SOURCE_OWNER", owners, [compressed])
    A.need(callable(reader), "same carrier with different observation labels and pointers is admitted")
    controls = [dict(control="same-carrier-identical-complete-description",
                     kind="positive", expected_rejection=False)]
    for label in ("same-carrier-different-raw-blob", "same-carrier-different-length-and-bytes"):
        bad = A.decode(A.encode(owners))
        if label == "same-carrier-different-raw-blob":
            bad[1]["raw"]["blob_sha"] = "2" * 40
        else:
            bad[1]["length"] = bad[1]["raw"]["bytes"] = 2
        try:
            owner_reader(A, custody, modules, root / PREFIX / "UNUSED_SOURCE_OWNER", bad, [compressed])
        except ValueError as error:
            A.need(str(error), "actual production roster check rejects inconsistent carrier metadata")
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("inconsistent reused Owner carrier escaped: " + label)
    return dict(schema="heptatorch.dtype-to.public.owner-carrier-source.v1",
        status="PASS_COMPLETE_OWNER_CARRIER_ROSTER_SOURCE_ONLY", controls=controls,
        total=3, positive=1, negative=2, actual_Owner_observed=False,
        original_Owner_bytes_decoded=False, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False)


def source_controls(A, custody, modules, root):
    """Execute all1337 public SOURCE controls and finite real-encoder format controls only."""
    public_pin = FIXED["dtype_input"]
    public_input = A.decode(custody.read(root / public_pin["path"], public_pin, 1 << 20))
    final14, complete_public = modules["dtype_apply"].derive_client14(root, public_input)
    A.need(complete_public["status"] == "PASS_ACTUAL_DTYPE_TO_PUBLIC_SOURCE_ONLY"
           and complete_public["complete_controls"]["whole_observation_total"] == 1337
           and complete_public["complete_controls"]["dtype_observations"] == 558
           and complete_public["complete_controls"]["all_ten_mutations_rejected"] is True
           and complete_public["complete_original_clone_source"]["complete_controls"]["all_seven_mutations_rejected"] is True,
           "all original public routes and new dtype SOURCE controls run in this process")
    M, N = modules["dtype_cases"], modules["encoder"]
    rows = selected_cases(A, modules)
    fixtures = M.fixtures()
    samples = [fixtures[index] for index in (0, 10, 20, 30)]
    A.need([row["dtype"] for row in samples] == [0, 1, 2, 4],
           "one exact full scalar fixture from each supported public real dtype")
    handle = (1 << 32) | (1 << 24) | 1
    positives = [(row["id"] + "-fixture", M.wire_create(row, N.Payload)) for row in samples]
    positives += [("settings", (60082, 0, 1)), ("rankn-metadata", (147, 1, 2, handle)),
                  ("physical-inspection", (96, handle, 6)),
                  ("public-dtype60018", M.canonical_command(handle, 4)),
                  ("public-release", (147, 1, 5, handle)), ("final-audit", (53,))]
    controls = []
    for label, command in positives:
        body = N.encode_packet([command])
        decoded = parse_application_request(A, body)
        A.need(decoded[0] == command[0], "actual original encoder positive profile")
        controls.append(dict(control=label, kind="positive", expected_rejection=False,
                             complete_packet_hex=body.hex(), decoded_command=decoded))
    ordinary = N.encode_packet([M.canonical_command(handle, 4)])
    inspection = N.encode_packet([(96, handle, 6)])
    def word(body, offset, value):
        return body[:offset] + struct.pack("<Q", value) + body[offset + 8:]
    double = word(word(inspection + inspection[32:], 8, 2), 16, 160)
    negatives = [
        ("ordinary-reserved-one", word(ordinary, 24, 1)),
        ("inspection-reserved-zero", word(inspection, 24, 0)),
        ("inspection-as-ordinary", b"HTORCH03" + word(inspection, 24, 0)[8:]),
        ("wrong-versioned-magic", b"HTSTOR01" + inspection[8:]),
        ("inspection-two-commands", double),
        ("other-inspection-query2", N.encode_packet([(96, handle, 2)])),
        ("other-inspection-query5", N.encode_packet([(96, handle, 5)])),
        ("inspection-wrong-opcode", word(inspection, 32, 13)),
        ("inspection-nonzero-padding", word(inspection, 88, 1)),
        ("inspection-storage-handle", word(inspection, 40, (1 << 32) | (2 << 24) | 1)),
        ("inspection-missing-generation", word(inspection, 40, (1 << 24) | 1)),
        ("incorrect-complete-length", word(inspection, 16, 97)),
        ("truncated-inspection", inspection[:-1]),
        ("outside-ordinary-domain", word(ordinary, 32, 186)),
    ]
    for label, body in negatives:
        try:
            parse_application_request(A, body)
        except ValueError as error:
            A.need(str(error), "actual source profile refusal")
            controls.append(dict(control=label, kind="negative", expected_rejection=True,
                complete_packet_hex=body.hex(), error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("finite public dtype profile mutant escaped: " + label)
    A.need(len(controls) == 24 and len({row["control"] for row in controls}) == 24
           and len(positives) == 10 and len(negatives) == 14,
           "all24 finite profile controls")
    identity = sum(row["target_dtype"] == row["input"]["dtype"] for row in rows)
    planned = sum(4 if row["target_dtype"] == row["input"]["dtype"] else 6 for row in rows) + 1
    A.need(identity == 42 and len(rows) - identity == 126 and planned == COUNTS["declared_calls"]
           and planned + 1 == COUNTS["actual_frames"]
           and 1 + 2 * planned == COUNTS["owner_observations"],
           "exact declared168/925/926/1851 schedule; no native execution inferred")
    custody.stable()
    return dict(schema="heptatorch.dtype-to.public.native-source-controls.v1",
        status="PASS_DTYPE168_NATIVE_ENTRY_SOURCE_ONLY",
        complete_public_SOURCE=complete_public,
        complete_final14={name: A.identity(raw) for name, raw in final14.items()},
        original_case_source=FIXED["dtype_cases"], complete168_case_identity=M.case_identity(),
        selected_original_inputs=rows, selected_ids=SELECTED_IDS, planned_routes=list(ROUTES),
        planned_counts=COUNTS, format_controls=controls, total=24, positive=10, negative=14,
        complete_owner_carrier_roster_SOURCE=owner_roster_source_controls(A, custody, modules, root),
        complete_cast_unit_binding_SOURCE=cast_unit_binding_source_controls(A, custody, modules, root),
        actual_CPython_SOURCE=True, actual_HIA=False, actual_Torch=False,
        actual_Owner_observed=False, real_frame_counts_observed=False,
        native_numeric_qualification=False, finite_defined_dtype_numeric_qualification=False,
        full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    for name in ("invocation", "invocation-sha256", "output"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    A, custody, I, root, modules = bootstrap(args.repository, args.input, args.input_sha256)
    if args.mode == "source":
        report = source_controls(A, custody, modules, root)
        custody.stable()
        print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
        return 0
    if args.invocation is None or args.invocation_sha256 is None or args.output is None:
        parser.error("run/read requires complete invocation, SHA256 and output")
    invocation_path = Path(args.invocation).absolute()
    raw = custody.read(invocation_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == args.invocation_sha256, "entire caller-bound actual invocation")
    invocation = A.decode(raw)
    function = run_public_dtype if args.mode == "run" else read_public_dtype
    result = function(A, custody, I, root, modules, invocation, args.output)
    print(json.dumps(dict(status=result["status"], report={
        key: result["report"][key] for key in ("path", "blob_sha", "bytes", "sha256")},
        actual_HIA_executed_by_this_mode=args.mode == "run", actual_Torch_rerun=False,
        finite_defined_dtype_numeric_qualification=True,
        public_input_creation_qualified=False, full_PyTorch_qualification=False),
        sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
