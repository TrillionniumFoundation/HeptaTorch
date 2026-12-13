"""Thin complete1646 bindings for unchanged shape, gather and fill validators."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS_SHA256 = "0ad4042c692864924098fd9930b9a71ee9594ff979a8932933d29942420a7092"
PROFILE = "float_half_complete1646"
REGISTRY_SHA256 = "db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca"
SOURCE_SHA256 = "ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc"
IMAGE_SHA256 = "a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), ("regular retained input", str(path)))
    raw = path.read_bytes()
    after = path.lstat()
    attrs = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in attrs)
         and len(raw) == before.st_size, ("entire stable file", str(path)))
    return raw


def config():
    raw = read(HERE / "pins.json")
    need(sha(raw) == PINS_SHA256, "fixed complete adapter configuration")
    result = json.loads(raw)
    need(result["profile"] == PROFILE and result["registry_sha256"] == REGISTRY_SHA256,
         "fixed registered complete image")
    return result


def source_inventory():
    selected = config()
    result = {}
    for relative, expected in selected["sources"].items():
        raw = read(ROOT / relative)
        need(sha(raw) == expected, ("unchanged whole original source", relative))
        result[relative] = dict(bytes=len(raw), sha256=expected)
    for path in sorted(HERE.glob("*.py")) + [HERE / "pins.json"]:
        raw = read(path)
        result[str(path.relative_to(ROOT))] = dict(bytes=len(raw), sha256=sha(raw))
    return result


def reference_inventory(family, reference):
    selected = config()["families"][family]
    reference = Path(reference)
    expected = selected["reference_files"]
    need({p.name for p in reference.iterdir()} == set(expected),
         ("complete seven original reference members", family))
    result = {}
    for name, item in expected.items():
        raw = read(reference / name)
        need(len(raw) == item["bytes"] and sha(raw) == item["sha256"],
             ("exact original Torch reference", family, name))
        result[name] = item
    if family == "shape":
        for relative, item in selected["reference_sources"].items():
            raw = read(reference.parent / "tests" / relative)
            need(len(raw) == item["bytes"] and sha(raw) == item["sha256"],
                 ("unchanged original shape reference producer", relative))
    return result


def module(relative, name):
    path = ROOT / relative
    raw = read(path)
    need(sha(raw) == config()["sources"][relative], ("pinned imported source", relative))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def binder():
    generic = module("tests/rankn_float_integration_v1/build_binding.py", "indexing_registered_complete_binder")
    def bind_build(report_path, binary):
        need(sha(read(ROOT / "tools/current_runtime/rankn_current/build.py")) == REGISTRY_SHA256,
             "registry remains exactly frozen")
        bound = generic.bind_build(PROFILE, report_path, binary)
        need(bound["source_sha256"] == SOURCE_SHA256 and bound["native_sha256"] == IMAGE_SHA256,
             "strict binder selects actual complete1646 bytes")
        return bound
    return SimpleNamespace(bind_build=bind_build)


def selected(family, phase):
    entry = config()["families"][family]
    value = module(entry[phase], "original_" + family + "_" + phase)
    target = ROOT / entry["original_binder"]
    replacement = binder()
    if family in ("shape", "gather") and phase == "native":
        loader_owner, loader_name = value.s, "load"
    else:
        loader_owner, loader_name = value, "module"
    original = getattr(loader_owner, loader_name)
    def delegated(path, name):
        actual = Path(path)
        if not actual.is_absolute():
            actual = ROOT / actual
        if actual == target:
            need(sha(read(target)) == config()["sources"][entry["original_binder"]],
                 "original standalone binder remains unchanged")
            return replacement
        return original(path, name)
    setattr(loader_owner, loader_name, delegated)
    return value


def audit_reference(family, reference):
    reference = Path(reference)
    reference_inventory(family, reference)
    reader = module(config()["families"][family]["reference_reader"], "unchanged_" + family + "_reference_reader")
    if family == "shape":
        result = reader.verify(reference, reference.parent / "tests")
    elif family == "gather":
        result = reader.verify(reference)
    else:
        result = reader.verify(reference, ROOT / "tests")
    reference_inventory(family, reference)
    return result


def save(path, data):
    path = Path(path)
    need(not path.exists(), ("fresh result", str(path)))
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def retain_sources(path, inventory):
    for relative, identity in inventory.items():
        raw = read(ROOT / relative)
        need(sha(raw) == identity["sha256"], ("unchanged adapter input", relative))
        target = Path(path) / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)


def verify_retained_sources(path, inventory):
    for relative, identity in inventory.items():
        raw = read(Path(path) / relative)
        need(sha(raw) == identity["sha256"] and len(raw) == identity["bytes"],
             ("complete original adapter source retained", relative))
    actual = {str(p.relative_to(path)) for p in Path(path).rglob("*") if p.is_file()}
    need(actual == set(inventory), "complete retained adapter source inventory")
