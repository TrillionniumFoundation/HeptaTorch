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
    "tests/typed_triangle60011_v2/cases.py": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c",
    "tests/typed_triangle60011_v2/model.py": "569a9a43a1699252cb9e8bd09a4999db37dff3b3dcb4e148b8bfbb5ef29ff371",
    "tests/typed_triangle60011_v2/reference.py": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9",
    "tests/typed_triangle60011_v2/reference_rows.py": "d778d99971c054cb4f45125881ded418cb0e48c6eba18dc2ca165e7fdeadd1e0",
    "tests/typed_triangle60011_v2/reference_admission.py": "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de",
    "tests/typed_triangle60011_v2/collect.py": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2",
    "tests/typed_triangle60011_v2/reference_custody.py": "328c85fff080cd9d1114742c73b3f354416b2f55182e10e37fb7be44fed5261e",
    "tests/typed_triangle60011_v2/reference_check.py": "f1e9b2be7d156c644eca014d709e803d45a249222d1922a8321de80d7cdd753f",
    "tests/typed_triangle60011_v2/reference-edits.json": "21b098bb2ce607019f0563fee899f46ed1deddc50537432ed078641410669483",
    "tests/typed_triangle60011_v2/original/cases3040.py": "142f8d273b904fc1180fde8cdbd2bed855e85ae42d76ceda12d56f3a6770674a",
    "tests/typed_triangle60011_v2/README.md": "fd48860b8adfef74d8371e54dbcde303f31fb177a11ce1e5c42223f776a8e42c",
    ".github/workflows/hia-typed-triangle-reference.yml": "c711f426dfa0f9626fab17d93e82a0b20a6eb6f63946cec9d50f44627e9aadc1",
    "reports/typed_triangle60011_v2/reference-source-review.json": "c9e68627cd2e98e1ef2607536146be3ff40ff02fc1941a8b3c68f653f61ce611",
    "tests/typed_triangle60011_layout_probe_v1/observe.py": "5e6f6d14bfcfbec4ba90ae92110bd12a2901e4299804894ea34667f2d4726afc",
    "tests/typed_triangle60011_layout_probe_v1/source-edits.json": "8e9a51d05c9fccdaf765df77b03fac91c7e4c257107287b12d321f545bc0d8ab",
    "tests/typed_triangle60011_layout_probe_v1/workflow-source-inverse.json": "12e5afbefc3c210f953171deca412c5d5ce9829ab1df29b9e03cc72ec7643a4c",
    "tests/typed_triangle60011_layout_probe_v1/README.md": "e7e26fed071ee984dd2549c8ff320657dd03964d0d74bad57da437f2c1d84fbc",
    ".github/workflows/hia-typed-triangle-direct-layout-probe.yml": "484bdde0c60e24ca6fe629b9604e52cf6cd10487fc64f1685da230e811764481",
    "tests/typed_triangle60011_native_v1/negative.py": "4cd96b30192861bc7f2e9a5c93abdc9a32db83cc2462d3d2091a69c78ea056ad"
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
    paths.extend((HERE / "README.md", HERE / "reference-workflow-edits.json",
                  ROOT / ".github/workflows/hia-typed-triangle-direct-layout-reference.yml"))
    need(len(paths) == len(set(paths)), "complete distinct current reference producer paths")
    return tuple(paths)
