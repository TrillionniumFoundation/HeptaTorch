#!/usr/bin/env python3
"""Execute floating argmin/argmax139 against the locked Torch and measured owners."""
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
PINS = {
    "product": ("opt_in_integral_prod/qualify.py", "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"),
    "extrema": ("opt_in_integral_extrema_axis/qualify.py", "963aa8f99381cee8714a0dd84db3c71bc648644b85ce9b9cb1e3e18e7248d9b0"),
    "logical": ("verify_existing_logical/qualify.py", "0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917"),
    "count": ("opt_in_count_nonzero/qualify.py", "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"),
    "life": ("opt_in_count_nonzero/lifecycle.py", "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"),
    "axes": ("opt_in_integral_prod_axis/qualify.py", "09dfb6f6e3fd491a4837f422fa9c913d011b6adea9c7973a25cc8c19291c63f8"),
    "recovered": ("qualify_integral_axis_recovery.py", "e819027aadbe08b05587eb39750d9744c08b8194165b000ff5766c06c7268a31"),
}
DTYPES = (0, 4, 5, 6)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sha(path):
    return digest(Path(path).read_bytes())


def load(path, name, expected=None):
    if expected and sha(path) != expected:
        raise ValueError("floating arg helper digest mismatch: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dependencies(a):
    prefix = a.repository / "tools/current_runtime"
    result = {name: load(prefix / path, "floating_arg_" + name, expected)
              for name, (path, expected) in PINS.items()}
    result["project"] = load(HERE / "project.py", "floating_arg_project")
    return result


def source_admission(a, modules):
    return {"profile": "FLOATING_ARG139_SUCCESSOR_OF_EXACT848",
            "projection": modules["project"].source_pin_report(
                a.parent_source.read_bytes(), a.runtime_source.read_bytes()),
            "build": modules["logical"].source_admission(a)}


def command(token, dim, keep, mode):
    return (139, token, dim, int(keep), mode, 0, 0, 0)


def special_families(dtype):
    fmt, width, mantissa, infinity, one = {
        0: ("I", 32, 23, 0x7f800000, 0x3f800000),
        4: ("Q", 64, 52, 0x7ff0000000000000, 0x3ff0000000000000),
        5: ("H", 16, 10, 0x7c00, 0x3c00),
        6: ("H", 16, 7, 0x7f80, 0x3f80),
    }[dtype]
    sign = 1 << (width - 1)
    quiet = infinity | (1 << (mantissa - 1)) | 1
    signaling = infinity | 1
    two = one + (1 << mantissa)
    normal = 1 << mantissa
    patterns = [
        ("first-nan-middle", (one, sign | two, quiet, infinity, sign | signaling, sign | infinity)),
        ("first-nan-negative-signaling", (sign | signaling, one, quiet, sign | quiet)),
        ("all-nan-payloads", (sign | quiet, signaling, quiet + 1, sign | signaling)),
        ("duplicate-finite-extrema", (two, sign | two, sign | two, two, one, one)),
        ("positive-zero-first-tie", (0, sign, 0, sign)),
        ("negative-zero-first-tie", (sign, 0, sign, 0)),
        ("infinity-ties", (infinity, sign | infinity, infinity, sign | infinity)),
        ("finite-extremes", (infinity - 1, sign | (infinity - 1), one, sign | one)),
        ("subnormal-order", (sign | 1, 0, 1, sign | 2, 2)),
        ("normal-subnormal-boundary", (normal, normal - 1, sign | normal, sign | (normal - 1))),
    ]
    for label, words in patterns:
        yield {"label": label, "shape": (len(words),), "words": words, "format": fmt}
    for label, shape, words in (
        ("rank2-nan-and-ties", (3, 4), (one, quiet, one, sign | one, sign | signaling, two, two, sign | two)),
        ("rank3-finite-and-nan", (2, 3, 4), (sign | two, two, two, sign | two, signaling, quiet, 0, sign)),
        ("rank4-extreme-ties", (2, 2, 2, 2), (sign | infinity, infinity, sign | infinity, infinity)),
    ):
        yield {"label": label, "shape": shape, "words": words, "format": fmt}


def fixtures(torch, modules, dtype, requires):
    ty = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
    for recipe in modules["logical"].families():
        x, raw, factory_dtype, factory_raw, conversion = modules["count"].fixture(
            torch, modules["logical"], dtype, recipe, requires)
        yield recipe, x, raw, factory_dtype, factory_raw, conversion
    for family in special_families(dtype):
        size = math.prod(family["shape"])
        values = [family["words"][index % len(family["words"])] for index in range(size)]
        raw = struct.pack("<" + family["format"] * size, *values)
        x = torch.frombuffer(bytearray(raw), dtype=ty).clone().reshape(family["shape"])
        x.requires_grad_(requires)
        recipe = (family["label"], family["shape"], None, "explicit-special-words")
        yield recipe, x, raw, dtype, raw, False


def run_cases(a, m, w, decoder, torch):
    prod, extrema, logical, count, life = (m[name] for name in ("product", "extrema", "logical", "count", "life"))
    session = w.Session(a.candidate, directory=a.output / "candidate")
    baseline = count.initialize(prod, w, session, decoder, life)
    rows = []
    for dtype in DTYPES:
        for requires in ((False, True) if dtype == 0 else (False,)):
            for family, (recipe, x, raw, factory_dtype, factory_raw, conversion) in enumerate(fixtures(torch, m, dtype, requires)):
                dimensions = range(-max(1, x.dim()), max(1, x.dim()))
                for sample, (dim, keep, mode) in enumerate(itertools.product(dimensions, (False, True), (0, 1))):
                    expected, refusal = None, None
                    try:
                        expected = (torch.argmin if mode == 0 else torch.argmax)(x, dim=dim, keepdim=keep)
                    except (IndexError, RuntimeError) as error:
                        assert x.dim() > 0 and x.shape[dim] == 0
                        refusal = {"exception": type(error).__name__, "message": str(error)}
                    token, handles = count.create_input(prod, logical, w, session, dtype, recipe, requires,
                                                        factory_dtype, factory_raw, conversion)
                    metadata = prod.meta(w, session, token)
                    before = session.owner()
                    before_counts = life.counts(before, decoder)
                    node = decoder(before["bytes"]).node(token)
                    assert tuple(node[12:12 + node[0]]) == tuple(x.shape)
                    assert tuple(node[16:16 + node[0]]) == tuple(x.stride())
                    assert node[29] == x.storage_offset() * x.element_size()
                    assert metadata["requires_grad"] == int(requires)
                    assert prod.physical(session, decoder, token, metadata)[0] == raw
                    layout = {"requested_view": recipe[2], "actual_shape": tuple(x.shape),
                              "actual_strides": tuple(x.stride()), "actual_storage_offset": x.storage_offset(),
                              "native_byte_offset": node[29],
                              "construction": "F32_view_preserve_format_cast" if conversion else "direct_view" if recipe[2] else "dense_raw"}
                    if conversion:
                        prior_node = decoder(before["bytes"]).node(handles[1])
                        layout["native_before_conversion"] = {"shape": prior_node[12:12 + prior_node[0]],
                                                               "strides": prior_node[16:16 + prior_node[0]],
                                                               "byte_offset": prior_node[29]}
                        layout["layout_materialized_by_conversion"] = (
                            tuple(x.stride()) != tuple(recipe[2][1]) or x.storage_offset() != recipe[2][2])
                    row = {"dtype": dtype, "family": family, "case": recipe[0], "input_requires_grad": requires,
                           "dim": dim, "keepdim": keep, "mode": mode, "input_sha256": digest(raw),
                           "layout": layout, "counts_before": before_counts}
                    request = command(token, dim, keep, mode)
                    if refusal is not None:
                        status, records = w.parse(session.exchange(w.packet([request])))
                        after = session.owner()
                        assert status == 7 and records == [] and before == after
                        assert life.counts(after, decoder) == before_counts
                        row.update(status="EXPECTED_EMPTY_AXIS_REFUSAL", native_status=7,
                                   torch_refusal=refusal, complete_owner_unchanged=True)
                    else:
                        assert expected.dtype == torch.int64 and not expected.requires_grad
                        output = session.run([request])[0]["value"]
                        after = session.owner()
                        after_counts = life.counts(after, decoder)
                        life.assert_results(before_counts, after_counts, 1)
                        assert output not in handles
                        result_meta, wanted = extrema.check_output(w, prod, decoder, session, output, expected, 2, [metadata])
                        result_node = decoder(after["bytes"]).node(output)
                        assert [result_node[offset // 8] for offset in count.NO_EDGES] == [0] * len(count.NO_EDGES)
                        row.update(status="MATCH", output_shape=tuple(expected.shape), output_strides=tuple(expected.stride()),
                                   output_count=expected.numel(), output_sha256=digest(wanted),
                                   counts_immediately_after=after_counts)
                    assert decoder(after["bytes"]).node(token) == node
                    assert prod.meta(w, session, token) == metadata
                    assert prod.physical(session, decoder, token, metadata)[0] == raw
                    assert bytes(x.untyped_storage()) == raw
                    session.run([(41, handle) for handle in handles])
                    released_inputs = session.owner()
                    released_input_counts = life.counts(released_inputs, decoder)
                    life.assert_results(baseline, released_input_counts, int(expected is not None))
                    if expected is not None:
                        assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == wanted
                        assert prod.physical(session, decoder, output, result_meta)[0] == wanted
                        session.run([(41, output)])
                    released_results = session.owner()
                    released_result_counts = life.counts(released_results, decoder)
                    life.assert_results(baseline, released_result_counts, 0)
                    row.update(counts_after_input_release=released_input_counts,
                               counts_after_result_release=released_result_counts)
                    if sample == 0:
                        row["owner_snapshots"] = {label: life.save_owner(a.output / "owners", owner) for label, owner in (
                            ("before", before), ("after", after), ("inputs_released", released_inputs),
                            ("results_released", released_results))}
                    rows.append(row)
    session.run([(53,)])
    session.finish()
    return rows


def controls(a, m, w, decoder, torch):
    prod, extrema, logical, count, life = (m[name] for name in ("product", "extrema", "logical", "count", "life"))
    session = w.Session(a.candidate, directory=a.output / "controls")
    baseline = count.initialize(prod, w, session, decoder, life)
    values = (1.0, -2.0, 3.0, 4.0, -5.0, 6.0)
    token = session.run([w.tensor((2, 3), values, 1)])[0]["value"]
    rows = []

    def refuse(label, requests, status):
        before = session.owner()
        observed, records = w.parse(session.exchange(w.packet(requests)))
        after = session.owner()
        assert observed == status and records == [] and after == before, (label, observed, status)
        assert life.counts(before, decoder) == life.counts(after, decoder)
        rows.append({"label": label, "native_status": status, "complete_owner_unchanged": True,
                     "counts": life.counts(before, decoder),
                     "before": life.save_owner(a.output / "control-owners", before),
                     "after": life.save_owner(a.output / "control-owners", after)})

    for dim in (2, -3, -(1 << 63), (1 << 63) - 1):
        refuse("invalid_axis_" + str(dim), [command(token, dim, False, 0)], 7)
    for keep in (2, (1 << 64) - 1):
        refuse("invalid_keep_" + str(keep), [command(token, -1, keep, 0)], 7)
    for mode in (2, 7, 8, (1 << 64) - 1):
        refuse("invalid_public_mode_" + str(mode), [command(token, -1, False, mode)], 7)
    for word in (5, 6, 7):
        invalid = list(command(token, -1, False, 0)); invalid[word] = 1
        refuse("reserved_word_" + str(word), [tuple(invalid)], 7)
    scalar = session.run([w.tensor((), (1.0,))])[0]["value"]
    for dim in (1, -2):
        refuse("scalar_invalid_axis_" + str(dim), [command(scalar, dim, False, 1)], 7)
    session.run([(41, scalar)])
    for bad in (0, 1, scalar):
        refuse("invalid_token_" + str(bad), [command(bad, 0, False, 1)], 1)
    for dtype, raw in ((1, b"\x01\x00"), (2, struct.pack("<2q", -7, 9))):
        integer = prod.create(w, session, dtype, (2,), raw)
        for mode in (0, 1):
            refuse("new139_refuses_integral_" + str((dtype, mode)), [command(integer, 0, False, mode)], 7)
        session.run([(41, integer)])
    for dtype, width in ((0, 4), (4, 8), (5, 2), (6, 2)):
        floating = prod.create(w, session, dtype, (2,), bytes(2 * width))
        for mode in (0, 1):
            refuse("old132_still_refuses_float_" + str((dtype, mode)), [(132, floating, 0, 0, mode, 0, 0, 0)], 7)
        if dtype in (5, 6):
            config = struct.pack("<10Q", 1, 2, 0, 0, 0, 1, 0, 0, 0, 0)
            refuse("half_direct111_boundary_" + str(dtype), [(111, floating, w.Payload(config), 80)], 7)
        session.run([(41, floating)])
    refuse("successful139_prefix_then_invalid_axis",
           [command(token, 0, True, 0), command(token, 2, False, 1)], 7)
    refuse("mixed_success_prefix_then_139_I64_refusal",
           [command(token, 0, True, 0), (132, w.reference(1), -1, 0, 1),
            command(w.reference(2), 0, False, 0)], 7)
    for opcode, bad, reserved in itertools.product((134, 135, 137), (0, 1, token), (0, 1)):
        refuse("unknown_" + str((opcode, bad, reserved)), [(opcode, bad, 0, 0, 0, 0, 0, reserved)], 4)
    root = torch.tensor(values, dtype=torch.float32, requires_grad=True).reshape(2, 3)
    first = torch.argmax(root, dim=0, keepdim=True)
    second = torch.argmin(first, dim=-1)
    third = torch.cumsum(second, dim=0)
    fourth = torch.count_nonzero(third)
    before_chain = life.counts(session.owner(), decoder)
    records = session.run([command(token, 0, True, 1), (132, w.reference(1), -1, 0, 0),
                           (136, w.reference(2), 0, 0), count.command(w, w.reference(3), None),
                           (98, w.reference(4), 0, fourth.numel())])
    after_chain = life.counts(session.owner(), decoder)
    life.assert_results(before_chain, after_chain, 4)
    assert records[4]["payload"] == bytes(fourth.untyped_storage())
    prior = [prod.meta(w, session, token)]
    for record, expected in zip(records[:4], (first, second, third, fourth)):
        metadata, wanted = extrema.check_output(w, prod, decoder, session, record["value"], expected, 2, prior)
        prior.append(metadata)
    session.run([(41, token)] + [(41, record["value"]) for record in records[:3]])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 1)
    assert prod.physical(session, decoder, records[3]["value"], prior[-1])[0] == wanted
    session.run([(41, records[3]["value"])])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
    same_frame = session.run([w.tensor((2, 3), values, 1), command(w.reference(1), -1, False, 0)])
    x = torch.tensor(values, dtype=torch.float32).reshape(2, 3)
    extrema.check_output(w, prod, decoder, session, same_frame[1]["value"], torch.argmin(x, dim=-1),
                         2, [prod.meta(w, session, same_frame[0]["value"])])
    session.run([(41, record["value"]) for record in same_frame])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
    boundaries = []
    for dtype, width in ((0, 4), (4, 8), (5, 2), (6, 2)):
        data = bytes(2 * width)
        cfg = struct.pack("<8Q", 1, 1, 2, 0, 0, 0, 160, len(data))
        request = b"HTORCH03" + struct.pack("<3Q", 1, 160 + len(data), 0)
        request += struct.pack("<8Q", 97, dtype, 96, 0, 0, 0, 0, 0) + cfg + data
        before = session.owner()
        status, result = w.parse(session.exchange(request))
        ty = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
        reference = torch.zeros(2, dtype=ty, requires_grad=True)
        assert not torch.argmax(reference).requires_grad
        if dtype == 0:
            assert status == 0
            session.run([(41, result[0]["value"])])
        else:
            assert status == 5 and result == [] and session.owner() == before
        life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
        boundaries.append({"dtype": dtype, "native_factory_opcode": 97, "native_factory_status": status,
                           "torch_requires_grad_input_accepted": True, "floating_arg_reached": False,
                           "remaining_factory_gap": dtype != 0})
    session.run([(53,)])
    session.finish()
    return {"state_preserving_refusals": len(rows), "refusals": rows,
            "unknown_commands_134_135_137": 18, "legacy132_float_refusals": 8,
            "half_direct111_refusals": 2, "same_frame_result_reference_outputs": 4,
            "same_frame_floating_creation_to139": True,
            "chain_counts_before": before_chain, "chain_counts_after": after_chain,
            "mixed_successful_prefix_full_rollback": True, "factory_gradient_boundaries": boundaries}


def arguments(description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    for name in ("repository", "candidate", "runtime-source", "parent-source", "build-report", "install-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    return parser


def runtime(a, m):
    prod = m["product"]
    wire = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "floating_arg_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    return wire, Memory


def main():
    a = arguments().parse_args()
    assert __debug__ and not sys.flags.optimize
    modules = dependencies(a)
    source = source_admission(a, modules)
    image = sha(a.candidate)
    watched = {str(HERE / name): sha(HERE / name) for name in ("qualify.py", "source-contract.json", "project.py")}
    a.output.mkdir(parents=True, exist_ok=False)
    wire, decoder = runtime(a, modules)
    _, provenance = modules["product"].observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, modules, wire, decoder, torch)
    guards = controls(a, modules, wire, decoder, torch)
    assert sha(a.candidate) == image and source_admission(a, modules) == source
    assert all(sha(path) == expected for path, expected in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image for r in receipts)
    report = {"status": "SCOPED_PASS", "profile": "FLOATING_ARG139_SUCCESSOR_OF_EXACT848",
              "candidate_sha256": image, "source_admission": source, "native_executed": True,
              "pytorch_executed": True, "oracle_checks": provenance, "canonical_credit": False,
              "cases": len(rows), "matched_outputs": sum(row["status"] == "MATCH" for row in rows),
              "empty_axis_refusals": sum(row["status"] == "EXPECTED_EMPTY_AXIS_REFUSAL" for row in rows),
              "empty_outputs": sum(row.get("output_count") == 0 for row in rows),
              "dtype_cases": {str(dtype): sum(row["dtype"] == dtype for row in rows) for dtype in DTYPES},
              "requires_grad_F32_cases": sum(row["input_requires_grad"] for row in rows),
              "first_nan_first_equal_and_signed_zero_ties_compared_to_locked_torch": True,
              "all_input_descriptor_words_and_physical_storage_unchanged": True,
              "all_actual_live_counts_measured_every_case": True, "fresh_detached_I64_outputs": True,
              "outputs_survive_input_release": True, "all_results_reclaimed": True,
              "half_direct_view_support_added": False, "half_conversion_actual_layout_compared": True,
              "controls": guards, "frames": sum(r["frames"] for r in receipts), "input_pins": watched,
              "transport_sha256": {name: {kind: sha(a.output / name / (kind + ".frames.bin"))
                                        for kind in ("requests", "responses")} for name in ("candidate", "controls")},
              "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("rows", "controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
