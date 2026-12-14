"""Strict whole-file inputs and exact native/reference identities."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS_SHA = "12ac5304be7d55d4f250e21bc543129126f9b082230bff04c14a2d4e87c54ddd"
SOURCE = "6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904"
IMAGE = "a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b"
PREFIX = Path("/home/qq/heptatorch-work/20261213-b0926bb42477/half-oracle-private-v1")
COPY_MANIFEST = PREFIX.with_name("half-oracle-private-v1-copy-manifest.json")
COPY_MANIFEST_SHA = "c7e856406657a2b6ac54f1d2140dcf3b81fb0170cea638ff3a1fb52953d2d0a4"
WHEEL = PREFIX / "pytorch-reference-wheel.whl"
LOCK = PREFIX / "strict-oracle.lock"
PYTHON = PREFIX / "bin/python3.12"
WHEEL_SHA = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
IMMUTABLE_SHA = "ca5b65cfc1871daf0e4999bc61b95104586bf42737b64836834d0ea06aafc4ca"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), ("ordinary file", str(path)))
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in
             ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns"))
         and len(raw) == before.st_size, ("unchanged full file", str(path)))
    return raw


def file_identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load_path(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(read(path), str(path), "exec", dont_inherit=True), module.__dict__)
    return module


def config():
    raw = read(HERE / "pins.json")
    need(sha(raw) == PINS_SHA, "whole external source configuration")
    return json.loads(raw)


def inventory():
    need(__debug__ and sys.flags.dont_write_bytecode, "assertions and -B")
    result = {}
    frozen = json.loads(read(HERE / "source-freeze.json"))
    for relative, digest in config()["sources"].items():
        identity = file_identity(ROOT / relative)
        need(identity["sha256"] == digest, ("frozen ancestor source", relative))
        result[relative] = identity
    for relative, wanted in frozen["files"].items():
        identity = file_identity(ROOT / relative)
        need(identity == wanted, ("frozen new producer", relative))
        result[relative] = identity
    relative = str((HERE / "source-freeze.json").relative_to(ROOT))
    result[relative] = file_identity(ROOT / relative)
    return result


def retain_sources(directory, sources):
    for relative, wanted in sources.items():
        path = directory / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = read(ROOT / relative)
        need(dict(bytes=len(raw), sha256=sha(raw)) == wanted, "retained entire producer")
        with path.open("xb") as stream:
            stream.write(raw)


def verify_retained(directory, sources):
    need(sources == inventory(), "entire retained/current producer inventory")
    for relative, wanted in sources.items():
        need(file_identity(directory / relative) == wanted, ("whole retained producer", relative))


def external(relative, name):
    need(sha(read(ROOT / relative)) == config()["sources"][relative], ("whole external source", relative))
    return load_path(ROOT / relative, name)


def bind(report, binary):
    module = external("tests/rankn_half_unary_v1/check_build.py", "gather_view_exact1660_binder")
    result = module.bind_build(report, binary)
    need(result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE, "exact1660 native image")
    return result


def environment():
    need(sha(read(COPY_MANIFEST)) == COPY_MANIFEST_SHA, "entire private copied installation manifest")
    verifier = external("tests/rankn_float_copysign_v1/reference_environment.py", "gather_view_private_environment")
    result = verifier.verify(PREFIX, WHEEL, COPY_MANIFEST)
    need(result["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and result["wheel_member_inventory_sha256"] == IMMUTABLE_SHA
         and result["copied_manifest_sha256"] == COPY_MANIFEST_SHA
         and result["wheel_members"] == 12567 and result["wheel_member_bytes"] == 751277549
         and result["copied_dependency_and_python_files"] == 8399
         and result["installation_files"] == 20967, "complete independent fixed reference environment")
    return result
