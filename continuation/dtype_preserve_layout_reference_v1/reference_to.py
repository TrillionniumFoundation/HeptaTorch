#!/usr/bin/env python3
"""One independently supervised fixed-wheel child observes168 bounded public dtype conversions."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import traceback
import types

PREFIX = "continuation/dtype_preserve_layout_reference_v1/"
PARENT_REFERENCE = {
    "path": "continuation/private_reference_cache_v1/reference.py",
    "blob_sha": "7f2f6810236c63e16cf3a86b78c6b8b17e78e951",
    "bytes": 50378,
    "sha256": "4588d54983db4223c2c88701bd53d47ed31463f812bd1f4105f70992b14215dc"
}
SELECTION = {
    "path": "continuation/dtype_preserve_layout_reference_v1/dtype-selection.json",
    "blob_sha": "ac1dcdebcca8ed33131d5a85d852df1b6345f2b4",
    "bytes": 22666,
    "sha256": "313c1fb48bfd5b84729e1558af75e633c38c959cbf4872be934018354bdd207d"
}
CASES = {
    "path": "continuation/dtype_preserve_layout_reference_v1/cases.py",
    "blob_sha": "09d67c01a92240bb0e10ab4a80c26a7c7dcd6242",
    "bytes": 14291,
    "sha256": "fc4bc8e73fccda63074ecaae607c3c31086a05c279f4e2df93345606833b4d68"
}
UTILITY = {
    "path": "continuation/source33_r45_geometry_postcondition_v1/apply_repair.py",
    "blob_sha": "3d0f44437b30adc5f003eb1629a8df5137d9e7fd",
    "bytes": 20321,
    "sha256": "6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b"
}
SEMANTIC_SOURCES = {
    "kernel_contract": {
        "path": "continuation/dtype_to_public_v1/original-hia-contract.json",
        "blob_sha": "7f8fc2093d9d7cde5d5816f5f75ee4b24a3c7ebe",
        "bytes": 63856,
        "sha256": "f4490ef910750f160c2336efca922cba8654c37a1b2224e147b991068991277c"
    },
    "tensor_conversions": {
        "path": "continuation/dtype_cast_boundary_review_v1/upstream/TensorConversions.cpp",
        "blob_sha": "7f667086682bc2bda9373259426d4cee9312e59d",
        "bytes": 87920,
        "sha256": "81b7019d5e7a31ba1f72d8d50a635f1dd637b827f75000fa85dfaf34bb5b9c3f"
    },
    "copy_kernel": {
        "path": "continuation/dtype_cast_boundary_review_v1/upstream/CopyKernel.cpp",
        "blob_sha": "8bf42c4cdff33f6dd3ebdaa4ad8f083e946779e5",
        "bytes": 13670,
        "sha256": "6a947ee45cbf2e72164060ff54ab72b33042edfc2773e8759481c1a4b79b0b4c"
    },
    "license": {
        "path": "continuation/public_tensor_truth_value_v1/primary/PYTORCH-LICENSE",
        "blob_sha": "c23172f7aff0254e4f0f163fb2e6e355cbaec5f4",
        "bytes": 3464,
        "sha256": "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43"
    },
    "layout_controls": {
        "path": "continuation/dtype_preserve_layout_reference_v1/source_controls.py",
        "blob_sha": "c5c5f20d8b392b32837934ed68dc29c197c8ceb6",
        "bytes": 14892,
        "sha256": "d4e0a5df86a2a0a3cf2c06e5c6a48afbb9f3db3e0f99b9f136d07cc15380629d"
    },
    "layout_case_delta": {
        "path": "continuation/dtype_preserve_layout_reference_v1/case-model-delta.json",
        "blob_sha": "335801bd4fc8aa43b70f957ee216b01eb4cff9c3",
        "bytes": 4079,
        "sha256": "a6cdcc7d81c886a672c899fea14b1065c6ba95b010068d7763430b71acb29873"
    },
    "layout_hia_evidence": {
        "path": "continuation/dtype_preserve_layout_reference_v1/current-hia-layout-evidence.json",
        "blob_sha": "fcd1ccde350e11f5050c901ebf80bd36b76b89df",
        "bytes": 36483,
        "sha256": "66907a1b88579781496661f7c6f15d05c4671b66a8a3f0c012a4539a507c37e1"
    },
    "layout_original_cases": {
        "path": "continuation/dtype_to_public_v1/native-v1/cases.py",
        "blob_sha": "4734b5433dec958f758723f313f7c616b43a1829",
        "bytes": 12676,
        "sha256": "087a995fa464fef2e22f7cb845163756ab7cd8adb67974497692a9ec53d74b53"
    },
    "layout_original_reference": {
        "path": "continuation/dtype_to_public_v1/native-v1/reference_to.py",
        "blob_sha": "a25fe665588b501a3798f1d371acf701a86fcd97",
        "bytes": 55699,
        "sha256": "ee748414e69e3211c0820b6a8b849b9b6b2a72c2d10ef827dbc337592107ebd0"
    },
    "layout_original_child": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-child-report.json",
        "blob_sha": "9c0cf4a5f3c97ecc5e12b74e5f85044b30c93f7a",
        "bytes": 122407,
        "sha256": "58c78829b6f8e05a28ebf55e7886e94bad64de9fd17f0d7b95f6ad5c53327407"
    },
    "layout_original_before": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-before-021.json",
        "blob_sha": "2cc8f8151c8849704d6ba836a20420bb3606d937",
        "bytes": 1046,
        "sha256": "e0a6bc8a10601864666cb1584f35306b7a1772b9fdeac1d2af45474b4470c418"
    },
    "layout_original_observed": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-observed-021.json",
        "blob_sha": "4be91cfa05a84eecba57c689bc245650df74a506",
        "bytes": 846,
        "sha256": "ff28a11d82b1a1a63f088ca49b42d8b6423fedca72f5689a4d1dc45f0bbc4e36"
    }
}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORACLE_VERSION = "2.15.0+cpu"
SCHEMA = "heptatorch.dtype-to.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CHILD_SCHEMA = "heptatorch.dtype-to.actual-reference-child.v1"
CHILD_PASS = "PASS_ACTUAL_FIXED_TORCH_DTYPE168_CHILD"
CHILD_FAIL = "FAIL_ACTUAL_FIXED_TORCH_DTYPE168_CHILD"
PARENT_SCHEMA = "heptatorch.dtype-to.complete-actual-reference.v1"
PARENT_PASS = "PASS_COMPLETE_ACTUAL_DTYPE168_TORCH_REFERENCE_ONLY"
PARENT_FAIL = "FAIL_COMPLETE_ACTUAL_DTYPE168_TORCH_REFERENCE"
EXPECTED_IDS = [
    "dtype-float32-scalar-to-float32",
    "dtype-float32-scalar-to-bool",
    "dtype-float32-scalar-to-int64",
    "dtype-float32-scalar-to-float64",
    "dtype-float32-boundaries-to-float32",
    "dtype-float32-boundaries-to-bool",
    "dtype-float32-boundaries-to-int64",
    "dtype-float32-boundaries-to-float64",
    "dtype-float32-permuted-to-float32",
    "dtype-float32-permuted-to-bool",
    "dtype-float32-permuted-to-int64",
    "dtype-float32-permuted-to-float64",
    "dtype-float32-gapped-to-float32",
    "dtype-float32-gapped-to-bool",
    "dtype-float32-gapped-to-int64",
    "dtype-float32-gapped-to-float64",
    "dtype-float32-broadcast-to-float32",
    "dtype-float32-broadcast-to-bool",
    "dtype-float32-broadcast-to-int64",
    "dtype-float32-broadcast-to-float64",
    "dtype-float32-overlap-to-float32",
    "dtype-float32-overlap-to-bool",
    "dtype-float32-overlap-to-int64",
    "dtype-float32-overlap-to-float64",
    "dtype-float32-rank5-to-float32",
    "dtype-float32-rank5-to-bool",
    "dtype-float32-rank5-to-int64",
    "dtype-float32-rank5-to-float64",
    "dtype-float32-rank64-large-strides-to-float32",
    "dtype-float32-rank64-large-strides-to-bool",
    "dtype-float32-rank64-large-strides-to-int64",
    "dtype-float32-rank64-large-strides-to-float64",
    "dtype-float32-empty-to-float32",
    "dtype-float32-empty-to-bool",
    "dtype-float32-empty-to-int64",
    "dtype-float32-empty-to-float64",
    "dtype-float32-empty-overhang-to-float32",
    "dtype-float32-empty-overhang-to-bool",
    "dtype-float32-empty-overhang-to-int64",
    "dtype-float32-empty-overhang-to-float64",
    "dtype-bool-scalar-to-float32",
    "dtype-bool-scalar-to-bool",
    "dtype-bool-scalar-to-int64",
    "dtype-bool-scalar-to-float64",
    "dtype-bool-boundaries-to-float32",
    "dtype-bool-boundaries-to-bool",
    "dtype-bool-boundaries-to-int64",
    "dtype-bool-boundaries-to-float64",
    "dtype-bool-permuted-to-float32",
    "dtype-bool-permuted-to-bool",
    "dtype-bool-permuted-to-int64",
    "dtype-bool-permuted-to-float64",
    "dtype-bool-gapped-to-float32",
    "dtype-bool-gapped-to-bool",
    "dtype-bool-gapped-to-int64",
    "dtype-bool-gapped-to-float64",
    "dtype-bool-broadcast-to-float32",
    "dtype-bool-broadcast-to-bool",
    "dtype-bool-broadcast-to-int64",
    "dtype-bool-broadcast-to-float64",
    "dtype-bool-overlap-to-float32",
    "dtype-bool-overlap-to-bool",
    "dtype-bool-overlap-to-int64",
    "dtype-bool-overlap-to-float64",
    "dtype-bool-rank5-to-float32",
    "dtype-bool-rank5-to-bool",
    "dtype-bool-rank5-to-int64",
    "dtype-bool-rank5-to-float64",
    "dtype-bool-rank64-large-strides-to-float32",
    "dtype-bool-rank64-large-strides-to-bool",
    "dtype-bool-rank64-large-strides-to-int64",
    "dtype-bool-rank64-large-strides-to-float64",
    "dtype-bool-empty-to-float32",
    "dtype-bool-empty-to-bool",
    "dtype-bool-empty-to-int64",
    "dtype-bool-empty-to-float64",
    "dtype-bool-empty-overhang-to-float32",
    "dtype-bool-empty-overhang-to-bool",
    "dtype-bool-empty-overhang-to-int64",
    "dtype-bool-empty-overhang-to-float64",
    "dtype-int64-scalar-to-float32",
    "dtype-int64-scalar-to-bool",
    "dtype-int64-scalar-to-int64",
    "dtype-int64-scalar-to-float64",
    "dtype-int64-boundaries-to-float32",
    "dtype-int64-boundaries-to-bool",
    "dtype-int64-boundaries-to-int64",
    "dtype-int64-boundaries-to-float64",
    "dtype-int64-permuted-to-float32",
    "dtype-int64-permuted-to-bool",
    "dtype-int64-permuted-to-int64",
    "dtype-int64-permuted-to-float64",
    "dtype-int64-gapped-to-float32",
    "dtype-int64-gapped-to-bool",
    "dtype-int64-gapped-to-int64",
    "dtype-int64-gapped-to-float64",
    "dtype-int64-broadcast-to-float32",
    "dtype-int64-broadcast-to-bool",
    "dtype-int64-broadcast-to-int64",
    "dtype-int64-broadcast-to-float64",
    "dtype-int64-overlap-to-float32",
    "dtype-int64-overlap-to-bool",
    "dtype-int64-overlap-to-int64",
    "dtype-int64-overlap-to-float64",
    "dtype-int64-rank5-to-float32",
    "dtype-int64-rank5-to-bool",
    "dtype-int64-rank5-to-int64",
    "dtype-int64-rank5-to-float64",
    "dtype-int64-rank64-large-strides-to-float32",
    "dtype-int64-rank64-large-strides-to-bool",
    "dtype-int64-rank64-large-strides-to-int64",
    "dtype-int64-rank64-large-strides-to-float64",
    "dtype-int64-empty-to-float32",
    "dtype-int64-empty-to-bool",
    "dtype-int64-empty-to-int64",
    "dtype-int64-empty-to-float64",
    "dtype-int64-empty-overhang-to-float32",
    "dtype-int64-empty-overhang-to-bool",
    "dtype-int64-empty-overhang-to-int64",
    "dtype-int64-empty-overhang-to-float64",
    "dtype-float64-scalar-to-float32",
    "dtype-float64-scalar-to-bool",
    "dtype-float64-scalar-to-int64",
    "dtype-float64-scalar-to-float64",
    "dtype-float64-boundaries-to-float32",
    "dtype-float64-boundaries-to-bool",
    "dtype-float64-boundaries-to-int64",
    "dtype-float64-boundaries-to-float64",
    "dtype-float64-permuted-to-float32",
    "dtype-float64-permuted-to-bool",
    "dtype-float64-permuted-to-int64",
    "dtype-float64-permuted-to-float64",
    "dtype-float64-gapped-to-float32",
    "dtype-float64-gapped-to-bool",
    "dtype-float64-gapped-to-int64",
    "dtype-float64-gapped-to-float64",
    "dtype-float64-broadcast-to-float32",
    "dtype-float64-broadcast-to-bool",
    "dtype-float64-broadcast-to-int64",
    "dtype-float64-broadcast-to-float64",
    "dtype-float64-overlap-to-float32",
    "dtype-float64-overlap-to-bool",
    "dtype-float64-overlap-to-int64",
    "dtype-float64-overlap-to-float64",
    "dtype-float64-rank5-to-float32",
    "dtype-float64-rank5-to-bool",
    "dtype-float64-rank5-to-int64",
    "dtype-float64-rank5-to-float64",
    "dtype-float64-rank64-large-strides-to-float32",
    "dtype-float64-rank64-large-strides-to-bool",
    "dtype-float64-rank64-large-strides-to-int64",
    "dtype-float64-rank64-large-strides-to-float64",
    "dtype-float64-empty-to-float32",
    "dtype-float64-empty-to-bool",
    "dtype-float64-empty-to-int64",
    "dtype-float64-empty-to-float64",
    "dtype-float64-empty-overhang-to-float32",
    "dtype-float64-empty-overhang-to-bool",
    "dtype-float64-empty-overhang-to-int64",
    "dtype-float64-empty-overhang-to-float64",
    "dtype-float32-outside-i64-domain-to-float32",
    "dtype-float32-outside-i64-domain-to-bool",
    "dtype-float32-outside-i64-domain-to-int64",
    "dtype-float32-outside-i64-domain-to-float64",
    "dtype-float64-outside-i64-domain-to-float32",
    "dtype-float64-outside-i64-domain-to-bool",
    "dtype-float64-outside-i64-domain-to-int64",
    "dtype-float64-outside-i64-domain-to-float64"
]


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    body = path.read_bytes()
    identity = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                    bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if identity != {key: UTILITY[key] for key in identity}:
        raise ValueError("complete original physical-custody utility identity")
    A = types.ModuleType("clone24_original_physical_utilities")
    A.__file__ = str(path)
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child),
           "unchanged original source/private interpreter flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "dtype-reference-input.json",
           "exact independent reference checkout,cwd and contract path")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    raw = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "entire caller-bound independent reference input")
    I = A.decode(raw)
    pp = PARENT_REFERENCE
    path = root / pp["path"]
    R = A.load_module(custody.read(path, pp, 1 << 20), path, "clone24_complete_original_reference")
    A.need(I["schema"] == SCHEMA and A.same(I["parent_reference"], pp)
           and A.same(I["selection"], SELECTION) and A.same(I["cases_source"], CASES)
           and A.same(I["dependencies"], R.FIXED) and A.same(I["semantic_sources"], SEMANTIC_SOURCES)
           and I["same_dtype_identity_cases"] == 42 and I["portable_numeric_domain_cases"] == 166
           and I["unqualified_float_to_i64_cases"] == 2
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT and I["oracle_version"] == ORACLE_VERSION
           and A.same([I["declared_case_count"], I["actual_reference_attempts"],
                       I["complete_reference_children"], I["child_deadline_seconds"]], [168, 168, 1, 600])
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False and set(I["programs"]) == {"reference"},
           "independent clone24 contract preserves every original private custody requirement")
    own = I["programs"]["reference"]
    A.need(root / own["path"] == Path(__file__).absolute(), "fixed complete independent reference entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    selection = A.decode(custody.read(root / SELECTION["path"], SELECTION, 1 << 20))
    bodies = {}
    for role, pin in R.FIXED.items():
        bodies[role] = custody.read(root / pin["path"], pin, max(32 << 20, pin["bytes"]))
        if pin["path"].endswith(".py"):
            compile(bodies[role], pin["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    role = "supervisor"
    modules[role] = A.load_module(bodies[role], root / R.FIXED[role]["path"], "clone24_original_" + role)
    for pin in SEMANTIC_SOURCES.values():
        custody.read(root / pin["path"], pin, 1 << 20)
    case_bytes = custody.read(root / CASES["path"], CASES, 1 << 20)
    modules["dtype_cases"] = A.load_module(case_bytes, root / CASES["path"], "clone24_complete_cases")
    layout_pin = SEMANTIC_SOURCES["layout_controls"]
    layout_path = root / layout_pin["path"]
    layout = A.load_module(custody.read(layout_path, layout_pin, 1 << 20),
                           layout_path, "dtype_preserve_layout_source_controls")
    modules["layout_source_controls"] = layout.verify(A, custody, root, modules["dtype_cases"])
    case_plan(A, R, modules, selection)
    return A, custody, I, root, R, modules, bodies, selection

def case_plan(A, R, modules, selection):
    module = modules["dtype_cases"]
    rows = module.cases()
    A.need(len(rows) == 168 and [row["id"] for row in rows] == list(EXPECTED_IDS)
           and sum(row["input"]["dtype"] == row["target_dtype"] for row in rows) == 42
           and sum(not row["portable_numeric_domain"] for row in rows) == 2,
           "complete168 real-dtype plans,42 exact identity and2 explicitly unqualified I64 observations")
    A.need(selection["schema"] == "heptatorch.dtype-to.reference-selection.v1"
           and A.same(selection["cases_source"], CASES)
           and A.same([selection["case_count"], selection["actual_reference_attempts"],
                       selection["reference_children"]], [168, 168, 1])
           and selection["selection_id"] == "dtype-byte-batch"
           and selection["qualified_numeric_domain_cases"] == 166
           and selection["unqualified_float_to_i64_cases"] == 2
           and selection["same_dtype_identity_cases"] == 42
           and selection["qualification"] is False, "entire explicit independent dtype selection")
    chosen = selection["selections"]
    A.need(type(chosen) is list and A.same(chosen, [
        dict(case_id=row["id"], actions=[row["target_dtype"]], route=row["route"]) for row in rows]),
        "one actual selected public conversion for each complete source/target/route plan")
    for row in rows:
        module.validate_plan(row)
    return [dict(id="dtype-byte-batch", family="dtype-to", selections=chosen)]


def snapshot(A, module, torch, value, dtype):
    A.need(dtype in module.DTYPE_NAMES and value.dtype == getattr(torch, module.DTYPE_NAMES[dtype])
           and value.device.type == "cpu" and value.layout == torch.strided
           and value.requires_grad is False, "actual CPU strided scalar-dtype noAD Tensor")
    physical = bytes(value.untyped_storage())
    result = dict(dtype=dtype, width=value.element_size(), shape=list(value.shape),
                  strides=list(value.stride()), offset=value.storage_offset(),
                  storage_bytes=value.untyped_storage().nbytes(), numel=value.numel(),
                  physical_hex=physical.hex(),
                  logical_hex=module.logical_bytes(physical, list(value.shape), list(value.stride()),
                                                   value.storage_offset(), value.element_size()).hex())
    module.validate_metadata(result)
    return result


def check_case(A, module, observed):
    A.need(type(observed) is dict and set(observed) == {"input", "source", "result"},
           "complete actual dtype observation")
    plan, source, result = observed["input"], observed["source"], observed["result"]
    module.validate_plan(plan)
    row, target = plan["input"], plan["target_dtype"]
    module.validate_metadata(source)
    A.need(A.same(source, module.expected_input(row)), "every original source byte and layout")
    A.need(type(result) is dict and set(result) == {
        "name", "status", "default", "input_after", "independent_storage", "python_identity",
        "source_version_before", "source_version_after", "result_version",
        "portable_numeric_domain", "portable_equivalence_claimed"}
        and result["name"] == "to" and result["status"] == "success",
        "one unchanged actual return status; unexpected exceptions cannot become a passing observation")
    module.validate_metadata(result["default"])
    module.validate_metadata(result["input_after"])
    same_dtype = target == row["dtype"]
    A.need(A.same(result["input_after"], source)
           and type(result["independent_storage"]) is bool
           and result["independent_storage"] is (not same_dtype)
           and type(result["python_identity"]) is bool and result["python_identity"] is same_dtype
           and type(result["source_version_before"]) is int and result["source_version_before"] == 0
           and type(result["source_version_after"]) is int and result["source_version_after"] == 0
           and type(result["result_version"]) is int and result["result_version"] == 0,
           "actual source, identity/fresh storage and versions without detach or mutation")
    output = result["default"]
    A.need(A.same({key: value for key, value in output.items()
                  if key not in ("logical_hex", "physical_hex")}, module.expected_output_geometry(plan)),
           "complete dtype width, exact preserve-layout strides, offset and storage geometry")
    if same_dtype:
        A.need(A.same(output, source), "same dtype is literally the source with every original byte preserved")
    A.need(result["portable_numeric_domain"] is plan["portable_numeric_domain"]
           and result["portable_equivalence_claimed"] is False,
           "actual out-of-range/nonfinite I64 observations are retained without portable numeric qualification")


def observe_to(A, module, torch, plan, output, number):
    module.validate_plan(plan)
    row, target = plan["input"], plan["target_dtype"]
    raw = bytes.fromhex(row["physical_hex"])
    backing = bytearray(raw)
    raw_tensor = (torch.frombuffer(backing, dtype=torch.uint8) if raw
                  else torch.empty(0, dtype=torch.uint8))
    base = raw_tensor.view(getattr(torch, module.DTYPE_NAMES[row["dtype"]]))
    source = torch.as_strided(base, size=row["shape"], stride=row["strides"],
                             storage_offset=row["offset"])
    before = snapshot(A, module, torch, source, row["dtype"])
    A.need(A.same(before, module.expected_input(row)), "actual complete dtype source")
    version = source._version
    before_call = dict(schema="heptatorch.dtype-to.before-actual-call.v1",
                       case=plan, name="to", source=before, source_version=version,
                       actual_process_pid=str(os.getpid()),
                       actual_python=str(Path(sys.executable).resolve()))
    A.put(output / ("before-%03d-to.json" % number), A.encode(before_call))
    try:
        dtype = getattr(torch, module.DTYPE_NAMES[target])
        if plan["route"] == "positional":
            actual = source.to(dtype)
        elif plan["route"] == "keyword":
            actual = source.to(dtype=dtype)
        else:
            A.need(plan["route"] == "convenience", "only the three exact declared public forms")
            actual = getattr(source, module.METHODS[target])()
    except BaseException as error:
        value = dict(name="to", status="error", error_type=type(error).__name__,
                     error_message=str(error), portable_numeric_domain=plan["portable_numeric_domain"],
                     portable_equivalence_claimed=False)
        A.put(output / ("observed-%03d-to.json" % number), A.encode(value))
        raise
    result = dict(name="to", status="success",
                  default=snapshot(A, module, torch, actual, target),
                  input_after=snapshot(A, module, torch, source, row["dtype"]),
                  independent_storage=source.untyped_storage()._cdata != actual.untyped_storage()._cdata,
                  python_identity=actual is source,
                  source_version_before=version, source_version_after=source._version,
                  result_version=actual._version,
                  portable_numeric_domain=plan["portable_numeric_domain"],
                  portable_equivalence_claimed=False)
    A.put(output / ("observed-%03d-to.json" % number), A.encode(result))
    observed = dict(input=plan, source=before, result=result)
    check_case(A, module, observed)
    relation = dict(case_id=plan["id"], independent_storage=result["independent_storage"],
                    python_identity=result["python_identity"],
                    input_version_before=version, input_version_after=source._version,
                    output_version=actual._version, portable_numeric_domain=plan["portable_numeric_domain"])
    return observed, relation


def process_identity_differences(left,right,path=()):
    """Exact typed differences; complete inputs are separately retained unchanged."""
    if type(left) is not type(right):
        return [dict(path=list(path),kind="type",left_type=type(left).__name__,
                     right_type=type(right).__name__,left=left,right=right)]
    if type(left) is dict:
        rows=[]
        for key in sorted(set(left)|set(right)):
            if key not in left or key not in right:
                row=dict(path=list(path+(key,)),kind="presence",
                         left_present=key in left,right_present=key in right)
                if key in left:row["left"]=left[key]
                if key in right:row["right"]=right[key]
                rows.append(row)
            else:
                rows.extend(process_identity_differences(left[key],right[key],path+(key,)))
        return rows
    if type(left) is list:
        rows=[]
        for index in range(max(len(left),len(right))):
            if index>=len(left) or index>=len(right):
                row=dict(path=list(path+(index,)),kind="presence",
                         left_present=index<len(left),right_present=index<len(right))
                if index<len(left):row["left"]=left[index]
                if index<len(right):row["right"]=right[index]
                rows.append(row)
            else:
                rows.extend(process_identity_differences(left[index],right[index],path+(index,)))
        return rows
    if left!=right:
        return [dict(path=list(path),kind="value",left=left,right=right)]
    return []


def process_identity_diagnostic(initial,receipt_actual,actual,updates):
    expected=dict(initial,environment=dict(initial["environment"],**updates))
    return dict(initial_process=initial,receipt_actual_process=receipt_actual,
                actual_process=actual,expected_process=expected,
                explicit_environment_updates=updates,
                receipt_matches_actual=receipt_actual==actual,
                actual_matches_expected=actual==expected,
                receipt_vs_actual=process_identity_differences(receipt_actual,actual),
                actual_vs_expected=process_identity_differences(actual,expected),
                initial_vs_actual=process_identity_differences(initial,actual))


def preserve_private_identity_failure(A,R,root,private,output,error):
    """Retain original failed begin-frame locals; never alter or bypass its rejection."""
    pin=R.FIXED["private_boundary"]
    A.need(pin["path"]=="continuation/private_reference_cache_v1/private_reference.py"
           and pin["blob_sha"]=="ad322ccd68ea9a246f8b9c735e0cea3648f50fe8"
           and private is not None
           and Path(private.__file__).absolute()==root/pin["path"],
           "diagnostic reads only the original complete private module")
    frames=[]
    cursor=error.__traceback__
    while cursor is not None:
        if cursor.tb_frame.f_code is private.begin.__code__:
            frames.append(cursor)
        cursor=cursor.tb_next
    report=dict(schema="heptatorch.private-reference.complete-process-identity-diagnostic.v1",
                status="ORIGINAL_PROCESS_IDENTITY_GUARD_NOT_REACHED",
                original_private_boundary=pin,original_error_type=type(error).__name__,
                original_error_message=str(error),original_begin_returned=None,
                traceback_begin_frame_count=len(frames),original_guard_relaxed=False,
                numerical_reference_started=None,qualification=False)
    if len(frames)==1:
        report.update(original_begin_returned=False,numerical_reference_started=False)
        trace=frames[0]
        A.need(Path(trace.tb_frame.f_code.co_filename).absolute()==root/pin["path"],
               "original immutable begin traceback code identity")
        local=trace.tb_frame.f_locals
        report["original_frame"]=dict(filename=trace.tb_frame.f_code.co_filename,
                                     function=trace.tb_frame.f_code.co_name,line=trace.tb_lineno)
        needed=("initial","receipt","actual")
        report["complete_identity_locals_present"]={name:name in local for name in needed}
        if (type(error) is ValueError
                and str(error)=="complete process identity and only explicit environment updates"
                and all(name in local for name in needed)):
            original_updates=A.decode(A.encode(private.ENVIRONMENT_UPDATES))
            updates=A.decode(A.encode(private.environment_updates(output)))
            A.need(A.same(original_updates,dict(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
                                               MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"))
                   and A.same(updates,dict(original_updates,TORCHINDUCTOR_CACHE_DIR=
                       str(Path(output).absolute()/"private-torchinductor-cache"))),
                   "original four updates and one exact per-output private cache remain fully bound")
            initial=A.decode(A.encode(local["initial"]))
            receipt_actual=A.decode(A.encode(local["receipt"]["actual_process"]))
            actual=A.decode(A.encode(local["actual"]))
            report.update(process_identity_diagnostic(initial,receipt_actual,actual,updates))
            A.need(not (report["receipt_matches_actual"] and report["actual_matches_expected"]),
                   "retained diagnostic preserves the original rejecting predicate")
            report.update(status="ORIGINAL_COMPLETE_PROCESS_IDENTITY_GUARD_REJECTED",
                          complete_original_frame_values_retained=True,
                          original_provenance=A.decode(A.encode(local["prov"])))
    return A.put(Path(output)/"process-identity-diagnostic.json",A.encode(report))


def child(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64",
           "unchanged exact original BASE3 private x86-64 child")
    prep = R.preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = case_plan(A, R, modules, selection)[0]
    A.need(args.selection == selected["id"], "one fixed independent child selection")
    module = modules["dtype_cases"]
    cases = {row["id"]: row for row in module.cases()}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external actual clone child evidence")
    output.mkdir(mode=0o700)
    report = dict(schema=CHILD_SCHEMA, status="ENTERED_ONCE", selection=selected,
                  source_selection=SELECTION, cases=[], case_relations=[],
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  actual_Torch_executed=False, native_HIA_executed=False,
                  complete_preparation=R.preparation_binding(prep), primary_failure=None, retention_failures=[],
                  complete_original_private_finish=False, target_source_qualification=False)
    state = primary = None
    try:
        env, private = R.original_boundary(A, custody, root, bodies)
        state = private.begin(env, output, Path(__file__).absolute())
        torch = state["torch"]
        A.need(torch.__version__ == ORACLE_VERSION and torch.version.git_version == ORACLE_COMMIT,
               "actual complete fixed official wheel version and commit")
        report["actual_Torch_executed"] = True
        report["torch_identity"] = dict(version=torch.__version__, git_version=torch.version.git_version,
            declared_dtypes=[str(getattr(torch, module.DTYPE_NAMES[dtype])) for dtype in (0, 1, 2, 4)],
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), python=str(Path(sys.executable).resolve()),
            original_eleven_predicates=state["provenance"])
        for number, chosen in enumerate(selected["selections"]):
            A.need(A.same(chosen["actions"], [cases[chosen["case_id"]]["target_dtype"]])
                   and chosen["route"] == cases[chosen["case_id"]]["route"],
                   "only the fixed target and public route may execute")
            case, relation = observe_to(A, module, torch, cases[chosen["case_id"]], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
        A.need(len(report["cases"]) == 168 and len(report["case_relations"]) == 168,
               "all168 actual dtype observations completed in the original private child")
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        try:
            report["process_identity_failure_diagnostic"] = preserve_private_identity_failure(
                A, R, root, locals().get("private"), output, error)
        except BaseException as diagnostic_error:
            report["retention_failures"].append(dict(type=type(diagnostic_error).__name__,
                message=str(diagnostic_error), traceback=traceback.format_exc()))
    finally:
        if state is not None:
            try:
                private.finish(state)
                report["complete_original_private_finish"] = True
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
        try:
            custody.stable()
            report["complete_fixed_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = CHILD_PASS if primary is None else CHILD_FAIL
        pin = A.put(output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report

def run_one(A, custody, root, R, I, modules, bodies, prep, input_path, input_sha256, selection, output):
    area = output / selection["id"]
    area.mkdir(mode=0o700)
    process = area / "process"
    process.mkdir(mode=0o700)
    child_output = area / "output"
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(input_path),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", selection["id"], "--output", str(child_output)]
    A.put(process / "intent.json", A.encode(dict(argv=argv, cwd=str(root),
                                               timeout_seconds=600, environment=BASE_ENV)))
    result = dict(selection=selection, argv=argv, process_directory=str(process),
                  child_output=str(child_output), original_terminal=None, complete_private_readback=None,
                  child_report=None, child_report_fact=None, error=None, signal=None)
    returned = None
    try:
        with (process / "parent-mirror.stdout").open("x") as mirror:
            with contextlib.redirect_stdout(mirror):
                returned = modules["supervisor"].execute(argv, process, 600, cwd=root, mirror_stderr=False)
        result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
        if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
            result["signal"] = -returned["exit_code"]
        A.need(returned.get("exit_code") == 0 and returned.get("forced_cleanup") is False
               and not returned.get("timed_out") and returned.get("terminated_process_groups") == [],
               "normal reference child; a retained signal grants no qualification")
        env, P = R.original_boundary(A, custody, root, bodies)
        result["complete_private_readback"] = P.read(env, child_output, process, returned, argv, 600)
        report_raw = custody.read(child_output / "report.json", limit=32 << 20)
        report = A.decode(report_raw)
        A.need(report["status"] == CHILD_PASS
               and A.same(report["selection"], selection)
               and report["primary_failure"] is None and report["retention_failures"] == []
               and report["complete_original_private_finish"] is True
               and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
               and report["source_semantics_commit"] == SOURCE_COMMIT
               and report["actual_oracle_build_commit"] == ORACLE_COMMIT
               and A.same(report["complete_preparation"], R.preparation_binding(prep)),
               "complete actual child report and original finished custody")
        result["child_report"] = report
        result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        result["actual_observation_readback"] = verify_observation_files(
            A, custody, R, modules["dtype_cases"], selection, child_output, report)
        summary = A.decode(custody.read(process / "runner.stdout"))
        A.need(summary["status"] == report["status"]
               and A.same(summary["report"], dict(path=str(child_output / "report.json"), **A.identity(report_raw))),
               "whole original stdout binds the entire saved report")
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if result["original_terminal"] is None and (process / "runner.json").is_file():
            try:
                returned = A.decode(custody.read(process / "runner.json"))
                result["original_terminal"] = R.full_terminal(A, custody, process, returned, argv, 600)
                if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
                    result["signal"] = -returned["exit_code"]
            except BaseException as error:
                result["terminal_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                          traceback=traceback.format_exc())
    if result["child_report"] is None and (child_output / "report.json").is_file():
        try:
            raw = custody.read(child_output / "report.json", limit=32 << 20)
            value = A.decode(raw)
            A.need(value["schema"] == CHILD_SCHEMA
                   and value["status"] in (CHILD_PASS, CHILD_FAIL)
                   and A.same(value["selection"], selection)
                   and type(value["actual_Torch_executed"]) is bool
                   and value["native_HIA_executed"] is False
                   and value["source_semantics_commit"] == SOURCE_COMMIT
                   and value["actual_oracle_build_commit"] == ORACLE_COMMIT,
                   "whole original failed child execution evidence, without qualification")
            result["child_report"] = value
            result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        except BaseException as error:
            result["child_report_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                         traceback=traceback.format_exc())
    put_report(A, area / "observation.json", A.encode(result))
    return result


def verify_observation_files(A, custody, R, module, selected, output, report):
    originals = {row["id"]: row for row in module.cases()}
    A.need(type(report["cases"]) is list and len(report["cases"]) == 168
           and type(report["case_relations"]) is list and len(report["case_relations"]) == 168,
           "all168 complete actual observations and identity/storage relationships")
    facts = []
    for number, (chosen, observed, relation) in enumerate(
            zip(selected["selections"], report["cases"], report["case_relations"])):
        original = originals[chosen["case_id"]]
        A.need(A.same(observed["input"], original)
               and A.same(chosen["actions"], [original["target_dtype"]])
               and chosen["route"] == original["route"], "entire original source/target/route plan")
        check_case(A, module, observed)
        result = observed["result"]
        expected_relation = dict(case_id=original["id"],
            independent_storage=result["independent_storage"], python_identity=result["python_identity"],
            input_version_before=result["source_version_before"],
            input_version_after=result["source_version_after"], output_version=result["result_version"],
            portable_numeric_domain=original["portable_numeric_domain"])
        A.need(A.same(relation, expected_relation), "actual identity/storage/version and domain relationship")
        path = output / ("before-%03d-to.json" % number)
        raw = custody.read(path, limit=1 << 20)
        before = A.decode(raw)
        A.need(set(before) == {"schema", "case", "name", "source", "source_version",
                              "actual_process_pid", "actual_python"}
               and before["schema"] == "heptatorch.dtype-to.before-actual-call.v1"
               and A.same(before["case"], original) and before["name"] == "to"
               and A.same(before["source"], observed["source"])
               and type(before["source_version"]) is int
               and before["source_version"] == result["source_version_before"]
               and type(before["actual_process_pid"]) is str
               and str(int(before["actual_process_pid"])) == before["actual_process_pid"]
               and int(before["actual_process_pid"]) > 0
               and before["actual_python"] == report["torch_identity"]["python"],
               "whole real before-call source and actual process identity")
        facts.append(dict(path=str(path), **A.identity(raw)))
        path = output / ("observed-%03d-to.json" % number)
        raw = custody.read(path, limit=1 << 20)
        A.need(A.same(A.decode(raw), result), "whole actual dtype result without reinterpreting failures")
        facts.append(dict(path=str(path), **A.identity(raw)))
    A.need(len(facts) == 336, "all168 before-call and168 complete actual result files")
    return dict(actual_before_and_after_files=facts, observations=168, cases=168,
                same_dtype_identity_cases=42, portable_numeric_domain_cases=166,
                retained_unqualified_float_to_i64_cases=2,
                all_complete_original_results_rebuilt=True)


def family_report(A, R, I, module, observations, input_identity):
    A.need(len(observations) == 1, "one independently observed dtype child")
    observation = observations[0]
    A.need(observation["error"] is None and observation["signal"] is None
           and observation["selection"]["id"] == "dtype-byte-batch"
           and observation["child_report"]["status"] == CHILD_PASS,
           "normal complete original-custody actual dtype child")
    originals = module.cases()
    report = observation["child_report"]
    ordered = report["cases"]
    A.need(len(ordered) == 168 and [row["input"]["id"] for row in ordered] == list(EXPECTED_IDS),
           "all168 complete inputs in their fixed order")
    for original, observed in zip(originals, ordered):
        A.need(A.same(observed["input"], original), "entire original source and target plan")
        check_case(A, module, observed)
    provenance = [dict(selection=observation["selection"],
                       child_report=observation["child_report_fact"],
                       complete_original_private_readback=observation["complete_private_readback"],
                       complete_original_terminal=observation["original_terminal"],
                       actual_observation_readback=observation["actual_observation_readback"],
                       torch_identity=report["torch_identity"])]
    return dict(schema="heptatorch.dtype-to.actual-torch-reference.v1",
                status="PASS_FIXED_TORCH_DTYPE168_REFERENCE_OBSERVATIONS",
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=CASES, source_selection=SELECTION,
                reference_input=input_identity, reference_program=I["programs"]["reference"],
                declared_cases=168, observed_actions=168, same_dtype_identity_cases=42,
                cross_dtype_cases=126, portable_numeric_domain_cases=166,
                unqualified_float_to_i64_cases=2,
                Torch_executed=True, native_HIA_executed=False,
                cases=ordered, complete_actual_child_evidence=provenance,
                payload_encoding="complete-little-endian-original-storage-bytes",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                target_source_version_equivalence_independently_reproved=False,
                target_source_qualification=False, full_PyTorch_qualification=False)


def put_report(A, path, raw):
    A.need(type(raw) is bytes and len(raw) <= 64 << 20, "fixed complete report64MiB bound")
    path = Path(path)
    A.no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        A.need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    A.need(A.Custody().read(path, A.identity(raw), 64 << 20) == raw, "entire report write/readback")
    return dict(path=str(path), **A.identity(raw))


def complete_tree(A, custody, output, *, omit=()):
    files = []
    for name in A.inventory(output):
        if name in omit:
            continue
        path = A.relative(output, name)
        raw = custody.read(path, limit=64 << 20)
        files.append(dict(path=name, **A.identity(raw)))
    return files


def run(args):
    A, custody, I, root, R, modules, bodies, selection = bootstrap(args.repository, args.input, args.input_sha256)
    A.need(platform.machine() == "x86_64", "fixed official x86-64 CPU wheel")
    prep = R.preparation(A, custody, root, args.reference_root)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external independent reference output")
    output.mkdir(mode=0o700)
    report = dict(schema=PARENT_SCHEMA, status="ENTERED_ONCE",
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  plan=case_plan(A, R, modules, selection), complete_preparation=prep,
                  observations=[], family=None, primary_failure=None, retention_failures=[],
                  actual_Torch_reference=False, actual_HIA=False,
                  target_source_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        selected = report["plan"][0]
        observation = run_one(A, custody, root, R, I, modules, bodies, prep,
                               Path(args.input).absolute(), args.input_sha256, selected, output)
        report["observations"].append(observation)
        A.need(observation["error"] is None and observation["signal"] is None,
               "independent clone child completed all original private-custody checks")
        input_identity = dict(path=PREFIX + "dtype-reference-input.json",
                              **custody.files[str(Path(args.input).absolute())]["identity"])
        family = family_report(A, R, I, modules["dtype_cases"], report["observations"], input_identity)
        report["family"] = put_report(A, output / "dtype-reference.json", A.encode(family))
        report["actual_Torch_reference"] = True
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        report["child_execution_evidence"] = [
            dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                 actual_Torch_executed=None if row["child_report"] is None
                     else row["child_report"]["actual_Torch_executed"],
                 signal=row["signal"], observation_error=row["error"])
            for row in report["observations"]]
        try:
            report["complete_original_artifacts"] = complete_tree(A, custody, output)
            custody.stable()
            report["complete_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = PARENT_PASS if primary is None else PARENT_FAIL
        pin = put_report(A, output / "reference-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def read_complete_reference(repository, input_path, input_sha256, output):
    """Full pure stopped private-child reference replay; does not import Torch or spawn a process."""
    A, custody, I, root, R, modules, bodies, selection = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    report_raw = custody.read(output / "reference-report.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["schema"] == PARENT_SCHEMA and report["status"] == PARENT_PASS
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["plan"], case_plan(A, R, modules, selection))
           and len(report["observations"]) == 1 and report["actual_Torch_reference"] is True
           and report["actual_HIA"] is False and report["target_source_qualification"] is False
           and report["full_PyTorch_qualification"] is False
           and report["source_semantics_commit"] == SOURCE_COMMIT
           and report["actual_oracle_build_commit"] == ORACLE_COMMIT
           and A.same(report["child_execution_evidence"], [
               dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                    actual_Torch_executed=row["child_report"]["actual_Torch_executed"],
                    signal=row["signal"], observation_error=row["error"])
               for row in report["observations"]])
           and report["child_execution_evidence"][0]["actual_Torch_executed"] is True,
           "complete independent168 reference observations and proven actual private child")
    pins = report["complete_original_artifacts"]
    A.need(type(pins) is list and len({row["path"] for row in pins}) == len(pins)
           and A.inventory(output) == sorted(["reference-report.json"] + [row["path"] for row in pins]),
           "complete exact original clone reference artifact inventory")
    for pin in pins:
        custody.read(A.relative(output, pin["path"]), pin, 64 << 20)
    prep = R.preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "entire original private preparation unchanged")
    observation, chosen = report["observations"][0], report["plan"][0]
    area = output / chosen["id"]
    saved = A.decode(custody.read(area / "observation.json", limit=64 << 20))
    A.need(A.same(saved, observation) and A.same(saved["selection"], chosen)
           and saved["error"] is None and saved["signal"] is None,
           "complete original independently observed actual clone child")
    argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
            "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
            "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
            "--selection", chosen["id"], "--output", str(area / "output")]
    terminal = R.full_terminal(A, custody, area / "process", saved["original_terminal"]["receipt"], argv, 600)
    A.need(A.same(terminal, saved["original_terminal"]), "all original process receipts and both complete streams")
    env, private = R.original_boundary(A, custody, root, bodies)
    whole = private.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
    A.need(A.same(whole, saved["complete_private_readback"]), "all unchanged original private predicates replayed")
    raw = custody.read(area / "output/report.json", saved["child_report_fact"]["identity"], 32 << 20)
    child_report = A.decode(raw)
    A.need(A.same(child_report, saved["child_report"]) and child_report["schema"] == CHILD_SCHEMA
           and child_report["status"] == CHILD_PASS and A.same(child_report["selection"], chosen)
           and A.same(child_report["source_selection"], SELECTION)
           and child_report["primary_failure"] is None and child_report["retention_failures"] == []
           and child_report["actual_Torch_executed"] is True and child_report["native_HIA_executed"] is False
           and child_report["complete_original_private_finish"] is True
           and A.same(child_report["complete_preparation"], R.preparation_binding(prep))
           and child_report["torch_identity"]["version"] == ORACLE_VERSION
           and child_report["torch_identity"]["git_version"] == ORACLE_COMMIT,
           "entire successful actual private child and exact frozen Torch identity")
    original_observations = verify_observation_files(
        A, custody, R, modules["dtype_cases"], chosen, area / "output", child_report)
    A.need(A.same(original_observations, saved["actual_observation_readback"]),
           "all336 complete original before-call and result files reread identically")
    input_identity = dict(path=PREFIX + "dtype-reference-input.json",
                          **custody.files[str(Path(input_path).absolute())]["identity"])
    wanted = family_report(A, R, I, modules["dtype_cases"], report["observations"], input_identity)
    path, pin = output / "dtype-reference.json", report["family"]
    A.need(pin["path"] == str(path), "exact independent reference family path")
    raw = custody.read(path, pin, 32 << 20)
    A.need(raw == A.encode(wanted), "entire dtype family rebuilt from the independent168 actual observations")
    family = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs reconstructed under exact current roles")
    for name, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[name], fact), "all original input bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.dtype-to.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_DTYPE168_TORCH_REFERENCE_ONLY",
                report=dict(fact=custody.files[str(output / "reference-report.json")], value=report),
                complete_family_file=family, complete_original_artifacts=pins,
                complete_input_custody=custody.files,
                actual_Torch_rerun=False, actual_HIA=False, target_source_qualification=False,
                full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "run", "child", "read"))
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--reference-root")
    parser.add_argument("--selection")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.mode == "source":
        A, custody, I, root, R, modules, bodies, selection = bootstrap(
            args.repository, args.input, args.input_sha256)
        plan = case_plan(A, R, modules, selection)
        custody.stable()
        print(json.dumps(dict(schema="heptatorch.dtype-to168.reference-source.v1",
                              status="PASS_COMPLETE_DTYPE168_REFERENCE_SOURCE_ONLY",
                              declared_case_count=168, actual_reference_attempts=168,
                              actual_plan=plan, fixed_dependencies=I["dependencies"],
                              layout_source_controls=modules["layout_source_controls"],
                              actual_CPython_source_execution=True, actual_Torch=False,
                              actual_HIA=False, qualification=False), sort_keys=True), flush=True)
        return 0
    if args.output is None or (args.mode in ("run", "child") and args.reference_root is None) \
            or (args.mode == "child" and args.selection is None):
        parser.error("mode requires explicit output/reference-root/child selection")
    if args.mode == "child":
        child(args)
    elif args.mode == "run":
        run(args)
    else:
        result = read_complete_reference(args.repository, args.input, args.input_sha256, args.output)
        print(json.dumps(dict(status=result["status"], reference=result["complete_family_file"]["pin"],
                              actual_Torch_rerun=False, actual_HIA=False), sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
