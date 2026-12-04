#!/usr/bin/env python3
"""Qualify existing commands118/119 across six dtypes without adding native code."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
PRODUCT_HELPER = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
EXTREMA_HELPER = "963aa8f99381cee8714a0dd84db3c71bc648644b85ce9b9cb1e3e18e7248d9b0"
WORDS = {
    0: ("I", (0, 0x80000000, 1, 0x80000001, 0x7f800000, 0xff800000, 0x7fc01234, 0xffa00001, 0x3f800000, 0xbf800000)),
    1: ("B", (0, 0, 1, 1, 1, 1, 1, 1, 1, 1)),
    2: ("Q", (0, 0, 1, (1 << 64) - 1, 1 << 63, (1 << 63) - 1, 1 << 32, 1 << 63, 7, 9)),
    4: ("Q", (0, 1 << 63, 1, (1 << 63) + 1, 0x7ff0000000000000, 0xfff0000000000000, 0x7ff8123456789abc, 0xfff0000000000001, 0x3ff0000000000000, 0xbff0000000000000)),
    5: ("H", (0, 0x8000, 1, 0x8001, 0x7c00, 0xfc00, 0x7e55, 0xfc01, 0x3c00, 0xbc00)),
    6: ("H", (0, 0x8000, 1, 0x8001, 0x7f80, 0xff80, 0x7fc5, 0xff81, 0x3f80, 0xbf80)),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, expected):
    assert sha(path) == expected
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_admission(a):
    source = a.runtime_source.read_bytes()
    contract = json.loads((HERE / "source-contract.json").read_text())
    for name, expected in contract["functions"].items():
        matches = list(re.finditer(rb"^fn " + name.encode() + rb"\(", source, re.M))
        assert len(matches) == 1
        start = matches[0].start()
        body = source[start:source.index(b"\nend\n", start) + 5]
        assert hashlib.sha256(body).hexdigest() == expected, name
    build = json.loads(a.build_report.read_text())
    assert build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
    assert build["source_sha256"] == sha(a.runtime_source) and build["native_sha256"] == sha(a.candidate)
    assert build["compiler_sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
    assert build["linker_sha256"] == "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
    assert len(build["processes"]) == len(build["units"]) + 1
    assert all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"] for p in build["processes"])
    return {"source_sha256": sha(a.runtime_source), "build_report_sha256": sha(a.build_report),
            "source_contract_sha256": sha(HERE / "source-contract.json"), "functions": contract["functions"],
            "existing_functions_unchanged": True, "new_native_commands": []}


def families():
    for shape in ((), (0,), (9,), (2, 3), (2, 0, 3), (2, 3, 4), (2, 3, 0, 4), (2, 3, 4, 2)):
        yield "dense", shape, None, "mixed"
    yield "scalar-truth", (), None, "truth"
    yield "signed-zeros-only", (2, 2), None, "zeros"
    yield "all-nonzero-specials", (2, 3), None, "truth"
    for label, backing, shape, strides, offset in (
        ("transpose", (3, 4), (4, 3), (1, 4), 0),
        ("positive-offset", (3, 4), (3, 2), (4, 1), 1),
        ("overlap", (8,), (3, 3), (1, 1), 2),
        ("zero-stride", (2,), (3, 2, 4), (0, 1, 0), 0),
        ("empty-first-axis", (10,), (0, 3), (20, 2), 3),
        ("empty-last-axis", (10,), (3, 0), (2, 20), 3),
        ("permuted-rank4", (2, 3, 4, 5), (5, 3, 2, 4), (1, 20, 60, 5), 0),
    ):
        yield label, backing, (shape, strides, offset), "mixed"


def dimensions(rank):
    result = [None, ()] + [(dim,) for dim in range(-max(1, rank), max(1, rank))]
    if rank > 1:
        result += [tuple(range(rank)), tuple(range(-1, -rank - 1, -1))]
    if rank > 2:
        result += [(0, rank - 1)]
    return result


def command(w, opcode, token, axes, keep):
    payload = w.Payload(struct.pack("<" + "q" * len(axes), *axes)) if axes else 0
    return (opcode, token, (1 << 64) - 1 if axes is None else len(axes), payload, int(keep), 1, 0, 0)


def view_token(w, session, token, view):
    if view is None:
        return token
    shape, strides, offset = view
    config = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                         *strides, *([0] * (4 - len(shape))), offset)
    # Public111 supports direct Bool/I64/F32/F64 views on this candidate.
    # Half inputs use F32 views followed by preserve-format conversion below.
    return session.run([(111, token, w.Payload(config), 80)])[0]["value"]


def run_cases(a, prod, extrema, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "candidate")
    rows = []
    dtypes = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}
    for dtype, (label, shape, view, category) in itertools.product(WORDS, families()):
        fmt, pattern = WORDS[dtype]
        pattern = pattern[:2] if category == "zeros" else pattern[4:] if category == "truth" else pattern
        if label == "zero-stride":
            pattern = (WORDS[dtype][1][0], WORDS[dtype][1][2])
        values = tuple(pattern[i % len(pattern)] for i in range(math.prod(shape)))
        raw = struct.pack("<" + fmt * len(values), *values)
        root = torch.frombuffer(bytearray(raw), dtype=dtypes[dtype]).clone().reshape(shape) if raw else torch.empty(shape, dtype=dtypes[dtype])
        x = torch.as_strided(root, *view) if view else root
        conversion = dtype in (5, 6) and view is not None
        factory_dtype, factory_raw = dtype, raw
        if conversion:
            # Public111 rejects a direct Half view. Public108 supplies the
            # supported native route. It preserves dense permutations but
            # densifies overlap/holes/zero strides exactly as Torch does.
            pattern32 = (0, 0x80000000, 0x3f800000, 0xc0000000, 0x40400000,
                         0xc0800000, 0x3e800000, 0xbe800000, 0x7f800000, 0xff800000)
            if label == "zero-stride":
                pattern32 = (0, 0x3f800000)
            factory_raw = struct.pack("<" + "I" * math.prod(shape),
                                      *(pattern32[i % len(pattern32)] for i in range(math.prod(shape))))
            root32 = torch.frombuffer(bytearray(factory_raw), dtype=torch.float32).clone().reshape(shape)
            x = torch.as_strided(root32, *view).to(dtypes[dtype])
            raw = bytes(x.untyped_storage())
            factory_dtype = 0
        for axes, keep, opcode in itertools.product(dimensions(x.dim()), (False, True), (118, 119)):
            expected = (torch.any if opcode == 118 else torch.all)(x, dim=axes, keepdim=keep)
            base = prod.create(w, session, factory_dtype, shape, factory_raw)
            token = view_token(w, session, base, view)
            handles = [token, base] if view else [base]
            if conversion:
                token = session.run([(108, token, dtype, 0, 0)])[0]["value"]
                handles.insert(0, token)
            before = prod.meta(w, session, token)
            original_node = prod.physical(session, decoder, token, before)[1]
            output = session.run([command(w, opcode, token, axes, keep)])[0]["value"]
            output_meta, wanted = extrema.check_output(w, prod, decoder, session, output, expected, 1, [before])
            assert prod.meta(w, session, token) == before
            after_raw, after_node = prod.physical(session, decoder, token, before)
            assert after_raw == raw and after_node == original_node
            actual_shape = tuple(original_node[12:12 + original_node[0]])
            actual_strides = tuple(original_node[16:16 + original_node[0]])
            assert actual_shape == tuple(x.shape) and actual_strides == tuple(x.stride())
            assert original_node[29] == x.storage_offset() * x.element_size()
            session.run([(41, handle) for handle in handles])
            assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == wanted
            assert prod.physical(session, decoder, output, output_meta)[0] == wanted
            session.run([(41, output)])
            rows.append({"dtype": dtype, "case": label, "shape": tuple(x.shape), "strides": tuple(x.stride()),
                         "offset": x.storage_offset(), "axes": axes, "keepdim": keep, "opcode": opcode,
                         "input_sha256": hashlib.sha256(raw).hexdigest(), "output_sha256": hashlib.sha256(wanted).hexdigest(),
                         "output_shape": tuple(expected.shape), "output_stride": tuple(expected.stride()),
                         "output_count": expected.numel(), "is_view": view is not None and not conversion,
                         "layout_recipe": view is not None,
                         "input_construction": "F32_view_preserve_format_cast" if conversion else "direct_view" if view else "dense_raw",
                         "native_shape": actual_shape, "native_strides": actual_strides,
                         "native_byte_offset": original_node[29]})
    session.finish()
    return rows


def controls(a, prod, extrema, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "controls")
    bits = (0, 1 << 63, 0x7ff8000000000001, 0x7ff0000000000000, 0xfff0000000000000, 1)
    raw = struct.pack("<6Q", *bits)
    token = prod.create(w, session, 4, (2, 3), raw)
    refused = 0
    for opcode in (118, 119):
        valid = list(command(w, opcode, token, None, False))
        for index, value, status in ((4, 2, 7), (5, 0, 7), (6, 1, 7), (7, 1, 7), (1, 0, 1), (1, 1, 1)):
            bad = valid.copy(); bad[index] = value
            session.error([tuple(bad)], status); refused += 1
        for axes, status in (((2,), 2), ((-3,), 2), ((0, -2), 7), ((0, 1, 0, 1, 0), 7)):
            session.error([command(w, opcode, token, axes, False)], status); refused += 1
        session.error([(opcode, token, 1, 4096, 0, 1, 0, 0)], 2); refused += 1
        session.error([tuple(valid), command(w, opcode, token, (2,), False)], 2); refused += 1
    x = torch.frombuffer(bytearray(raw), dtype=torch.float64).clone().reshape(2, 3)
    first = torch.all(x, dim=0, keepdim=True)
    second = torch.any(first, dim=-1)
    third = torch.all(second)
    mixed = session.run([command(w, 119, token, (0,), True), command(w, 118, w.reference(1), (-1,), False),
                         command(w, 119, w.reference(2), None, False), (98, w.reference(3), 0, third.numel())])
    assert mixed[3]["payload"] == bytes(third.untyped_storage())
    prior = [prod.meta(w, session, token)]
    for record, expected in zip(mixed[:3], (first, second, third)):
        meta, wanted = extrema.check_output(w, prod, decoder, session, record["value"], expected, 1, prior)
        prior.append(meta)
    session.run([(41, token)] + [(41, row["value"]) for row in mixed[:2]])
    assert prod.physical(session, decoder, mixed[2]["value"], prior[-1])[0] == wanted
    session.run([(41, mixed[2]["value"])])
    for opcode in (118, 119):
        session.error([command(w, opcode, token, None, False)], 1); refused += 1
    session.finish()
    return {"state_preserving_refusals": refused, "same_frame_native_result_references": 3,
            "successful_prefix_invalid_suffix_rollback": True, "post_rollback_recovery": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "runtime-source", "build-report", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    qualifier_sha = sha(__file__)
    image_sha = sha(a.candidate)
    source = source_admission(a)
    a.output.mkdir(parents=True, exist_ok=False)
    prefix = a.repository / "tools/current_runtime"
    prod = load(prefix / "opt_in_integral_prod/qualify.py", "logical_existing_helpers", PRODUCT_HELPER)
    extrema = load(prefix / "opt_in_integral_extrema_axis/qualify.py", "logical_existing_storage", EXTREMA_HELPER)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "logical_existing_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, extrema, w, Memory, torch)
    guards = controls(a, prod, extrema, w, Memory, torch)
    assert sha(a.candidate) == image_sha and source_admission(a) == source
    assert sha(__file__) == qualifier_sha
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image_sha for r in receipts)
    report = {"status": "SCOPED_PASS", "candidate_sha256": image_sha, "source_admission": source,
              "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance,
              "canonical_credit": False, "reused_native_commands": [118, 119], "new_native_commands": [],
              "cases": len(rows), "controls": guards, "families_per_dtype": len(list(families())),
              "dtype_cases": {str(dtype): sum(row["dtype"] == dtype for row in rows) for dtype in WORDS},
              "empty_outputs": sum(row["output_count"] == 0 for row in rows), "view_cases": sum(row["is_view"] for row in rows),
              "layout_recipe_cases": sum(row["layout_recipe"] for row in rows),
              "half_layout_boundary": "Public111 refuses direct Half views; public108 preserves dense permutations and densifies overlap, holes and zero strides. Actual post-conversion layouts are compared with Torch and recorded.",
              "physical_storage_compared": True, "all_input_descriptor_words_unchanged": True,
              "fresh_storage_and_version": True, "outputs_survive_input_release": True,
              "frames": sum(r["frames"] for r in receipts), "qualifier_sha256": qualifier_sha,
              "requests_sha256": sha(a.output / "candidate/requests.frames.bin"),
              "responses_sha256": sha(a.output / "candidate/responses.frames.bin"),
              "control_requests_sha256": sha(a.output / "controls/requests.frames.bin"),
              "control_responses_sha256": sha(a.output / "controls/responses.frames.bin"), "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
