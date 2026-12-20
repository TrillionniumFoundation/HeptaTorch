"""Source custody and complete JSON receipts for the finite public Tensor gate."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise ValueError("public Tensor: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path == path.resolve(strict=True) and stat.S_ISREG(before.st_mode), "canonical regular input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened input custody")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(
        getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS),
        "whole file unchanged while read")
    actual = identity(raw)
    need(expected is None or actual == expected, "whole file identity: " + str(path))
    return raw, dict(path=str(path), identity=actual,
        physical={key: getattr(final, key) for key in FIELDS})


def decode(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda word: (_ for _ in ()).throw(ValueError("nonfinite JSON " + word)))


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = canonical(value)
    temporary = path.with_name(path.name + ".new")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)
    need(whole(path, identity(raw))[0] == raw, "complete output readback")
    return identity(raw)


def module(path, name, expected=None):
    path = Path(path).resolve(strict=True)
    raw, fact = whole(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    need(name not in sys.modules, "fresh source module name")
    sys.modules[name] = value
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    finally:
        del sys.modules[name]
    need(whole(path, fact["identity"])[1] == fact, "source unchanged while loaded")
    return value


def sources():
    path = ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/contract.json"
    raw, fact = whole(path)
    contract = decode(raw)
    need(contract["schema"] == "heptatorch.public.tensor-autograd-front-end-contract.v1"
         and contract["runtime_profile"] == "main3908-f32-autograd-v1"
         and contract["native"] is None
         and contract["native_variant"] == "main3908-exp"
         and contract["native_execution_enabled"] is False
         and contract["old_image_qualification_transferred"] is False
         and contract["source"] == dict(bytes=12837451,
             sha256="71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b")
         and contract["exp_extension"]["historical_source"] == dict(bytes=12839315,
             sha256="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165")
         and contract["exp_extension"]["historical_native"] == dict(bytes=14401536,
             sha256="29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166")
         and contract["full_frontend_qualified"] is False
         and contract["canonical_default_changed"] is False, "fixed finite source contract")
    observed = {str(path): fact}
    for name, pin in contract["production_files"].items():
        source = ROOT / name
        unused, item = whole(source, pin)
        observed[str(source)] = item
    return contract, observed


def recheck(observed):
    for path, before in observed.items():
        need(whole(path, before["identity"])[1] == before, "complete input/physical custody: " + path)


def installation(path):
    contract, observed = sources()
    raw, item = whole(path)
    observed[item["path"]] = item
    result = decode(raw)
    need(result["schema"] == "heptatorch.public.tensor-autograd-installation.v1"
         and result["status"] == "PASS_PUBLIC_TENSOR_AUTOGRAD_SOURCE_INSTALLATION_UNEXECUTED"
         and result["source_root"] == str(ROOT)
         and result["source_contract"] == observed[str(ROOT / "tools/public_tensor_autograd_main3908_frontend_v1/contract.json")]
         and result["native"] == contract["native"] and result["source"] == contract["source"]
         and result["native_executed"] is False and result["public_Tensor_API_executed"] is False,
         "whole installed finite public source")
    for name, fact in result["installed_files"].items():
        need(whole(Path(result["package_root"]) / name, fact["identity"])[1] == fact,
             "all installed files remain complete")
        observed[fact["path"]] = fact
    for fact in result["unchanged_dtype_files"].values():
        need(whole(fact["path"], fact["identity"])[1] == fact, "existing native dtype installation remains exact")
        observed[fact["path"]] = fact
    for fact in result["complete_admission_inputs"]:
        need(whole(fact["path"], fact["identity"])[1] == fact, "complete installation admission input")
        observed[fact["path"]] = fact
    recheck(observed)
    return contract, result, observed
