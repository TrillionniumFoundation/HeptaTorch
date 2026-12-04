#!/usr/bin/env python3
"""Replay pinned PR117 assertions on an explicitly bound common native image.

Only source/ELF/install identities and the declared legacy bias126-to133 wire
mapping change. A caller may supply a separately reported semantic successor;
the default replay preserves every original domain refusal.
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import traceback
import types


HERE = Path(__file__).resolve().parent
MAPPING_SHA256 = "6d40d9661adb4f0954844a74777b1c1facc9f5fe94d228f2ce71058417c65855"
ORIGINAL_INSTALL_SHA256 = "7f21f097a758b7c3be10ede0a33ec1c58437dd5fccffc7bbb45b6a24d6c9a6dc"
OUTER = "tools/current_runtime/opt_in_conv2d_spatial_fma/qualify.py"
FMA = "tools/current_runtime/opt_in_conv2d_cpu_fma/qualify.py"
INPUT_PINS = {
    "tools/current_runtime/opt_in_conv2d_spatial_fma/qualify.py": "d276d451f2778ed0aca5661a878a2ea08841cec62630098729741acd7c57e44c",
    "tools/current_runtime/opt_in_conv2d_cpu_fma/qualify.py": "d430800644c0e20ef51b358259fcd368b2a3f2d7e9c8322a2375dd4bfb125d29",
    "tools/current_runtime/opt_in_conv2d_cpu_route_slow_only/qualify.py": "79f779cbbb552efd438e845bf7d46a628fcd0a470adbdf2d1bbecde729a85fbb",
    "tools/current_runtime/opt_in_conv2d_cpu_route_n3/qualify.py": "5fd06d70e4b69d16a1195f9c591f3bf25f2bc21513d24f6b8ba17bd8a259038f",
    "tools/current_runtime/opt_in_conv2d_cpu_route/qualify.py": "9e4d3adb654dc39f787a51db0bcb91e7a81754d56dec92fd120d9d20f9817cb1",
    "tools/current_runtime/opt_in_conv2d_bias_first/qualify.py": "67a3e46781bd058953a0e7ef767e1bf606eada54ba596e3643ce9310951c0211",
    "tools/current_runtime/opt_in_conv2d_bias_rounding/qualify.py": "ff0b606108d0b94ea518166fb7372b4b0f0a2f0551bcfa1ebd39180885a9b978",
    "tools/current_runtime/opt_in_conv2d_bias/qualify.py": "55f3cb63f35ea3fbc2db917dfde14914bdfb4629a1c7ce2774f03e904835da9c",
    "tools/current_runtime/opt_in_conv2d/qualify.py": "9303b6f564d471881f5bcaf88e693f6911bbbe7a40ac0d4ad180f666f56a338c",
    "tools/current_runtime/opt_in_adaptive_avg_pool2d/qualify.py": "02e1f60fbced15bed3efe909173e22fcfc37a8c158a6e30c919b33d316bcc1cd",
    "tools/current_runtime/opt_in_adaptive_avg_pool2d/adaptive_pool.py": "983fd3358ba36ba4e556c6393a5d8dc394907ed1eccc27e016a9a93daeb0777c",
    "tools/current_runtime/opt_in_spatial_ad/qualify.py": "1279912d9540f20696aa8f91b1d752c4a810882ed4343075b50a26274f726b3e",
    "tools/current_runtime/opt_in_spatial_ad/qualification.json": "446c9b609ff81a0500c1cd39de99a893361b468a579fb06a4a722d2a16260747",
    "tools/current_runtime/opt_in_conv2d_cpu_fma/qualification-avx512.json": "1e9fec8fcff5a64ebe5165454e6ba8f1c0a078c25100952f19340e5ff937a5c6",
    "tools/current_runtime/opt_in_conv2d_cpu_fma/qualification-capped-avx2.json": "d15878cc331b1892a4225d7e6a9d54eaad4ae2f712f2d0fa9f9ac25be42c468e",
    "tests/integer_tensor_review/wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/integer_tensor_review/wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/half_logical/reference.py": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528",
    "tools/current_runtime/opt_in_spatial_ad/project.py": "5fb15ea0a77c698d0dadcf54145857e5715e257994063dc11857871f31689c1e"
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with Path(path).open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def once(raw, old, new):
    require(raw.count(old) == 1, "missing or ambiguous explicit adapter anchor")
    return raw.replace(old, new, 1)


def module_from_source(name, path, raw=None):
    module = types.ModuleType(name)
    module.__file__ = str(Path(path).resolve())
    exec(compile(Path(path).read_bytes() if raw is None else raw, module.__file__, "exec"),
         module.__dict__)
    return module


def load_mapping():
    path = HERE / "spatial_wire_mapping.py"
    require(file_sha(path) == MAPPING_SHA256, "wire mapping adapter changed")
    return module_from_source("explicit_legacy_spatial_mapping", path)


def child_scope(namespace, directory, image):
    """Called only by the explicit shim around the immutable spatial qualifier."""
    mapping = load_mapping()
    scope = mapping.MappingScope(Path(directory) / "spatial-mapping.jsonl.gz", (image,))
    scope.install_loader(namespace)
    return scope


class RetainedTemporaryDirectory:
    def __init__(self, root, *, prefix):
        self.name = tempfile.mkdtemp(prefix=prefix, dir=root)

    def __enter__(self):
        return self.name

    def __exit__(self, typ, value, traceback):
        return False


def json_value(value):
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, dict):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    return value


def bind_inputs(args):
    require(not sys.flags.optimize, "optimized assertions are forbidden")
    for digest in (args.source_sha256, args.elf_sha256):
        require(re.fullmatch(r"[0-9a-f]{64}", digest) is not None, "invalid image identity")
    repository = args.repo.resolve(strict=True)
    bound = {}
    for relative, expected in INPUT_PINS.items():
        path = repository / relative
        require(file_sha(path) == expected, "pinned qualifier input changed: " + relative)
        bound[path] = expected
    for name in ("binary", "source", "build_report", "spatial_base", "slow_base",
                 "baseline", "wheel", "install"):
        path = getattr(args, name).resolve(strict=True)
        require(path.is_file(), "regular input required: " + name)
        bound[path] = file_sha(path)
    require(bound[args.source.resolve()] == args.source_sha256, "wrong common source")
    require(bound[args.binary.resolve()] == args.elf_sha256, "wrong common executable")
    build = json.loads(args.build_report.read_bytes())
    require(build["status"] == "PASS_NATIVE_BUILD_ONLY"
            and build["source_sha256"] == args.source_sha256
            and build["native_sha256"] == args.elf_sha256,
            "build receipt is not bound to the actual candidate")
    require(build["compiler_sha256"] == "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
            and build["linker_sha256"] == "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
            "unexpected native toolchain")
    for name, expected in (
        ("spatial_base", "41d17a95bdc89b37bd9050c63372a244497c32114b7ef9c2366f5340fc3e380c"),
        ("slow_base", "6d4f452a6fb1d5db9bab6840ff23aa8a6e5ba624d44abf0cfb63b71e658d72e7"),
        ("baseline", "ef82340209edc4dfb8d7ed0ecbc65e144fe26078cb29a0ba327798533476e86e"),
    ):
        require(bound[getattr(args, name).resolve()] == expected, "wrong exact parent: " + name)
    bound[Path(__file__).resolve()] = file_sha(__file__)
    mapping_path = HERE / "spatial_wire_mapping.py"
    require(file_sha(mapping_path) == MAPPING_SHA256, "mapping source changed")
    bound[mapping_path] = MAPPING_SHA256
    return repository, bound, build


def run_bound(args, customize=None):
    repository, bound, build = bind_inputs(args)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    retained = output / "retained"
    retained.mkdir()
    mapping = load_mapping()
    scope = mapping.MappingScope(output / "physical-wire.jsonl.gz", (args.elf_sha256,))
    report = {
        "schema": "heptatorch.explicit-common-spatial-fma-replay.v1",
        "status": "RUNNING",
        "mode": args.mode,
        "source_sha256": args.source_sha256,
        "native_sha256": args.elf_sha256,
        "functions": build["functions"],
        "build_receipt_sha256": file_sha(args.build_report),
        "original_qualifier_sha256": INPUT_PINS[OUTER],
        "original_fma_qualifier_sha256": INPUT_PINS[FMA],
        "mapping_sha256": MAPPING_SHA256,
        "frozen_source_elf_gate_claimed": False,
        "historical_qualification_transferred": False,
        "full_pytorch_qualification": False,
        "receipt_identity_changes": [],
        "measure_failure": None,
    }
    install_sha = file_sha(args.install)
    raw_outer = (repository / OUTER).read_bytes()
    patched = once(raw_outer,
        b'wire.need(actual==expected,"spatial replay changed beyond exact candidate identity")',
        b'wire.need(receipt_equal("spatial",actual,expected),"spatial replay changed beyond exact candidate identity")')
    patched = once(patched,
        b'wire.need(actual==json.loads(promised),"complete FMA replay changed beyond candidate identity")',
        b'wire.need(receipt_equal("fma",actual,json.loads(promised)),"complete FMA replay changed beyond candidate identity")')
    shim = (
        "import importlib.util as _iu\n"
        "_spec=_iu.spec_from_file_location('explicit_spatial_child'," + repr(str(Path(__file__).resolve())) + ")\n"
        "_adapter=_iu.module_from_spec(_spec); _spec.loader.exec_module(_adapter)\n"
        "_out=pathlib.Path(sys.argv[sys.argv.index('--output')+1]).parent\n"
        "_scope=_adapter.child_scope(ns,_out,ns['ELF'])\n"
        "try:\n    ns['main']()\n"
        "finally:\n"
        "    _scope.close()\n"
        "    _adapter.write_json(_out/'spatial-mapping.json',_scope.summary())\n"
    ).encode()
    patched = once(patched, b"ns['main']()\n", shim)
    report["executed_outer_source_sha256"] = sha(patched)
    outer = module_from_source("explicit_common_spatial_fma", repository / OUTER, patched)
    outer.ELF, outer.SOURCE = args.elf_sha256, args.source_sha256
    hook = customize(outer, args, output, report) if customize is not None else None
    outer.wire, outer.custody = outer.fma.wire, outer.fma.custody

    def receipt_equal(kind, actual, expected):
        observed = copy.deepcopy(actual)
        branch = "oracle" if kind == "spatial" else "reference"
        require(observed[branch]["install_report_sha256"] == install_sha,
                "actual install receipt identity changed")
        require(expected[branch]["install_report_sha256"] == ORIGINAL_INSTALL_SHA256,
                "unexpected original install receipt")
        report["receipt_identity_changes"].append({
            "report": kind, "field": branch + ".install_report_sha256",
            "actual": install_sha, "original": ORIGINAL_INSTALL_SHA256})
        observed[branch]["install_report_sha256"] = ORIGINAL_INSTALL_SHA256
        if hook is not None:
            hook(kind, observed, expected)
        write_json(output / (kind + "-comparison-actual.json"), actual)
        write_json(output / (kind + "-comparison-normalized.json"), observed)
        write_json(output / (kind + "-comparison-expected.json"), expected)
        return observed == expected

    outer.receipt_equal = receipt_equal
    temp_factory = lambda **kwargs: RetainedTemporaryDirectory(retained, **kwargs)
    outer.tempfile = types.SimpleNamespace(TemporaryDirectory=temp_factory)
    outer.fma.tempfile = types.SimpleNamespace(TemporaryDirectory=temp_factory)
    original_run = outer.fma.run

    def capture_fma(*positional, **keyword):
        result = original_run(*positional, **keyword)
        write_json(output / "actual-fma-report.json", result)
        return result

    outer.fma.run = capture_fma
    original_measure = outer.fma.prior.measure
    measurements = (output / "measurements.jsonl").open("x")
    measurement_count = 0

    def capture_measure(executable, geometry, raw, target, **options):
        nonlocal measurement_count
        measurement_count += 1
        row = {
            "measurement": measurement_count,
            "native_sha256": scope.image(executable),
            "geometry": json_value(geometry),
            "input_hex": [item.hex() for item in raw],
            "target": json_value(target),
            "options": json_value(options),
        }
        try:
            result = original_measure(executable, geometry, raw, target, **options)
        except Exception as error:
            row.update(error_type=type(error).__name__, error=str(error))
            report["measure_failure"] = row
            measurements.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
            measurements.flush()
            raise
        row["result"] = json_value(result)
        measurements.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
        return result

    outer.fma.prior.measure = capture_measure
    write_json(output / "qualification.json", report)
    try:
        with scope:
            scope.install_adaptive(outer.fma.wire)
            scope.install_loader(outer.__dict__)
            actual = outer.run(
                args.binary.resolve(), args.source.resolve(),
                args.spatial_base.resolve(), args.slow_base.resolve(),
                args.baseline.resolve(), args.wheel.resolve(), args.install.resolve(),
                repository, args.mode)
        require(actual["exact_fma_native_word_count"] == 1800
                and len(actual["mixed_single_session"]) == 8,
                "complete original FMA and mixed-owner census changed")
        require(actual["exact_spatial"]["native_data_frames"] == 3534
                and actual["exact_spatial"]["ad_cases"] == 20
                and actual["exact_spatial"]["exceptional_runs"] == 257,
                "complete original spatial/AD census changed")
        child_reports = sorted(retained.glob("*/spatial-mapping.json"))
        require(len(child_reports) == 1, "missing original spatial child mapping")
        child = json.loads(child_reports[0].read_bytes())
        require(scope.mapped_records == 4 and child["mapped_records"] == 20,
                "legacy bias-first mapping census changed")
        report.update(status="PASS_ORIGINAL_ASSERTIONS_WITH_EXPLICIT_BINDINGS",
                      actual=actual, child_mapping=child,
                      original_numerical_owner_ad_assertions_retained=True)
        return report
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        (output / "failure.txt").write_text(traceback.format_exc())
        raise
    finally:
        scope.close()
        outer.fma.prior.measure = original_measure
        measurements.close()
        report["mapping"] = scope.summary()
        report["measurement_count"] = measurement_count
        report["measurements_sha256"] = file_sha(output / "measurements.jsonl")
        report["environment"] = {
            "python": sys.version,
            **{key: os.environ.get(key) for key in
               ("ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                "ONEDNN_MAX_CPU_ISA", "DNNL_MAX_CPU_ISA", "MKL_CBWR")}}
        report["inputs_unchanged"] = all(file_sha(path) == digest for path, digest in bound.items())
        report["bound_input_sha256"] = {str(path): digest for path, digest in bound.items()}
        if not report["inputs_unchanged"]:
            report["status"] = "FAIL_INPUT_CHANGED"
        write_json(output / "qualification.json", report)
        require(report["inputs_unchanged"], "qualification input changed during execution")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "binary", "source", "build-report", "spatial-base",
                 "slow-base", "baseline", "wheel", "install", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--source-sha256", required=True)
    p.add_argument("--elf-sha256", required=True)
    p.add_argument("--mode", type=int, choices=(0, 1), required=True)
    return p


def main():
    args = parser().parse_args()
    result = run_bound(args)
    print(json.dumps({key: result[key] for key in
                      ("status", "mode", "source_sha256", "native_sha256",
                       "measurement_count", "inputs_unchanged")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
