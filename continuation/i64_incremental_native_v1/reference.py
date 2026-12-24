#!/usr/bin/env python3
"""Actual fixed I64 Torch reference; complete original private custody retained.

Word payloads are hex. Retained JSON layout integers are exact Python ints.
Target source 31a77 and actual wheel d0f2 are separate qualification scopes.
"""
import argparse
import contextlib
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import struct
import sys
import traceback
import types

FIXED = json.loads("{\"utilities\":{\"path\":\"continuation/source33_r45_geometry_postcondition_v1/apply_repair.py\",\"blob_sha\":\"3d0f44437b30adc5f003eb1629a8df5137d9e7fd\",\"bytes\":20321,\"sha256\":\"6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b\"},\"process_boundary\":{\"path\":\"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py\",\"blob_sha\":\"436d7e91f68eba887a4d08d98d54336997254819\",\"bytes\":9931,\"sha256\":\"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d\"},\"private_boundary\":{\"path\":\"tests/main3908_cumsum_autograd_f32_v1/forward224/private_reference.py\",\"blob_sha\":\"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66\",\"bytes\":6860,\"sha256\":\"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62\"},\"custody\":{\"path\":\"tests/pinned_reference_custody.py\",\"blob_sha\":\"bd8f02a22ebee134580e87781352fe9f00a06598\",\"bytes\":52536,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"prepare\":{\"path\":\"tools/strict_private_reference_v1/prepare.py\",\"blob_sha\":\"7211fd2089361fd06c0f7219d7946a6b0c6a5b80\",\"bytes\":8270,\"sha256\":\"e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d\"},\"dependencies\":{\"path\":\"tools/strict_private_reference_v1/dependencies.py\",\"blob_sha\":\"bb8705bb5b5fbe9c23c1da3e4653eae582a41eb7\",\"bytes\":8480,\"sha256\":\"e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c\"},\"private_environment\":{\"path\":\"tests/rankn_float_copysign_v1/reference_environment.py\",\"blob_sha\":\"3097ffe23e71e1dfc30e296f75d1fb546d8c9186\",\"bytes\":7644,\"sha256\":\"04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1\"},\"independent_prepare\":{\"path\":\"tools/private_reference_single_link_v1/prepare.py\",\"blob_sha\":\"36fa1289367fbb9a709c498f34883678dfa0d9e8\",\"bytes\":13176,\"sha256\":\"a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599\"},\"independent_controls\":{\"path\":\"tests/private_reference_single_link_v1/source_controls.py\",\"blob_sha\":\"7000ff67a91ac5474f35dd321ba9d4e315f4a59d\",\"bytes\":9778,\"sha256\":\"d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9\"},\"original_oracle\":{\"path\":\"tests/pytorch_oracle.py\",\"blob_sha\":\"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8\",\"bytes\":61783,\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\"},\"oracle_lock\":{\"path\":\"compatibility/pytorch-oracle-lock.json\",\"blob_sha\":\"e6518f36fb7065145d6b2746e458b9d389b662ca\",\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"inventory_lock\":{\"path\":\"compatibility/upstream-lock.json\",\"blob_sha\":\"8f4933f0e641d12eaaaefdfc72a2412d80296176\",\"bytes\":2743,\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\"},\"requirements\":{\"path\":\"compatibility/pytorch-reference-requirements.txt\",\"blob_sha\":\"ca2a75b08583618df47b76febea18e00bf104e80\",\"bytes\":447,\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\"},\"wheel_anchor\":{\"path\":\"compatibility/pytorch-official-wheel-members.json\",\"blob_sha\":\"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9\",\"bytes\":2227036,\"sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\"},\"layout_oracle\":{\"path\":\"tests/layout_extensions_v1/oracle.py\",\"blob_sha\":\"f33e405739e7a40108c44bb6b5d64d151bd6aede\",\"bytes\":4610,\"sha256\":\"d6bc53798ee258018e752466a9567ae44aa804bcd38b1e0e5cec805c6a02c566\"},\"shift_cases\":{\"path\":\"continuation/i64_bitwise_shift_v1/cases.py\",\"blob_sha\":\"77064343ae255ca8fe0604e070d25962f0a77586\",\"bytes\":7418,\"sha256\":\"3613e1520a26382c7cb462be14d398571b40b32e2871f9edf88496f75837d053\"},\"divrem_cases\":{\"path\":\"continuation/i64_signed_divrem_v1/cases.py\",\"blob_sha\":\"55e9856d9141e62dc149687e7022645538f0ccda\",\"bytes\":7563,\"sha256\":\"0d1d5512f1272d47b076dcf521da01d77a1193a651b1860bbe2b650796be0e3a\"},\"supervisor\":{\"path\":\"tests/current_runtime_process.py\",\"blob_sha\":\"d4341ebeaea9423433f92b1ea19807445a843724\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"private_pth\":{\"path\":\"tools/strict_private_reference_v1/private-site-packages.pth\",\"blob_sha\":\"b735d8c7b8e5fb3739b9fd40cc45b2efbe0f1e04\",\"bytes\":31,\"sha256\":\"586e739fb2f30a054df7954e630ead1d21d902186fcabb58dfd02eb309dc0f5d\"}}")
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
ORACLE_VERSION = "2.15.0+cpu"
SCHEMA = "heptatorch.i64-incremental.reference-input.v1"
BASE_ENV = {"PATH": "/bin:/usr/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
BOUNDARY_IDS = ("boundary-zero-divisor", "boundary-min-negative-one", "boundary-mixed-sign")
WHEEL = {"bytes": 209530490, "sha256": "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"}
SNAPSHOT_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes", "numel", "logical_hex", "physical_hex"}


def bootstrap(repository, input_path, input_sha256, *, torch_child=False):
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    pin = FIXED["utilities"]
    path = repository / pin["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: pin[key] for key in actual} or path.resolve(strict=True) != path:
        raise ValueError("complete fixed original physical utility module")
    A = types.ModuleType("i64_original_geometry_physical_utilities")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__
           and bool(sys.flags.no_site) is (not torch_child), "original private/source interpreter flags")
    A.no_links(repository)
    A.need(repository.resolve(strict=True) == repository and Path.cwd() == repository,
           "exact reference producer checkout and cwd")
    custody = A.Custody()
    source = custody.read(input_path, limit=2 << 20)
    A.need(A.identity(source)["sha256"] == input_sha256, "whole current reference input SHA")
    I = A.decode(source)
    A.need(I["schema"] == SCHEMA and A.same(I["dependencies"], FIXED)
           and I["source_semantics_commit"] == SOURCE_COMMIT
           and I["actual_oracle_build_commit"] == ORACLE_COMMIT
           and I["oracle_version"] == ORACLE_VERSION
           and type(I["child_deadline_seconds"]) is int and I["child_deadline_seconds"] == 600
           and I["isolated_boundary_case_ids"] == list(BOUNDARY_IDS)
           and type(I["complete_reference_children"]) is int and I["complete_reference_children"] == 11
           and I["target_source_version_equivalence_independently_reproved"] is False
           and I["full_PyTorch_qualification"] is False,
           "distinct source/wheel identities and complete bounded eleven-child plan")
    own = I["programs"]["reference"]
    A.need(A.relative(repository, own["path"]) == Path(__file__).absolute(), "current complete entry")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    A.need(set(I["programs"]) == {"reference", "reference_source_controls"}, "complete two current reference programs")
    for role, pin in I["programs"].items():
        program_raw = custody.read(A.relative(repository, pin["path"]), pin, 1 << 20)
        compile(program_raw, pin["path"], "exec", dont_inherit=True, optimize=0)
    all_pins = list(FIXED.values()) + list(I["programs"].values())
    A.need(len({row["path"] for row in all_pins}) == len(all_pins), "unique fixed source paths")
    bodies = {}
    for role, row in FIXED.items():
        bodies[role] = custody.read(A.relative(repository, row["path"]), row)
        if row["path"].endswith(".py"):
            compile(bodies[role], row["path"], "exec", dont_inherit=True, optimize=0)
    modules = {}
    for role in ("shift_cases", "divrem_cases", "supervisor"):
        modules[role] = A.load_module(bodies[role], A.relative(repository, FIXED[role]["path"]),
                                      "i64_reference_" + role)
    return A, custody, I, repository, modules, bodies


class ReferenceInputs:
    def __init__(self, A, custody, repository, anchor):
        self.A, self.inner, self.repository = A, custody, repository
        self.members = {name: row for name, row in anchor["members"].items() if row["kind"] == "file"}

    def bind(self, path, pin=None):
        path = Path(path).absolute()
        cap, expected = 32 << 20, pin if isinstance(pin, dict) else None
        if path == self.repository / "build/pytorch-reference-wheel.whl":
            cap, expected = WHEEL["bytes"], WHEEL
        installed = self.repository / "build/pytorch-reference-installed"
        if path.is_relative_to(installed):
            name = path.relative_to(installed).as_posix()
            self.A.need(name in self.members, "fixed original installed member")
            row = self.members[name]
            cap = max(1, row["bytes"])
            expected = dict(bytes=row["bytes"], sha256=row["sha256"])
        raw = self.inner.read(path, expected, cap)
        if isinstance(pin, str):
            self.A.need(self.A.identity(raw)["sha256"] == pin, "whole original reference SHA")
        return raw

    read = bind

    def finish(self):
        self.inner.stable()
        return self.inner.files

    recheck = finish


def original_boundary(A, custody, repository, bodies):
    F = A.load_module(bodies["process_boundary"], repository / FIXED["process_boundary"]["path"],
                      "i64_complete_original_process_boundary")
    inputs = ReferenceInputs(A, custody, repository, A.decode(bodies["wheel_anchor"]))
    env = dict(producer=repository, inputs=inputs, G=types.SimpleNamespace(relative=A.relative))
    C = types.ModuleType("common")
    for name in ("environment", "identity", "canonical", "decode", "check_process"):
        setattr(C, name, getattr(F, name))
    C.need, C.save = A.need, lambda path, value: A.put(path, A.encode(value))
    sources = {repository / row["path"]: row for row in FIXED.values()}

    def module(current_env, path, name):
        path = Path(path).absolute()
        A.need(current_env is env and path in sources, "fixed original private module")
        return A.load_module(inputs.bind(path, sources[path]), path, name)

    C.module = module
    marker = object()
    previous = sys.modules.get("common", marker)
    sys.modules["common"] = C
    try:
        P = A.load_module(bodies["private_boundary"], repository / FIXED["private_boundary"]["path"],
                          "i64_unchanged_original_isolated_private_boundary")
    finally:
        if previous is marker:
            del sys.modules["common"]
        else:
            sys.modules["common"] = previous
    A.need(P.C is C, "whole original private functions retain explicit physical adapter")
    return env, P


def preparation(A, custody, repository, reference_root, *, actual_python=None):
    root = Path(reference_root).absolute()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir()
           and not root.is_relative_to(repository), "external reference preparation scope")
    prefix = root / "private-reference"
    rows = {}
    names = ("evidence/pytorch-install.json", "evidence/private-copy-manifest.json",
             "evidence/private-preparation.json", "evidence/private-environment-before.json",
             "evidence/complete-reference-dependencies.json", "evidence/private-dependencies-before.json",
             "independent-preparation/report.json")
    for name in names:
        path = root / name
        raw = custody.read(path, limit=32 << 20)
        rows[name] = dict(fact=custody.files[str(path)], value=A.decode(raw))
    initial = rows["evidence/private-preparation.json"]["value"]
    independent = rows["independent-preparation/report.json"]["value"]
    A.need(initial["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
           and initial["actual_python"] == str(prefix / "bin/python3.12")
           and initial["actual_prefix"] == str(prefix) and initial["preparation_only"] is True
           and initial["torch_executed"] is False and initial["native_executed"] is False,
           "whole original standalone private interpreter preparation")
    A.need(independent["status"] == "PASS_INDEPENDENT_WHEEL_AND_UNCHANGED_ORIGINAL_PRIVATE_CUSTODY"
           and independent["repository"] == str(repository)
           and independent["private_prefix"] == str(prefix)
           and independent["wheel"] == str(prefix / "pytorch-reference-wheel.whl")
           and independent["copied_manifest"] == str(root / "evidence/private-copy-manifest.json")
           and independent["complete_primary_failure"] is None
           and independent["complete_secondary_failures"] == []
           and A.same(independent["private_before"], independent["private_after"])
           and independent["actual_Torch"] is False and independent["actual_native"] is False,
           "complete original independent snapshot preparation")
    for key in ("private_before", "private_after"):
        A.need(independent[key]["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
               and independent[key]["wheel_members"] == 12567
               and independent[key]["wheel_member_bytes"] == 751277549,
               "all original installed members and private copied dependencies")
    pip_raw = custody.read(root / "evidence/pytorch-install.json")
    for name in ("pytorch-install.json", "pytorch-reference-support-install.json"):
        A.need(custody.read(repository / "build" / name) == pip_raw,
               "both pip roles are complete same-execution original bytes")
    for package in ("torch", "numpy"):
        matches = [row for row in A.decode(pip_raw)["install"]
                   if row.get("metadata", {}).get("name", "").lower() == package]
        A.need(len(matches) == 1 and matches[0]["requested"] is True, "original requested pip row")
    python = prefix / "bin/python3.12"
    custody.read(python)
    if actual_python is not None:
        A.need(Path(actual_python).resolve(strict=True) == python
               and Path(sys.prefix).resolve(strict=True) == prefix
               and Path(sys.base_prefix).resolve(strict=True) == prefix,
               "actual standalone copied private interpreter")
    return dict(reference_root=str(root), prefix=str(prefix), python=str(python),
                complete_original_preparation=rows, python_fact=custody.files[str(python)])


def preparation_binding(value):
    return dict(reference_root=value["reference_root"], prefix=value["prefix"], python=value["python"],
                python_fact=value["python_fact"],
                complete_original_report_facts={name: row["fact"]
                    for name, row in value["complete_original_preparation"].items()})


def case_plan(A, modules):
    shift, divrem = modules["shift_cases"].cases(), modules["divrem_cases"].cases()
    A.need(len(shift) == 27 and sum(len(row["actions"]) for row in shift) == 135
           and len(divrem) == 50 and sum(len(row["actions"]) for row in divrem) == 183,
           "all original finite case rows and actions")
    names = {row["id"]: row for row in divrem}
    A.need(len(names) == 50 and all(name in names and names[name]["actions"] == [4, 5, 6]
                                  for name in BOUNDARY_IDS), "three separately isolated boundaries")
    plan = [dict(id="shift-batch", family="shift",
                 selections=[dict(case_id=row["id"], actions=row["actions"]) for row in shift]),
            dict(id="divrem-batch", family="divrem",
                 selections=[dict(case_id=row["id"], actions=row["actions"]) for row in divrem
                             if row["id"] not in BOUNDARY_IDS])]
    for name in BOUNDARY_IDS:
        for action in (4, 5, 6):
            plan.append(dict(id=name + "-action-" + str(action), family="divrem",
                             selections=[dict(case_id=name, actions=[action])]))
    A.need(len(plan) == 11 and len({row["id"] for row in plan}) == 11
           and sum(len(s["actions"]) for row in plan for s in row["selections"]) == 318,
           "one actual attempt per action with nine isolated boundary processes")
    return plan


def broadcast_shape(A, left, right):
    shape = []
    for axis in range(max(len(left), len(right))):
        a = left[-1-axis] if axis < len(left) else 1
        b = right[-1-axis] if axis < len(right) else 1
        A.need(a == b or a == 1 or b == 1, "independent broadcast shape")
        shape.append(b if a == 1 else a)
    return list(reversed(shape))


def logical_values(A, desc, target):
    raw = bytes.fromhex(desc["physical_hex"])
    A.need(len(raw) == desc["storage_elements"] * 8, "complete operand Storage")
    words = struct.unpack("<" + "q" * desc["storage_elements"], raw)
    result = []
    for index in range(math.prod(target)):
        coordinates, remain = [0] * len(target), index
        for axis in reversed(range(len(target))):
            coordinates[axis], remain = remain % target[axis], remain // target[axis]
        offset, difference = desc["offset"], len(target) - len(desc["shape"])
        for axis, (size, stride) in enumerate(zip(desc["shape"], desc["strides"])):
            offset += (0 if size == 1 else coordinates[axis+difference]) * stride
        A.need(0 <= offset < len(words), "complete logical word address")
        result.append(words[offset])
    return result


def expected_success(A, module, row, action):
    shape = broadcast_shape(A, row["left"]["shape"], row["right"]["shape"])
    if module.ACTIONS[action].startswith("bitwise_"):
        return module.expected_logical(row, action)
    left, right = logical_values(A, row["left"], shape), logical_values(A, row["right"], shape)
    result = [module.scalar_expected(action, a, b) for a, b in zip(left, right)]
    return dict(shape=shape, logical_hex=b"".join(struct.pack("<q", value) for value in result).hex())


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


def check_metadata(A, value):
    A.need(type(value) is dict and set(value) == SNAPSHOT_KEYS
           and type(value["dtype"]) is int and value["dtype"] == 2
           and type(value["width"]) is int and value["width"] == 8
           and type(value["shape"]) is list and type(value["strides"]) is list
           and len(value["shape"]) == len(value["strides"]) <= 64
           and all(type(n) is int and n >= 0 for n in value["shape"] + value["strides"])
           and all(type(value[key]) is int and value[key] >= 0
                   for key in ("offset", "storage_bytes", "numel"))
           and value["storage_bytes"] % 8 == 0 and value["numel"] == math.prod(value["shape"])
           and type(value["physical_hex"]) is str and type(value["logical_hex"]) is str,
           "complete typed I64 Tensor snapshot")
    physical, logical = bytes.fromhex(value["physical_hex"]), bytes.fromhex(value["logical_hex"])
    A.need(physical.hex() == value["physical_hex"] and logical.hex() == value["logical_hex"]
           and len(physical) == value["storage_bytes"] and len(logical) == 8 * value["numel"],
           "entire canonical physical and logical hex")
    declared = dict(shape=value["shape"], strides=value["strides"], offset=value["offset"],
                    storage_elements=value["storage_bytes"] // 8, physical_hex=value["physical_hex"])
    A.need(logical == b"".join(struct.pack("<q", word)
           for word in logical_values(A, declared, value["shape"])), "complete logical/physical snapshot relation")


def check_input(A, actual, declared):
    check_metadata(A, actual)
    expected = dict(dtype=2, width=8, shape=declared["shape"], strides=declared["strides"],
                    offset=declared["offset"], storage_bytes=declared["storage_elements"] * 8,
                    numel=math.prod(declared["shape"]), physical_hex=declared["physical_hex"],
                    logical_hex=b"".join(struct.pack("<q", word)
                        for word in logical_values(A, declared, declared["shape"])).hex())
    A.need(A.same(actual, expected), "all typed actual input bytes and geometry match the fixed operand")


def check_result(A, module, original, result, action):
    A.need(type(result) is dict and type(result.get("action")) is int and result["action"] == action
           and result.get("name") == module.ACTIONS[action], "exact typed original operation")
    if original["expected_error"] is None:
        A.need(set(result) == {"action", "name", "status", "default"} and result["status"] == "success",
               "complete actual successful result")
        check_metadata(A, result["default"])
        expected = expected_success(A, module, original, action)
        A.need(A.same(result["default"]["shape"], expected["shape"])
               and result["default"]["logical_hex"] == expected["logical_hex"]
               and result["default"]["offset"] == 0, "entire actual output and independent integer cross-check")
    else:
        A.need(set(result) == {"action", "name", "status", "error_type", "error_message"}
               and result["status"] == "error" and result["error_type"] == "RuntimeError"
               and type(result["error_message"]) is str and result["error_message"],
               "complete original expected exception")
        if original["expected_error"] == "zero_division":
            A.need("ZeroDivisionError" in result["error_message"], "actual integral zero error")


def observe_case(A, module, torch, row, actions, output, case_number):
    left, right, relation = construct(A, torch, row)
    before_left, before_right = snapshot(A, torch, left), snapshot(A, torch, right)
    check_input(A, before_left, row["left"])
    check_input(A, before_right, row["right"])
    result = dict(input=copy.deepcopy(row), left=before_left, right=before_right, results=[])
    for action in actions:
        name = module.ACTIONS[action]
        before_call = dict(schema="heptatorch.i64-reference.before-actual-call.v1",
                           case=copy.deepcopy(row), action=action, name=name,
                           left=snapshot(A, torch, left), right=snapshot(A, torch, right),
                           actual_process_pid=str(os.getpid()), actual_python=str(Path(sys.executable).resolve()))
        A.put(output / ("before-%03d-action-%d.json" % (case_number, action)), A.encode(before_call))
        operation_error = None
        try:
            actual = getattr(torch, name)(left, right)
        except Exception as error:
            operation_error = error
            item = dict(action=action, name=name, status="error",
                        error_type=type(error).__name__, error_message=str(error))
        else:
            item = dict(action=action, name=name, status="success", default=snapshot(A, torch, actual))
        result["results"].append(item)
        A.put(output / ("observed-%03d-action-%d.json" % (case_number, action)), A.encode(item))
        A.need(A.same(snapshot(A, torch, left), before_left)
               and A.same(snapshot(A, torch, right), before_right),
               "complete actual input and Storage bytes unchanged after every operation")
        if row["expected_error"] is not None:
            A.need(operation_error is not None and item["error_type"] == "RuntimeError"
                   and bool(item["error_message"]), "actual expected Torch exception retained")
            if row["expected_error"] == "zero_division":
                A.need("ZeroDivisionError" in item["error_message"], "original integral zero-divisor message")
        else:
            A.need(operation_error is None, "unexpected actual Torch exception")
            expected = expected_success(A, module, row, action)
            A.need(item["default"]["shape"] == expected["shape"]
                   and item["default"]["logical_hex"] == expected["logical_hex"]
                   and item["default"]["offset"] == 0, "actual result and independent exact integer cross-check")
    return result, relation


def child(args):
    A, custody, I, root, modules, bodies = bootstrap(
        args.repository, args.input, args.input_sha256, torch_child=True)
    A.need(dict(os.environ) == BASE_ENV and platform.machine() == "x86_64", "actual original BASE3 x86-64 child")
    prep = preparation(A, custody, root, args.reference_root, actual_python=sys.executable)
    selected = [row for row in case_plan(A, modules) if row["id"] == args.selection]
    A.need(len(selected) == 1, "one exact child selection")
    selected = selected[0]
    module = modules[selected["family"] + "_cases"]
    cases = {row["id"]: row for row in module.cases()}
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink() and not output.is_relative_to(root),
           "fresh external child evidence")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-incremental.actual-reference-child.v1",
                  status="ENTERED_ONCE", selection=selected, cases=[], case_relations=[],
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  actual_Torch_executed=False, native_HIA_executed=False,
                  complete_preparation=preparation_binding(prep), primary_failure=None, retention_failures=[],
                  complete_original_private_finish=False, target_source_qualification=False)
    state = primary = None
    try:
        env, P = original_boundary(A, custody, root, bodies)
        state = P.begin(env, output, Path(__file__).absolute())
        torch = state["torch"]
        A.need(torch.__version__ == ORACLE_VERSION and torch.version.git_version == ORACLE_COMMIT,
               "actual complete frozen wheel version and git commit")
        report["actual_Torch_executed"] = True
        report["torch_identity"] = dict(version=torch.__version__, git_version=torch.version.git_version,
             dtype=str(torch.int64), cpu_capability=torch.backends.cpu.get_cpu_capability(),
             threads=torch.get_num_threads(), python=str(Path(sys.executable).resolve()),
             original_eleven_predicates=state["provenance"])
        for number, selection in enumerate(selected["selections"]):
            case, relation = observe_case(A, module, torch, cases[selection["case_id"]],
                                          selection["actions"], output, number)
            report["cases"].append(case)
            report["case_relations"].append(relation)
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        if state is not None:
            try:
                P.finish(state)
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
        report["status"] = "PASS_ACTUAL_FIXED_TORCH_REFERENCE_CHILD" if primary is None else "FAIL_ACTUAL_FIXED_TORCH_REFERENCE_CHILD"
        pin = A.put(output / "report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def full_terminal(A, custody, directory, returned, argv, seconds):
    directory = Path(directory)
    raw = custody.read(directory / "runner.json")
    saved = A.decode(raw)
    intent = A.decode(custody.read(directory / "intent.json"))
    A.need(A.same(saved, returned) and saved["argv"] == list(map(str, argv))
           and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"] == seconds
           and A.same(intent, dict(argv=list(map(str, argv)), cwd=str(Path.cwd()),
                                  timeout_seconds=seconds, environment=BASE_ENV)),
           "whole original receipt and exact pre-spawn intent")
    streams = {}
    for channel in ("stdout", "stderr"):
        path = directory / ("runner." + channel)
        custody.read(path, dict(bytes=saved[channel + "_bytes"],
                                sha256=saved[channel + "_sha256"]), 32 << 20)
        streams[channel] = dict(fact=custody.files[str(path)], complete_bytes_retained=True)
    A.need(saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
           and saved.get("running_descendants_after_cleanup") == []
           and saved.get("cleanup_errors") == [], "both complete streams closed and process tree stopped")
    return dict(receipt=saved, receipt_fact=custody.files[str(directory / "runner.json")],
                intent=intent, intent_fact=custody.files[str(directory / "intent.json")], streams=streams)


def run_one(A, custody, root, I, modules, bodies, prep, input_path, input_sha256, selection, output):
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
        result["original_terminal"] = full_terminal(A, custody, process, returned, argv, 600)
        if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
            result["signal"] = -returned["exit_code"]
        A.need(returned.get("exit_code") == 0 and returned.get("forced_cleanup") is False
               and not returned.get("timed_out") and returned.get("terminated_process_groups") == [],
               "normal reference child; a retained signal grants no qualification")
        env, P = original_boundary(A, custody, root, bodies)
        result["complete_private_readback"] = P.read(env, child_output, process, returned, argv, 600)
        report_raw = custody.read(child_output / "report.json", limit=32 << 20)
        report = A.decode(report_raw)
        A.need(report["status"] == "PASS_ACTUAL_FIXED_TORCH_REFERENCE_CHILD"
               and A.same(report["selection"], selection)
               and report["primary_failure"] is None and report["retention_failures"] == []
               and report["complete_original_private_finish"] is True
               and report["actual_Torch_executed"] is True and report["native_HIA_executed"] is False
               and report["source_semantics_commit"] == SOURCE_COMMIT
               and report["actual_oracle_build_commit"] == ORACLE_COMMIT
               and A.same(report["complete_preparation"], preparation_binding(prep)),
               "complete actual child report and original finished custody")
        result["child_report"] = report
        result["child_report_fact"] = custody.files[str(child_output / "report.json")]
        summary = A.decode(custody.read(process / "runner.stdout"))
        A.need(summary["status"] == report["status"]
               and A.same(summary["report"], dict(path=str(child_output / "report.json"), **A.identity(report_raw))),
               "whole original stdout binds the entire saved report")
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if result["original_terminal"] is None and (process / "runner.json").is_file():
            try:
                returned = A.decode(custody.read(process / "runner.json"))
                result["original_terminal"] = full_terminal(A, custody, process, returned, argv, 600)
                if type(returned.get("exit_code")) is int and returned["exit_code"] < 0:
                    result["signal"] = -returned["exit_code"]
            except BaseException as error:
                result["terminal_retention_error"] = dict(type=type(error).__name__, message=str(error),
                                                          traceback=traceback.format_exc())
    if result["child_report"] is None and (child_output / "report.json").is_file():
        try:
            raw = custody.read(child_output / "report.json", limit=32 << 20)
            value = A.decode(raw)
            A.need(value["schema"] == "heptatorch.i64-incremental.actual-reference-child.v1"
                   and value["status"] in ("PASS_ACTUAL_FIXED_TORCH_REFERENCE_CHILD", "FAIL_ACTUAL_FIXED_TORCH_REFERENCE_CHILD")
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
    A.put(area / "observation.json", A.encode(result))
    return result


def family_report(A, I, module, family, observations):
    cases = module.cases()
    indexed = {row["id"]: dict(input=copy.deepcopy(row), left=None, right=None, results=[]) for row in cases}
    provenance = []
    for observation in observations:
        if observation["selection"]["family"] != family:
            continue
        A.need(observation["error"] is None and observation["signal"] is None,
               "every family observation completed normally")
        report = observation["child_report"]
        provenance.append(dict(selection=observation["selection"], child_report=observation["child_report_fact"],
                               complete_original_private_readback=observation["complete_private_readback"],
                               complete_original_terminal=observation["original_terminal"],
                               torch_identity=report["torch_identity"]))
        for row in report["cases"]:
            target = indexed[row["input"]["id"]]
            A.need(A.same(row["input"], target["input"]) and set(row) == {"input", "left", "right", "results"},
                   "complete unchanged original family row")
            for side in ("left", "right"):
                check_input(A, row[side], target["input"][side])
                if target[side] is None:
                    target[side] = row[side]
                else:
                    A.need(A.same(target[side], row[side]), "isolated boundaries have identical complete operands")
            target["results"].extend(row["results"])
    ordered = []
    for original in cases:
        row = indexed[original["id"]]
        actions = {result["action"]: result for result in row["results"]}
        A.need(len(actions) == len(row["results"]) == len(original["actions"])
               and set(actions) == set(original["actions"]), "one actual result per fixed action")
        row["results"] = [actions[action] for action in original["actions"]]
        for action, result in zip(original["actions"], row["results"]):
            check_result(A, module, original, result, action)
        ordered.append(row)
    status = "PASS_FIXED_TORCH_I64_SHIFT_REFERENCE" if family == "shift" else "PASS_FIXED_TORCH_I64_DIVREM_REFERENCE"
    return dict(schema="heptatorch.i64-" + family + ".actual-torch-reference.v1", status=status,
                upstream_commit=SOURCE_COMMIT, source_semantics_commit=SOURCE_COMMIT,
                actual_oracle_build_commit=ORACLE_COMMIT, oracle_version=ORACLE_VERSION,
                cases_source=FIXED[family + "_cases"], Torch_executed=True, native_HIA_executed=False,
                cases=ordered, complete_actual_child_evidence=provenance,
                word_payload_encoding="complete-little-endian-I64-hex",
                original_JSON_layout_integers_retained_without_hosted_Number_conversion=True,
                target_source_version_equivalence_independently_reproved=False,
                target_source_qualification=False, full_PyTorch_qualification=False)


def run(args):
    A, custody, I, root, modules, bodies = bootstrap(args.repository, args.input, args.input_sha256)
    A.need(platform.machine() == "x86_64", "frozen official x86-64 CPU wheel")
    prep = preparation(A, custody, root, args.reference_root)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink() and not output.is_relative_to(root),
           "fresh complete reference parent output")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.i64-incremental.complete-actual-reference.v1", status="ENTERED_ONCE",
                  source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=ORACLE_COMMIT,
                  plan=case_plan(A, modules), complete_preparation=prep, observations=[], families={},
                  primary_failure=None, retention_failures=[], actual_Torch_reference=False,
                  child_execution_evidence=[],
                  actual_HIA=False, target_source_qualification=False, full_PyTorch_qualification=False)
    primary = None
    try:
        for selection in report["plan"]:
            # A signal is retained; the other independent boundaries are still observed.
            report["observations"].append(run_one(A, custody, root, I, modules, bodies, prep,
                Path(args.input).absolute(), args.input_sha256, selection, output))
        A.need(all(row["error"] is None and row["signal"] is None for row in report["observations"]),
               "all eleven actual processes passed complete original custody")
        for family in ("shift", "divrem"):
            value = family_report(A, I, modules[family + "_cases"], family, report["observations"])
            report["families"][family] = A.put(output / (family + "-reference.json"), A.encode(value))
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
        report["actual_Torch_reference"] = any(
            row["actual_Torch_executed"] is True for row in report["child_execution_evidence"])
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        report["status"] = "PASS_COMPLETE_ACTUAL_I64_TORCH_REFERENCE_ONLY" if primary is None else "FAIL_COMPLETE_ACTUAL_I64_TORCH_REFERENCE"
        pin = A.put(output / "reference-report.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    return report


def read_complete_reference(repository, input_path, input_sha256, output):
    A, custody, I, root, modules, bodies = bootstrap(repository, input_path, input_sha256)
    output = Path(output).absolute()
    report_raw = custody.read(output / "reference-report.json", limit=64 << 20)
    report = A.decode(report_raw)
    A.need(report["status"] == "PASS_COMPLETE_ACTUAL_I64_TORCH_REFERENCE_ONLY"
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["plan"], case_plan(A, modules))
           and len(report["observations"]) == 11 and report["actual_Torch_reference"] is True
           and A.same(report["child_execution_evidence"], [
               dict(selection=row["selection"]["id"], complete_report=row["child_report_fact"],
                    actual_Torch_executed=row["child_report"]["actual_Torch_executed"],
                    signal=row["signal"], observation_error=row["error"])
               for row in report["observations"]])
           and all(row["actual_Torch_executed"] is True for row in report["child_execution_evidence"]),
           "complete actual reference parent success and proven child execution")
    prep = preparation(A, custody, root, report["complete_preparation"]["reference_root"])
    A.need(A.same(prep, report["complete_preparation"]), "complete original preparation unchanged")
    for observation, selection in zip(report["observations"], report["plan"]):
        area = output / selection["id"]
        saved = A.decode(custody.read(area / "observation.json", limit=32 << 20))
        A.need(A.same(saved, observation) and A.same(saved["selection"], selection),
               "whole original independently observed child report")
        argv = [prep["python"], "-I", "-B", str(root / I["programs"]["reference"]["path"]),
                "child", "--repository", str(root), "--input", str(Path(input_path).absolute()),
                "--input-sha256", input_sha256, "--reference-root", prep["reference_root"],
                "--selection", selection["id"], "--output", str(area / "output")]
        terminal = full_terminal(A, custody, area / "process",
                                 saved["original_terminal"]["receipt"], argv, 600)
        A.need(A.same(terminal, saved["original_terminal"]), "complete original process and both streams")
        env, P = original_boundary(A, custody, root, bodies)
        whole = P.read(env, area / "output", area / "process", terminal["receipt"], argv, 600)
        A.need(A.same(whole, saved["complete_private_readback"]), "all stopped private custody re-evaluated")
        raw = custody.read(area / "output/report.json", saved["child_report_fact"]["identity"], 32 << 20)
        A.need(A.same(A.decode(raw), saved["child_report"]), "complete actual child report re-read")
    family_files = {}
    for family in ("shift", "divrem"):
        wanted = family_report(A, I, modules[family + "_cases"], family, report["observations"])
        path, pin = output / (family + "-reference.json"), report["families"][family]
        A.need(pin["path"] == str(path), "exact stopped family report path")
        raw = custody.read(path, pin, 32 << 20)
        A.need(raw == A.encode(wanted), "entire family rebuilt from all actual observations")
        family_files[family] = dict(pin=pin, fact=custody.files[str(path)], value=wanted)
    A.need(set(report["complete_input_custody"]) <= set(custody.files),
           "all original parent inputs have independently reconstructed current roles")
    for path, fact in report["complete_input_custody"].items():
        A.need(A.same(custody.files[path], fact), "whole original parent input physical facts unchanged")
    custody.stable()
    return dict(schema="heptatorch.i64-incremental.complete-reference-readback.v1",
                status="PASS_COMPLETE_STOPPED_I64_TORCH_REFERENCE_ONLY",
                report=dict(fact=custody.files[str(output / "reference-report.json")], value=report),
                complete_family_files=family_files, complete_input_custody=custody.files,
                actual_Torch_rerun=False, actual_HIA=False, target_source_qualification=False,
                full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "child", "read"))
    for name in ("repository", "input", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--reference-root", type=Path)
    parser.add_argument("--selection")
    args = parser.parse_args()
    if args.mode == "child":
        if args.reference_root is None or args.selection is None:
            parser.error("child requires exact reference root and one fixed selection")
        child(args)
    elif args.mode == "run":
        if args.reference_root is None or args.selection is not None:
            parser.error("run requires exact reference root and no partial selection")
        run(args)
    else:
        if args.reference_root is not None or args.selection is not None:
            parser.error("read uses the complete saved parent contract")
        value = read_complete_reference(args.repository, args.input, args.input_sha256, args.output)
        print(json.dumps(dict(status=value["status"], families=list(value["complete_family_files"])), sort_keys=True))


if __name__ == "__main__":
    main()
