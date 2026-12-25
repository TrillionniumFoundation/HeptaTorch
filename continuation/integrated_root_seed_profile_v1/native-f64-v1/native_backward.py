"""Actual public backward lifecycle, whole Owner/transport and pure stopped replay."""
import argparse
import base64
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import struct
import sys
import threading
import traceback
import types
import zlib

PREFIX = "continuation/integrated_root_seed_profile_v1/native-f64-v1/"
FIXED = {
    "public_support": {
        "path": "continuation/client14_canonical_import_v1/native_public_worker.py",
        "blob_sha": "6c2d4f24b60ec1f19cfdf22ee2f6a9cd33466284",
        "bytes": 60975,
        "sha256": "2548d5bc8ea7dd83b7b9df464a35cf4c045ae29d78d7dec01c7eada3b3ab421c"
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
    }
}
CASES = {
    "path": "continuation/public_backward_retain_none_v1/native-v1/cases.py",
    "blob_sha": "0e7c7995a148ef176d83c7976a3e38522d693ed7",
    "bytes": 13332,
    "sha256": "6918eb54889ad46afc5e19e95e51eda46f7c18ddfb8b14032c1b2cd2546ed1e1"
}
CORE_INPUT = {
    "path": "continuation/public_backward_retain_none_v1/input.json",
    "blob_sha": "2e332c2222e32a5d6e447706d159e6709b07cdf3",
    "bytes": 12469,
    "sha256": "147308ab4069f2f203dc6f3eff2cae318dbcc4f6fa6c4b7bc7261f1e5841b058"
}
REFERENCE_INPUT = {
    "path": "continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/reference-input.json",
    "blob_sha": "94288d34684a7281e287510e23bf7d7857279d90",
    "bytes": 7416,
    "sha256": "371539ae834552eda77c4e1d349b13805cb438e3c98e3144be69c958dc00ae1d"
}
REFERENCE_PROGRAM = {
    "path": "continuation/public_backward_retain_none_v1/terminal-contract-repair-v1/reference_backward.py",
    "blob_sha": "9ec1075bcf23f10a4b71a0760f0e46c0b44f47cf",
    "bytes": 36977,
    "sha256": "7655a08461b66981abbeb4e4ad9f791f34420ca69e6f90e172eda21a9c4f5c82"
}
PROFILE_PROGRAM = {
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
}
PROFILE_INPUT = {
    "path": "continuation/integrated_root_seed_profile_v1/input.json",
    "blob_sha": "e76afc035407fe730a994985db8dc502dd8d6b36",
    "bytes": 141269,
    "sha256": "eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"
}
CLIENT_DERIVATION = {
    "path": "continuation/public_backward_inputs_v1/ordered-targets-v1/complete-client-derivation.json",
    "blob_sha": "fdef3e271e0b7134d08cc11998bc07df94655eac",
    "bytes": 7391,
    "sha256": "6788e2bb301d860c818fa78b15b8314ef05c695ab675043875eeb6723daa0a8c"
}
CLIENT_COMPOSITION = {
    "path": "continuation/integrated_operator_profile_v1/complete-source-composition.json",
    "blob_sha": "9de03e2305dec899f7b204c74a57fc8ef5fac5db",
    "bytes": 147965,
    "sha256": "72430ad90d5735979095055d0556b12a69db307faf0b16d730f285c3d6d9a95c"
}
PROFILE_NAME = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
CLIENT_COMPOSITION_PROFILE = "operator-inputs-gc-f64-leaf-heaviside-power-v1"
REPORT_LIMIT_BYTES = 64 << 20
SCHEMA = "heptatorch.public-backward-retain-none.actual-native.v1"
PASS = "PASS_ACTUAL_PUBLIC_BACKWARD28_46_AND_ORIGINAL_NONE_REFUSALS"


def exact_pin(A, value):
    A.need(type(value) is dict and set(value) == {"blob_sha", "bytes", "sha256"}
           and type(value["bytes"]) is int and 0 <= value["bytes"] <= 64 << 20
           and type(value["blob_sha"]) is str and len(value["blob_sha"]) == 40
           and type(value["sha256"]) is str and len(value["sha256"]) == 64,
           "complete exact typed three-field runtime identity")
    return value


def integrated_client_projection(A, custody, repository, actual_after):
    raw = custody.read(Path(repository) / CLIENT_COMPOSITION["path"], CLIENT_COMPOSITION, 1 << 20)
    value = A.decode(raw)
    A.need(value["schema"] == "heptatorch.integrated-operator-profile.complete-source-composition.v1"
           and value["profile"] == CLIENT_COMPOSITION_PROFILE
           and value["client_composition_order"] == ["power", "heaviside"]
           and type(actual_after) is dict and len(actual_after) == 14
           and set(actual_after) == set(value["after_client14"]) == set(value["parent_client14"])
           and all(type(body) is bytes and A.same(A.identity(body), value["after_client14"][name])
                   for name, body in actual_after.items()),
           "all fourteen complete integrated client files and exact composition domain")
    rows = value["client_routes"]
    A.need(type(rows) is list and len(rows) == 3
           and [item["name"] for item in rows] ==
               ["heptatorch/_tensor.py", "heptatorch/_functional_binary.py", "heptatorch/__init__.py"],
           "exact ordered three complete client routes")
    parent = dict(actual_after)
    observations = []
    for row in rows:
        A.need(set(row) == {"name", "before", "power", "heaviside", "after",
                            "power_literal", "heaviside_literals"},
               "complete original client route fields")
        name = row["name"]
        literals = [row["power_literal"]] + row["heaviside_literals"]
        A.need(type(row["heaviside_literals"]) is list and row["heaviside_literals"],
               "complete original Heaviside client literals")
        for item in literals:
            A.need(type(item) is dict and set(item) == {"before", "after", "count"}
                   and type(item["count"]) is int and item["count"] == 1
                   and type(item["before"]) is str and type(item["after"]) is str
                   and item["before"] and item["after"] and item["before"] != item["after"],
                   "nonempty exact complete literal with one declared occurrence")
        current = actual_after[name].decode("utf-8")
        A.need(A.same(A.identity(actual_after[name]),
                      {key: row["after"][key] for key in ("blob_sha", "bytes", "sha256")}),
               "whole final client matches its independent route")
        for item in reversed(row["heaviside_literals"]):
            A.need(current.count(item["after"]) == 1,
                   "unique complete inserted Heaviside fragment")
            current = current.replace(item["after"], item["before"])
        power = current.encode("utf-8")
        A.need(A.same(A.identity(power),
                      {key: row["power"][key] for key in ("blob_sha", "bytes", "sha256")}),
               "whole inverse recovers exact frozen power client")
        item = row["power_literal"]
        A.need(current.count(item["after"]) == 1, "unique complete inserted power fragment")
        current = current.replace(item["after"], item["before"])
        parent[name] = current.encode("utf-8")
        A.need(A.same(A.identity(parent[name]), value["parent_client14"][name])
               and A.same(A.identity(parent[name]),
                          {key: row["before"][key] for key in ("blob_sha", "bytes", "sha256")}),
               "whole inverse restores exact original ordered client")
        for item in literals:
            A.need(current.count(item["before"]) == 1, "unique complete forward client anchor")
            current = current.replace(item["before"], item["after"])
        A.need(current.encode("utf-8") == actual_after[name],
               "complete forward composition restores every actual final byte")
        observations.append(dict(name=name, original=A.identity(parent[name]),
                                 power=A.identity(power), final=A.identity(actual_after[name])))
    A.need(all(A.same(A.identity(body), value["parent_client14"][name])
               for name, body in parent.items()),
           "all fourteen original ordered identities and eleven unchanged files")
    return parent, dict(path=str(Path(repository) / CLIENT_COMPOSITION["path"]),
                        **A.identity(raw), value=value, complete_client_routes=observations)


def load_inputs(A, custody, I, repository, client_admission):
    root = Path(repository).absolute()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root,
           "actual full checkout and current native caller working directory")
    path = root / PREFIX / "native-input.json"
    raw = custody.read(path, limit=1 << 20)
    A.need(A.same(A.decode(raw), I) and I["schema"] ==
           "heptatorch.public-backward-retain-none.native-input.v1"
           and A.same(I["dependencies"], FIXED) and A.same(I["cases"], CASES)
           and A.same(I["core_input"], CORE_INPUT) and A.same(I["reference_input"], REFERENCE_INPUT)
           and A.same(I["reference_program"], REFERENCE_PROGRAM)
           and set(I["programs"]) == {"native"} and I["case_count"] == 28
           and I["backward_attempts"] == 46 and I["before_None_refusals"] == 2
           and I["HIA_modified"] is True and A.same(I["profile_program"], PROFILE_PROGRAM)
           and A.same(I["profile_input"], PROFILE_INPUT)
           and A.same(I["client_derivation"], CLIENT_DERIVATION)
           and A.same(I["client_composition"], CLIENT_COMPOSITION),
           "entire caller-bound native lifecycle and repaired profile input")
    own = I["programs"]["native"]
    A.need(root / own["path"] == Path(__file__).absolute(), "actual fixed native worker full path")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    modules = {}
    for role, pin in FIXED.items():
        modules[role] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                     root / pin["path"], "backward_original_" + role)
    modules["cases"] = A.load_module(custody.read(root / CASES["path"], CASES, 1 << 20),
                                     root / CASES["path"], "backward_whole_cases")
    core_raw = custody.read(root / CORE_INPUT["path"], CORE_INPUT, 1 << 20)
    CI = A.decode(core_raw)
    cp = CI["programs"]["apply"]
    core = A.load_module(custody.read(root / cp["path"], cp, 1 << 20),
                        root / cp["path"], "backward_complete_source_producer")
    A.need(type(client_admission) is dict and set(client_admission) ==
           {"original_client_source", "profile_root", "profile_report"},
           "separate original108 SOURCE and repaired complete two-cold profile admissions")
    original_admission = client_admission["original_client_source"]
    A.need(type(original_admission) is dict and set(original_admission) == {"path", "pin"},
           "original client SOURCE admission shape is retained")
    exact_pin(A, original_admission["pin"])
    report_path = Path(original_admission["path"]).absolute()
    admission_raw = custody.read(report_path, original_admission["pin"], 4 << 20)
    original_source = core.read_source_report(A, custody, root, CI,
        dict(path=str(root / CORE_INPUT["path"]), **A.identity(core_raw)), report_path.parent)
    A.need(A.same(original_source["report"], dict(path=str(report_path), **A.identity(admission_raw))),
           "actual original108 client SOURCE report and all original output files")
    original_after = {name: custody.read(Path(pin["path"]), pin, 1 << 20)
                      for name, pin in original_source["complete_client14"].items()}
    profile_program = A.load_module(
        custody.read(root / PROFILE_PROGRAM["path"], PROFILE_PROGRAM, 1 << 20),
        root / PROFILE_PROGRAM["path"], "backward_repaired_whole_profile_reader")
    custody.read(root / PROFILE_INPUT["path"], PROFILE_INPUT, 1 << 20)
    A.need(type(client_admission["profile_root"]) is str
           and type(client_admission["profile_report"]) is dict
           and set(client_admission["profile_report"]) == {"path", "pin"},
           "literal repaired profile root and whole report pin")
    profile_root = Path(client_admission["profile_root"]).absolute()
    profile_admission = client_admission["profile_report"]
    exact_pin(A, profile_admission["pin"])
    A.need(Path(profile_admission["path"]).absolute() == profile_root / "PROFILE.json",
           "original repaired profile report retained at its actual producer path")
    profile_raw = custody.read(profile_root / "PROFILE.json", profile_admission["pin"], REPORT_LIMIT_BYTES)
    profile = profile_program.read_profile(root, root / PROFILE_INPUT["path"],
        PROFILE_INPUT["sha256"], profile_root, profile=PROFILE_NAME)
    A.need(A.same(profile, A.decode(A.encode(profile)))
           and profile["profile"] == PROFILE_NAME and profile["actual_HIA_compilation"] is True
           and profile["units"] == 53 and profile["external_calls"] == 22463
           and profile["all44_original_objects_exact_each"] is True
           and profile["all108_tool_processes_stopped"] is True
           and profile["all114_product_instances_read"] is True
           and profile["all57_products_equal"] is True
           and A.same(profile["source_runtime"], profile_program.EXPECTED_RUNTIME)
           and A.same(profile["runtime_counts"], profile_program.EXPECTED_COUNTS)
           and A.same(profile["qualification"], profile_program.QUALIFICATION),
           "entire repaired source71/client14, strict original limits and complete two-cold readback")
    profile_fact = {key: profile["full_report"][key] for key in ("path", "blob_sha", "bytes", "sha256")}
    A.need(A.same(profile_fact, dict(path=str(profile_root / "PROFILE.json"), **A.identity(profile_raw))),
           "fixed original repaired profile report and complete reader return")
    after = {name: custody.read(Path(pin["path"]), pin, 1 << 20)
             for name, pin in profile["complete_client14"].items()}
    actual_after = after
    after, integrated_client = integrated_client_projection(A, custody, root, actual_after)
    derivative_raw = custody.read(root / CLIENT_DERIVATION["path"], CLIENT_DERIVATION, 1 << 20)
    derivative = A.decode(derivative_raw)
    tensor = "heptatorch/_tensor.py"
    A.need(set(after) == set(original_after) and len(after) == 14
           and all(after[name] == original_after[name] for name in after if name != tensor)
           and A.same(A.identity(original_after[tensor]),
                      {key: derivative["before"][key] for key in ("blob_sha", "bytes", "sha256")})
           and A.same(A.identity(after[tensor]),
                      {key: derivative["after"][key] for key in ("blob_sha", "bytes", "sha256")}),
           "complete exact None-after962 to ordered9bf Tensor with thirteen unchanged modules")
    current = original_after[tensor].decode("utf-8")
    A.need(len(derivative["edits"]) == 4, "all four fixed whole client literals")
    for item in derivative["edits"]:
        A.need(set(item) == {"old", "new", "count"} and type(item["count"]) is int
               and item["count"] == 1 and type(item["old"]) is str and type(item["new"]) is str
               and item["old"] and item["new"] and item["old"] != item["new"]
               and current.count(item["old"]) == item["count"], "exact complete client literal before")
        current = current.replace(item["old"], item["new"])
    A.need(current.encode("utf-8") == after[tensor], "entire final Tensor derived without a line shortcut")
    for item in reversed(derivative["edits"]):
        A.need(current.count(item["new"]) == item["count"], "exact complete client literal inverse")
        current = current.replace(item["new"], item["old"])
    A.need(current.encode("utf-8") == original_after[tensor]
           and derivative["original_None_False_True_and_create_graph_path_retained"] is True,
           "entire final Tensor inverse restores original None exercise body")
    after = actual_after
    images = profile["full_report"]["value"]["observed_images"]
    A.need(type(images) is dict and set(images) == {"cold-a", "cold-b"},
           "both actual stopped repaired profile images are explicitly named")
    modules["profile_readback"] = profile
    source = dict(original_client_source=original_source,
        repaired_profile=dict(schema=profile["schema"], status=profile["status"], profile=PROFILE_NAME,
            repository=profile["repository"], profile_root=profile["profile_root"],
            report=profile_fact, source_runtime=profile["source_runtime"], runtime_counts=profile["runtime_counts"],
            units=53, external_calls=22463, observed_images=images,
            complete_readback_identity=A.identity(A.encode(profile)),
            qualification=profile["qualification"]),
        complete_client14=profile["complete_client14"],
        complete_integrated_client_composition=integrated_client,
        complete_client_derivation=dict(path=str(root / CLIENT_DERIVATION["path"]),
            **A.identity(derivative_raw), value=derivative),
        original108_client_SOURCE_reexecuted=True, original28_None_exercise_unchanged=True,
        numeric_qualification_transferred=False)
    before = {name: custody.read(root / pin["path"], pin, 1 << 20)
              for name, pin in CI["client_before14"].items()}
    lp = CI["loader"]
    loader = A.load_module(custody.read(root / lp["path"], lp, 1 << 20),
                          root / lp["path"], "backward_original_exact_client14_loader")
    reference = A.load_module(custody.read(root / REFERENCE_PROGRAM["path"], REFERENCE_PROGRAM, 1 << 20),
                              root / REFERENCE_PROGRAM["path"], "backward_complete_reference_reader")
    custody.read(root / REFERENCE_INPUT["path"], REFERENCE_INPUT, 1 << 20)
    return root, modules, loader, before, after, source, reference


def bind_reference(A, custody, modules, reference_path, reference_pin):
    path = Path(reference_path).absolute()
    raw = custody.read(path, reference_pin, REPORT_LIMIT_BYTES)
    value = A.decode(raw)
    K = modules["cases"]
    A.need(value["schema"] == "heptatorch.public-backward-retain-none.actual-torch-reference.v1"
           and value["status"] == "PASS_COMPLETE_ACTUAL_TORCH_BACKWARD28_46"
           and A.same(value["cases_source"], CASES) and value["case_count"] == 28
           and value["backward_attempts"] == 46 and value["expected_successes"] == 34
           and value["released_graph_errors"] == 8 and value["saved_version_errors"] == 4
           and value["explicit_None_attempts"] == 22 and value["actual_Torch_executed"] is True
           and value["actual_native_HIA"] is False and value["native_numeric_qualification"] is False
           and value["full_PyTorch_qualification"] is False
           and value["source_semantics_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
           and value["actual_oracle_build_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and len(value["cases"]) == 28, "whole actual fixed-wheel lifecycle family")
    for case, record in zip(K.case_plan(), value["cases"]):
        K.validate_case(record, case)
    return value


def released(A, memory):
    counts = []
    for kind in range(1, 9):
        count = 0
        for slot in range(1, memory.slots + 1):
            offset = 139264 + 128 + ((kind - 1) * memory.slots + slot - 1) * 64
            count += memory.q(offset + 8) == 1
        counts.append(count)
    holds = memory.geometry_holds()
    message = "all eight real Owner tables empty after releasing every public object"
    if counts != [0] * 8 or holds != {}:
        live_rows = []
        for kind in range(1, 9):
            for slot in range(1, memory.slots + 1):
                offset = 139264 + 128 + ((kind - 1) * memory.slots + slot - 1) * 64
                if memory.q(offset + 8) == 1:
                    live_rows.append(dict(kind=kind, slot=slot, offset=offset,
                        complete_words=[str(memory.q(offset + index * 8)) for index in range(8)]))
        complete_raw = memory.raw
        compressed = gzip.compress(complete_raw, compresslevel=9, mtime=0)
        diagnostic = dict(schema="heptatorch.public-backward-retain-none.owner-release-diagnostic.v1",
            exact_eight_table_counts=counts, slots=memory.slots,
            geometry_holds=[dict(token=str(token), node=str(node))
                            for token, node in sorted(holds.items())],
            complete_live_rows=live_rows, complete_Owner=A.identity(complete_raw),
            complete_Owner_gzip=A.identity(compressed),
            complete_Owner_gzip_base64=base64.b64encode(compressed).decode("ascii"),
            all_original_Owner_bytes_retained=True, actual_HIA_reexecuted=False,
            native_numeric_qualification=False)
        message += "\nCOMPLETE_OWNER_RELEASE_DIAGNOSTIC " + json.dumps(
            diagnostic, sort_keys=True, separators=(",", ":"), allow_nan=False)
    A.need(counts == [0] * 8 and memory.geometry_holds() == {}, message)
    return counts


def owner_cleanup_source_controls(A):
    """Synthetic serialization boundary only; no HIA or Owner operation runs."""
    base, slots = 139264 + 128, 2
    class SourceMemory:
        def __init__(self, raw, holds):
            self.raw, self.slots, self.holds = raw, slots, holds
        def q(self, offset):
            return struct.unpack_from("<Q", self.raw, offset)[0]
        def geometry_holds(self):
            return dict(self.holds)
    rows = []
    for kind in range(10):
        raw = bytearray(base + 8 * slots * 64)
        holds = {}
        expected = [0] * 8
        if 1 <= kind <= 8:
            offset = base + ((kind - 1) * slots) * 64
            struct.pack_into("<8Q", raw, offset, 1, 1, (1 << 63) + 1, 0, 0, 0, 0, 0)
            expected[kind - 1] = 1
        elif kind == 9:
            holds[(1 << 63) + 3] = (1 << 63) + 5
        memory = SourceMemory(bytes(raw), holds)
        before = bytes(raw)
        try:
            result = released(A, memory)
        except ValueError as error:
            A.need(kind != 0, "the complete empty SOURCE fixture must remain accepted")
            prefix = "all eight real Owner tables empty after releasing every public object\nCOMPLETE_OWNER_RELEASE_DIAGNOSTIC "
            text = str(error)
            A.need(text.startswith(prefix), "the original strict zero gate still rejects")
            value = A.decode(text[len(prefix):].encode())
            packed = base64.b64decode(value["complete_Owner_gzip_base64"], validate=True)
            A.need(A.same(A.identity(packed), value["complete_Owner_gzip"])
                   and gzip.decompress(packed) == before
                   and A.same(value["complete_Owner"], A.identity(before))
                   and value["exact_eight_table_counts"] == expected
                   and value["slots"] == slots
                   and value["geometry_holds"] == [dict(token=str(k), node=str(v))
                                                   for k,v in sorted(holds.items())]
                   and value["all_original_Owner_bytes_retained"] is True
                   and value["actual_HIA_reexecuted"] is False
                   and value["native_numeric_qualification"] is False,
                   "whole diagnostic, exact counts, large integer lexemes and all Owner bytes")
            expected_rows = []
            if 1 <= kind <= 8:
                offset = base + ((kind - 1) * slots) * 64
                expected_rows.append(dict(kind=kind,slot=1,offset=offset,
                    complete_words=[str(v) for v in struct.unpack_from("<8Q", before, offset)]))
            A.need(value["complete_live_rows"] == expected_rows
                   and memory.raw == before and memory.geometry_holds() == holds,
                   "all complete live rows and source fixture remain unchanged")
            rows.append(dict(ordinal=kind,outcome="strict-original-rejection",
                             complete_diagnostic=value, original_error_prefix=prefix))
        else:
            A.need(kind == 0 and result == [0] * 8 and memory.raw == before,
                   "unchanged positive zero-table SOURCE result")
            rows.append(dict(ordinal=kind,outcome="original-empty-accepted", result=result))
    A.need(len(rows) == 10, "one empty positive, each of eight nonzero tables, one geometry hold")
    return dict(schema="heptatorch.public-backward-retain-none.owner-cleanup-source.v1",
        status="PASS_OWNER_CLEANUP_DIAGNOSTIC_SOURCE_ONLY", control_count=10,
        positive=1,rejected_nonempty_tables=8,rejected_geometry_holds=1,
        complete_controls=rows, synthetic_serialization_only=True,
        actual_HIA=False,actual_Torch=False,native_numeric_qualification=False)


class Live:
    def __init__(self, A, custody, modules, package, binary, binary_pin, output):
        self.A, self.modules, self.package, self.output = A, modules, package, output
        self.N = sys.modules[package.__name__ + "._native"]
        A.need(package.is_grad_enabled() is True, "original default public gradient mode")
        self.actual = modules["public_support"].PublicRun(A, custody, modules, package, binary, binary_pin, output)
        self.session = self.actual.session
        self.records, self.label, self.within = [], None, 0
        try:
            initial, fact = self.owner("initial-after-settings")
            released(A, initial)
            A.need(self.session.native._attempted == self.session.native._completed == 1,
                   "one original actual settings request")
            self.original_exchange = self.session.native.exchange
            self.session.native.exchange = self.exchange
        except BaseException:
            self.session.close()
            raise

    def owner(self, label):
        return self.actual.owner(label)

    @property
    def owners(self):
        return self.actual.owner_records

    def exchange(self, body, *, expected_opcodes=None):
        A, N = self.A, self.N
        A.need(self.label is not None and type(body) is bytes, "each actual frame belongs to a public operation")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        unused, before = self.owner(label + "-before")
        started = self.session.native._attempted
        rows, status, failure, error_value = (), 0, None, None
        try:
            rows = self.original_exchange(body, expected_opcodes=expected_opcodes)
        except BaseException as error:
            failure = error
            status = error.status if type(error) is N.NativeError else None
            error_value = dict(type=type(error).__name__, message=str(error), status=status)
        try:
            unused, after = self.owner(label + "-after")
        except BaseException as error:
            if failure is not None:
                failure.add_note("post-frame Owner retention failed: " + str(error))
                raise failure
            raise
        ended = self.session.native._completed
        record = dict(label=label, frame_start=started, frame_end=ended, status=status,
            application_body_hex=body.hex(), expected_opcodes=None if expected_opcodes is None else list(expected_opcodes),
            rows=[dict(opcode=r.opcode, value=r.value, payload_hex=r.payload.hex()) for r in rows],
            error=error_value, owner_before=before, owner_after=after)
        self.records.append(record)
        A.need(type(status) is int and ended == started + 1 and self.session.native._attempted == ended,
               "one complete actual successful or native-refused frame, no retry")
        if failure is not None:
            raise failure
        return rows

    def perform(self, label, operation):
        self.A.need(self.label is None and type(label) is str and label, "one declared public operation")
        self.label, self.within = label, 0
        try:
            return operation()
        finally:
            self.label = None

    def close(self):
        self.session.close()


class Replay:
    """Execute actual public Python methods against complete retained HIA replies only."""
    def __init__(self, A, modules, package, binary, binary_pin, output, records, owners, reader, responses):
        self.A, self.modules, self.package, self.output = A, modules, package, output
        self.N = sys.modules[package.__name__ + "._native"]
        self.saved_records, self.saved_owners, self.read_owner = records, owners, reader
        self.responses = responses
        self.records, self.owner_index, self.label, self.within = [], 0, None, 0
        outer = self
        N = self.N
        A.need(package.is_grad_enabled() is True, "stopped public default gradient mode")
        class ReplayNative(N.NativeSession):
            def __init__(self, selected_binary, **options):
                A.need(selected_binary == binary and options == dict(timeout=120,
                    expected_sha256=binary_pin["sha256"], trace_directory=output / "transport"),
                    "same actual TensorSession construction in stopped reader")
                self._attempted = self._completed = 0
                self._closed = False
                self._lock = threading.RLock()
            def exchange(self, body, *, expected_opcodes=None):
                if self._attempted == 0:
                    A.need(body == N.encode_packet([(60082, 0, 1)])
                           and tuple(expected_opcodes) == (60082,),
                           "actual initialization regenerated through original request")
                    rows = N._parse_response(outer.responses[0])
                    A.need(tuple((r.opcode, r.value, r.payload) for r in rows) == ((60082, 2, b""),),
                           "actual retained initialization acknowledgement")
                    self._attempted = self._completed = 1
                    return rows
                return outer.exchange(body, expected_opcodes=expected_opcodes)
            def close(self):
                self._closed = True
            def _abort(self):
                self._closed = True
        T = sys.modules[package.__name__ + "._tensor"]
        original = T.NativeSession
        T.NativeSession = ReplayNative
        try:
            self.session = package.TensorSession(binary, timeout=120,
                expected_sha256=binary_pin["sha256"], trace_directory=output / "transport")
        finally:
            T.NativeSession = original
        memory, unused = self.owner("initial-after-settings")
        released(A, memory)

    def owner(self, label):
        self.A.need(self.owner_index < len(self.saved_owners), "all original Owner observations available")
        item = self.saved_owners[self.owner_index]
        self.owner_index += 1
        self.A.need(item["label"] == label, "exact complete original Owner ordering")
        return self.read_owner(item), item

    def exchange(self, body, *, expected_opcodes=None):
        A, N = self.A, self.N
        A.need(self.label is not None and len(self.records) < len(self.saved_records),
               "one retained public request")
        self.within += 1
        label = self.label + "-frame" + str(self.within)
        old = self.saved_records[len(self.records)]
        unused, before = self.owner(label + "-before")
        unused, after = self.owner(label + "-after")
        started = self.session.native._attempted
        self.session.native._attempted = self.session.native._completed = started + 1
        rows, status, failure, error_value = (), 0, None, None
        try:
            rows = N._parse_response(self.responses[started])
            if expected_opcodes is not None:
                A.need(tuple(r.opcode for r in rows) == tuple(expected_opcodes), "original expected response opcodes")
        except N.NativeError as error:
            status, failure = error.status, error
            error_value = dict(type=type(error).__name__, message=str(error), status=status)
        got = dict(label=label, frame_start=started, frame_end=started + 1, status=status,
            application_body_hex=bytes(body).hex(),
            expected_opcodes=None if expected_opcodes is None else list(expected_opcodes),
            rows=[dict(opcode=r.opcode, value=r.value, payload_hex=r.payload.hex()) for r in rows],
            error=error_value, owner_before=before, owner_after=after)
        A.need(A.same(got, old), "all real public frames, errors and complete Owner facts exactly replayed")
        self.records.append(got)
        if failure is not None:
            raise failure
        return rows

    def perform(self, label, operation):
        self.A.need(self.label is None, "one stopped public operation")
        self.label, self.within = label, 0
        try:
            return operation()
        finally:
            self.label = None

    def close(self):
        self.session.close()

    def finish(self):
        self.A.need(len(self.records) == len(self.saved_records)
                    and self.owner_index == len(self.saved_owners)
                    and self.session.native._attempted == self.session.native._completed == len(self.responses)
                    and self.session.closed is True, "all whole retained frames and Owners consumed after stop")


class NativeAPI:
    def __init__(self, A, K, live, case):
        self.A, self.K, self.live, self.package = A, K, live, live.package
        self.case, self.held, self.partial_case = case, [], None
        self.snapshot_facts, self.error_facts, self.last_backward_records = [], [], []
        self.prefix = case["id"].replace("/", "-")

    def call(self, label, operation):
        return self.live.perform(self.prefix + "-" + label, operation)

    def hold(self, value):
        self.A.need(isinstance(value, self.package.Tensor) and value._session is self.live.session,
                    "actual public Tensor belongs to the selected real session")
        self.held.append(value)
        return value

    def tensor(self, desc, dtype, label):
        return self.hold(self.call(label + "-literal", lambda: self.live.session.from_bytes(
            bytes.fromhex(desc["logical_hex"]), desc["shape"], dtype=getattr(self.package, dtype),
            requires_grad=desc["requires_grad"])))

    def multiply(self, left, right, label):
        return self.hold(self.call(label, lambda: left * right))

    def add(self, left, right, label):
        return self.hold(self.call(label, lambda: left + right))

    def snapshot(self, value, label):
        A, width = self.A, self.case["width"]
        meta = self.call(label + "-metadata", value.metadata)
        logical = self.call(label + "-values", value.to_bytes)
        memory, owner = self.live.owner(self.prefix + "-" + label + "-owner")
        public = memory.row(1, value._handle)
        node = memory.node(public[6])
        storage, physical = memory.storage(meta.storage_id)
        version = memory.row(3, meta.version_id)
        A.need(meta.dtype.value == self.case["dtype_code"] and meta.dtype.itemsize == width
               and node[24] == value._handle and node[27] == meta.storage_id
               and node[28] == meta.version_id and node[29] == meta.storage_offset_bytes
               and node[40] == meta.incarnation and node[72] == meta.dtype.value
               and node[0] == len(meta.shape) <= 1 and node[1] == meta.numel
               and list(node[12:12 + node[0]]) == list(meta.shape)
               and list(node[16:16 + node[0]]) == list(meta.strides)
               and node[4] == int(meta.requires_grad)
               and version[2] == meta.version and len(physical) == meta.storage_bytes
               and meta.storage_offset_bytes % width == 0,
               "all actual public floating metadata binds the complete original Owner")
        independent = bytearray()
        for coordinates in itertools.product(*(range(size) for size in meta.shape)):
            offset = meta.storage_offset_bytes + width * sum(i * s for i, s in zip(coordinates, meta.strides))
            A.need(0 <= offset <= len(physical) - width, "each real logical word is inside original Storage")
            independent.extend(physical[offset:offset + width])
        A.need(logical == bytes(independent), "whole real public logical values equal independently read Storage")
        result = dict(dtype=meta.dtype.value, width=width, shape=list(meta.shape), strides=list(meta.strides),
            offset=meta.storage_offset_bytes // width, storage_bytes=len(physical), numel=meta.numel,
            logical_hex=logical.hex(), physical_hex=physical.hex(),
            requires_grad=meta.requires_grad, is_leaf=meta.is_leaf, version=meta.version)
        self.K.metadata_contract(result)
        self.snapshot_facts.append(dict(label=label, metadata=result, handle=str(value._handle),
            storage=str(meta.storage_id), version_handle=str(meta.version_id),
            incarnation=str(meta.incarnation), owner=owner))
        return result

    def gradient(self, value, label):
        result = self.call(label, lambda: value.grad)
        return None if result is None else self.hold(result)

    def reset_grad(self, value, label):
        self.call(label, lambda: setattr(value, "grad", None))

    def mutate_no_grad(self, value, scalar, label):
        def mutate():
            with self.package.no_grad():
                return value.fill_(scalar)
        return self.call(label, mutate)

    def backward(self, value, seed, retain, label):
        args = {} if seed is None else {"gradient": seed}
        if retain != "default":
            args["retain_graph"] = {"None": None, "False": False, "True": True}[retain]
        first = len(self.live.records)
        try:
            return self.call(label + "-backward", lambda: value.backward(**args))
        finally:
            self.last_backward_records = self.live.records[first:]

    def validate_expected_error(self, error, kind):
        dtype = self.case["dtype_code"]
        self.A.need(type(dtype) is int and dtype in (0, 4)
                    and self.case["dtype"] == ("float32" if dtype == 0 else "float64")
                    and self.case["width"] == (4 if dtype == 0 else 8)
                    and self.case["graph"] == "scalar-square"
                    and kind in ("released-graph-error", "saved-version-error"),
                    "only the fixed floating scalar-square Saved lifecycle failures")
        expected_opcode = 57 if dtype == 0 else 58
        expected = (10 if dtype == 0 else 5) if kind == "released-graph-error" else 6
        backwards = []
        for row in self.last_backward_records:
            body = bytes.fromhex(row["application_body_hex"])
            if len(body) >= 96 and struct.unpack_from("<Q", body, 32)[0] in (57, 58):
                backwards.append(row)
        self.A.need(isinstance(error, RuntimeError) and len(backwards) == 1,
                    "one actual native backward caused the public RuntimeError")
        row = backwards[0]
        self.A.need(struct.unpack_from("<Q", bytes.fromhex(row["application_body_hex"]), 32)[0]
                    == expected_opcode and type(row["status"]) is int,
                    "fixed F32 atomic57 or F64 partial58 Saved error route")
        if dtype == 0:
            self.A.need(row["status"] != 0 and row["rows"] == [],
                        "ordinary F32 Saved refusal is the complete atomic error response")
            actual = row["status"]
        else:
            self.A.need(row["status"] == 0 and len(row["rows"]) == 1
                        and row["rows"][0]["opcode"] == 58,
                        "original F64 partial-backward refusal response")
            response = row["rows"][0]
            raw = bytes.fromhex(response["payload_hex"])
            self.A.need(len(raw) == 32 and struct.unpack("<4Q", raw)[0] == response["value"],
                        "whole original native partial error payload")
            actual = response["value"]
        self.A.need(type(actual) is int and actual == expected,
                    "exact F32 atomic freed-Saved10, F64 partial freed-Saved5, or Saved-version6")
        self.error_facts.append(dict(kind=kind, original_native_error=actual, complete_backward_frame=row,
                                     exact_error_text_qualified=False))

    def cleanup(self):
        released_handles, seen = [], set()
        for value in reversed(self.held):
            handle = value._handle
            if handle not in seen:
                seen.add(handle)
                self.call("release-" + str(len(released_handles)), value.release)
                released_handles.append(str(handle))
        memory, owner = self.live.owner(self.prefix + "-all-released")
        counts = released(self.A, memory)
        self.A.need(self.call("final-audit", self.live.session.audit) is True,
                    "actual final public object audit after every release")
        return dict(released_handles=released_handles, owner=owner, empty_eight_tables=counts,
                    actual_public_audit=True)


def comparison_observation(A, K, ordinal, actual, expected, snapshot_facts, error_facts):
    """Freeze complete real observations before the unchanged original equality gate."""
    A.need(type(ordinal) is int and 0 <= ordinal < 28
           and A.same(actual["case"], expected["case"])
           and A.same(actual["case"], K.case_plan()[ordinal]),
           "complete current original case and actual fixed reference identity")
    value = dict(schema="heptatorch.public-backward.complete-precomparison-observation.v1",
        ordinal=ordinal, case=actual["case"], actual=actual, expected=expected,
        actual_comparable=K.comparable(actual), expected_comparable=K.comparable(expected),
        complete_comparable_equality=A.same(K.comparable(actual), K.comparable(expected)),
        actual_snapshot_facts=snapshot_facts, actual_error_facts=error_facts,
        original_assertion_unchanged=True, native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    raw = A.encode(value)
    A.need(len(raw) <= 8 << 20, "complete precomparison evidence stays within original case-file bound")
    return A.decode(raw)


def exercise(A, K, live, family, before=False):
    cases = (K.case_plan()[0], K.case_plan()[14]) if before else K.case_plan()
    results = []
    for case in cases:
        api = NativeAPI(A, K, live, case)
        live.current_api = api
        live.last_comparison = None
        if before:
            x = api.tensor(case["x"], case["dtype"], "x")
            y = api.multiply(x, x, "square")
            memory_before, owner_before = live.owner(api.prefix + "-old-None-before")
            start = len(live.records)
            try:
                api.backward(y, None, "None", "original-None")
            except TypeError as error:
                A.need(type(error) is TypeError and str(error) == "retain_graph must be bool",
                       "actual original complete public None refusal")
                original_error = dict(type=type(error).__name__, message=str(error))
            else:
                raise ValueError("original public None counterexample was not reproduced")
            memory_after, owner_after = live.owner(api.prefix + "-old-None-after")
            A.need(start == len(live.records) and memory_before.raw == memory_after.raw
                   and all(owner_before[k] == owner_after[k] for k in ("pointer", "length", "live")),
                   "original client refuses None before any native frame and preserves entire Owner")
            value = dict(case=case, error=original_error, new_frames=0,
                         owner_before=owner_before, owner_after=owner_after, whole_owner_unchanged=True)
        else:
            value = K.execute_case(api, case)
            K.validate_case(value, case)
            expected = family["cases"][len(results)]
            live.last_comparison = comparison_observation(A, K, len(results), value, expected,
                                                         api.snapshot_facts, api.error_facts)
            if isinstance(live, Live):
                A.put(live.output / ("comparison-" + str(len(results)).zfill(2) + ".json"),
                      A.encode(live.last_comparison))
            A.need(A.same(K.comparable(value), K.comparable(expected)),
                   "all complete actual public results, gradients, layout, version and lifecycle equal fixed Torch")
            value = dict(case_result=value, actual_reference=expected, full_comparable_equality=True,
                         exact_error_text_qualified=False)
        value["actual_snapshot_facts"] = api.snapshot_facts
        value["actual_error_facts"] = api.error_facts
        value["cleanup"] = api.cleanup()
        results.append(value)
        if isinstance(live, Live):
            path = live.output / ("case-" + str(len(results) - 1).zfill(2) + ".json")
            A.put(path, A.encode(value))
    A.need(len(results) == (2 if before else 28), "entire fixed before/after population")
    return results


def owner_reader(A, custody, modules, output, owners, files):
    A.need(type(owners) is list and 1 <= len(owners) <= 20000, "finite full actual Owner observation roster")
    by_path = {name: fact["identity"] for name, fact in files.items()}
    carriers = {}
    for item in owners:
        A.need(type(item) is dict and set(item) == {"label", "pointer", "length", "live", "raw", "compressed"}
               and type(item["label"]) is str and item["label"]
               and type(item["pointer"]) is str and str(int(item["pointer"])) == item["pointer"]
               and 0 < int(item["pointer"]) < 1 << 64 and type(item["live"]) is int and item["live"] == 1
               and type(item["length"]) is int and 0 < item["length"] == item["raw"]["bytes"] <= 64 << 20,
               "complete actual Owner pointer/length/live/raw identity")
        name = item["compressed"]["path"]
        A.need(name == "owners/" + item["raw"]["sha256"] + ".bin.gz"
               and name in by_path and A.same({k: item["compressed"][k] for k in ("blob_sha","bytes","sha256")},
                                             by_path[name]), "whole fixed compressed Owner carrier")
        descriptor = dict(raw=item["raw"], compressed=item["compressed"], length=item["length"])
        A.need(name not in carriers or A.same(carriers[name], descriptor),
               "same complete carrier always binds the same raw Owner descriptor")
        carriers[name] = descriptor
    A.need(set(carriers) == {n for n in by_path if n.startswith("owners/")}, "all actual Owner carriers retained")
    cache = {}
    def read(item):
        name = item["compressed"]["path"]
        if name not in cache:
            compressed = custody.read(output / name, item["compressed"], 64 << 20)
            decoder = zlib.decompressobj(31)
            raw = decoder.decompress(compressed, (64 << 20) + 1)
            A.need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                   and len(raw) == item["length"] and A.same(A.identity(raw), item["raw"]),
                   "whole actual gzip/CRC and entire original Owner bytes")
            cache.clear()
            cache[name] = modules["observer"].Memory(raw)
        return cache[name]
    return read


def verify_transport(A, modules, package, binary_pin, output, records, custody, before):
    N = sys.modules[package.__name__ + "._native"]
    names = ("requests.frames.bin", "responses.frames.bin", "frames.jsonl", "transport.json",
             "stderr.bin", "stdout-after-responses.bin")
    raw = {name: custody.read(output / "transport" / name, limit=64 << 20) for name in names}
    parse = modules["public_support"].parse_envelopes
    requests, responses = parse(A, raw["requests.frames.bin"], b"HTOWNR01"), parse(A, raw["responses.frames.bin"], b"HTOWNS01")
    A.need(raw["frames.jsonl"].endswith(b"\n"), "complete original transport journal")
    events = [A.decode(line) for line in raw["frames.jsonl"].splitlines()]
    summary = A.decode(raw["transport.json"])
    A.need(len(requests) == len(responses) == len(events) == len(records) + 1 <= 10000
           and summary["process_stopped"] is True and summary["clean_eof"] is True
           and type(summary["exit_code"]) is int and summary["exit_code"] == 0
           and summary["error"] is None and summary["cleanup_errors"] == []
           and summary["automatic_request_retry"] is False
           and summary["attempted_frames"] == summary["completed_frames"] == len(events)
           and type(summary["pid"]) is int and summary["pid"] > 0, "complete original stopped process, both EOFs, no retry")
    for key in ("binary_before", "binary_after"):
        A.need(A.same(summary[key], {k: binary_pin[k] for k in ("bytes","sha256")}),
               "whole caller-bound original native executable before and after")
    for name in names[:3]:
        pin = A.identity(raw[name])
        A.need(A.same(summary[name], {k: pin[k] for k in ("bytes","sha256")}), "entire original transport identity")
    for key, name in (("stderr","stderr.bin"), ("stdout_after_responses","stdout-after-responses.bin")):
        A.need(raw[name] == b"" and A.same(summary[key], {"bytes":0, "sha256":hashlib.sha256(b"").hexdigest()}),
               "complete terminal stdout/stderr retain both empty EOFs")
    backwards, forward, decoded = [], 0, []
    allowed = {2,13,41,53,57,58,91,92,96,97,98,201,60082,60130,60133,60135,61139}
    for number, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        body = request["body"]
        expected = N.encode_packet([(60082,0,1)]) if number == 1 else bytes.fromhex(records[number-2]["application_body_hex"])
        A.need(body == expected and len(body) >= 32, "whole real public request retained")
        magic, count, length, versioned = struct.unpack_from("<8s3Q", body)
        A.need(magic in (b"HTORCH03",b"HTINSP01") and length == len(body) and 1 <= count <= 2
               and versioned == (1 if magic == b"HTINSP01" else 0)
               and 32 + count * 64 <= length, "complete original ordinary/physical-inspection frame")
        commands = [list(struct.unpack_from("<8Q", body, 32 + index * 64)) for index in range(count)]
        A.need(all(command[0] in allowed for command in commands), "only original lifecycle public opcode domain")
        if magic == b"HTINSP01":
            A.need(count == 1 and commands[0][0] == 96 and commands[0][2] == 6 and length == 96,
                   "exact physical metadata inspection profile")
        for command in commands:
            if command[0] in (57,58):
                backwards.append(command)
            if command[0] == 2:
                forward += 1
        rows, status = (), 0
        try:
            rows = N._parse_response(response["body"])
        except N.NativeError as error:
            status = error.status
        values = [dict(opcode=r.opcode,value=r.value,payload_hex=r.payload.hex()) for r in rows]
        A.need(set(event) == {"frame","request","response","status"}
               and type(event["frame"]) is int and event["frame"] == number
               and type(event["status"]) is int and event["status"] == status,
               "whole actual event bound to exact original response")
        for key, whole in (("request",request["raw"]),("response",response["raw"])):
            pin = A.identity(whole)
            A.need(A.same(event[key],{k:pin[k] for k in ("bytes","sha256")}),"complete envelope hash equality")
        if number == 1:
            A.need(status == 0 and values == [dict(opcode=60082,value=2,payload_hex="")],
                   "actual initialization acknowledgement retained")
        else:
            record = records[number-2]
            A.need(record["frame_start"] == number-1 and record["frame_end"] == number
                   and record["status"] == status and A.same(record["rows"],values),
                   "entire successful or refused response agrees with its actual observation")
        decoded.append(dict(frame=number, commands=commands, status=status, rows=values,
                            request=A.identity(request["raw"]),response=A.identity(response["raw"])))
    A.need(len(backwards) == (0 if before else 46) and forward == (2 if before else 30),
           "all real fixed forward and backward operations, including original pre-dispatch refusals")
    return dict(summary=summary, complete_frames=decoded, backward_commands=backwards,
                original_before_client=before), [response["body"] for response in responses]


def complete_reference(A, custody, root, reader, reference_path, reference_pin):
    reference_path = Path(reference_path).absolute()
    parent_raw = custody.read(reference_path.parent / "report.json", limit=REPORT_LIMIT_BYTES)
    parent = A.decode(parent_raw)
    value = reader.read_complete_reference(str(root), str(root / REFERENCE_INPUT["path"]),
        REFERENCE_INPUT["sha256"], parent["complete_preparation"]["reference_root"], reference_path.parent)
    raw = custody.read(reference_path, reference_pin, REPORT_LIMIT_BYTES)
    A.need(reference_path.name == "reference.json" and A.same(A.decode(raw), value["family"]),
           "whole stopped private readback authorizes exactly this original reference family")
    return value


def output_files(A, custody, output, *, excluding=()):
    names = [n for n in A.inventory(output) if n not in excluding]
    result, total = {}, 0
    for name in names:
        path = output / name
        raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
        total += len(raw)
        A.need(total <= 1 << 30, "finite complete actual native output tree")
        result[name] = custody.files[str(path)]
    A.need(names == [n for n in A.inventory(output) if n not in excluding], "complete stopped roster stable")
    return result


def run_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family, before):
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.public-backward-retain-none.actual-session.v1",
        status="ENTERED_ONCE", original_before_client=before, actual_native_HIA=False,
        binary=dict(path=str(binary), **binary_pin), client14={n:A.identity(b) for n,b in client.items()},
        cases=[], complete_records=[], complete_owners=[], primary_failure=None, retention_failures=[])
    live = primary = None
    package_name = "backward_none_original" if before else "backward_none_current"
    with loader.import_client(client, root, package_name) as package:
        try:
            live = Live(A, custody, modules, package, binary, binary_pin, output)
            report["actual_native_HIA"] = True
            report["cases"] = exercise(A, modules["cases"], live, family, before)
        except BaseException as error:
            primary = error
            report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            A.put(output / "FAILURE.json", A.encode(report["primary_failure"]))
            if live is not None and getattr(live, "last_comparison", None) is not None:
                try:
                    A.put(output / "comparison-at-failure.json", A.encode(live.last_comparison))
                except BaseException as retaining:
                    report["retention_failures"].append(dict(type=type(retaining).__name__,
                        message=str(retaining), traceback=traceback.format_exc()))
            if live is not None and getattr(live, "current_api", None) is not None:
                api = live.current_api
                report["partial_case"] = api.partial_case
                report["partial_snapshot_facts"] = api.snapshot_facts
                report["partial_error_facts"] = api.error_facts
                try:
                    report["failure_cleanup"] = api.cleanup()
                except BaseException as closing:
                    report["retention_failures"].append(dict(type=type(closing).__name__, message=str(closing),
                                                            traceback=traceback.format_exc()))
        finally:
            if live is not None:
                try:
                    live.close()
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
                report["complete_records"], report["complete_owners"] = live.records, live.owners
            try:
                report["complete_files_before_report"] = output_files(A, custody, output)
            except BaseException as error:
                report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                        traceback=traceback.format_exc()))
                if primary is None:
                    primary = error
            transport_path = output / "transport/transport.json"
            if transport_path.is_file():
                try:
                    terminal = A.decode(custody.read(transport_path, limit=4 << 20))
                    A.need(type(terminal["attempted_frames"]) is int
                           and A.same(terminal["binary_before"], {k:binary_pin[k] for k in ("bytes","sha256")}),
                           "actual failed-session execution evidence")
                    report["actual_native_HIA"] = terminal["attempted_frames"] > 0
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__,message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
            report["status"] = "PASS_COMPLETE_ACTUAL_BACKWARD_SESSION" if primary is None else "FAIL_ACTUAL_BACKWARD_SESSION"
            modules["reference"].put_report(A, output / "report.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family, before)


def read_phase(A, custody, modules, loader, client, root, binary, binary_pin, output, family, before):
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.public-backward-retain-none.actual-session.v1"
           and report["status"] == "PASS_COMPLETE_ACTUAL_BACKWARD_SESSION"
           and report["original_before_client"] is before and report["actual_native_HIA"] is True
           and report["primary_failure"] is None and report["retention_failures"] == []
           and A.same(report["binary"], dict(path=str(binary), **binary_pin))
           and A.same(report["client14"], {n:A.identity(b) for n,b in client.items()})
           and len(report["cases"]) == (2 if before else 28), "entire actual stopped session and fixed sources")
    files = output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_files_before_report"]), "all whole actual session files retained unchanged")
    package_name = "backward_none_original" if before else "backward_none_current"
    with loader.import_client(client, root, package_name) as package:
        transport, responses = verify_transport(A, modules, package, binary_pin, output,
                                                  report["complete_records"], custody, before)
        read_owner = owner_reader(A, custody, modules, output, report["complete_owners"], files)
        replay = Replay(A, modules, package, binary, binary_pin, output, report["complete_records"],
                        report["complete_owners"], read_owner, responses)
        try:
            values = exercise(A, modules["cases"], replay, family, before)
        finally:
            replay.close()
        replay.finish()
        A.need(A.same(values, report["cases"]), "entire actual public case/Owner/error/lifetime evidence exactly replayed")
    for ordinal, value in enumerate(values):
        body = custody.read(output / ("case-" + str(ordinal).zfill(2) + ".json"), limit=8 << 20)
        A.need(A.same(A.decode(body), value), "whole original per-case file equals replayed actual result")
        if not before:
            comparison_raw = custody.read(output / ("comparison-" + str(ordinal).zfill(2) + ".json"),
                                          limit=8 << 20)
            observed = comparison_observation(A, modules["cases"], ordinal, value["case_result"],
                value["actual_reference"], value["actual_snapshot_facts"], value["actual_error_facts"])
            A.need(A.same(A.decode(comparison_raw), observed),
                   "whole original precomparison actual/expected and evidence equals stopped replay")
    custody.stable()
    return dict(report=dict(path=str(output / "report.json"), **A.identity(raw)), original_before_client=before,
        complete_cases=values, complete_transport=transport, complete_original_files=files,
        all_Owner_bytes_replayed=True, all_frames_replayed=True, no_process_started_by_reader=True,
        full_PyTorch_qualification=False)


def bind_profile_image(A, source, binary, expected_binary_pin):
    exact_pin(A, expected_binary_pin)
    wanted = dict(path=str(Path(binary).absolute()), **expected_binary_pin)
    images = source["repaired_profile"]["observed_images"]
    A.need(sum(A.same(wanted, image) for image in images.values()) == 1,
           "caller image is exactly one whole actual image from the repaired two-cold profile")
    return wanted


def run_native(A, custody, I, repository, binary, expected_binary_pin,
               reference_path, reference_pin, output, client_admission):
    root, modules, loader, before, after, source, reference = load_inputs(A, custody, I, repository, client_admission)
    modules["reference"] = reference
    exact_pin(A, expected_binary_pin)
    exact_pin(A, reference_pin)
    output, binary = Path(output).absolute(), Path(binary).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink() and output.parent.is_dir()
           and not output.is_relative_to(root), "fresh external actual native output")
    custody.read(binary, expected_binary_pin, 64 << 20)
    family = bind_reference(A, custody, modules, reference_path, reference_pin)
    complete_ref = complete_reference(A, custody, root, reference, reference_path, reference_pin)
    bind_profile_image(A, source, binary, expected_binary_pin)
    output.mkdir(mode=0o700)
    reference.put_report(A, output / "complete-profile-readback.json", A.encode(modules["profile_readback"]))
    report = dict(schema=SCHEMA, status="ENTERED_ONCE", primary_failure=None, retention_failures=[],
        input=I, client_admission=client_admission, complete_client_source=source,
        complete_reference_readback=complete_ref, reference=dict(path=str(Path(reference_path).absolute()), **reference_pin),
        binary=dict(path=str(binary), **expected_binary_pin), phases={}, actual_native_HIA=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False, HIA_modified=True)
    primary = None
    try:
        report["phases"]["before"] = run_phase(A, custody, modules, loader, before, root, binary,
                                               expected_binary_pin, output / "before", family, True)
        report["phases"]["after"] = run_phase(A, custody, modules, loader, after, root, binary,
                                              expected_binary_pin, output / "after", family, False)
        report["native_numeric_qualification"] = True
    except BaseException as error:
        primary = error
        report["primary_failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        A.put(output / "FAILURE.json", A.encode(report["primary_failure"]))
    finally:
        retained = {}
        for name in ("before", "after"):
            path = output / name / "report.json"
            if path.is_file():
                try:
                    raw = custody.read(path, limit=REPORT_LIMIT_BYTES)
                    value = A.decode(raw)
                    A.need(value["schema"] == "heptatorch.public-backward-retain-none.actual-session.v1"
                           and type(value["actual_native_HIA"]) is bool, "complete original session execution fact")
                    retained[name] = dict(path=str(path), **A.identity(raw))
                    report["actual_native_HIA"] |= value["actual_native_HIA"]
                except BaseException as error:
                    report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                            traceback=traceback.format_exc()))
                    if primary is None:
                        primary = error
        report["retained_session_reports"] = retained
        try:
            report["complete_output_files_before_report"] = output_files(A, custody, output)
            custody.stable()
        except BaseException as error:
            report["retention_failures"].append(dict(type=type(error).__name__, message=str(error),
                                                    traceback=traceback.format_exc()))
            if primary is None:
                primary = error
        if primary is not None:
            report["native_numeric_qualification"] = False
        report["status"] = PASS if primary is None else "FAIL_ACTUAL_PUBLIC_BACKWARD"
        reference.put_report(A, output / "report.json", A.encode(report))
    if primary is not None:
        raise primary
    return read_native(A, custody, I, repository, binary, expected_binary_pin,
                       reference_path, reference_pin, output, client_admission)


def read_native(A, custody, I, repository, binary, expected_binary_pin,
                reference_path, reference_pin, output, client_admission):
    root, modules, loader, before, after, source, reference = load_inputs(A, custody, I, repository, client_admission)
    modules["reference"] = reference
    exact_pin(A, expected_binary_pin)
    exact_pin(A, reference_pin)
    output, binary = Path(output).absolute(), Path(binary).absolute()
    custody.read(binary, expected_binary_pin, 64 << 20)
    family = bind_reference(A, custody, modules, reference_path, reference_pin)
    complete_ref = complete_reference(A, custody, root, reference, reference_path, reference_pin)
    bind_profile_image(A, source, binary, expected_binary_pin)
    retained_profile_raw = custody.read(output / "complete-profile-readback.json", limit=REPORT_LIMIT_BYTES)
    A.need(retained_profile_raw == A.encode(modules["profile_readback"]),
           "complete saved repaired profile readback equals independent full stopped reread")
    raw = custody.read(output / "report.json", limit=REPORT_LIMIT_BYTES)
    report = A.decode(raw)
    A.need(report["schema"] == SCHEMA and report["status"] == PASS
           and report["primary_failure"] is None and report["retention_failures"] == []
           and report["actual_native_HIA"] is True and report["native_numeric_qualification"] is True
           and report["full_PyTorch_qualification"] is False and report["HIA_modified"] is True
           and A.same(report["input"], I) and A.same(report["client_admission"], client_admission)
           and A.same(report["complete_client_source"], source)
           and A.same(report["complete_reference_readback"], complete_ref)
           and A.same(report["binary"], dict(path=str(binary), **expected_binary_pin))
           and A.same(report["reference"], dict(path=str(Path(reference_path).absolute()), **reference_pin)),
           "whole client, private reference and explicit caller image identities")
    phases = {}
    for name, client, old in (("before",before,True),("after",after,False)):
        phases[name] = read_phase(A, custody, modules, loader, client, root, binary,
                                   expected_binary_pin, output / name, family, old)
    A.need(A.same(phases, report["phases"]) and A.same(report["retained_session_reports"],
           {n:phase["report"] for n,phase in phases.items()}), "all before/after original session readbacks equal")
    files = output_files(A, custody, output, excluding=("report.json",))
    A.need(A.same(files, report["complete_output_files_before_report"]), "every retained physical native output unchanged")
    custody.stable()
    return dict(schema="heptatorch.public-backward-retain-none.stopped-native.v1",
        status="PASS_COMPLETE_STOPPED_PUBLIC_BACKWARD28_46",
        report=dict(path=str(output / "report.json"), **A.identity(raw)), phases=phases,
        complete_client_source=source, complete_reference_readback=complete_ref, complete_files=files,
        actual_native_HIA=True, native_numeric_qualification=True, full_PyTorch_qualification=False,
        source_image_authority="complete repaired profile readback, both stopped cold builds and exact selected image verified")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("run","read"))
    p.add_argument("--repository", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--input-sha256", required=True)
    p.add_argument("--binary", required=True)
    p.add_argument("--binary-pin", required=True)
    p.add_argument("--reference", required=True)
    p.add_argument("--reference-pin", required=True)
    p.add_argument("--client-admission", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    root = Path(args.repository).absolute()
    core_raw = (root / CORE_INPUT["path"]).read_bytes()
    if dict(blob_sha=hashlib.sha1(b"blob "+str(len(core_raw)).encode()+b"\0"+core_raw).hexdigest(),
            bytes=len(core_raw),sha256=hashlib.sha256(core_raw).hexdigest()) != {
            k:CORE_INPUT[k] for k in ("blob_sha","bytes","sha256")}:
        raise ValueError("complete fixed original core contract")
    core_input = json.loads(core_raw)
    utility = core_input["utility"]
    body = (root / utility["path"]).read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest(),
               bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    if got != {k:utility[k] for k in got}:
        raise ValueError("complete fixed original utility")
    A = types.ModuleType("backward_native_original_utility")
    A.__file__ = str(root / utility["path"])
    exec(compile(body,A.__file__,"exec",dont_inherit=True),A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__, "actual original isolated native Python flags")
    custody = A.Custody()
    path = Path(args.input).absolute()
    A.need(path == root / PREFIX / "native-input.json", "actual fixed native input path")
    raw = custody.read(path,limit=1<<20)
    A.need(A.identity(raw)["sha256"] == args.input_sha256, "whole caller-bound native input hash")
    I = A.decode(raw)
    call = run_native if args.mode == "run" else read_native
    value = call(A,custody,I,root,Path(args.binary).absolute(),A.decode(args.binary_pin.encode()),
        Path(args.reference).absolute(),A.decode(args.reference_pin.encode()),Path(args.output).absolute(),
        A.decode(args.client_admission.encode()))
    print(json.dumps(dict(status=value["status"], report=value["report"]),sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
