"""Pinned complete physical readers and lossless evidence for opcode 60028."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MASK = (1 << 64) - 1
PINS = {
    "tools/ci/common2699_original_groups_v1/resource.py": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/rankn_views/support.py": "e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_views/controls_replay.py": "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_tensor/cases.py": "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432",
    "tests/rankn_views/cases.py": "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1",
}


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), (str(path), "ordinary complete file"))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), (str(path), "stable while reading every byte"))
    return dict(bytes=after.st_size, sha256=digest)


def inventory(root):
    root = Path(root)
    rows = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), (str(path), "no redirected evidence members"))
        if path.is_file():
            rows[str(path.relative_to(root))] = dict(identity(path), mode=stat.S_IMODE(path.stat().st_mode))
        else:
            need(path.is_dir(), (str(path), "no special evidence members"))
    return rows


def read(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    path = Path(path)
    need(not path.exists(), (str(path), "new evidence, never overwrite an old result"))
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    path = Path(path)
    try:
        relative = str(path.relative_to(ROOT))
    except ValueError:
        relative = None
    if relative in PINS:
        need(identity(path)["sha256"] == PINS[relative], (relative, "complete unchanged original helper"))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def helpers():
    for name, digest in PINS.items():
        need(identity(ROOT / name)["sha256"] == digest, (name, "fixed whole original source"))
    support = load(ROOT / "tests/rankn_views/support.py", "inplace_not_original_support")
    support.pin_helpers()
    return dict(support=support,
        wire=load(ROOT / "tests/differentiable_view_native_review/protocol.py", "inplace_not_original_wire"),
        observer=load(ROOT / "tests/rankn_views/observer.py", "inplace_not_complete_original_owner"),
        cas=load(ROOT / "tests/rankn_views/owner_cas.py", "inplace_not_lossless_original_cas"),
        pure=load(ROOT / "tests/rankn_views/controls_replay.py", "inplace_not_complete_original_replay"))


def source_paths():
    return sorted({*(ROOT / name for name in PINS), *HERE.glob("*.py"), *HERE.glob("*.json")})


def capture(sources, output):
    """Explicit absolute path map; do not project distinct source roots together."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    mapping = {}
    for number, path in enumerate(sorted({Path(p).absolute() for p in sources})):
        pin = identity(path)
        name = f"{number:05d}-{pin['sha256']}-{path.name}"
        destination = output / name
        with path.open("rb") as source, destination.open("xb") as target:
            while chunk := source.read(1 << 20):
                target.write(chunk)
        destination.chmod(stat.S_IMODE(path.stat().st_mode))
        need(identity(destination) == pin, (str(path), "complete captured source"))
        mapping[str(path)] = dict(pin, mode=stat.S_IMODE(path.stat().st_mode), captured=name)
    return mapping


def recheck(mapping, captured):
    captured = Path(captured)
    need({p.name for p in captured.iterdir()} == {p['captured'] for p in mapping.values()}, "complete exact source capture population")
    for path, row in mapping.items():
        expected = dict(bytes=row["bytes"], sha256=row["sha256"])
        need(identity(path) == identity(captured / row["captured"]) == expected,
             (path, "both real current source and complete captured source unchanged"))
        need(stat.S_IMODE(Path(path).stat().st_mode) == stat.S_IMODE((captured / row["captured"]).stat().st_mode) == row["mode"],
             (path, "actual and captured source mode unchanged"))
