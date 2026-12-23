"""Open sessions on this source-matched HeptaTorch distribution."""
import hashlib
import importlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys


PROFILE_SHA256 = "__PROFILE_SHA256__"
ROOT = Path(__file__).resolve().parent


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _read(path, identity):
    _require(not path.is_symlink() and stat.S_ISREG(path.stat().st_mode),
             "runtime input must be a regular file: " + str(path))
    raw = path.read_bytes()
    _require(len(raw) == identity["bytes"] and
             hashlib.sha256(raw).hexdigest() == identity["sha256"],
             "runtime input differs from this build: " + str(path))
    return raw


def _relative(value):
    path = PurePosixPath(value)
    _require(not path.is_absolute() and ".." not in path.parts and path.as_posix() == value,
             "invalid runtime-relative path")
    result = ROOT.joinpath(*path.parts)
    _require(not any(part.is_symlink() for part in (result, *result.parents)),
             "runtime path contains a symbolic link")
    return result


def _prepare():
    profile_path = ROOT / "runtime-profile.json"
    _require(not profile_path.is_symlink(), "runtime profile must be a regular file")
    raw = profile_path.read_bytes()
    _require(hashlib.sha256(raw).hexdigest() == PROFILE_SHA256,
             "runtime profile differs from the installed launcher")
    profile = json.loads(raw)
    _require(profile.get("schema") == "heptatorch.rankn-f64-runtime.r41.v1",
             "unsupported runtime profile")
    image = _relative(profile["image"]["path"])
    _read(image, profile["image"])
    client = _relative(profile["client"]["directory"])
    modules = profile["client"]["modules"]
    _require(len(modules) == 13 and {path.name for path in client.iterdir()} == set(modules),
             "this runtime needs its complete thirteen-module client")
    for name, identity in sorted(modules.items()):
        _require(Path(name).name == name and name.endswith(".py"), "invalid client module name")
        _read(client / name, identity)
    for name, module in tuple(sys.modules.items()):
        if name == "heptatorch" or name.startswith("heptatorch."):
            path = getattr(module, "__file__", None)
            _require(path is not None and Path(path).resolve().parent == client,
                     "a different HeptaTorch client is already imported")
    sys.dont_write_bytecode = True
    parent = str(client.parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)
    return profile, image


def open_session(**options):
    """Return TensorSession using the fixed native image and matching client."""
    profile, image = _prepare()
    expected = profile["image"]["sha256"]
    _require(options.get("expected_sha256", expected) == expected,
             "the session image identity must match this distribution")
    options["expected_sha256"] = expected
    api = importlib.import_module("heptatorch")
    return api.TensorSession(image, **options)
