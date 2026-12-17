"""Pinned identities for the F32/F64 unary Torch collector."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import zipfile

TORCH_VERSION = "2.15.0+cpu"
TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
WHEEL_BYTES = 209530490
WHEEL_SHA = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
MEMBERS = {
    "torch/__init__.py": (133486, "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
    "torch/_C.cpython-312-x86_64-linux-gnu.so": (10721, "b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
    "torch/lib/libtorch_cpu.so": (440280512, "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"),
}
CASES_SHA = "4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656"
BASE_CASES_SHA = "4507ab75a91bab8e7e9917c1e3a3c2e8fb9a38b5eee9d060814c8647310f0656"
POPULATION_SHA = "8e4ebce71aa02d873986b856c2a1973a81287d8e1f24fe8f48dbeaf7eba39e3c"
LOCK_PATH = str(Path(__file__).resolve().parents[2] / "build/strict-oracle.lock")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stream_identity(stream):
    count, hasher = 0, hashlib.sha256()
    for block in iter(lambda: stream.read(1 << 20), b""):
        count += len(block)
        hasher.update(block)
    return dict(bytes=count, sha256=hasher.hexdigest())


def file_identity(path):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), f"not a regular file: {path}")
    with path.open("rb") as stream:
        identity = stream_identity(stream)
    after = path.stat()
    attrs = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_mode")
    need(all(getattr(before, name) == getattr(after, name) for name in attrs), f"file changed while read: {path}")
    need(identity["bytes"] == before.st_size, f"file length changed: {path}")
    identity.update(path=str(path), device=before.st_dev, inode=before.st_ino,
                    mode=stat.S_IMODE(before.st_mode), mtime_ns=before.st_mtime_ns)
    return identity


def source_identities():
    own = Path(__file__).resolve().parent
    paths = [own / name for name in ("cases.py", "reference.py", "collect_reference.py", "reference_identity.py")]
    for path in paths:
        need(not Path(importlib.util.cache_from_source(str(path))).exists(), "reference requires uncached raw source: " + str(path))
    answer = {str(path.relative_to(own.parent)): file_identity(path) for path in paths}
    need(answer["rankn_float_unary_v1/cases.py"]["sha256"] == CASES_SHA, "frozen F32/F64 unary input source")
    return answer


def load_cases():
    path = Path(__file__).with_name("cases.py")
    need(file_identity(path)["sha256"] == CASES_SHA, "F32/F64 unary input source pin")
    spec = importlib.util.spec_from_file_location("float_unary_frozen_inputs", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    rows = module.cases()
    need(len(rows) == 570 and digest(rows) == POPULATION_SHA, "whole fixed F32/F64 unary population")
    need(set(module.ACTIONS) == {1, 2, 3}, "all three F32/F64 unary actions")
    return module, rows


def wheel_members(path):
    before = file_identity(path)
    need((before["bytes"], before["sha256"]) == (WHEEL_BYTES, WHEEL_SHA), "official wheel pin mismatch")
    observed = {}
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        for name, (size, sha) in MEMBERS.items():
            need(names.count(name) == 1, f"ambiguous/missing wheel member: {name}")
            with archive.open(name) as stream:
                member = stream_identity(stream)
            need((member["bytes"], member["sha256"]) == (size, sha), f"wheel member pin: {name}")
            observed[name] = member
    need(file_identity(path) == before, "official wheel changed while inspected")
    return dict(wheel=before, members=observed)


def loaded_members(torch, wheel):
    need(str(torch.__version__) == TORCH_VERSION and torch.version.git_version == TORCH_GIT, "Torch version/git pin")
    need(all(getattr(torch.version, key, None) is None for key in ("cuda", "hip", "xpu")), "non-CPU Torch package")
    need(torch.backends.cpu.get_cpu_capability() == "AVX2", "reference CPU capability is not AVX2")
    root = Path(torch.__file__).resolve().parent
    paths = {
        "torch/__init__.py": Path(torch.__file__).resolve(),
        "torch/_C.cpython-312-x86_64-linux-gnu.so": Path(torch._C.__file__).resolve(),
        "torch/lib/libtorch_cpu.so": (root / "lib/libtorch_cpu.so").resolve(),
    }
    answer = {}
    for member, path in paths.items():
        need(path == (root.parent / member).resolve(), f"loaded member outside Torch package: {member}")
        identity = file_identity(path)
        need(all(identity[key] == wheel["members"][member][key] for key in ("bytes", "sha256")), f"loaded member differs from official wheel: {member}")
        answer[member] = identity
    return answer
