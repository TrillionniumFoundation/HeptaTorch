#!/usr/bin/env python3
"""Qualify native F64 abs layouts with unchanged scalar numerical kernels."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
OPERATIONS = {26: "abs"}
ROUNDING = {19: "trunc", 20: "floor", 21: "ceil", 22: "frac"}
PINS = {
    "opt_in_f64_unary_strided/qualify.py": "dbf657ddc65483d230f37dbe780e87189e89c0c22c974e3ecc89ab1a9f292348",
    "opt_in_round_strided/qualify.py": "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196",
    "opt_in_frac_f64/qualify.py": "13993b6e2765d41a86741a39c68bea903087448e3a53a3aca8c3e3f995d06264",
    "opt_in_frac_f32/qualify.py": "19f7d91ab895c33684211aaa1d7b8ff7fbb8e91750ced4d5b4485bf420770d4f",
    "opt_in_rounding_f64/qualify.py": "f3e22b31c9e931abcc1683148ff309d21ba3b056c7886297764291a86c9e02fe",
    "opt_in_abs/qualify_common.py": "1a4e48beba1a99585deb61255428b8c8ce1ddd639c4da2184e00b125604bceee",
    "opt_in_abs/qualify_current800_views.py": "9113f0ec19ad397acf21fe46af93767b4f49101bd4492b7d8e9f0456a996c9db",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError("F64 abs verification dependency changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bind(function, **changes):
    """Preserve original function bytecode with explicit isolated bindings."""
    if function.__closure__:
        raise ValueError("inherited verifier unexpectedly has a closure")
    return types.FunctionType(function.__code__, dict(function.__globals__, **changes),
                              function.__name__, function.__defaults__)


def fixtures(helper, strided):
    rows = list(helper.fixtures(strided))
    assert len(rows) == 160
    words = (0, 0x8000000000000000, 0x7ff0000000000000, 0xfff0000000000000,
             0x7ff0000000000001, 0xfff0000000000123, 0x7ff8000000000456,
             0xfff8000000000789, 1, 0x8000000000000001,
             0x7fefffffffffffff, 0xffefffffffffffff)
    geometry = (
        ("scalar", (), (), 5, 9),
        ("gapped", (7,), (3,), 2, 23),
        ("transpose", (3, 4), (1, 3), 2, 16),
        ("overlap", (3, 3), (1, 1), 1, 8),
        ("zero-stride", (2, 3, 4), (0, 1, 0), 2, 8),
        ("channels-last", (2, 3, 2, 4), (24, 1, 12, 3), 3, 54),
        ("singletons", (1, 2, 1, 3), (99, 1, 17, 2), 2, 12),
        ("empty-high-offset", (2, 0, 3, 4), (24, 12, 4, 1), 1 << 40, 8),
    )
    for word in words:
        for name, shape, strides, offset, backing in geometry:
            rows.append({"name": "special-word-" + name, "shape": shape, "strides": strides,
                         "offset": offset, "backing": (backing,), "fill_word_hex": f"{word:016x}"})
    for name, shape, strides, offset, backing in (
        ("high-offset-scalar", (), (), 65536, 65538),
        ("high-offset-gapped", (5,), (3,), 65536, 65552),
        ("high-offset-rank2", (2, 3), (9, 2), 4096, 4115),
        ("very-high-empty-offset", (0, 3), (1 << 31, 1), (1 << 48) + 17, 8),
    ):
        rows.append({"name": name, "shape": shape, "strides": strides, "offset": offset, "backing": (backing,)})
    assert len(rows) == 260
    return rows


def input_tensor(original, torch, words, layout, index):
    if "fill_word_hex" not in layout:
        return original(torch, words, layout, index)
    raw = struct.pack("<Q", int(layout["fill_word_hex"], 16)) * math.prod(layout["backing"])
    base = torch.frombuffer(bytearray(raw), dtype=torch.float64).reshape(layout["backing"])
    return torch.as_strided(base, layout["shape"], layout["strides"], layout["offset"]), raw


def dense(a, original, helpers, m, w, decoder, torch):
    """Execute the original abs corpus and original byte/ownership predicates."""
    data, expected = original.observe(a, torch, helpers)
    assert {width: len(rows) for width, rows in data.items()} == {32: 351, 64: 637}
    sessions = {label: w.Session(path / "heptatorch", directory=a.output / (label + "-dense"))
                for label, path in (("candidate", a.build), ("parent", a.parent_build))}
    for session in sessions.values():
        m["count"].initialize(m["prod"], w, session, decoder, m["life"])
    rows = []
    for width, helper in helpers.items():
        positive = bind(helper.run_positive, OPERATIONS=OPERATIONS)
        for index, ((label, shape, words), (stride, wanted)) in enumerate(zip(data[width], expected[width], strict=True)):
            observed = {image: positive(w, decoder, session, shape, words, stride, wanted, 26)
                        for image, session in sessions.items()}
            assert observed["candidate"] == observed["parent"]
            rows.append(dict(observed["candidate"], width=width, label=label, index=index,
                             parent_and_candidate_both_executed=True))
    assert len(rows) == 988
    return {"rows": rows, "terminal_counts": {name: m["round"].finish(session, m["life"], decoder)
                                             for name, session in sessions.items()}}


def rounding_regressions(a, helper, strided, words, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    sessions = {label: w.Session(path / "heptatorch", directory=a.output / (label + "-rounding"))
                for label, path in (("candidate", a.build), ("parent", a.parent_build))}
    baseline = {name: m["count"].initialize(prod, w, session, decoder, life) for name, session in sessions.items()}
    rows = []
    for index, layout in enumerate(helper.fixtures(strided)):
        x, raw = helper.input_tensor(torch, words, layout, index)
        sources = {}
        for label, session in sessions.items():
            token, handles = strided.create_input(m, w, session, 4, layout, 4, raw, False)
            metadata = [prod.meta(w, session, handle) for handle in handles]
            snapshots = [prod.physical(session, decoder, handle, meta) for handle, meta in zip(handles, metadata)]
            sources[label] = token, handles, metadata, snapshots
        for operation, name in ROUNDING.items():
            expected = getattr(torch.ops.aten, name).default(x)
            observed = {}
            for label, session in sessions.items():
                token, _, metadata, _ = sources[label]
                before = life.counts(session.owner(), decoder)
                output = session.run([(3, operation, token)])[0]["value"]
                previous.delta(before, life.counts(session.owner(), decoder), 4, 1)
                observed[label] = strided.check_output(m, w, decoder, session, output, expected, 4, metadata)
                session.run([(41, output)])
            assert observed["candidate"] == observed["parent"]
            rows.append({"operation": operation, "name": name, "recipe": layout, "elements": expected.numel(),
                         "physical_sha256": sha(observed["candidate"][1]), "logical_sha256": sha(observed["candidate"][2]),
                         "parent_candidate_metadata_and_words_equal": True})
        for label, session in sessions.items():
            _, handles, metadata, snapshots = sources[label]
            for handle, meta, before in zip(handles, metadata, snapshots):
                assert prod.meta(w, session, handle) == meta
                assert prod.physical(session, decoder, handle, meta) == before
            session.run([(41, handle) for handle in handles])
            previous.delta(baseline[label], life.counts(session.owner(), decoder), 4, 0)
        assert bytes(x.untyped_storage()) == raw
    assert len(rows) == 640
    terminal = {name: previous.finish(session, life, decoder) for name, session in sessions.items()}
    for name in ("requests.frames.bin", "responses.frames.bin"):
        assert (a.output / "candidate-rounding" / name).read_bytes() == (a.output / "parent-rounding" / name).read_bytes()
    return {"rows": rows, "terminal_counts": terminal, "complete_native_frame_streams_byte_identical": True}


def controls(a, views, helpers, strided, m, w, decoder, torch):
    prod, life, previous, common = m["prod"], m["life"], m["round"], m["common"]
    sessions = {label: w.Session(path / "heptatorch", directory=a.output / (label + "-controls"))
                for label, path in (("candidate", a.build), ("parent", a.parent_build))}
    baselines = {name: m["count"].initialize(prod, w, session, decoder, life) for name, session in sessions.items()}
    rows, view_rows = [], []

    def capture(label, session):
        owner = session.owner()
        return dict(life.save_owner(a.output / (label + "-owners"), owner), counts=life.counts(owner, decoder))

    for label, session in sessions.items():
        for invalid in (0, 1):
            before = capture(label, session)
            session.error([(3, 26, invalid)], 1)
            rows.append({"image": label, "name": "invalid-handle", "status": 1, "before": before,
                         "after": capture(label, session)})
        before = capture(label, session)
        request = helpers[64].tensor(w, (2,), helpers[64].WORDS[:2], requires=1)
        session.error([request], 5)
        rows.append({"image": label, "name": "original-F64-gradient-constructor-refusal", "status": 5,
                     "unary_reached": False, "request_hex": w.packet([request]).hex(),
                     "before": before, "after": capture(label, session)})
        for dtype, raw in ((1, b"\x00\x01"), (2, struct.pack("<2q", -1, 2)),
                           (5, struct.pack("<2H", 0x3c00, 0xbc00)), (6, struct.pack("<2H", 0x3f80, 0xbf80))):
            token = prod.create(w, session, dtype, (2,), raw)
            before = capture(label, session)
            session.error([(3, 26, token)], 7)
            rows.append({"image": label, "name": "original-abs-dtype-refusal", "dtype": dtype,
                         "status": 7, "before": before, "after": capture(label, session)})
            session.run([(41, token)])

    payloads = {
        "original-control": helpers[64].WORDS[:6],
        "original-view-lifetime": (0x8000000000000000, 0xfff0000000000123, 0x7ff0000000000321,
                                   0xfff8000000000007, 0x8000000000000001, 0x7ff0000000000000),
    }
    for payload_name, values in payloads.items():
        raw = helpers[64].raw(values)
        for index, (shape, stride, offset) in enumerate((*views.LAYOUTS, *views.ALIASES)):
            root = views.torch_tensor(torch, helpers[64], 64, (2, 3), values)
            reference = torch.as_strided(root, shape, stride, offset)
            expected = reference.abs()
            for label, session in sessions.items():
                source = session.run([helpers[64].tensor(w, (2, 3), values)])[0]["value"]
                source_meta = prod.meta(w, session, source)
                view = session.run([previous.view_packet(w, source, shape, stride, offset)])[0]["value"]
                view_meta, first = views.view_snapshot(a, prod, w, decoder, helpers[64], 64, session,
                    view, reference, raw, f"{payload_name}-{index}-{label}-both", source_meta)
                admitted = label == "candidate" or (shape, stride, offset) in views.ALIASES
                if admitted:
                    before = life.counts(session.owner(), decoder)
                    output = session.run([(3, 26, view)])[0]["value"]
                    previous.delta(before, life.counts(session.owner(), decoder), 4, 1)
                    strided.check_output(m, w, decoder, session, output, expected, 4, [source_meta, view_meta])
                    snapshot = capture(label, session)
                    session.error([(3, 26, view), (3, 26, 0)], 1)
                    assert capture(label, session) == snapshot
                else:
                    session.error([(3, 26, view)], 7)
                assert prod.meta(w, session, source) == source_meta
                assert prod.physical(session, decoder, source, source_meta)[0] == raw
                session.run([(41, source)])
                session.error([(13, source)], 1)
                _, second = views.view_snapshot(a, prod, w, decoder, helpers[64], 64, session,
                    view, reference, raw, f"{payload_name}-{index}-{label}-view-only", source_meta)
                assert prod.meta(w, session, view) == view_meta
                session.run([(41, view)])
                session.error([(3, 26, view)], 1)
                if admitted:
                    strided.check_output(m, w, decoder, session, output, expected, 4, [])
                    session.run([(41, output)])
                view_rows.append({"image": label, "payload": payload_name, "index": index,
                                  "shape": shape, "strides": stride, "offset": offset,
                                  "status": 0 if admitted else 7, "before_source_release": first,
                                  "after_source_release": second, "successful_output_survives_both_inputs": admitted})

    for label, session in sessions.items():
        values = (0.0, -0.0, 1.0, -1.0, 2.5, -3.75)
        x = torch.tensor(values, dtype=torch.float32, requires_grad=True)
        expected = x.abs()
        expected.backward(torch.ones_like(expected))
        token = session.run([w.tensor((6,), values, requires=1)])[0]["value"]
        old = prod.meta(w, session, token)
        raw = bytes(x.untyped_storage())
        before = capture(label, session)
        output = session.run([(3, 26, token)])[0]["value"]
        common.observe(w, session, decoder, output, expected, [old])
        seed = session.run([w.tensor((6,), (1.0,) * 6)])[0]["value"]
        assert session.run([(29, output, seed)])[0]["value"] == 1
        assert session.run([(11, token)])[0]["payload"] == bytes(x.grad.untyped_storage())
        assert prod.meta(w, session, token) == old and prod.physical(session, decoder, token, old)[0] == raw
        rows.append({"image": label, "name": "preserved-F32-abs-gradient-success", "status": 0,
                     "gradient_sha256": sha(bytes(x.grad.untyped_storage())), "before": before,
                     "after_backward": capture(label, session)})
        session.run([(41, output), (41, seed), (41, token)])
        session.error([(3, 26, token)], 1)
        rows.append({"image": label, "name": "stale-handle", "status": 1})
        token = session.run([helpers[32].tensor(w, (2, 3), helpers[32].WORDS[:6])])[0]["value"]
        for shape, stride, offset in views.LAYOUTS:
            view = session.run([previous.view_packet(w, token, shape, stride, offset)])[0]["value"]
            session.error([(3, 26, view)], 7)
            session.run([(41, view)])
            rows.append({"image": label, "name": "preserved-F32-layout-refusal", "status": 7,
                         "shape": shape, "strides": stride, "offset": offset})
        session.run([(41, token)])

    candidate = sessions["candidate"]
    values = payloads["original-view-lifetime"]
    source = candidate.run([helpers[64].tensor(w, (2, 3), values)])[0]["value"]
    view = candidate.run([previous.view_packet(w, source, (3, 2), (1, 3), 0)])[0]["value"]
    root = views.torch_tensor(torch, helpers[64], 64, (2, 3), values).transpose(0, 1)
    records = candidate.run([(3, 26, view), (3, 26, w.reference(1)), (3, 26, w.reference(2))])
    expected, independent = root, [prod.meta(w, candidate, source), prod.meta(w, candidate, view)]
    references = []
    for record in records:
        expected = expected.abs()
        references.append(expected)
        meta, _, _ = strided.check_output(m, w, decoder, candidate, record["value"], expected, 4, independent)
        independent.append(meta)
    candidate.run([(41, source), (41, view)])
    for record, expected in zip(records, references, strict=True):
        strided.check_output(m, w, decoder, candidate, record["value"], expected, 4, [])
        candidate.run([(41, record["value"])])
    rows.append({"image": "candidate", "name": "same-frame-strided-abs-chain", "operations": 3,
                 "request_local_edges": 2, "independent_results_survive_source_and_view_release": True})
    for label, session in sessions.items():
        previous.delta(baselines[label], life.counts(session.owner(), decoder), 4, 0)
    assert len(rows) == 27 and len(view_rows) == 24
    return {"rows": rows, "original_view_rows": view_rows,
            "terminal_counts": {label: previous.finish(session, life, decoder) for label, session in sessions.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "rebuild", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--composed-parent", action="store_true")
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.f64-abs-strided-qualification.v1", "status": "RUNNING",
              "canonical_credit": False, "full_abs_declarations_complete": False}
    try:
        runtime = a.repository / "tools/current_runtime"
        modules = {name: load(runtime / name, "f64_abs_" + str(i), digest)
                   for i, (name, digest) in enumerate(PINS.items())}
        helper = modules["opt_in_f64_unary_strided/qualify.py"]
        strided = modules["opt_in_round_strided/qualify.py"]
        helpers = {width: modules[f"opt_in_frac_f{width}/qualify.py"] for width in (32, 64)}
        original = modules["opt_in_abs/qualify_common.py"]
        views = modules["opt_in_abs/qualify_current800_views.py"]
        project = load(HERE / "project.py", "f64_abs_source")
        m = strided.dependencies(a.repository)
        builds, bound = {}, {}
        for name, path in (("candidate", a.build), ("rebuild", a.rebuild), ("parent", a.parent_build)):
            builds[name], inputs = m["common"].admit_build(a.repository, path)
            bound.update(inputs)
        assert a.build != a.rebuild
        assert builds["candidate"]["native_sha256"] == builds["rebuild"]["native_sha256"]
        assert builds["candidate"]["units"] == builds["rebuild"]["units"]
        assert (a.build / "heptatorch").read_bytes() == (a.rebuild / "heptatorch").read_bytes()
        assert (a.build / "runtime.hepta").read_bytes() == (a.rebuild / "runtime.hepta").read_bytes()
        assert (a.parent_build / "runtime.hepta").read_bytes() == a.parent_source.read_bytes()
        source = project.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes(), a.composed_parent)
        watched = {str(runtime / path): digest for path, digest in PINS.items()}
        watched.update({str(runtime / path): digest for path, digest in strided.PINS.values()})
        for path in (Path(__file__), HERE / "project.py", HERE / "abs.hepta", HERE / "source-contract.json",
                     a.parent_source, a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        _, oracle_checks = m["prod"].observe(a.repository, a.output / "oracle", a.install_report, [])
        import torch
        w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "f64_abs_wire", m["prod"].WIRE)
        m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        cases = fixtures(helper, strided)
        factory = lambda torch, words, layout, index: input_tensor(helper.input_tensor, torch, words, layout, index)
        exercise = bind(helper.layouts, OPERATIONS=OPERATIONS, fixtures=lambda _strided: iter(cases), input_tensor=factory)
        rows, terminal, parent_terminal = exercise(a, strided, helpers[64], m, w, Memory, torch)
        assert len(rows) == 260
        save(a.output / "strided-cases.json", {"rows": rows, "terminal_counts": terminal,
                                               "parent_terminal_counts": parent_terminal})
        print(json.dumps({"phase": "strided", "cases": len(rows)}), flush=True)
        guards = controls(a, views, helpers, strided, m, w, Memory, torch)
        save(a.output / "controls.json", guards)
        resources = bind(helper.exhaustion, OPERATIONS=OPERATIONS)(a, strided, helpers[64], m, w, Memory, torch)
        assert len(resources) == 1
        save(a.output / "resource-cases.json", {"rows": resources})
        old = dense(a, original, helpers, m, w, Memory, torch)
        save(a.output / "legacy-dense.json", old)
        print(json.dumps({"phase": "legacy-dense", "cases": len(old["rows"])}), flush=True)
        unchanged = rounding_regressions(a, helper, strided, modules["opt_in_rounding_f64/qualify.py"], m, w, Memory, torch)
        save(a.output / "rounding-regressions.json", unchanged)
        for name, path in (("candidate", a.build), ("rebuild", a.rebuild), ("parent", a.parent_build)):
            assert m["common"].admit_build(a.repository, path)[0] == builds[name]
        assert all(path.read_bytes() == raw for path, raw in bound.items())
        assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
        assert project.source_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes(), a.composed_parent) == source
        transports = []
        for path in sorted(a.output.rglob("transport.json")):
            actual = json.loads(path.read_bytes())
            expected = builds["parent" if path.parent.name.startswith("parent-") else "candidate"]["native_sha256"]
            assert actual["exit_code"] == 0 and actual["responses_before_stdin_eof"] and actual["executable_sha256"] == expected
            transports.append({"directory": str(path.parent.relative_to(a.output)), "frames": actual["frames"],
                               "native_sha256": expected, "receipt_sha256": sha(path.read_bytes()),
                               "requests_sha256": sha((path.parent / "requests.frames.bin").read_bytes()),
                               "responses_sha256": sha((path.parent / "responses.frames.bin").read_bytes())})
        report.update(status="SCOPED_PASS", native_executed=True, pytorch_executed=True, source=source,
                      native_sha256=builds["candidate"]["native_sha256"], parent_native_sha256=builds["parent"]["native_sha256"],
                      oracle_checks=oracle_checks, two_cold_builds_identical=True,
                      cold_compiler_and_linker_processes=sum(len(builds[name]["processes"]) for name in ("candidate", "rebuild")),
                      strided_cases=len(rows), strided_elements=sum(row["elements"] for row in rows),
                      newly_admitted_cases=sum(row["newly_admitted_layout"] for row in rows),
                      old_dense_cases=len(old["rows"]), old_dense_elements=sum(row["elements"] for row in old["rows"]),
                      old_dense_cases_by_width={str(width): sum(row["width"] == width for row in old["rows"]) for width in helpers},
                      both_images_executed_old_dense=True, controls=len(guards["rows"]),
                      original_view_boundary_observations=len(guards["original_view_rows"]),
                      unchanged_rounding_cases=len(unchanged["rows"]),
                      unchanged_rounding_complete_native_frames_byte_identical=True,
                      actual_resource_controls=len(resources), unchanged_word_kernels=True,
                      physical_and_logical_words_checked=True, inputs_unchanged=True,
                      outputs_survive_input_release=True, frames=sum(row["frames"] for row in transports),
                      input_pins=watched, transports=transports)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        save(a.output / "qualification.json", report)
    print(json.dumps({key: report[key] for key in ("status", "strided_cases", "old_dense_cases",
          "unchanged_rounding_cases", "actual_resource_controls", "native_sha256", "frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
