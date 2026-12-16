"""Complete fixed actual-reference inputs and unchanged probe process/custody primitives."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_PINS = {
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/typed_backward_ieee_v1/scenarios.py": "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df",
    "tests/typed_triangle60011_version_probe_v1/observe.py": "fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63",
    "compatibility/pytorch-official-wheel-members.json": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "tools/strict_private_reference_v1/prepare.py": "e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d",
    "tools/strict_private_reference_v1/dependencies.py": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
}
LOCAL_SOURCES = (
    "cases.py", "model.py", "reference.py", "reference_rows.py",
    "reference_admission.py", "collect.py", "reference_custody.py",
    "reference_check.py", "reference-edits.json",
)
def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary non-symlink input")
    size, state = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            state.update(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "entire file identity stable through read")
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete pinned source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "complete source unchanged during import")
    return value


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        fact = identity(path)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete required identity: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == fact, "repeated input unchanged")
        raw = path.read_bytes()
        need(len(raw) == fact["bytes"] and sha(raw) == fact["sha256"] and identity(path) == fact,
             "full returned bytes match complete identity")
        self.rows[str(path)] = fact
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        need(all(identity(path) == fact for path, fact in self.rows.items()), "all complete inputs unchanged")
        return dict(self.rows)


def completed(receipt, directory, inputs):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "actual supervised process completed with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    need(inputs.read(directory / "runner.stderr") == b"", "empty successful process stderr")
    need(inputs.json(directory / "runner.json") == receipt, "entire actual supervisor receipt")
    return dict(bytes=len(inputs.read(directory / "runner.json")), sha256=sha(inputs.read(directory / "runner.json")))



def byte_identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def producer_paths():
    names = set(ORIGINAL_PINS)
    names.update(("tests/rankn_triangle_autograd_v1/cases.py", "tests/rankn_triangle_v1/cases.py"))
    ledger = json.loads((HERE / "reference-edits.json").read_bytes())
    names.update(record["source"] for record in ledger["whole_source_inverses"])
    paths = [ROOT / name for name in sorted(names)]
    paths.extend(HERE / name for name in LOCAL_SOURCES)
    need(len(paths) == len(set(paths)), "complete distinct current reference producer paths")
    return tuple(paths)
