#!/usr/bin/env python3
"""Execute native count_nonzero and measure temporary reclamation against locked Torch."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PRODUCT_HELPER = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
EXTREMA_HELPER = "963aa8f99381cee8714a0dd84db3c71bc648644b85ce9b9cb1e3e18e7248d9b0"
LOGICAL_FIXTURES = "0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917"
NO_EDGES = (32, 40, 48, 56, 72, 80, 88, 176, 184, 248, 280, 288, 296, 312,
            360, 384, 392, 400, 408, 584, 592, 600, 608, 616, 624, 640, 648, 656, 664)
MASK = (1 << 64) - 1


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, expected=None):
    if expected:
        assert sha(path) == expected
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def command(w, token, axes):
    payload = w.Payload(struct.pack("<" + "q" * len(axes), *axes)) if axes else 0
    return (138, token, MASK if axes is None else len(axes), payload, 0, 2, 0, 0)


def fixture(torch, logical, dtype, recipe, requires):
    label, shape, view, category = recipe
    ty = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64,
          5: torch.float16, 6: torch.bfloat16}[dtype]
    fmt, pattern = logical.WORDS[dtype]
    pattern = pattern[:2] if category == "zeros" else pattern[4:] if category == "truth" else pattern
    if label == "zero-stride":
        pattern = (logical.WORDS[dtype][1][0], logical.WORDS[dtype][1][2])
    raw = struct.pack("<" + fmt * math.prod(shape), *(pattern[i % len(pattern)] for i in range(math.prod(shape))))
    root = torch.frombuffer(bytearray(raw), dtype=ty).clone().reshape(shape) if raw else torch.empty(shape, dtype=ty)
    root.requires_grad_(requires)
    x = torch.as_strided(root, *view) if view else root
    conversion = dtype in (5, 6) and view is not None
    factory_dtype, factory_raw = dtype, raw
    if conversion:
        pattern32 = (0, 0x80000000, 0x3f800000, 0xc0000000, 0x40400000,
                     0xc0800000, 0x3e800000, 0xbe800000, 0x7f800000, 0xff800000)
        if label == "zero-stride":
            pattern32 = (0, 0x3f800000)
        factory_raw = struct.pack("<" + "I" * math.prod(shape),
                                  *(pattern32[i % len(pattern32)] for i in range(math.prod(shape))))
        root32 = torch.frombuffer(bytearray(factory_raw), dtype=torch.float32).clone().reshape(shape)
        x = torch.as_strided(root32, *view).to(ty)
        raw = bytes(x.untyped_storage())
        factory_dtype = 0
    return x, raw, factory_dtype, factory_raw, conversion


def create_input(prod, logical, w, session, dtype, recipe, requires, factory_dtype, factory_raw, conversion):
    _, shape, view, _ = recipe
    base = prod.create(w, session, factory_dtype, shape, factory_raw, requires=int(requires))
    token = logical.view_token(w, session, base, view)
    handles = [token, base] if view else [base]
    if conversion:
        token = session.run([(108, token, dtype, 0, 0)])[0]["value"]
        handles.insert(0, token)
    return token, handles


def initialize(prod, w, session, decoder, life):
    warm = prod.create(w, session, 1, (), b"\x00")
    session.run([(41, warm)])
    baseline = life.counts(session.owner(), decoder)
    assert baseline["live_objects"][0] == baseline["valid_descriptors"] == 0
    return baseline


def run_cases(a, prod, extrema, logical, w, decoder, life, torch):
    session = w.Session(a.candidate, directory=a.output / "candidate")
    baseline = initialize(prod, w, session, decoder, life)
    rows = []
    for dtype, recipe in itertools.product(logical.WORDS, logical.families()):
        for requires in ((False, True) if dtype == 0 else (False,)):
            x, raw, factory_dtype, factory_raw, conversion = fixture(torch, logical, dtype, recipe, requires)
            for index, axes in enumerate(logical.dimensions(x.dim())):
                expected = torch.count_nonzero(x, dim=axes)
                assert expected.dtype == torch.int64 and not expected.requires_grad
                token, handles = create_input(prod, logical, w, session, dtype, recipe, requires,
                                              factory_dtype, factory_raw, conversion)
                before_meta = prod.meta(w, session, token)
                before_owner = session.owner()
                before_counts = life.counts(before_owner, decoder)
                node = decoder(before_owner["bytes"]).node(token)
                assert tuple(node[12:12 + node[0]]) == tuple(x.shape)
                assert tuple(node[16:16 + node[0]]) == tuple(x.stride())
                assert node[29] == x.storage_offset() * x.element_size()
                assert before_meta["requires_grad"] == int(requires)
                assert prod.physical(session, decoder, token, before_meta)[0] == raw
                output = session.run([command(w, token, axes)])[0]["value"]
                # Observe immediately after the reduction, before metadata or
                # readback commands could perform another collection.
                after_owner = session.owner()
                after_counts = life.counts(after_owner, decoder)
                life.assert_results(before_counts, after_counts, 1)
                result_meta, wanted = extrema.check_output(w, prod, decoder, session, output, expected, 2, [before_meta])
                result_node = decoder(after_owner["bytes"]).node(output)
                assert [result_node[o // 8] for o in NO_EDGES] == [0] * len(NO_EDGES)
                assert decoder(after_owner["bytes"]).node(token) == node
                assert prod.meta(w, session, token) == before_meta
                assert prod.physical(session, decoder, token, before_meta)[0] == raw
                assert bytes(x.untyped_storage()) == raw
                session.run([(41, handle) for handle in handles])
                released_inputs_owner = session.owner()
                released_inputs = life.counts(released_inputs_owner, decoder)
                life.assert_results(baseline, released_inputs, 1)
                assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == wanted
                assert prod.physical(session, decoder, output, result_meta)[0] == wanted
                session.run([(41, output)])
                released_output_owner = session.owner()
                released_output = life.counts(released_output_owner, decoder)
                life.assert_results(baseline, released_output, 0)
                row = {"dtype": dtype, "case": recipe[0], "axes": axes, "input_requires_grad": requires,
                       "input_is_leaf": x.is_leaf, "input_shape": tuple(x.shape), "input_strides": tuple(x.stride()),
                       "input_storage_offset": x.storage_offset(), "output_shape": tuple(expected.shape),
                       "output_strides": tuple(expected.stride()), "output_count": expected.numel(),
                       "input_sha256": hashlib.sha256(raw).hexdigest(), "output_sha256": hashlib.sha256(wanted).hexdigest(),
                       "input_construction": "F32_view_preserve_format_cast" if conversion else "direct_view" if recipe[2] else "dense_raw",
                       "counts_before": before_counts, "counts_immediately_after": after_counts,
                       "counts_after_input_release": released_inputs, "counts_after_result_release": released_output}
                if index == 0:
                    row["owner_snapshots"] = {label: life.save_owner(a.output / "owners", owner) for label, owner in (
                        ("before", before_owner), ("after", after_owner),
                        ("inputs_released", released_inputs_owner), ("result_released", released_output_owner))}
                rows.append(row)
    session.run([(53,)])
    session.finish()
    return rows


def controls(a, prod, extrema, logical, w, decoder, life, torch):
    session = w.Session(a.candidate, directory=a.output / "controls")
    baseline = initialize(prod, w, session, decoder, life)
    raw = struct.pack("<6Q", 0, 1 << 63, 0x7ff8000000000001, 0x7ff0000000000000, 1, 0)
    token = prod.create(w, session, 4, (2, 3), raw)
    rows = []

    def refuse(label, commands, status):
        before = session.owner()
        observed, records = w.parse(session.exchange(w.packet(commands)))
        after = session.owner()
        assert observed == status and records == [] and before == after
        counts = life.counts(before, decoder)
        assert life.counts(after, decoder) == counts
        rows.append({"label": label, "native_status": status, "counts": counts,
                     "before": life.save_owner(a.output / "control-owners", before),
                     "after": life.save_owner(a.output / "control-owners", after)})

    valid = list(command(w, token, None))
    mutations = ((4, 1, 7), (4, 2, 7), (5, 0, 7), (5, 1, 7), (5, MASK, 7),
                 (6, 1, 7), (7, 1, 7), (1, 0, 1), (1, 1, 1), (3, 96, 7))
    for index, value, status in mutations:
        bad = valid.copy(); bad[index] = value
        refuse(f"word{index}={value}", [tuple(bad)], status)
    for axes, status in (((2,), 2), ((-3,), 2), ((-(1 << 63),), 2), (((1 << 63) - 1,), 2),
                         ((0, 0), 7), ((0, -2), 7), ((1, -1), 7), ((0, 1, 0, 1, 0), 7)):
        try:
            torch.count_nonzero(torch.empty((2, 3)), dim=axes)
        except (IndexError, RuntimeError):
            pass
        else:
            raise AssertionError("Torch accepted invalid axis fixture")
        refuse("invalid_axes_" + repr(axes), [command(w, token, axes)], status)
    refuse("missing_axis_payload", [(138, token, 1, 4096, 0, 2, 0, 0)], 2)
    refuse("nonzero_payload_for_empty_tuple", [(138, token, 0, 96, 0, 2, 0, 0)], 7)
    refuse("successful_prefix_then_invalid_axis", [tuple(valid), command(w, token, (2,))], 2)
    scalar = prod.create(w, session, 2, (), struct.pack("<q", -7))
    for axes in ((1,), (-2,)):
        refuse("scalar_invalid_axis_" + repr(axes), [command(w, scalar, axes)], 2)
    session.run([(41, scalar)])
    refuse("released_tensor", [command(w, scalar, None)], 1)
    before_chain = life.counts(session.owner(), decoder)
    x = torch.frombuffer(bytearray(raw), dtype=torch.float64).clone().reshape(2, 3)
    first = torch.count_nonzero(x, dim=0)
    second = torch.count_nonzero(first, dim=())
    third = torch.count_nonzero(second, dim=-1)
    result = session.run([command(w, token, (0,)), command(w, w.reference(1), ()), command(w, w.reference(2), (-1,))])
    after_chain = life.counts(session.owner(), decoder)
    life.assert_results(before_chain, after_chain, 3)
    prior = [prod.meta(w, session, token)]
    for record, expected in zip(result, (first, second, third)):
        meta, _ = extrema.check_output(w, prod, decoder, session, record["value"], expected, 2, prior)
        prior.append(meta)
    session.run([(41, token)] + [(41, item["value"]) for item in result])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
    boundaries = []
    for dtype, width in ((0, 4), (1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
        data = bytes(2 * width)
        cfg = struct.pack("<8Q", 1, 1, 2, 0, 0, 0, 160, len(data))
        request = b"HTORCH03" + struct.pack("<3Q", 1, 160 + len(data), 0)
        request += struct.pack("<8Q", 97, dtype, 96, 0, 0, 0, 0, 0) + cfg + data
        before = session.owner()
        status, records = w.parse(session.exchange(request))
        ty = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
        try:
            reference = torch.zeros(2, dtype=ty, requires_grad=True)
            torch_accepts, torch_error = True, None
            counted = torch.count_nonzero(reference)
            assert not counted.requires_grad and counted.dtype == torch.int64
        except RuntimeError as error:
            torch_accepts, torch_error = False, str(error)
        if dtype == 0:
            assert status == 0
            session.run([(41, records[0]["value"])])
        else:
            assert status == 5 and records == [] and session.owner() == before
        life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
        boundaries.append({"dtype": dtype, "native_factory_opcode": 97, "native_factory_status": status,
                           "torch_requires_grad_input_accepted": torch_accepts, "torch_error": torch_error,
                           "count_nonzero_was_reached": False,
                           "gap": dtype in (4, 5, 6), "owner_rollback_on_refusal": status != 0})
    session.run([(53,)])
    session.finish()
    return {"state_preserving_refusals": len(rows), "refusals": rows,
            "same_frame_native_result_references": 3, "same_frame_counts_before": before_chain,
            "same_frame_counts_after": after_chain, "factory_gradient_boundaries": boundaries}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "runtime-source", "parent-source", "build-report", "install-report", "output"):
        p.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = p.parse_args()
    assert not sys.flags.optimize
    watched = {str(path): sha(path) for path in (Path(__file__), HERE / "lifecycle.py", HERE / "project.py")}
    image_sha = sha(a.candidate)
    prefix = a.repository / "tools/current_runtime"
    prod = load(prefix / "opt_in_integral_prod/qualify.py", "count_helpers", PRODUCT_HELPER)
    extrema = load(prefix / "opt_in_integral_extrema_axis/qualify.py", "count_output", EXTREMA_HELPER)
    logical = load(prefix / "verify_existing_logical/qualify.py", "count_fixtures", LOGICAL_FIXTURES)
    project = load(HERE / "project.py", "count_project")
    life = load(HERE / "lifecycle.py", "count_lifecycle")
    source = project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes())
    build_admission = logical.source_admission(a)
    a.output.mkdir(parents=True, exist_ok=False)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "count_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, extrema, logical, w, Memory, life, torch)
    guards = controls(a, prod, extrema, logical, w, Memory, life, torch)
    assert sha(a.candidate) == image_sha and logical.source_admission(a) == build_admission
    assert project.source_pin_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes()) == source
    assert all(sha(path) == expected for path, expected in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image_sha for r in receipts)
    report = {"status": "SCOPED_PASS", "candidate_sha256": image_sha, "source_admission": source,
              "build_admission": build_admission, "native_executed": True, "pytorch_executed": True,
              "oracle_checks": provenance, "canonical_credit": False, "new_native_commands": [138],
              "cases": len(rows), "controls": guards, "frames": sum(r["frames"] for r in receipts),
              "dtype_cases": {str(dtype): sum(row["dtype"] == dtype for row in rows) for dtype in logical.WORDS},
              "requires_grad_F32_cases": sum(row["input_requires_grad"] for row in rows),
              "empty_outputs": sum(row["output_count"] == 0 for row in rows),
              "all_intermediate_bool_descriptors_reclaimed": True, "actual_object_counts_measured_every_case": True,
              "detached_fresh_I64_outputs": True, "all_input_descriptor_words_unchanged": True,
              "half_direct_view_supported": False, "half_conversion_actual_layout_compared": True,
              "input_pins": watched,
              "transport_sha256": {name: {kind: sha(a.output / name / (kind + ".frames.bin"))
                                            for kind in ("requests", "responses")} for name in ("candidate", "controls")},
              "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
