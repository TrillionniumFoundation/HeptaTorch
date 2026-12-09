#!/usr/bin/env python3
"""Execute ordered activation compositions and first backward on the same1009 image.

This focused matrix supplements Hard1044; it does not replace that strict gate,
replay the complete reference-wheel custody, or qualify all PyTorch contracts.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
NAMES = ("hardsigmoid", "hardswish", "elu", "hardshrink", "softshrink")
SELECTORS = dict(zip(NAMES, range(65543, 65548)))
GEOMETRIES = (
    ("scalar", (), (), 0, 1),
    ("vector-tail", (17,), (1,), 0, 17),
    ("singleton-middle", (2, 1, 3), (3, 17, 1), 2, 10),
    ("transpose", (2, 3), (1, 2), 1, 8),
    ("gapped", (2, 3), (9, 2), 1, 16),
    ("channels-last", (2, 3, 2, 2), (12, 1, 6, 3), 0, 24),
)
CHAINS = tuple(itertools.product(NAMES, repeat=2)) + (
    ("elu", "hardswish", "softshrink"),
    ("hardshrink", "elu", "hardsigmoid"),
    ("hardswish", "softshrink", "elu"),
    ("softshrink", "hardsigmoid", "hardshrink"),
    ("hardsigmoid", "elu", "hardswish"),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "exact original helper source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def tensor_bytes(tensor):
    # A clone binds exactly this logical tensor's bytes even for storage-offset views.
    return bytes(tensor.detach().contiguous().clone().untyped_storage())


def apply_reference(torch, name, value):
    function = getattr(torch.nn.functional, name)
    if name == "elu":
        return function(value, alpha=0.5)
    if name in ("hardshrink", "softshrink"):
        return function(value, lambd=0.5)
    return function(value)


def command(name, handle):
    values = (3, SELECTORS[name], handle)
    if name in ("elu", "hardshrink", "softshrink"):
        values += (struct.unpack("<Q", struct.pack("<d", 0.5))[0],)
    return values


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized native/reference matrix")
    args.output.mkdir(parents=True, exist_ok=False)
    project = load(HERE / "project.py", "composition1009_project")
    watched = project.verify_inputs()
    q = load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py", "composition1009_helpers", HELPERS)
    ctx = q.helpers()
    wire, prod, count, life, Memory, old = (ctx[key] for key in ("wire", "prod", "count", "life", "Memory", "old"))
    common = load(ROOT / "tools/current_runtime/unified_cpu/qualify.py", "composition1009_build_reader", COMMON)
    built, entities = common.admit_build(ROOT, args.build)
    second, second_entities = common.admit_build(ROOT, args.second_build)
    need(args.build != args.second_build and built["source_sha256"] == second["source_sha256"]
         and built["native_sha256"] == second["native_sha256"] and built["units"] == second["units"]
         and built["functions"] == second["functions"] == 1009,
         "two actual complete1009 source/object/ELF identities")
    source = (args.build / "runtime.hepta").read_bytes()
    admission = project.verify_parent(args.parent_source.read_bytes(), source)
    save(args.output / "source-admission.json", admission)
    watched.update(entities)
    watched.update(second_entities)
    for module in (q, common, *ctx["modules"]):
        path = Path(module.__file__).resolve()
        watched[path] = path.read_bytes()
    for path in (Path(__file__).resolve(), args.parent_source, args.install_report):
        watched[path] = path.read_bytes()
    oracle = args.output / "oracle"
    oracle.mkdir()
    _, provenance = prod.observe(ROOT, oracle, args.install_report, [])
    need(len(provenance) == 11 and all(type(value) is bool and value for value in provenance.values()),
         "all original eleven fixed-Torch provenance predicates")
    import torch
    need(torch.get_num_threads() == 1 and torch.backends.cpu.get_cpu_capability() == "AVX2",
         "original AVX2 single-thread reference contract")
    owners = q.Owners(args.output)
    Capture = q.capture_session_class(wire)
    completed = []
    native = None
    try:
        for geometry_index, (label, shape, strides, offset, span) in enumerate(GEOMETRIES):
            native = Capture(args.build / "heptatorch", args.output / ("native-%02d" % geometry_index), owners)
            count.initialize(prod, wire, native, Memory, life)
            for chain_index, chain in enumerate(CHAINS):
                native.phase = "composition-%03d" % len(completed)
                save(args.output / "current-case.json", dict(index=len(completed), geometry=label, chain=chain))
                baseline = life.counts(native.owner(), Memory)
                values = [-4.0, -3.0, -1.25, -0.5, -0.125, 0.0, 0.125, 0.5, 1.25, 3.0, 4.0]
                raw = struct.pack("<" + "f" * span, *[values[(index + chain_index) % len(values)] for index in range(span)])
                root = prod.create(wire, native, 0, (span,), raw, 1)
                root_meta = prod.meta(wire, native, root)
                view = native.run([old.view_packet(wire, root, shape, strides, offset)])[0]["value"]
                need(native.run([(93, view)])[0]["value"] == 1, "retain actual source view")
                py_root = torch.tensor(list(struct.unpack("<" + "f" * span, raw)), dtype=torch.float32, requires_grad=True)
                py_value = torch.as_strided(py_root, shape, strides, offset)
                py_view = py_value
                py_view.retain_grad()
                handle = view
                outputs = []
                expected_stages = []
                n = math.prod(shape)
                for operation in chain:
                    previous_meta = prod.meta(wire, native, handle)
                    handle = native.run([command(operation, handle)])[0]["value"]
                    outputs.append(handle)
                    py_value = apply_reference(torch, operation, py_value)
                    meta = prod.meta(wire, native, handle)
                    physical, node = prod.physical(native, Memory, handle, meta)
                    logical = native.run([(98, handle, 0, n)])[0]
                    need(meta["rank"] == len(shape) and tuple(meta["shape"][:len(shape)]) == shape
                         and tuple(meta["strides"][:len(shape)]) == py_value.stride()
                         and node[72] == 0 and meta["requires_grad"] == 1
                         and meta["storage_offset"] == py_value.storage_offset() == 0
                         and meta["version"] == py_value._version == 0
                         and meta["storage_id"] != previous_meta["storage_id"]
                         and meta["version_id"] != previous_meta["version_id"],
                         "complete stage output metadata and fresh Storage/Version: " + operation)
                    wanted_logical = tensor_bytes(py_value)
                    wanted_physical = bytes(py_value.untyped_storage())
                    need(logical["value"] == n and logical["payload"] == wanted_logical
                         and physical == wanted_physical, "exact stage output words: " + operation)
                    expected_stages.append(dict(operation=operation, shape=shape, strides=py_value.stride(),
                        logical_hex=wanted_logical.hex(), physical_hex=wanted_physical.hex(), metadata=meta))
                seed_values = [(-1.0 if index % 2 else 0.5) for index in range(n)]
                seed_raw = struct.pack("<" + "f" * n, *seed_values)
                seed = prod.create(wire, native, 0, shape, seed_raw, 0)
                py_seed = torch.tensor(seed_values, dtype=torch.float32).reshape(shape)
                py_value.backward(py_seed)
                need(native.run([(29, handle, seed)])[0]["value"] == 1, "composed native first backward")
                got = native.run([(11, root)])[0]
                expected_gradient = tensor_bytes(py_root.grad)
                need(got["value"] == span and got["payload"] == expected_gradient,
                     "exact composed root cotangents including storage gaps")
                retained = native.run([(91, view)])[0]["value"]
                retained_words = native.run([(98, retained, 0, n)])[0]
                need(retained_words["value"] == n and retained_words["payload"] == tensor_bytes(py_view.grad),
                     "exact composed retained source-view cotangents")
                need(prod.meta(wire, native, root) == root_meta
                     and prod.physical(native, Memory, root, root_meta)[0] == raw,
                     "composed forwards/backward preserve original source bytes and version")
                releases = native.run([(41, value) for value in [retained, seed, *reversed(outputs), view, root]])
                need(all(row["value"] == 1 for row in releases), "every graph/gradient/input public release")
                terminal = life.counts(native.owner(), Memory)
                life.assert_results(baseline, terminal, 0)
                completed.append(dict(index=len(completed), geometry=label, chain=chain, stages=expected_stages,
                    root_gradient_hex=expected_gradient.hex(), retained_gradient_hex=tensor_bytes(py_view.grad).hex(),
                    terminal_counts=terminal))
            native.phase = "terminal-owner-audit"
            need(native.run([(53,)])[0]["value"] == 1, "complete final native owner audit")
            native.finish()
            need(native.exit_code == 0, "native process completed successfully")
            native = None
            save(args.output / "cases.json", completed)
            print(json.dumps(dict(completed=len(completed), total=len(GEOMETRIES) * len(CHAINS))), flush=True)
        need(len(completed) == 180, "all25 ordered operation pairs and five triple chains on six geometries")
        need(all(path.read_bytes() == raw for path, raw in watched.items()), "all executed inputs unchanged")
        report = dict(schema="heptatorch.canonical1009-activation-composition.v1", status="PASS_FOCUSED_COMPOSITION",
            functions=1009, cases=len(completed), first_backwards=len(completed), geometries=len(GEOMETRIES),
            ordered_pairs=25, triple_chains=5, source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
            original_eleven_reference_checks=provenance, input_pins={str(path): sha(raw) for path, raw in watched.items()},
            owner_files=owners.records, native_executed=True, Torch_executed=True,
            full_reference_custody_replayed=False, independent_physical_readback_completed=False,
            replaces_original_hard1044=False, full_pytorch_rewrite_complete=False)
        save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "cases", "source_sha256", "native_sha256")}))
        return report
    except BaseException:
        save(args.output / "partial-cases.json", completed)
        save(args.output / "failure.json", dict(status="FAIL", completed=len(completed), traceback=traceback.format_exc()))
        raise
    finally:
        if native is not None and native.poll() is None:
            native.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).absolute())
    run(parser.parse_args())


if __name__ == "__main__":
    main()
