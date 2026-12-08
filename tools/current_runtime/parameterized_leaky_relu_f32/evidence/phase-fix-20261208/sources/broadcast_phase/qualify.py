#!/usr/bin/env python3
"""Independent native LeakyReLU NaN witnesses for scalar-broadcast iterator paths.

These 216 cases supplement the original 9,672-case component matrix. They do
not alter its cases, counts, comparator, expected outputs, or source pins.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
COMPONENT = HERE.parent
ORACLE_CHECKS = {"python_matches", "platform_matches", "version_backend_matches",
                 "git_matches_oracle_build_pin", "distribution_version_matches",
                 "direct_url_matches", "direct_url_archive_sha256_matches",
                 "pip_report_url_matches", "pip_report_archive_sha256_matches",
                 "pip_report_version_matches", "pip_report_requested"}
SLOPES = (("positive-qnan", 0x7ff8deadbeef1234),
          ("negative-snan", 0xfff123456789abcd),
          ("finite-quarter", 0x3fd0000000000000))
INPUTS = (("qnan", 0x7fc00042), ("snan", 0x7f800042), ("positive", 0x3f800000))
SEEDS = (("qnan", 0xffc000ef), ("snan", 0xff8000ef), ("positive-qnan", 0x7fc000ef))
MODES = (("contiguous", 1, 1), ("input-broadcast", 0, 1),
         ("seed-broadcast", 1, 0), ("both-broadcast", 0, 0))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def f64(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]


def qualify(args, source_admission=None):
    if sys.flags.optimize:
        raise ValueError("independent witnesses require assertions")
    runtime = args.repository / "tools/current_runtime"
    project = load(COMPONENT / "project.py", "leaky_broadcast_project")
    watched = project.verify_inputs(args.repository)
    layout = load(runtime / "opt_in_round_strided/qualify.py", "leaky_broadcast_layout")
    modules = layout.dependencies(args.repository)
    common, prod, count, life, old = (modules[name] for name in ("common", "prod", "count", "life", "round"))
    build, _ = common.admit_build(args.repository, args.build)
    source = (args.build / "runtime.hepta").read_bytes()
    admission = (source_admission or project.verify)(args.parent_source.read_bytes(), source)
    assert build["source_sha256"] == sha(source)
    if getattr(args, "second_build", None):
        second, _ = common.admit_build(args.repository, args.second_build)
        assert second["source_sha256"] == build["source_sha256"]
        assert second["native_sha256"] == build["native_sha256"]
        assert [(r["name"], r["object_sha256"]) for r in second["units"]] == [
            (r["name"], r["object_sha256"]) for r in build["units"]]
    for path in (Path(__file__), COMPONENT / "project.py", COMPONENT / "source-contract.json",
                 args.parent_source, args.install_report, runtime / "build.py", runtime / "partition.py",
                 runtime / "opt_in_round_strided/qualify.py",
                 args.repository / "tests/integer_tensor_review/wire/protocol.py",
                 args.repository / "tests/half_logical/native.py",
                 args.repository / "tests/pytorch_oracle.py"):
        watched[path] = path.read_bytes()
    for relative, _ in layout.PINS.values():
        path = runtime / relative
        watched[path] = path.read_bytes()
    oracle_dir = args.output / "oracle"
    oracle_dir.mkdir()
    _, checks = prod.observe(args.repository, oracle_dir, args.install_report, [])
    assert set(checks) == ORACLE_CHECKS and all(value is True for value in checks.values())
    import torch
    assert torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == "AVX2"
    wire = prod.load(args.repository / "tests/integer_tensor_review/wire/protocol.py", "leaky_broadcast_wire", prod.WIRE)
    prod.bind(args.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(args.repository / "tests"))
    from half_logical.native import Memory

    actual = wire.Session(args.build / "heptatorch", directory=args.output / "native")
    count.initialize(prod, wire, actual, Memory, life)
    rows, frames = [], []
    expected_dir = args.output / "expected"
    expected_dir.mkdir()

    def create(shape, raw, requires=0):
        return prod.create(wire, actual, 0, shape, raw, requires)

    def release(*handles):
        actual.run([(41, handle) for handle in handles])

    def read(handle, n):
        row = actual.run([(39, handle, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def capture(name, raw):
        path = expected_dir / (name + ".bin")
        path.write_bytes(raw)
        row = {"path": str(path.relative_to(args.output)), "bytes": len(raw), "sha256": sha(raw)}
        frames.append(row)
        return row

    def tensor_bytes(handle, expected, name):
        meta = prod.meta(wire, actual, handle)
        physical, node = prod.physical(actual, Memory, handle, meta)
        logical = read(handle, expected.numel())
        wanted_physical = bytes(expected.untyped_storage())
        wanted_logical = bytes(expected.contiguous().untyped_storage())
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape), (name, "shape", meta)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (name, "strides", meta)
        assert physical == wanted_physical, (name, "physical", physical.hex(), wanted_physical.hex())
        assert logical == wanted_logical, (name, "logical", logical.hex(), wanted_logical.hex())
        assert meta["numel"] == expected.numel() and meta["storage_bytes"] == len(wanted_physical)
        return meta, node, {"physical": capture(name + "-physical", wanted_physical),
                            "logical": capture(name + "-logical", wanted_logical)}

    try:
        for n in (17, 33):
            for mode, xs, gs in MODES:
                for slope, alpha in SLOPES:
                    for input_family, input_word in INPUTS:
                        for seed_family, seed_word in SEEDS:
                            name = f"n{n}-{mode}-{slope}-{input_family}-{seed_family}"
                            save(args.output / "current-case.json", {"name": name, "slope_binary64": f"{alpha:016x}",
                                 "shape": [n], "input_stride": xs, "seed_stride": gs,
                                 "input_word": f"{input_word:08x}", "seed_word": f"{seed_word:08x}"})
                            xsize, gsize = n if xs else 1, n if gs else 1
                            raw = struct.pack("<" + "I" * xsize, *([input_word] * xsize))
                            seed = struct.pack("<" + "I" * gsize, *([seed_word] * gsize))
                            px = torch.frombuffer(bytearray(raw), dtype=torch.float32).requires_grad_()
                            pv = torch.as_strided(px, (n,), (xs,))
                            pv.retain_grad()
                            pg0 = torch.frombuffer(bytearray(seed), dtype=torch.float32)
                            pg = torch.as_strided(pg0, (n,), (gs,))
                            py = torch.nn.functional.leaky_relu(pv, negative_slope=f64(alpha))
                            x = create((xsize,), raw, 1)
                            v = actual.run([old.view_packet(wire, x, (n,), (xs,), 0)])[0]["value"]
                            assert actual.run([(93, v)])[0]["value"] == 1
                            before, vm = [prod.meta(wire, actual, h) for h in (x, v)]
                            y = actual.run([(3, 65541, v, alpha)])[0]["value"]
                            ym, node, output = tensor_bytes(y, py, name + "-output")
                            assert node[5] == 62 and node[22] == alpha and node[23] == 0
                            assert ym["requires_grad"] == 1 and ym["version"] == ym["storage_offset"] == 0
                            assert ym["storage_id"] != before["storage_id"] and ym["version_id"] != before["version_id"]
                            g0 = create((gsize,), seed)
                            g = actual.run([old.view_packet(wire, g0, (n,), (gs,), 0)])[0]["value"]
                            gm = prod.meta(wire, actual, g)
                            release(g0)
                            py.backward(pg)
                            assert actual.run([(29, y, g)])[0]["value"] == 1
                            answer = actual.run([(91, v), (59, v)])
                            retained = answer[0]["value"]
                            assert retained and answer[1]["value"] == 1 and pv.grad is not None
                            _, _, retained_frames = tensor_bytes(retained, pv.grad, name + "-retained")
                            release(retained)
                            root_grad = actual.run([(11, x)])[0]
                            wanted_root = bytes(px.grad.untyped_storage())
                            assert root_grad["value"] == xsize and root_grad["payload"] == wanted_root, (
                                name, "root-gradient", root_grad["payload"].hex(), wanted_root.hex())
                            assert prod.meta(wire, actual, x) == before and prod.meta(wire, actual, v) == vm
                            assert prod.physical(actual, Memory, x, before)[0] == raw
                            assert prod.meta(wire, actual, g) == gm
                            assert read(g, n) == bytes(pg.contiguous().untyped_storage())
                            release(g, y, v, x)
                            terminal = life.counts(actual.owner(), Memory)
                            assert terminal["valid_descriptors"] == 0
                            assert all(terminal["live_objects"][index] == 0 for index in (0, 2, 3, 6))
                            rows.append({"name": name, "elements": n, "mode": mode, "input_stride": xs,
                                         "seed_stride": gs, "slope_binary64": f"{alpha:016x}",
                                         "input_word": f"{input_word:08x}", "seed_word": f"{seed_word:08x}",
                                         "output": output, "retained_gradient": retained_frames,
                                         "root_gradient": capture(name + "-root-gradient", wanted_root),
                                         "saved_original_slope_verified": True, "seed_root_released": True,
                                         "input_and_seed_unchanged": True, "terminal_counts": terminal})
        assert len(rows) == 216 and len(frames) == 1080
        terminal = old.finish(actual, life, Memory)
    except BaseException:
        save(args.output / "partial-cases.json", rows)
        save(args.output / "partial-expected-index.json", frames)
        if actual.poll() is None:
            actual.finish()
        raise
    assert common.admit_build(args.repository, args.build)[0] == build
    assert all(path.read_bytes() == raw for path, raw in watched.items())
    save(args.output / "expected/index.json", frames)
    save(args.output / "cases.json", rows)
    report = {"schema": "heptatorch.parameterized-leaky-relu-broadcast-qualification.v1", "status": "PASS",
              "cases": 216, "backward_cases": 216, "retained_gradient_cases": 216, "expected_frames": 1080,
              "standard_component_cases_replaced": False, "source": admission,
              "source_sha256": build["source_sha256"], "native_sha256": build["native_sha256"],
              "oracle_checks": checks, "oracle": {"version": torch.__version__, "git": torch.version.git_version,
              "cpu": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads()},
              "source_inputs": {str(path): sha(raw) for path, raw in watched.items()},
              "expected_index_sha256": sha((args.output / "expected/index.json").read_bytes()),
              "cases_sha256": sha((args.output / "cases.json").read_bytes()), "terminal_counts": terminal,
              "native_executed": True, "pytorch_executed": True, "all_inputs_unchanged": True,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    return report


def run(args, source_admission=None):
    return qualify(args, source_admission=source_admission)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--second-build", type=lambda value: Path(value).absolute())
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(args)
        print(json.dumps({key: report[key] for key in ("status", "cases", "retained_gradient_cases", "native_sha256")}))
    except BaseException:
        save(args.output / "failure.json", {"status": "FAIL", "traceback": traceback.format_exc(),
                                           "runtime_qualified": False})
        raise


if __name__ == "__main__":
    main()
