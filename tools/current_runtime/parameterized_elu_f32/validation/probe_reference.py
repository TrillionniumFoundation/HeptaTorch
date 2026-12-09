#!/usr/bin/env python3
"""Actual fixed CPU ELU observations; no native qualification is claimed."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import runpy
import struct
import sys
import traceback

CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORACLE = "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
LOCK = "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
WORDS = (0xff800000, 0xc2d00000, 0xc1a00000, 0xc18aa123, 0xc1851592,
         0xc1851591, 0xc1200000, 0xc0000000, 0xbf800000, 0xbf317218,
         0xbf000000, 0xb3800000, 0x80800000, 0x80000001, 0x80000000,
         0x00000000, 0x00000001, 0x00800000, 0x33800000, 0x3f000000,
         0x3f800000, 0x7f800000, 0x7fc00042, 0xffc000ef, 0x7f800123, 0xff800456)
ALPHAS = (0, 0x8000000000000000, 0x3fb999999999999a, 0xbfb999999999999a,
          0x3ff0000000000000, 0xbff0000000000000, 0x4000000000000000,
          1, 0x3690000000000000, 0x47efffffe0000000, 0x47f0000000000000,
          0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000042,
          0xfff80000000000ef, 0x7ff8deadbeef1234)
SEEDS = (0x3f800000, 0xc0000000, 0, 0x80000000, 0x00000001,
         0x7fc00042, 0xffc000ef, 0x7f800000, 0xff800000)

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")

def read(path, expected=None):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, "source identity: " + str(path))
    return raw

def module(path, name, expected):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def cases():
    rows = []
    lengths = (0, 1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 65)
    for alpha in ALPHAS:
        for n in lengths:
            for stride in (1, 2):
                for pattern in ("mixed", "negative"):
                    for seed_mode in ("contiguous", "broadcast"):
                        values = WORDS if pattern == "mixed" else WORDS[:15]
                        words = [values[(i * 7 + n) % len(values)] for i in range(n)]
                        seeds = [SEEDS[(i * 5 + n) % len(SEEDS)] for i in range(n)]
                        if seed_mode == "broadcast":
                            seeds = [0xffc000ef] * n
                        rows.append(dict(index=len(rows), alpha_u64=alpha, length=n,
                                         input_stride=stride, pattern=pattern,
                                         seed_mode=seed_mode, input_u32=words, seed_u32=seeds))
    need(len(rows) == 1536, "literal research case count")
    return rows

def tensor(torch, words):
    if not words:
        return torch.empty((0,), dtype=torch.float32)
    return torch.frombuffer(bytearray(struct.pack("<" + "I" * len(words), *words)),
                            dtype=torch.float32).clone()

def raw(torch, value):
    if value.numel() == 0:
        return ""
    return value.detach().clone(memory_format=torch.contiguous_format).view(torch.uint8).numpy().tobytes().hex()

def geometry(value):
    return dict(shape=list(value.shape), strides=list(value.stride()),
                storage_offset_bytes=value.storage_offset() * 4, version=value._version,
                requires_grad=value.requires_grad, storage_bytes=value.untyped_storage().nbytes())

def observe(torch, spec):
    n, stride = spec["length"], spec["input_stride"]
    width = 0 if n == 0 else (n - 1) * stride + 1
    physical = [0x40a00000] * width
    physical[::stride] = spec["input_u32"]
    root = tensor(torch, physical).requires_grad_()
    view = torch.as_strided(root, (n,), (stride,), 0)
    view.retain_grad()
    alpha = struct.unpack("<d", struct.pack("<Q", spec["alpha_u64"]))[0]
    row = dict(index=spec["index"], input=geometry(view), physical_input_hex=raw(torch, root))
    try:
        out = torch.nn.functional.elu(view, alpha=alpha, inplace=False)
    except (RuntimeError, OverflowError) as exc:
        row["forward_exception"] = dict(type=type(exc).__name__, message=str(exc))
        row["input_after_hex"] = raw(torch, root)
        need(row["input_after_hex"] == row["physical_input_hex"], "failed forward preserves input")
        return row
    row["output"] = geometry(out)
    row["output_hex"] = raw(torch, out)
    if spec["seed_mode"] == "broadcast":
        seed_root = tensor(torch, [0xffc000ef])
        seed = torch.as_strided(seed_root, (n,), (0,), 0)
    else:
        seed = tensor(torch, spec["seed_u32"])
    row["seed"] = geometry(seed)
    row["seed_hex"] = raw(torch, seed)
    out.backward(seed, retain_graph=True)
    row["root_gradient_hex"] = raw(torch, root.grad)
    row["retained_gradient_hex"] = raw(torch, view.grad)
    row["root_gradient"] = geometry(root.grad)
    row["retained_gradient"] = geometry(view.grad)
    need(raw(torch, root) == row["physical_input_hex"] and root._version == view._version == 0,
         "out-of-place ELU and backward preserve source")
    return row

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    R = args.repository.resolve(strict=True)
    O = args.output.absolute()
    O.mkdir(parents=True, exist_ok=False)
    complete = []
    try:
        need(__debug__ and not sys.flags.optimize and Path.cwd().resolve() == R,
             "unchanged strict original reference environment")
        support = R / "tests/pytorch_oracle.py"
        lock = R / "compatibility/pytorch-oracle-lock.json"
        watched = {Path(__file__).resolve(): read(__file__), support: read(support, ORACLE),
                   lock: read(lock, LOCK), R / "tests/pinned_reference_custody.py":
                   read(R / "tests/pinned_reference_custody.py", CUSTODY)}
        custody = module(R / "tests/pinned_reference_custody.py", "elu_research_custody", CUSTODY)
        capsule = O / "reference-capsule"
        capsule.mkdir()
        capture = custody.begin_torch_capture(capsule)
        previous = sys.argv
        try:
            sys.argv = [str(support), str(O / "NO_NATIVE_EXECUTABLE"), str(O / "oracle-error.json"), str(lock)]
            original = runpy.run_path(str(support), run_name="heptatorch_elu_research_original_reference")
        finally:
            sys.argv = previous
            custody.finish_torch_capture(capture)
        torch, provenance = original["torch"], original["PROVENANCE"]
        need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
             and all(provenance["checks"].values()), "original eleven strict provenance predicates")
        need(torch.__version__ == "2.15.0+cpu" and torch.version.git_version ==
             "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
             torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1,
             "fixed wheel CPU backend and thread count")
        dump(O / "oracle-provenance.json", provenance)
        receipt = custody.record_reference(R, capsule, torch, provenance, False)
        need(all(row["bytes"] == 0 for row in receipt["import_streams"].values()), "empty actual import streams")
        installed = custody.capture_wheel_entities(R, capsule, receipt["actual_process"])
        declared = cases()
        dump(O / "cases.json", declared)
        with (O / "observations.jsonl").open("x") as out:
            for spec in declared:
                dump(O / "current-case.json", spec)
                row = observe(torch, spec)
                out.write(json.dumps(row, sort_keys=True) + "\n")
                out.flush()
                complete.append(row)
                if len(complete) % 256 == 0:
                    print(json.dumps(dict(stage="actual-ELU-research-reference", completed=len(complete), total=len(declared))), flush=True)
        custody.finish_wheel_entities(installed, custody.actual_process(Path(__file__).resolve()))
        sources = {}
        (O / "source-inputs").mkdir()
        for path, before in watched.items():
            need(read(path) == before, "source unchanged")
            destination = O / "source-inputs" / (sha(before) + ".bin")
            destination.write_bytes(before)
            sources[str(path)] = dict(bytes=len(before), sha256=sha(before), snapshot=str(destination.relative_to(O)))
        dump(O / "source-input-manifest.json", sources)
        libraries = {}
        for line in Path("/proc/self/maps").read_text().splitlines():
            part = line.split(maxsplit=5)
            if len(part) == 6 and part[5].startswith("/") and "/libm.so" in part[5]:
                path = Path(part[5]).resolve(strict=True)
                value = path.read_bytes()
                libraries[str(path)] = dict(bytes=len(value), sha256=sha(value))
        result = dict(schema="heptatorch.parameterized-elu-f32.reference-research.v1",
            status="PASS_FIXED_TORCH_ELU_OBSERVATION_CAPTURE", cases=len(complete),
            forward_successes=sum("output_hex" in row for row in complete),
            forward_refusals=sum("forward_exception" in row for row in complete),
            source_sha256=sha(read(__file__)), cases_sha256=sha(read(O / "cases.json")),
            observations_sha256=sha(read(O / "observations.jsonl")),
            actual_process=receipt["actual_process"], original_eleven_checks_unchanged=True,
            installed_reference_custody=True, native_executed=False, native_qualification_claimed=False,
            backend="AVX2", threads=1, libc=platform.libc_ver(), loaded_libm=libraries,
            scope="Public out-of-place F32 ELU alpha only, scalar/vector/broadcast research observations; no native implementation is inferred from this capture.")
        dump(O / "report.json", result)
        print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException as exc:
        dump(O / "failure.json", dict(status="FAIL", completed=len(complete), exception=repr(exc), traceback=traceback.format_exc()))
        raise

if __name__ == "__main__":
    main()
