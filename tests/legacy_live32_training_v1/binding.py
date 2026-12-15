#!/usr/bin/env python3
"""Bind the complete fixed 2269 cold build for unchanged Live32 replay."""
import hashlib
import json
from pathlib import Path
import re
import struct

import archive

HERE = Path(__file__).resolve().parent
SOURCE = "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"
IMAGE = "57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126"
IMAGE_BYTES = 8671232
ORIGINAL_READER = "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_READER_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
NEW_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
DERIVE_SHA = "7c8d5b5a59e251996381d0b52d67b60c6f603b0b261746819d579bd98c95c5d8"
COORDINATOR_SHA = "90470eed6e40acf302848a08b7de1e9d47e5f956f1947ff20c306caba89ce146"
TRAINING_COORDINATOR_SHA = "3aeeda4b490059ad9acd1e342171b0f03da2018710978e00b698ed975dbf46c7"
FAMILY_SHA = "95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e"
EDITS = (
    (b'report["units_planned"] == 36', b'report["units_planned"] == 41', 1),
    (b'"complete fresh declared-profile, 36-unit native build receipt"',
     b'"complete fresh declared-profile, 41-unit native build receipt"', 1),
    (b'range(34)', b'range(39)', 1),
    (b'len(report["processes"]) == 37', b'len(report["processes"]) == 42', 1),
    (b'struct.pack("<3Q", 36, 4, 0)', b'struct.pack("<3Q", 41, 4, 0)', 1),
    (b'units=36', b'units=41', 2),
    (OLD_LINKER.encode(), NEW_LINKER.encode(), 1),
)
OUTPUT = None
EXECUTED_FILES = {}
SOURCE_PROOF = None
SOURCE_INPUTS = {}


def configure(output, executed_files, proof, source_inputs):
    global OUTPUT, EXECUTED_FILES, SOURCE_PROOF, SOURCE_INPUTS
    OUTPUT = Path(output).absolute()
    EXECUTED_FILES = executed_files
    SOURCE_PROOF = proof
    SOURCE_INPUTS = source_inputs


def bind_declared(inputs, repository, values):
    for name, expected in values.items():
        if isinstance(expected, str):
            path, pin = name, dict(sha256=expected)
        else:
            path = expected.get("path", name)
            pin = {key: expected[key] for key in ("bytes", "sha256", "git_blob_sha1") if key in expected}
        archive.need("sha256" in pin, "complete declared input identity")
        path = Path(path)
        inputs.read(path if path.is_absolute() else repository / path, pin)


def preserve_derivations(inputs):
    archive.need(OUTPUT is not None and OUTPUT.is_dir(), "new actual runner output exists")
    for path, pin in SOURCE_INPUTS.items():
        inputs.read(path, pin)
    files = dict(EXECUTED_FILES)
    files["source-inverses.json"] = (json.dumps(SOURCE_PROOF, sort_keys=True, indent=2) + "\n").encode()
    for name, raw in files.items():
        path = OUTPUT / name
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(raw)
        archive.need(inputs.read(path, archive.identity(raw)) == raw,
                     "complete actual executed source/derivation bytes")


def cold_reader(repository, inputs):
    path = repository / ORIGINAL_READER
    original = inputs.read(path, dict(sha256=ORIGINAL_READER_SHA))
    derived = original
    for before, after, count in EDITS:
        archive.need(derived.count(before) == count, "exact cold-reader inventory/tool edit")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(EDITS):
        archive.need(inverse.count(after) == count, "exact cold-reader inverse count")
        inverse = inverse.replace(after, before)
    archive.need(inverse == original, "whole original cold-reader inverse")
    module = archive.load(path, derived, "live32_training2269_complete_cold_reader")
    proof = dict(original=archive.identity(original), derived=archive.identity(derived),
                 complete_original_reader_inverse=True,
                 edits=[dict(before=a.decode(), after=b.decode(), count=n) for a, b, n in EDITS],
                 functions=2269, units=41, compile_link_processes=42, artifacts=129,
                 all_original_stream_object_link_request_tool_and_inode_predicates_preserved=True,
                 previous_linker_sha256=OLD_LINKER, selected_linker_sha256=NEW_LINKER)
    return module, proof


def bind_current(repository, inputs, build):
    repository, build = Path(repository), Path(build)
    preserve_derivations(inputs)
    module, inverse = cold_reader(repository, inputs)
    proof = module.bind(build, 2269, "hiatosgdc")
    archive.need(proof["functions"] == 2269 and proof["units"] == 41
                 and len(proof["artifacts"]) == 129
                 and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE,
                 "complete selected 2269 source/image and 129 artifacts")
    inputs.read(build / "build.json", proof["build_report"])
    inputs.read(build / "manifest.json", proof["manifest"])
    for name, pin in proof["artifacts"].items():
        inputs.read(build / name, pin)
    binary = build / "heptatorch"
    archive.need(proof["artifacts"]["heptatorch"] == dict(bytes=IMAGE_BYTES, sha256=IMAGE)
                 and IMAGE_BYTES <= 16 << 20, "exact image with explicitly selected image16 capacity")
    native = inputs.json(build / "build.json")
    limits, admission = native["limits"], native["linker_image16_derivation"]
    archive.need(native["linker_sha256"] == NEW_LINKER and limits["image_bytes"] == 16777216
                 and limits["link_bytes"] == 33554432 and limits["stack_bytes"] == 8388608
                 and admission["selected_linker_sha256"] == NEW_LINKER
                 and admission["selected_image_bytes"] == 16777216
                 and admission["unchanged_input_bytes"] == 33554432
                 and admission["unchanged_stack_bytes"] == 8388608
                 and admission["complete_original_source_inverse"] is True
                 and admission["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"] is True,
                 "explicit image16 tool/profile with unchanged original build predicates")
    bind_declared(inputs, repository, native["inputs"])

    root = build.parent
    coordinator = inputs.json(root / "report.json")
    archive.need(coordinator["schema"] == "heptatorch.typed-owned-training-build.v1"
                 and coordinator["status"] == "PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY"
                 and coordinator["functions"] == 2269 and coordinator["units"] == 41
                 and coordinator["final_compile_link_processes"] == 42
                 and coordinator["final_source_stage"] == "combined"
                 and coordinator["native"] == dict(bytes=IMAGE_BYTES, sha256=IMAGE)
                 and Path(coordinator["native_path"]) == binary
                 and coordinator["all_reported_inputs_rechecked_after_final_build"] is True
                 and coordinator["all_declared_source_inverses_passed"] is True,
                 "complete actual selected owned-training coordinator receipt")
    bind_declared(inputs, repository, coordinator["inputs"])
    derive_path = repository / "tools/current_runtime/typed_owned_training_v1/derive.py"
    derive_raw = inputs.read(derive_path, dict(sha256=DERIVE_SHA))
    inputs.read(derive_path.with_name("build.py"), dict(sha256=COORDINATOR_SHA))
    inputs.read(repository / "tools/current_runtime/typed_training_v1/build.py",
                dict(sha256=TRAINING_COORDINATOR_SHA))
    derivation = archive.load(derive_path, derive_raw, "live32_training_coordinator_derivation")
    _, expected_derivation = derivation.derive()
    archive.need(coordinator["coordinator_derivation"] == expected_derivation,
                 "whole actual coordinator derivative equals its complete original inverse")
    for label, item in coordinator["sources"].items():
        source = inputs.read(Path(item["path"]), {k: item[k] for k in ("bytes", "sha256")})
        archive.need(len(re.findall(rb"^fn ", source, re.M)) == item["functions"],
                     "whole declared source function count: " + label)
    for label, item in coordinator["child_reports"].items():
        child = inputs.json(Path(item["path"]), {k: item[k] for k in ("bytes", "sha256")})
        for field in ("inputs", "input_files"):
            bind_declared(inputs, repository, child.get(field, {}))
    for process in coordinator["processes"]:
        folder = root / "processes" / process["stage"]
        archive.need(process["exit_code"] == 0 and process["timed_out"] is False
                     and process["stderr"]["bytes"] == 0, "successful actual constructor/build process")
        archive.need(inputs.json(folder / "process.json") == process, "whole stored coordinator process receipt")
        for stream in ("stdout", "stderr"):
            inputs.read(folder / (stream + ".bin"), process[stream])
    combined = inputs.json(root / "combined/source-admission.json")
    archive.need(combined["status"] == "PASS_BOTH_COMPLETE_BRANCH_INVERSES"
                 and combined["complete_parent_inverse"] is True
                 and combined["complete_view2262_inverse"] is True
                 and combined["complete_maximize2267_inverse"] is True
                 and combined["branches_regenerated_from_declared_inputs"] is True
                 and combined["source"] == proof["artifacts"]["runtime.hepta"],
                 "both complete owned-training source branch inverses")
    source = inputs.read(build / "runtime.hepta")
    bodies = {m[1].decode(): m[0] for m in re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M)}
    archive.need(archive.identity(bodies["ua_family"])["sha256"] == FAMILY_SHA,
                 "fixed family discriminator; no Owner bytes omitted")
    inverse.update(image16_build_derivation=admission,
                   coordinator_report=archive.identity(inputs.read(root / "report.json")),
                   declared_inputs_scope=coordinator["input_scope"],
                   all_transitive_constructor_inputs_discovered=False,
                   owner_function_count_only=2269,
                   numerical_or_owner_comparison_predicates_changed=False,
                   ancestor_qualification_transferred=False)
    return proof, inverse, binary, coordinator


def check_requests(history, original_report):
    """Check the entire unchanged population cannot select a typed family."""
    counts, frames, records = {}, 0, 0
    children = original_report["native_children_actual"]
    archive.need(len(children) == 32, "all original thirty-two children")
    for child in children:
        for frame in child["frames"]:
            raw = history.read(archive.ORIGINAL + "/" + frame["directory"] + "/request.bin",
                               dict(sha256=frame["request_sha256"]))
            archive.need(len(raw) >= 48 and raw[:8] == b"HTOWNR01"
                         and struct.unpack_from("<Q", raw, 8)[0] == len(raw) - 16
                         and raw[16:24] == b"HTORCH03", "complete historical transport and frame header")
            count, size, reserved = struct.unpack_from("<3Q", raw, 24)
            archive.need(count == frame["command_count"] and 1 <= count <= 16383
                         and size == len(raw) - 16 and reserved == 0
                         and count <= (len(raw) - 48) // 64,
                         "complete bounded original command array")
            for index in range(count):
                opcode = struct.unpack_from("<Q", raw, 48 + index * 64)[0]
                archive.need(opcode not in (168, 217, 218, 220, 221),
                             "original Live32 population must not select a typed family")
                counts[str(opcode)] = counts.get(str(opcode), 0) + 1
            frames += 1
            records += count
    archive.need(frames == 2132, "complete historical frame census")
    return dict(frames=frames, commands=records, opcodes=counts,
                typed_family_selecting_opcodes_absent=True, owner_family_offset=4088,
                whole_owner_bytes_still_compared=True, native_executed_by_scan=False)
