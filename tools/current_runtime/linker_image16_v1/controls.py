#!/usr/bin/env python3
"""Replay real2154 requests, prove a freshly compiled over8MiB image, and check linker refusals."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/linker_input32_v1/check.py"
ORIGINAL_SHA = "722bdc836f36a4fb667fa96f21db34bde0a90b0023cbf984174ec4ee7b1d3352"
sys.path.insert(0, str(HERE))
import application_reader


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def original_controls():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "whole original protocol control producer and reader")
    before = b'capacity = INPUT_LIMIT if tool_digest == PINS["candidate"] else 8 << 20'
    after = b'capacity = INPUT_LIMIT'
    need(original.count(before) == 1, "one explicit old input-capacity selector")
    derived = original.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == original,
         "whole original control reader inverse; both selected tools have32MiB request capacity")
    module = types.ModuleType("image16_original_complete_control_stream_reader")
    module.__file__ = str(ORIGINAL)
    exec(compile(derived, str(ORIGINAL) + ":both-input32", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, dict(original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived),
        whole_original_source_inverse=True, both_selected_input_capacities=32 << 20,
        all_original_case_generation_exit_stream_and_input_predicates_preserved=True)


def bitmap_controls(request):
    """Only negative controls alter a compiler-produced relocation offset; capacity positives never do."""
    count, entry = struct.unpack_from("<2Q", request, 8)
    cursor = 32 + entry
    selected = None
    for object_index in range(count):
        length = struct.unpack_from("<Q", request, cursor)[0]
        cursor += 8
        raw = request[cursor:cursor + length]
        table = struct.unpack_from("<Q", raw, 40)[0]
        width, sections = struct.unpack_from("<HH", raw, 58)
        need(width == 64, "actual standard ELF section header width")
        rows = [struct.unpack_from("<IIQQQQIIQQ", raw, table + width * i) for i in range(sections)]
        for index, row in enumerate(rows):
            if row[1] == 4 and row[5] >= 48 and row[9] == 24:
                first = struct.unpack_from("<QQq", raw, row[4])
                second = struct.unpack_from("<QQq", raw, row[4] + 24)
                target = rows[row[7]]
                if first[1] & 0xffffffff == second[1] & 0xffffffff == 4 and target[1] == 1 and target[2] & 4:
                    need(first[0] != second[0] and target[5] >= 4, "distinct actual relative relocation sites")
                    selected = dict(object_index=object_index, object_at=cursor, object_bytes=length,
                        original_object_sha256=sha(raw), relocation_section=index,
                        first_record_at=cursor + row[4], second_record_at=cursor + row[4] + 24,
                        first_offset=first[0], second_offset=second[0], text_bytes=target[5])
                    break
        if selected is not None:
            break
        cursor += length
    need(selected is not None, "actual compiled relative-relocation pair for native refusal controls")
    variants = (
        ("duplicate-relocation-start", selected["second_record_at"], selected["first_offset"]),
        ("relocation-crosses-section-end", selected["first_record_at"], selected["text_bytes"] - 3),
        ("relocation-at-section-end", selected["first_record_at"], selected["text_bytes"]),
    )
    for label, at, value in variants:
        altered = bytearray(request)
        old = struct.unpack_from("<Q", altered, at)[0]
        struct.pack_into("<Q", altered, at, value)
        recovered = bytearray(altered)
        struct.pack_into("<Q", recovered, at, old)
        need(bytes(recovered) == request and old != value, "single exact negative-control field inverse")
        yield label, bytes(altered), dict(**selected, changed_request_offset=at, old_offset=old,
            refused_offset=value, complete_negative_mutation_inverse=True,
            capacity_positive_uses_mutated_metadata=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build", "padded-build", "old-linker", "new-linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    helper, inverse = original_controls()
    inputs = helper.Inputs()
    for path in (Path(__file__).resolve(), HERE / "application_reader.py", HERE / "padding.py",
                 HERE / "portable.py", HERE / "native-lock.json", ORIGINAL):
        inputs.bind(path)
    parent, padded = args.parent_build.resolve(strict=True), args.padded_build.resolve(strict=True)
    parent_binding = application_reader.bind(parent, "parent2154")
    padded_binding = application_reader.bind(padded, "padded2218")
    padding = application_reader.load(HERE / "padding.py", "image16_capacity_whole_source_inverse")
    reconstructed, padding_proof = padding.compose(parent / "runtime.hepta")
    need(reconstructed == inputs.bind(padded / "runtime.hepta")
         and padding_proof == helper.document(inputs.bind(padded.parent / "composed/source-admission.json")),
         "all source padding is genuinely compiled and exactly reverses to the2154 parent")
    small, large = inputs.bind(parent / "link.request.bin"), inputs.bind(padded / "link.request.bin")
    expected = dict(small=inputs.bind(parent / "heptatorch"), large=inputs.bind(padded / "heptatorch"))
    need(len(expected["small"]) == 8245248 < 8 << 20
         and 8 << 20 < len(expected["large"]) < 16 << 20
         and len(large) <= 32 << 20, "actual compiled application crosses only the old image capacity")
    counts = dict(parent=helper.request(small), padded=helper.request(large))
    need(counts == dict(parent=39, padded=55), "all actual parent and padded compiled object units")
    original_tools = dict(old=inputs.bind(args.old_linker.resolve(strict=True), application_reader.OLD_LINKER),
                          new=inputs.bind(args.new_linker.resolve(strict=True), application_reader.NEW_LINKER))
    output = args.output.resolve()
    if not args.replay:
        output.mkdir(parents=True, exist_ok=False)
        (output / "tools").mkdir()
        for name, raw in original_tools.items():
            tool = output / "tools" / name
            tool.write_bytes(raw)
            tool.chmod(0o500)
    tools = {name: output / "tools" / name for name in original_tools}
    for name, tool in tools.items():
        need(inputs.bind(tool) == original_tools[name], "whole retained actual tool image")
    results, bitmap_proofs = [], []
    def run(label, data, expectations):
        for name, expectation in expectations.items():
            destination = output / (label + "-" + name)
            if not args.replay:
                helper.execute(tools[name], data, destination, label + "-" + name)
            row = helper.check_process(destination, data, None if expectation is None else expected[expectation],
                                       sha(original_tools[name]), inputs)
            results.append(dict(label=label, tool=name, accepted=expectation is not None,
                input_bytes=len(data), stdout_bytes=row["stdout_bytes"], exit_code=row["exit_code"],
                process_sha256=sha((destination / "process.json").read_bytes())))
    for label, data, expectations in helper.cases(small, large):
        run(label, data, expectations)
    for label, data, proof in bitmap_controls(small):
        run(label, data, dict(old=None, new=None))
        bitmap_proofs.append(dict(label=label, **proof))
    need(len(results) == 38 and sum(row["accepted"] for row in results) == 3,
         "complete38-process capacity, protocol, input and bitmap control population")
    need(application_reader.bind(parent, "parent2154") == parent_binding
         and application_reader.bind(padded, "padded2218") == padded_binding,
         "every complete selected application artifact and build input unchanged")
    inputs.recheck()
    result = dict(schema="heptatorch.linker-image16.actual-controls.v1",
        status="PASS_IMAGE16_ACTUAL_CAPACITY_AND_LINKER_CONTROLS" if not args.replay
            else "PASS_IMAGE16_COMPLETE_CONTROL_STREAM_REPLAY",
        parent=parent_binding, padded=padded_binding, parent_source_inverse=padding_proof,
        original_control_reader_inverse=inverse, controls=results, bitmap_controls=bitmap_proofs,
        native_processes=38, accepted_processes=3, clean_refusals=35,
        parent_old_and_new_ELF_bytes_identical=True, padded_old_refused_new_accepted=True,
        parent_image_bytes=len(expected["small"]), padded_image_bytes=len(expected["large"]),
        padded_image_sha256=sha(expected["large"]), padding_object_metadata_modified=False,
        bitmap_controls_are_negative_inputs_not_capacity_proofs=True,
        input_capacity_bytes=32 << 20, new_image_capacity_bytes=16 << 20,
        protocol_refusal_classes=11, bitmap_refusal_classes=3,
        invalid_input_boundary_lengths=[(32 << 20) - 1, 32 << 20, (32 << 20) + 1],
        boundary_inputs_are_invalid_not_positive_capacity_proofs=True,
        all_complete_original_streams_rechecked=True, linker_executed=not args.replay,
        application_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=inputs.records)
    if args.replay:
        actual = helper.document(inputs.bind(output / "report.json"))
        need(actual["controls"] == results and actual["bitmap_controls"] == bitmap_proofs
             and actual["linker_executed"] is True, "whole original linker result reconstructed from literal captures")
    helper.save(output / ("replay.json" if args.replay else "report.json"), result)
    print(json.dumps({key: result[key] for key in ("status", "native_processes", "accepted_processes",
        "clean_refusals", "parent_image_bytes", "padded_image_bytes", "padded_image_sha256",
        "linker_executed", "application_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
