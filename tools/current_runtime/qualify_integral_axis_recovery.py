#!/usr/bin/env python3
"""Fresh native arg/scan qualification after source reconstruction."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PRODUCT = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
AXES = "09dfb6f6e3fd491a4837f422fa9c913d011b6adea9c7973a25cc8c19291c63f8"
EXTREMA = "963aa8f99381cee8714a0dd84db3c71bc648644b85ce9b9cb1e3e18e7248d9b0"
LOGICAL = "0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917"
COUNT = "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"
LIFECYCLE = "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected=None):
    if expected and sha(path) != expected:
        raise ValueError("qualification helper digest mismatch: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def body(source, name):
    name = name.encode() if isinstance(name, str) else name
    starts = list(re.finditer(rb"^fn " + re.escape(name) + rb"\(", source, re.M))
    if len(starts) != 1:
        raise ValueError("expected one native function: " + name.decode())
    at = starts[0].start()
    return source[at:source.index(b"\nend\n", at) + 5]


def source_admission(a, logical):
    """Pin the public command and one of the explicit new shared-kernel stages."""
    prefix = a.repository / "tools/current_runtime"
    contracts = {}
    for kind in ("arg", "scan"):
        folder = prefix / ("opt_in_integral_" + kind + "_axis")
        project = load(folder / "project.py", "source_project_" + kind)
        contracts[kind] = project.source_contract()
    source = a.runtime_source.read_bytes()
    shared = b"".join(body(source, name) for name in (
        "opt_in_integral_reduce_axis", "opt_in_integral_axis_extrema_word"))
    allowed_kinds = ("arg", "scan") if a.kind == "arg" else ("scan",)
    allowed = {contracts[kind]["shared_kernel_sha256"] for kind in allowed_kinds}
    assert digest(shared) in allowed, "unexpected shared axis kernel implementation"
    command = (prefix / ("opt_in_integral_" + a.kind + "_axis") / "command.hepta").read_bytes()
    matches = []
    for name in re.findall(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", source, re.M):
        candidate = body(source, name)
        normalized = candidate.replace(b"fn " + name + b"(", b"fn predicate_command(", 1)
        if normalized == command:
            matches.append(name.decode())
    assert len(matches) == 1, "exact public wrapper missing or duplicated"
    entry = body(source, "entry")
    prefix_name = ("integral_" + a.kind).encode()
    code = str(contracts[a.kind]["opcode"]).encode()
    assert entry.count(b"  " + prefix_name + b'_code:u64 = const() {"value":' + code + b"}\n") == 1
    assert len(re.findall(b"  " + prefix_name + rb"_selected:bool = compare.eq\([A-Za-z_][A-Za-z_0-9]*," + prefix_name + rb"_code\)\n", entry)) == 1
    return {"runtime_source_sha256": sha(a.runtime_source),
            "shared_kernel_sha256": digest(shared), "explicit_allowed_kernel_sha256": sorted(allowed),
            "public_command_sha256": digest(command), "public_command_function": matches[0],
            "new_recovery_implementation": True, "historical_pass_credit": False,
            "build": logical.source_admission(a)}


def fixtures(kind, axes):
    yield from axes.cases()
    low, high = -(1 << 63), (1 << 63) - 1
    if kind == "arg":
        yield 2, "arg-scalar", (), (-7,), None
        yield 2, "arg-all-equal", (7,), (high,) * 7, None
        yield 2, "arg-repeated-signed-limits", (2, 4), (high, low, low, high, low, high, low, high), None
        yield 2, "arg-interleaved-ties", (3, 3), (5, 1, 1, 5, 8, 8, 5, 8, 1), None
        yield 2, "arg-rank3-ties", (2, 2, 2), (low, high, low, high, low, high, low, high), None
        yield 2, "arg-overlap-ties", (7,), (high, low, low, high, high, low, high), ((3, 3), (1, 1), 1)
    else:
        yield 2, "scan-wrap-positive", (4,), (high, 1, 1, low), None
        yield 2, "scan-wrap-negative", (4,), (low, -1, -1, high), None
        yield 1, "scan-bool-prefix", (5,), (1, 1, 0, 1, 1), None
        yield 2, "scan-opposed-signs", (2, 4), (2, -3, 5, -7, low, -1, 1, high), None


def packet(kind, token, dim, keep, mode):
    if kind == "arg":
        return (132, token, dim, int(keep), mode, 0, 0, 0)
    return (136, token, dim, mode, 0, 0, 0, 0)


def expected_result(kind, torch, x, dim, keep, mode):
    if kind == "arg":
        return (torch.argmin if mode == 0 else torch.argmax)(x, dim=dim, keepdim=keep)
    return (torch.cumsum if mode == 0 else torch.cumprod)(x, dim=dim)


def run_cases(a, prod, axes, extrema, count, life, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "candidate")
    baseline = count.initialize(prod, w, session, decoder, life)
    rows = []
    families = list(fixtures(a.kind, axes))
    for family, (dtype, label, shape, values, view) in enumerate(families):
        root = torch.tensor(values, dtype={1: torch.bool, 2: torch.int64}[dtype]).reshape(shape).clone()
        x = torch.as_strided(root, *view) if view else root
        dimensions = range(-max(1, x.dim()), max(1, x.dim()))
        options = itertools.product(dimensions, (False, True) if a.kind == "arg" else (False,), (0, 1))
        for sample, (dim, keep, mode) in enumerate(options):
            expected, refusal = None, None
            try:
                expected = expected_result(a.kind, torch, x, dim, keep, mode)
            except (IndexError, RuntimeError) as error:
                assert a.kind == "arg"
                assert dtype == 1 or (x.dim() > 0 and x.shape[dim] == 0)
                refusal = {"exception": type(error).__name__, "message": str(error)}
            if a.kind == "arg" and dtype == 1:
                assert refusal is not None, "locked Torch unexpectedly accepts Bool arg operation"
            raw = prod.words(dtype, values)
            base = prod.create(w, session, dtype, shape, raw)
            token = prod.view_token(w, session, base, view)
            metadata = prod.meta(w, session, token)
            before = session.owner()
            before_counts = life.counts(before, decoder)
            node = decoder(before["bytes"]).node(token)
            assert tuple(node[12:12 + node[0]]) == tuple(x.shape)
            assert tuple(node[16:16 + node[0]]) == tuple(x.stride())
            assert node[29] == x.storage_offset() * x.element_size()
            assert prod.physical(session, decoder, token, metadata)[0] == raw
            row = {"family": family, "case": label, "dtype": dtype, "shape": tuple(x.shape),
                   "strides": tuple(x.stride()), "storage_offset": x.storage_offset(),
                   "dim": dim, "keepdim": keep, "mode": mode, "input_sha256": digest(raw),
                   "counts_before": before_counts}
            request = packet(a.kind, token, dim, keep, mode)
            if refusal is not None:
                status, records = w.parse(session.exchange(w.packet([request])))
                after = session.owner()
                assert status == 7 and records == [] and after == before
                assert life.counts(after, decoder) == before_counts
                row.update(status="EXPECTED_BOOL_REFUSAL" if dtype == 1 else "EXPECTED_EMPTY_AXIS_REFUSAL",
                           native_status=7, torch_refusal=refusal, complete_owner_unchanged=True)
            else:
                assert expected.dtype == torch.int64 and not expected.requires_grad
                output = session.run([request])[0]["value"]
                after = session.owner()
                after_counts = life.counts(after, decoder)
                life.assert_results(before_counts, after_counts, 1)
                assert output not in (base, token)
                result_meta, wanted = extrema.check_output(w, prod, decoder, session, output, expected, 2, [metadata])
                result_node = decoder(after["bytes"]).node(output)
                assert [result_node[o // 8] for o in count.NO_EDGES] == [0] * len(count.NO_EDGES)
                row.update(status="MATCH", output_shape=tuple(expected.shape),
                           output_strides=tuple(expected.stride()), output_count=expected.numel(),
                           output_sha256=digest(wanted), counts_immediately_after=after_counts)
            assert decoder(after["bytes"]).node(token) == node
            assert prod.meta(w, session, token) == metadata
            assert prod.physical(session, decoder, token, metadata)[0] == raw
            assert bytes(root.untyped_storage()) == raw
            if view:
                session.run([(41, token)])
            session.run([(41, base)])
            inputs_released = session.owner()
            inputs_released_counts = life.counts(inputs_released, decoder)
            life.assert_results(baseline, inputs_released_counts, int(expected is not None))
            if expected is not None:
                assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == wanted
                assert prod.physical(session, decoder, output, result_meta)[0] == wanted
                session.run([(41, output)])
            result_released = session.owner()
            result_released_counts = life.counts(result_released, decoder)
            life.assert_results(baseline, result_released_counts, 0)
            row.update(counts_after_input_release=inputs_released_counts,
                       counts_after_result_release=result_released_counts)
            if sample == 0:
                row["owner_snapshots"] = {name: life.save_owner(a.output / "owners", owner) for name, owner in (
                    ("before", before), ("after", after), ("inputs_released", inputs_released),
                    ("result_released", result_released))}
            rows.append(row)
    session.run([(53,)])
    session.finish()
    return rows


def controls(a, prod, extrema, count, life, w, decoder, torch):
    session = w.Session(a.candidate, directory=a.output / "controls")
    baseline = count.initialize(prod, w, session, decoder, life)
    values = (2, -3, 5, 7, 11, -13)
    source = prod.create(w, session, 2, (2, 3), prod.words(2, values))
    rows = []

    def refuse(label, commands, status):
        before = session.owner()
        observed, records = w.parse(session.exchange(w.packet(commands)))
        after = session.owner()
        assert observed == status and records == [] and after == before
        assert life.counts(before, decoder) == life.counts(after, decoder)
        rows.append({"label": label, "native_status": status, "complete_owner_unchanged": True,
                     "counts": life.counts(before, decoder),
                     "before": life.save_owner(a.output / "control-owners", before),
                     "after": life.save_owner(a.output / "control-owners", after)})

    for dim in (2, -3, -(1 << 63), (1 << 63) - 1):
        refuse("invalid_axis_" + str(dim), [packet(a.kind, source, dim, False, 0)], 7)
    if a.kind == "arg":
        for keep in (2, (1 << 64) - 1):
            refuse("invalid_keep_" + str(keep), [packet(a.kind, source, -1, keep, 1)], 7)
    for mode in (2, (1 << 64) - 1):
        refuse("invalid_mode_" + str(mode), [packet(a.kind, source, -1, False, mode)], 7)
    for word in range(5 if a.kind == "arg" else 4, 8):
        command = list(packet(a.kind, source, 0, False, 0))
        command[word] = 1
        refuse("reserved_word_" + str(word), [tuple(command)], 7)
    scalar = prod.create(w, session, 2, (), prod.words(2, (-7,)))
    for dim in (1, -2):
        refuse("scalar_invalid_axis_" + str(dim), [packet(a.kind, scalar, dim, False, 1)], 7)
    session.run([(41, scalar)])
    for token in (0, 1, scalar):
        refuse("invalid_token_" + str(token), [packet(a.kind, token, 0, False, 0)], 1)
    for requires in (0, 1):
        floating = session.run([w.tensor((2,), (1.25, 2.5), requires)])[0]["value"]
        refuse("F32_requires_" + str(requires), [packet(a.kind, floating, 0, False, 0)], 7)
        session.run([(41, floating)])
    for dtype, width in ((4, 8), (5, 2), (6, 2)):
        floating = prod.create(w, session, dtype, (2,), bytes(width * 2))
        refuse("unsupported_dtype_" + str(dtype), [packet(a.kind, floating, 0, False, 1)], 7)
        session.run([(41, floating)])
    refuse("successful_prefix_then_invalid_axis",
           [packet(a.kind, source, 0, True, 0), packet(a.kind, source, 2, False, 1)], 7)
    for opcode, token, reserved in itertools.product((134, 135, 137), (0, 1, source), (0, 1)):
        refuse("unknown_" + str((opcode, token, reserved)), [(opcode, token, 0, 0, 0, 0, 0, reserved)], 4)
    root = torch.tensor(values, dtype=torch.int64).reshape(2, 3)
    first = expected_result(a.kind, torch, root, 0, True, 0)
    second = expected_result(a.kind, torch, first, -1, False, 1)
    third = torch.prod(second, dim=0)
    before_chain = life.counts(session.owner(), decoder)
    mixed = session.run([packet(a.kind, source, 0, True, 0),
                         packet(a.kind, w.reference(1), -1, False, 1),
                         (130, w.reference(2), 0, 0),
                         (98, w.reference(3), 0, third.numel())])
    after_chain = life.counts(session.owner(), decoder)
    life.assert_results(before_chain, after_chain, 3)
    assert mixed[3]["payload"] == bytes(third.untyped_storage())
    predecessors = [prod.meta(w, session, source)]
    for record, expected in zip(mixed[:3], (first, second, third)):
        metadata, wanted = extrema.check_output(w, prod, decoder, session, record["value"], expected, 2, predecessors)
        predecessors.append(metadata)
    session.run([(41, source), (41, mixed[0]["value"]), (41, mixed[1]["value"])])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 1)
    assert prod.physical(session, decoder, mixed[2]["value"], predecessors[-1])[0] == wanted
    session.run([(41, mixed[2]["value"])])
    life.assert_results(baseline, life.counts(session.owner(), decoder), 0)
    session.run([(53,)])
    session.finish()
    return {"state_preserving_refusals": len(rows), "refusals": rows,
            "unknown_command_refusals": 18, "same_frame_native_result_references": 3,
            "chain_counts_before": before_chain, "chain_counts_after": after_chain,
            "successful_prefix_invalid_suffix_full_rollback": True, "post_rollback_recovery": True}


def main(kind, wrapper):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "candidate", "runtime-source", "build-report", "install-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).resolve())
    a = parser.parse_args()
    assert __debug__ and kind in ("arg", "scan")
    a.kind = kind
    image = sha(a.candidate)
    prefix = a.repository / "tools/current_runtime"
    prod = load(prefix / "opt_in_integral_prod/qualify.py", "recovered_axis_helpers", PRODUCT)
    axes = load(prefix / "opt_in_integral_prod_axis/qualify.py", "recovered_axis_fixtures", AXES)
    extrema = load(prefix / "opt_in_integral_extrema_axis/qualify.py", "recovered_axis_output", EXTREMA)
    logical = load(prefix / "verify_existing_logical/qualify.py", "recovered_axis_build", LOGICAL)
    count = load(prefix / "opt_in_count_nonzero/qualify.py", "recovered_axis_owner_init", COUNT)
    life = load(prefix / "opt_in_count_nonzero/lifecycle.py", "recovered_axis_lifecycle", LIFECYCLE)
    source = source_admission(a, logical)
    watched = {str(path): sha(path) for path in (Path(__file__), Path(wrapper),
               prefix / "verify_existing_logical/source-contract.json",
               prefix / "opt_in_count_nonzero/qualify.py", prefix / "opt_in_count_nonzero/lifecycle.py")}
    a.output.mkdir(parents=True, exist_ok=False)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "recovered_axis_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    rows = run_cases(a, prod, axes, extrema, count, life, w, Memory, torch)
    guards = controls(a, prod, extrema, count, life, w, Memory, torch)
    assert sha(a.candidate) == image and source_admission(a, logical) == source
    assert all(sha(path) == digest for path, digest in watched.items())
    receipts = [json.loads((a.output / name / "transport.json").read_text()) for name in ("candidate", "controls")]
    assert all(r["exit_code"] == 0 and r["responses_before_stdin_eof"] and r["executable_sha256"] == image for r in receipts)
    report = {"status": "SCOPED_PASS", "kind": kind, "candidate_sha256": image,
              "source_admission": source, "oracle_checks": provenance, "native_executed": True,
              "pytorch_executed": True, "canonical_credit": False, "historical_pass_credit": False,
              "source_reconstruction": "NEW_IMPLEMENTATION_FRESH_EXECUTION",
              "cases": len(rows), "matched_outputs": sum(row["status"] == "MATCH" for row in rows),
              "bool_refusals": sum(row["status"] == "EXPECTED_BOOL_REFUSAL" for row in rows),
              "empty_axis_refusals": sum(row["status"] == "EXPECTED_EMPTY_AXIS_REFUSAL" for row in rows),
              "empty_outputs": sum(row.get("output_count") == 0 for row in rows),
              "source_families": len(list(fixtures(kind, axes))), "controls": guards,
              "actual_owner_counts_every_case": True, "input_all_descriptor_words_unchanged": True,
              "physical_storage_compared": True, "fresh_detached_I64_outputs": True,
              "outputs_survive_input_release": True, "all_results_reclaimed": True,
              "frames": sum(r["frames"] for r in receipts), "input_pins": watched,
              "transport_sha256": {name: {direction: sha(a.output / name / (direction + ".frames.bin"))
                                  for direction in ("requests", "responses")} for name in ("candidate", "controls")},
              "rows": rows}
    (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("rows", "controls")}, sort_keys=True))
