"""Pinned identities for the ordinary F32 binary Torch collector."""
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
CASES_SHA = "49a1ab227f6539ac903783930fd494ef273edb3d51f652c0558a5b8cf85d29c9"
BASE_CASES_SHA = "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432"
POPULATION_SHA = "9b4d58453fe1db364027065f37ad00b0443558342d9c5e4de7d6d10b61908bc7"
LOCK_PATH = "/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock"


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
    answer = {str(path.relative_to(own.parent)): file_identity(path) for path in paths}
    need(answer["rankn_f32_binary/cases.py"]["sha256"] == CASES_SHA, "frozen ordinary F32 binary input source")
    return answer


def load_cases():
    path = Path(__file__).with_name("cases.py")
    need(file_identity(path)["sha256"] == CASES_SHA, "ordinary F32 binary input source pin")
    spec = importlib.util.spec_from_file_location("f32_binary_frozen_inputs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows = module.cases()
    need(len(rows) == 496 and digest(rows) == POPULATION_SHA, "whole fixed ordinary F32 binary population")
    need(set(module.ACTIONS) == {1, 2, 3}, "all three ordinary F32 binary actions")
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
