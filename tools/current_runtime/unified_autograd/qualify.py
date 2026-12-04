#!/usr/bin/env python3
"""Execute native common-image regressions under a complete source composition."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
SUITES = ("round-ad", "round-layout", "round-cross", "rounding-ad", "rounding-retained", "abs-ad", "floating-arg", "floating-resources",
          "arg", "scan", "count", "logical", "product", "extrema", "common", "mixed",
          "arg-resources", "scan-resources")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path, name, pin=None):
    if pin and sha(path) != pin:
        raise ValueError("qualification input changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def abs_observer(runtime):
    """Inject complete source admission into the unchanged numerical observer."""
    path = runtime / "opt_in_abs_f32_autograd/qualify.py"
    expected = "5d859f4a4503e9a37879c405db2be9ca279d1d2feb195dc6d5fbd80e7fbf05c4"
    if sha(path) != expected:
        raise ValueError("the executed abs observer changed")
    original = path.read_bytes()
    signature = b"def qualify(a):\n"
    assignment = b'    project = load(HERE / "project.py", "abs_project")\n'
    if original.count(signature) != 1 or original.count(assignment) != 1:
        raise ValueError("ambiguous abs admission adapter")
    changed = original.replace(signature, b"def qualify(a, project):\n", 1)
    changed = changed.replace(assignment, b"    # Complete composition admission is supplied by the caller.\n", 1)
    restored = changed.replace(b"def qualify(a, project):\n", signature, 1).replace(
        b"    # Complete composition admission is supplied by the caller.\n", assignment, 1)
    if restored != original:
        raise ValueError("abs observer adapter did not invert exactly")
    namespace = {"__name__": "composed_abs_numerical_observer", "__file__": str(path)}
    exec(compile(changed, str(path), "exec"), namespace)
    return namespace["qualify"], {"original_observer_sha256": expected,
                                  "only_source_admission_argument_changed": True,
                                  "numerical_owner_resource_assertions_unchanged": True,
                                  "exact_observer_inverse_verified": True}


def cross(a, modules, wire, decoder, torch):
    prod, count, life, old = (modules[name] for name in ("prod", "count", "life", "round"))
    session = wire.Session(a.build / "heptatorch", directory=a.output / "round-cross")
    count.initialize(prod, wire, session, decoder, life)
    recipes = [((3, 2), (1, 3), 0, 6), ((2, 3), (7, 2), 1, 16),
               ((3, 3), (1, 1), 1, 8), ((2, 3), (0, 1), 2, 8),
               ((2, 1, 3, 2), (6, 99, 2, 1), 1, 16),
               ((), (), 3, 6), ((0, 3), (7, 2), 2, 8)]
    patterns = (0, 0x80000000, 0x3f000000, 0xbfc00000, 0x40200000,
                0x7f800000, 0xff800000, 0x7fc01234, 0xff800001)
    seed_patterns = (0, 0x80000000, 0x7f800000, 0xff800000, 0x7f800001,
                     0xffc01234, 0x3f800000, 0xbf800000)
    rows = []
    for shape, strides, offset, size in recipes:
        for seed_shift in (0, 3, 5):
            raw = struct.pack("<" + "I" * size, *(patterns[i % len(patterns)] for i in range(size)))
            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_(True)
            pv = torch.as_strided(px, shape, strides, offset)
            py = torch.round(pv)
            seed = struct.pack("<" + "I" * py.numel(), *(seed_patterns[(i + seed_shift) % len(seed_patterns)] for i in range(py.numel())))
            pg = torch.frombuffer(bytearray(seed), dtype=torch.float32).reshape(shape) if seed else torch.empty(shape)
            py.backward(pg)
            root = prod.create(wire, session, 0, (size,), raw, requires=1)
            viewed = session.run([old.view_packet(wire, root, shape, strides, offset)])[0]["value"]
            root_meta = prod.meta(wire, session, root)
            view_meta = prod.meta(wire, session, viewed)
            y = session.run([(3, 27, viewed)])[0]["value"]
            meta = prod.meta(wire, session, y)
            physical, node = prod.physical(session, decoder, y, meta)
            assert meta["requires_grad"] == 1 and node[5] == 52
            assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
            assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
            assert physical == bytes(py.untyped_storage())
            assert meta["storage_id"] not in (root_meta["storage_id"], view_meta["storage_id"])
            g = prod.create(wire, session, 0, shape, seed)
            session.run([(29, y, g)])
            gradient = session.run([(11, root)])[0]
            expected = bytes(px.grad.untyped_storage())
            assert gradient["value"] == size and gradient["payload"] == expected
            assert prod.physical(session, decoder, root, root_meta)[0] == raw
            session.error([(3, 27, viewed), (3, 27, 0)], 1)
            session.run([(41, g), (41, y), (41, viewed), (41, root)])
            counts = life.counts(session.owner(), decoder)
            assert counts["valid_descriptors"] == 0
            assert all(counts["live_objects"][i] == 0 for i in (0, 2, 3, 6))
            rows.append({"shape": shape, "strides": strides, "offset": offset,
                         "seed_shift": seed_shift, "backing_elements": size,
                         "output_elements": py.numel(), "output_strides": list(py.stride()),
                         "gradient_sha256": hashlib.sha256(expected).hexdigest(),
                         "native_graph_operation": 52, "input_unchanged": True,
                         "prefix_failure_rollback": True, "terminal_counts": counts})
    return rows, {"terminal_counts": old.finish(session, life, decoder)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "round-parent-build", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--suite", choices=SUITES, required=True)
    parser.add_argument("--profile", choices=("base", "expanded", "fixed"), default="base")
    parser.add_argument("--base-build", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a = args
    a.candidate, a.runtime_source, a.build_report = (a.build / name for name in ("heptatorch", "runtime.hepta", "build.json"))
    a.output.mkdir(parents=True, exist_ok=False)
    result = {"schema": "heptatorch.unified-autograd-qualification.v1", "suite": a.suite,
              "status": "RUNNING", "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    try:
        runtime = a.repository / "tools/current_runtime"
        reviewer = HERE / ({"base": "compose.py", "expanded": "expanded.py", "fixed": "fixed.py"}[a.profile])
        project = load(reviewer, "unified_ad_project")
        previous = load(runtime / "unified_round_arg/qualify.py", "unified_ad_previous")
        common = load(runtime / "unified_cpu/qualify.py", "unified_ad_common", previous.COMMON_QUALIFIER)
        source = project.source_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes())
        built, bound = common.admit_build(a.repository, a.build)
        parent, parent_bound = common.admit_build(a.repository, a.parent_build)
        rounded, round_bound = common.admit_build(a.repository, a.round_parent_build)
        assert parent["source_sha256"] == project.PARENT == sha(a.parent_source)
        assert rounded["source_sha256"] == source["round_parent_source_sha256"]
        assert built["source_sha256"] == source["source_sha256"]
        bound.update(parent_bound)
        bound.update(round_bound)
        watched = {str(p): sha(p) for p in (Path(__file__), reviewer, a.parent_source, a.install_report)}
        watched.update({str(runtime / p): pin for p, pin in project.PINS.items()})
        controls_parent_sha = rounded["native_sha256"]
        if a.profile != "base":
            if a.base_build is None:
                raise ValueError("composed qualification requires the exact base854 cold build")
            base, base_bound = common.admit_build(a.repository, a.base_build)
            assert base["source_sha256"] == source["base_source_sha256"]
            bound.update(base_bound)
        elif a.suite in ("rounding-ad", "rounding-retained", "abs-ad"):
            raise ValueError("the selected derivative requires a composed profile")
        q = load(runtime / "opt_in_floating_arg_axis/qualify.py", "unified_ad_arg", previous.ARG_QUALIFIER)
        m = q.dependencies(a)
        wire, decoder = q.runtime(a, m)
        watched.update({str(runtime / path): digest for path, digest in q.PINS.values()})
        prod, count, life, extrema = (m[name] for name in ("product", "count", "life", "extrema"))
        rows, resources, guards, extra = [], [], {}, {}
        if a.suite in ("rounding-ad", "rounding-retained", "abs-ad"):
            local = copy.copy(a)
            local.parent_build = a.base_build
            local.parent_source = a.base_build / "runtime.hepta"
            controls_parent_sha = base["native_sha256"]
            full_admission = types.SimpleNamespace(PARENT=source["base_source_sha256"], verify=project.verify)
            if a.suite == "abs-ad":
                observer, adapter = abs_observer(runtime)
                watched[str(runtime / "opt_in_abs_f32_autograd/qualify.py")] = adapter["original_observer_sha256"]
                detail = observer(local, full_admission)
                save(a.output / "original-abs-ad-report.json", detail)
                rows = json.loads((a.output / "autograd-cases.json").read_text())["rows"]
                resources = detail["actual_resource_controls"]
                guards = detail["saved_version_and_retention_controls"]
                extra = {"observer_admission_adapter": adapter,
                         "original_report_sha256": sha(a.output / "original-abs-ad-report.json"),
                         "seeded_backward_rounds": detail["seeded_backward_rounds"],
                         "round_regression_cases": detail["round_regression_cases"]}
                assert len(rows) == 390
            else:
                rounding_path = runtime / "opt_in_rounding_autograd/qualify.py"
                rounding_pin = "172e57c22a40e2d1290862db9f3ac585bfd89a1d08ec1435acdd59c4d465806c"
                rounding = load(rounding_path, "composed_rounding_observer", rounding_pin)
                watched[str(rounding_path)] = rounding_pin
                watched.update({str(runtime / path): pin for path, pin in rounding.PINS.items()})
                if a.suite == "rounding-ad":
                    deps = [rounding.load(runtime / path, "composed_rounding_" + str(i), pin)
                            for i, (path, pin) in enumerate(rounding.PINS.items())]
                    detail = rounding.qualify(local, *deps, full_admission)
                    rows, resources, guards = detail["autograd_rows"], detail["actual_resource_controls"], detail["controls"]
                    assert len(rows) == 189
                else:
                    retain_path = runtime / "opt_in_rounding_autograd/retain.py"
                    retain_pin = "89b25ca1dff712c417b216b122f751225ac53b45ab4534352c5524eaf84ccf4c"
                    retain = load(retain_path, "composed_rounding_retain", retain_pin)
                    watched[str(retain_path)] = retain_pin
                    detail = retain.run(local, rounding, full_admission)
                    rows, guards = detail["rows"], {"terminal_counts": detail["terminal_counts"]}
                    assert len(rows) == 6
                save(a.output / "original-rounding-report.json", detail)
                extra = {"original_report_sha256": sha(a.output / "original-rounding-report.json"),
                         "seeded_backward_rounds": detail["seeded_backward_rounds"]}
            provenance = detail["oracle_checks"]
        elif a.suite == "round-ad":
            ad = load(runtime / "opt_in_round_autograd/qualify.py", "unified_ad_round")
            ad_args = copy.copy(a)
            ad_args.parent_build = a.round_parent_build
            ad_args.parent_source = a.round_parent_build / "runtime.hepta"
            def verify_ad(original, candidate):
                assert hashlib.sha256(original).hexdigest() == source["round_parent_source_sha256"]
                return project.source_report(a.parent_source.read_bytes(), candidate)
            full_admission = types.SimpleNamespace(PARENT=source["round_parent_source_sha256"], verify=verify_ad)
            dependencies = [ad.load(runtime / path, "unified_ad_dependency" + str(i), pin)
                            for i, (path, pin) in enumerate(ad.PINS.items())]
            watched.update({str(runtime / path): pin for path, pin in ad.PINS.items()})
            detail = ad.qualify(ad_args, *dependencies, full_admission)
            save(a.output / "original-round-ad-report.json", detail)
            rows, resources, guards = detail["autograd_rows"], detail["actual_resource_controls"], detail["controls"]
            provenance = detail["oracle_checks"]
            extra = {key: detail[key] for key in ("no_grad_cases", "no_grad_elements", "seeded_backward_rounds", "graph_compositions")}
            assert len(rows) == 63 and detail["no_grad_cases"] == 120
        elif a.suite in ("round-layout", "round-cross"):
            layout = load(runtime / "opt_in_round_strided/qualify.py", "unified_ad_layout")
            deps = layout.dependencies(a.repository)
            watched.update({str(runtime / path): pin for path, pin in layout.PINS.values()})
            oracle = deps["observer"].observe(a.repository, a.output / "oracle", a.install_report)
            provenance = oracle["oracle_checks"]
            import torch
            local = copy.copy(a)
            local.parent_build = a.round_parent_build
            if a.suite == "round-layout":
                rows, terminal, parent_terminal, boundaries = layout.round_layouts(local, deps, wire, decoder, torch)
                resources = layout.exhaustion(local, deps, wire, decoder, torch)
                guards = {"terminal_counts": terminal, "parent_terminal_counts": parent_terminal,
                          "constructor_boundaries": boundaries,
                          "gradient_successors_executed_in_round_ad_and_cross": True}
                assert len(rows) == 476
            else:
                rows, guards = cross(local, deps, wire, decoder, torch)
                assert len(rows) == 21
        else:
            _, provenance = prod.observe(a.repository, a.output, a.install_report, [])
            import torch
            if a.suite == "floating-arg":
                rows = q.run_cases(a, m, wire, decoder, torch)
                guards = q.controls(a, m, wire, decoder, torch)
            elif a.suite == "floating-resources":
                path = runtime / "opt_in_floating_arg_axis/resources.py"
                watched[str(path)] = sha(path)
                resource = load(path, "unified_ad_float_resources")
                resources = [resource.exercise(a, q, m, wire, decoder, torch, dtype, requires, mode)
                             for dtype in q.DTYPES for requires in ((False, True) if dtype == 0 else (False,)) for mode in (0, 1)]
            elif a.suite in ("arg", "scan"):
                a.kind = a.suite
                rows = m["recovered"].run_cases(a, prod, m["axes"], extrema, count, life, wire, decoder, torch)
                guards = m["recovered"].controls(a, prod, extrema, count, life, wire, decoder, torch)
            elif a.suite in ("arg-resources", "scan-resources"):
                a.kind = a.suite.split("-")[0]
                path = runtime / "resources_integral_axis_recovery.py"
                watched[str(path)] = "6890da621876bb86f4dc596251a414c7b43c1b626333f5cde7c16b8e63b42f71"
                resource = load(path, "unified_ad_integer_resources", watched[str(path)])
                resources = [resource.exercise(a, m["recovered"], count, prod, m["logical"], life, wire, decoder, torch, dtype, mode)
                             for dtype in ((2,) if a.kind == "arg" else (1, 2)) for mode in (0, 1)]
            elif a.suite == "count":
                rows = count.run_cases(a, prod, extrema, m["logical"], wire, decoder, life, torch)
                guards = count.controls(a, prod, extrema, m["logical"], wire, decoder, life, torch)
            elif a.suite == "logical":
                m["logical"].source_admission(a)
                rows = m["logical"].run_cases(a, prod, extrema, wire, decoder, torch)
                guards = m["logical"].controls(a, prod, extrema, wire, decoder, torch)
            elif a.suite == "product":
                rows = m["axes"].run_cases(a, prod, wire, decoder, torch)
                guards = m["axes"].controls(a, prod, wire, decoder, torch)
            elif a.suite == "extrema":
                rows = extrema.run_cases(a, prod, m["axes"], wire, decoder, torch)
                guards = extrema.controls(a, prod, m["axes"], wire, decoder, torch)
            elif a.suite == "common":
                session = wire.Session(a.candidate, directory=a.output / "common")
                common.exercise_unary(torch, wire, session, decoder, rows)
                common.exercise_copysign(torch, wire, session, decoder, rows)
                common.exercise_integral(torch, wire, session, decoder, rows)
                if a.profile == "base":
                    guards = common.controls(wire, session, torch, True)
                else:
                    controls_path = HERE / "common_controls.py"
                    watched[str(controls_path)] = sha(controls_path)
                    controls = load(controls_path, "composed_common_controls")
                    guards = controls.controls(wire, session, torch, True)
                session.finish()
            else:
                old = load(runtime / "opt_in_round_rne/qualify.py", "unified_ad_mixed_round", previous.ROUND_QUALIFIER)
                rows, guards = previous.mixed(a, q, m, old, wire, decoder, torch)
            if a.suite in previous.EXPECTED_CASES:
                assert len(rows) == previous.EXPECTED_CASES[a.suite]
        assert common.admit_build(a.repository, a.build)[0] == built
        assert all(path.read_bytes() == raw for path, raw in bound.items())
        assert all(sha(path) == pin for path, pin in watched.items())
        assert project.source_report(a.parent_source.read_bytes(), a.runtime_source.read_bytes()) == source
        transports = []
        for path in sorted(a.output.rglob("transport.json")):
            receipt = json.loads(path.read_text())
            expected = controls_parent_sha if path.parent.name in ("parent-controls", "parent-strided") else built["native_sha256"]
            assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
            assert receipt["executable_sha256"] == expected
            transports.append({"directory": str(path.parent.relative_to(a.output)), "frames": receipt["frames"],
                               "native_sha256": expected, "receipt_sha256": sha(path),
                               "requests_sha256": sha(path.parent / "requests.frames.bin"),
                               "responses_sha256": sha(path.parent / "responses.frames.bin")})
        result.update(status="SCOPED_PASS", native_executed=True, pytorch_executed=True,
                      source_admission=source, native_sha256=built["native_sha256"],
                      source_sha256=built["source_sha256"], build_report_sha256=sha(a.build_report),
                      oracle_checks=provenance, cases=len(rows), rows=rows, controls=guards,
                      resource_results=resources, actual_resource_controls=len(resources),
                      input_pins=watched, transports=transports,
                      frames=sum(r["frames"] for r in transports), **extra)
    except BaseException as error:
        result.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        save(a.output / "qualification.json", result)
    print(json.dumps({key: result[key] for key in ("suite", "status", "cases", "frames", "actual_resource_controls", "native_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
