"""Run and reread only the existing cache24 and Owner-diagnostic10 SOURCE controls."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

PREFIX = "continuation/f64_shared_leaf_gradient_version_v1/workflow-v1/"
UTILITY = {
    "path": "continuation/i64_incremental_native_v1/apply_composition.py",
    "blob_sha": "0091a90b0ff5c4d8b38ed9b50b091fdf45e1d4c1",
    "bytes": 24553,
    "sha256": "64e33a18a17607025d71fac8169def42442b9717555b834e7277c91c671aa00a"
}
CACHE = {
    "path": "continuation/private_reference_cache_v1/source_controls.py",
    "blob_sha": "0d627cfb88a7768bb913af4c4ce4aeb905edf311",
    "bytes": 14648,
    "sha256": "9a34cf2eadffd441ebcd151f348bf533c3c0226a1720a10c1a4ea12c2f29ea3c"
}
NATIVE = {
    "path": "continuation/f64_shared_leaf_gradient_version_v1/profile-native-v1/native_backward.py",
    "blob_sha": "d43aa4556b1e36d0ffc0aa201c7bc067a9291338",
    "bytes": 67316,
    "sha256": "b3104e4c61f3c409ee16ead1976711bc91f2261f32ff16a46a67395a3b765456"
}
SCHEMA = "heptatorch.f64-private-leaf.existing-runtime-controls.v1"
STATUS = "PASS_COMPLETE_EXISTING_CACHE24_AND_OWNER_DIAGNOSTIC10_SOURCE_ONLY"


def bootstrap(repository, input_path, input_sha256):
    root, input_path = Path(repository).absolute(), Path(input_path).absolute()
    path = root / UTILITY["path"]
    raw = path.read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if got != {key: UTILITY[key] for key in got}:
        raise ValueError("complete original utility before project module load")
    A = types.ModuleType("f64_leaf_existing_control_utility")
    A.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
           and sys.flags.optimize == 0 and __debug__, "original isolated CPython3.12 SOURCE flags")
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and Path.cwd() == root
           and input_path == root / PREFIX / "workflow-input.json", "complete fixed SOURCE roots")
    custody = A.Custody()
    custody.read(path, UTILITY, 1 << 20)
    whole = custody.read(input_path, limit=1 << 20)
    A.need(A.identity(whole)["sha256"] == input_sha256, "whole caller-bound workflow contract")
    W = A.decode(whole)
    A.need(W["schema"] == "heptatorch.f64-shared-leaf-gradient-version.workflow-input.v1"
           and A.same(W["programs"]["native_utility"], UTILITY)
           and A.same(W["programs"]["private_cache_source"], CACHE)
           and A.same(W["programs"]["native"], NATIVE), "exact existing control providers")
    own = W["programs"]["runtime_controls"]
    A.need(root / own["path"] == Path(__file__).absolute(), "actual current SOURCE provider path")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    modules = {}
    for role, pin in (("cache", CACHE), ("native", NATIVE)):
        modules[role] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                     root / pin["path"], "f64_leaf_existing_" + role)
    return A, custody, root, W, modules


def read_source(A, custody, root, modules, output):
    output = Path(output).absolute()
    raw = custody.read(output / "report.json", limit=4 << 20)
    value = A.decode(raw)
    cache = modules["cache"].read_source(A, custody, root, output / "cache")
    owner = modules["native"].owner_cleanup_source_controls(A)
    owner_raw = custody.read(output / "owner-cleanup-source.json", limit=4 << 20)
    A.need(A.same(value["cache"], cache) and A.same(value["owner"], owner)
           and A.same(A.decode(owner_raw), owner)
           and value["schema"] == SCHEMA and value["status"] == STATUS
           and value["original_control_count"] == 34
           and cache["value"]["control_count"] == 24
           and owner["control_count"] == 10
           and value["actual_CPython"] is True and value["actual_HIA"] is False
           and value["actual_Torch"] is False and value["native_numeric_qualification"] is False
           and value["full_PyTorch_qualification"] is False,
           "all existing cache24 and diagnostic10 controls rederived without native qualification")
    custody.stable()
    return dict(report=dict(path=str(output / "report.json"), **A.identity(raw)), value=value)


def run_source(A, custody, root, modules, output):
    output = Path(output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and not output.is_relative_to(root), "fresh external original-controls output")
    output.mkdir(mode=0o700)
    cache = A.decode(A.encode(modules["cache"].run_source(A, custody, root, output / "cache")))
    A.need(A.same(cache, modules["cache"].read_source(A, custody, root, output / "cache")),
           "original cache run and complete stopped reader agree")
    owner = A.decode(A.encode(modules["native"].owner_cleanup_source_controls(A)))
    A.put(output / "owner-cleanup-source.json", A.encode(owner))
    value = dict(schema=SCHEMA, status=STATUS, cache=cache, owner=owner, original_control_count=34,
        actual_CPython=True, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
    A.put(output / "report.json", A.encode(value))
    return read_source(A, custody, root, modules, output)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, W, modules = bootstrap(args.repository, args.input, args.input_sha256)
    result = (run_source if args.mode == "run" else read_source)(
        A, custody, root, modules, Path(args.output).absolute())
    print(json.dumps(dict(status=result["value"]["status"], report=result["report"],
                          original_control_count=34), sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
