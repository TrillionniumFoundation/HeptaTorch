#!/usr/bin/env python3
"""Stress normal clone gradients across leaf/seed layouts with original14/Owner observers."""
import argparse
import gzip
import hashlib
import importlib.util
import inspect
import itertools
import json
import math
from pathlib import Path
import struct
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def canonical(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.insert(0, stride)
        stride *= max(size, 1)
    return result


def cases():
    geometry = (
        ("scalar", [], [], 0, 1),
        ("permutation", [2, 3], [1, 2], 0, 6),
        ("holes", [2, 3], [8, 2], 1, 16),
        ("singleton", [1, 2, 3], [99, 3, 1], 1, 7),
        ("singleton-zero", [2, 1, 3], [3, 0, 1], 1, 7),
        ("empty-vector", [0], [7], 0, 0),
        ("empty-rank4", [1, 0, 3, 1], [99, 8, 2, 0], 0, 0),
        ("expanded-leaf", [2, 3], [0, 1], 0, 3),
    )
    for dtype in (5, 6):
        for name, shape, strides, offset, storage in geometry:
            count = math.prod(shape)
            for seed_kind in ("contiguous", "transposed", "holes"):
                seed_strides = canonical(shape)
                if seed_kind == "transposed":
                    step = 1
                    seed_strides = []
                    for size in shape:
                        seed_strides.append(step)
                        step *= max(size, 1)
                elif seed_kind == "holes":
                    seed_strides = [2 * value for value in seed_strides]
                seed_offset = int(seed_kind == "holes" and count > 0)
                seed_storage = 0 if not count else seed_offset + 1 + sum((n - 1) * s for n, s in zip(shape, seed_strides))
                for retain in (False, True):
                    yield dict(name=f"d{dtype}-{name}-{seed_kind}-retain{int(retain)}", dtype=dtype,
                               shape=shape, depth=2, retain=retain,
                               values=[float(i % 4 - 2) for i in range(count)],
                               seed=[(i + 1) / 4 for i in range(count)],
                               leaf_layout=dict(strides=strides, offset=offset, storage=storage),
                               seed_layout=dict(strides=seed_strides, offset=seed_offset, storage=seed_storage))


def physical(dtype, shape, layout, values):
    raw = bytearray(b"\x55\x35" * layout["storage"])
    for coordinates, value in zip(itertools.product(*(range(size) for size in shape)), values):
        offset = layout["offset"] + sum(i * stride for i, stride in zip(coordinates, layout["strides"]))
        if dtype == 5:
            encoded = struct.pack("<e", value)
        else:
            encoded = struct.pack("<f", value)[2:]
        raw[offset * 2:offset * 2 + 2] = encoded
    return bytes(raw)


def reference(project, oracle_root, output):
    shared = load(HERE / "qualify108.py", "layout96_original_eleven")
    torch, proof = shared.provenance(oracle_root, output)
    collector_path = project / "tests/lowrank_half_clone108_reference_v1/collect.py"
    collector = load(collector_path, "layout96_original_halfclone_collector")
    original = inspect.getsource(collector.observe_case)
    replacements = (
        ("leaf=torch.tensor(recipe['values'],dtype=dtype).reshape(shape).clone().requires_grad_(True)",
         "leaf=make_layout_tensor(torch,recipe,'leaf_layout','values').requires_grad_(True)"),
        ("seed=torch.tensor(recipe['seed'],dtype=dtype).reshape(shape).clone()",
         "seed=make_layout_tensor(torch,recipe,'seed_layout','seed')"),
    )
    derived = original
    for before, after in replacements:
        assert derived.count(before) == 1 and after not in derived
        derived = derived.replace(before, after)
    inverse = derived
    for before, after in reversed(replacements):
        inverse = inverse.replace(after, before)
    assert inverse == original
    def make_layout_tensor(torch, recipe, layout_name, value_name):
        layout = recipe[layout_name]
        raw = physical(recipe["dtype"], recipe["shape"], layout, recipe[value_name])
        words = list(struct.unpack("<" + "H" * (len(raw) // 2), raw))
        backing = torch.tensor(words, dtype=torch.uint16).view(torch.float16 if recipe["dtype"] == 5 else torch.bfloat16)
        return torch.as_strided(backing, recipe["shape"], layout["strides"], layout["offset"]).detach()
    snapshot_original = inspect.getsource(collector.snapshot)
    snapshot_before = "logical=bytes(value.detach().reshape(-1).contiguous().view(torch.uint8).tolist())"
    snapshot_after = "logical=b'' if value.numel()==0 else bytes(value.detach().reshape(-1).contiguous().view(torch.uint8).tolist())"
    assert snapshot_original.count(snapshot_before) == 1
    snapshot_derived = snapshot_original.replace(snapshot_before, snapshot_after)
    assert snapshot_derived.replace(snapshot_after, snapshot_before) == snapshot_original
    namespace = dict(vars(collector), make_layout_tensor=make_layout_tensor)
    exec(compile(snapshot_derived, "<original-snapshot-empty-logical-bytes>", "exec"), namespace)
    exec(compile(derived, "<original-observe-case-two-layout-input-substitutions>", "exec"), namespace)
    observe = namespace["observe_case"]
    rows = []
    for index, recipe in enumerate(cases()):
        row = observe(torch, recipe)
        assert row["status"] == "PASS_NORMAL_ACTUAL_TORCH_HALF_CLONE"
        raw = json.dumps(row, sort_keys=True).encode()
        compressed = gzip.compress(raw, compresslevel=1, mtime=0)
        name = "%03d.json.gz" % index
        (output / name).write_bytes(compressed)
        rows.append(dict(index=index, recipe=recipe, name=name, raw=pin(raw), compressed=pin(compressed)))
    assert len(rows) == 96
    report = dict(status="PASS_FRESH_LAYOUT96_REFERENCE_ORIGINAL11", cases=96, rows=rows, provenance=proof,
                  original_collector=pin(collector_path.read_bytes()),
                  observation_derivation=dict(original=pin(original.encode()), derived=pin(derived.encode()),
                                              replacements=replacements, complete_inverse=True),
                  snapshot_derivation=dict(original=pin(snapshot_original.encode()), derived=pin(snapshot_derived.encode()),
                                           before=snapshot_before, after=snapshot_after, complete_inverse=True),
                  actual_Torch_executed=True, complete_fixed_private_environment_verified=False)
    save(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], cases=96)), flush=True)


def native(project, binary, reference_root, output, indices=None):
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    directory = project / "tests/lowrank_half_clone108_native2833_v1"
    driver, probe, wire, memory, life = [load(directory / (name + ".py"), "layout96_" + name)
                                        for name in ("driver", "probe", "protocol", "memory", "lifetime")]
    reference_raw = (reference_root / "report.json").read_bytes()
    reference_data = json.loads(reference_raw)
    assert reference_data["status"] == "PASS_FRESH_LAYOUT96_REFERENCE_ORIGINAL11"
    assert [row["recipe"] for row in reference_data["rows"]] == list(cases())
    image = pin(binary.read_bytes())
    rows, failures, fields = [], [], {}
    for binding in reference_data["rows"]:
        if indices is not None and binding["index"] not in indices:
            continue
        recipe = binding["recipe"]
        compressed = (reference_root / binding["name"]).read_bytes()
        assert pin(compressed) == binding["compressed"]
        raw = gzip.decompress(compressed)
        assert pin(raw) == binding["raw"]
        expected = json.loads(raw)
        class LayoutObserver(probe.Observer):
            creations = 0
            def create(self, spec):
                index = self.creations
                self.creations += 1
                assert index in (0, 1)
                layout = recipe["leaf_layout" if index == 0 else "seed_layout"]
                data = physical(recipe["dtype"], recipe["shape"], layout,
                                recipe["values" if index == 0 else "seed"])
                words = [recipe["dtype"], len(recipe["shape"]), layout["offset"], layout["storage"],
                         *recipe["shape"], *layout["strides"]]
                geo = struct.pack("<" + "Q" * len(words), *words)
                token = self.one((147, 1, 1, wire.Payload(geo), len(geo), wire.Payload(data), len(data), 0))["value"]
                if spec["requires"]:
                    self.one((202, 1, 1, token))
                return token, [token]
        proxy = SimpleNamespace(**{**vars(probe), "Observer": LayoutObserver})
        row = driver.one_case(binary, output / ("%03d" % binding["index"]), recipe, expected,
                              proxy, wire, memory, life)
        if row["status"] != "PASS_NORMAL108_CASE_ALL14_FIELDS_AND_OWNER":
            failures.append(binding["index"])
        for difference in row["differences"]:
            fields[difference["field"]] = fields.get(difference["field"], 0) + 1
        result = dict(index=binding["index"], name=recipe["name"], status=row["status"],
                      frames=row["frames"], owners=row["owners"], differences=len(row["differences"]),
                      exit_code=row["exit_code"], error=row["error"])
        rows.append(result)
        print(json.dumps(result), flush=True)
    assert pin(binary.read_bytes()) == image and (reference_root / "report.json").read_bytes() == reference_raw
    population = "LAYOUT96" if indices is None else "LAYOUT_SELECTED"
    report = dict(status=("PASS_" if not failures else "FAIL_") + population + "_STRICT14_OWNER",
                  cases=len(rows), planned_population=96, selected_indices=indices,
                  failures=failures, differences_by_field=fields, rows=rows,
                  frames=sum(row["frames"] for row in rows), owners=sum(row["owners"] for row in rows),
                  native=image, reference=pin(reference_raw), actual_native_executed=True,
                  runner=pin(Path(__file__).read_bytes()),
                  full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "failures", "differences_by_field", "frames", "owners")}), flush=True)
    assert not failures


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("reference", "native"), required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--oracle-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--indices", help="Optional comma-separated case indices for a targeted regression")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.mode == "reference":
        reference(args.project, args.oracle_root, args.output)
    else:
        indices = None if args.indices is None else sorted(set(int(value) for value in args.indices.split(",")))
        assert indices is None or indices and all(0 <= value < 96 for value in indices)
        native(args.project, args.binary, args.reference, args.output, indices)


if __name__ == "__main__":
    main()
