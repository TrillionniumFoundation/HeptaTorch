"""Complete fresh scoped-depth controls custody and original process primitives."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_PINS = {
    "tests/pinned_reference_custody.py": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
    "tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "compatibility/pytorch-official-wheel-members.json": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "tools/strict_private_reference_v1/prepare.py": "e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d",
    "tools/strict_private_reference_v1/dependencies.py": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c",
    "tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "tests/scoped_view_positive_depth64_v1/admission.py": "f12336ea6f2883832e45b6647f3d96455e1730aad306d7ceb3290d3d6e36d6e0",
    "tests/scoped_legacy_session_v1/admission.py": "839675bf2470b98a1adea7e72c46d9d66d934174801e8560aaad8ec3e8f1a88a",
    "tests/public_leaf_canonical_handle_v1/common.py": "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777",
    "tests/typed_view_vjp_common_v1/support.py": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f",
    "tests/typed_view_vjp_common_v1/original-manifest.json": "9754576fa6579c27a0d92bd5d7ea72bb42c97529df67d6e18a464f066278038d",
    "tests/typed_view_vjp_common_v1/original/adview_observer.py": "0084cc435faeb3d7829800ef51a357ccd9110e693e711cac06f433e1a2b982e1",
    "tests/typed_view_vjp_common_v1/original/arena.py": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
    "tests/typed_view_vjp_common_v1/original/cases.py": "ab2a1eb1c1b8e9bc464fd87afb3730bab73dad39bf52124ed9823ce85b1aee68",
    "tests/typed_view_vjp_common_v1/original/evidence.py": "3d9e0048dc0c5416efa9882a83d5c6a8e2898d43b43391ce807d02307af3087a",
    "tests/typed_view_vjp_common_v1/original/frozen-observer.py": "c83401d8eb321a564145b63c62fe1aefe4e4a3b2b62d4588fe7a847b24255b21",
    "tests/typed_view_vjp_common_v1/original/frozen-recipes24.jsonl": "01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655",
    "tests/typed_view_vjp_common_v1/original/gate.py": "5b61d277d4abe98399f154b541e4242cdf7c5f6ca36bcf69e4b8ac95a9140f1e",
    "tests/typed_view_vjp_common_v1/original/integer_geometry_v2.py": "c17fc28993eb00efc565c70990916b036a4cb5c186d4d8fb6bdce42475b098ed",
    "tests/typed_view_vjp_common_v1/original/leaf_observer.py": "ed57aad108ce4f7b42e96ec54788c6244b31f24ee4cadc99cf7d0028c67d387d",
    "tests/typed_view_vjp_common_v1/original/native.py": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "tests/typed_view_vjp_common_v1/original/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/typed_view_vjp_common_v1/original/reference-recipes.py": "95e54f2fd7f9e76d9028b09c6406c7745068d969817b247e5653470e193d5f47",
    "tests/typed_view_vjp_common_v1/original/reference_records_v4.py": "343c790fcd177c25be85e877e58b935cbd978d9b806f748f2e693c83dcfc44af",
    "tests/typed_view_vjp_common_v1/original/replay.py": "c505636e26328c1adcfe24b5932560101ab82b7fe00a7cf5bd295ce8f8fbe1b2",
    "tests/typed_view_vjp_common_v1/original/retained_adview_gate.py": "5b61d277d4abe98399f154b541e4242cdf7c5f6ca36bcf69e4b8ac95a9140f1e",
    "tests/typed_view_vjp_common_v1/original/vjp_cases.py": "6e2bbccc495552c5b4df9259e087d532c886ae9e1230f57ab9c8fbfe25f73f16",
    "tests/typed_view_vjp_common_v1/original/vjp_gate.py": "4e426b596a9f729ee758b29571053337e5fa3b3ada5b2eb1aa00bca2601bf978",
    "tests/typed_view_vjp_common_v1/original/wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/typed_view_vjp_common_v1/original/wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/cross_family_views_v3/support.py": "7950e938fc797263b96524828357f22808967f191aa7f5736e6a917138eb52c8",
    "tests/cross_family_views_v3/cases.py": "f4ffcb58715bea9c17e2a9d7ea87db788aed35b9a6579575c3064d621dd2ed94",
    "tests/cross_family_views_v3/snapshot.py": "7862eaecf6b9a3cb404c7aeb04785d95b1941347627686a71efdb710ec4800e7",
    "tests/cross_family_views_v3/reference.py": "f0d6ba9cd5906c36d5f89d0e47da0db3aad546495c198af406b8e44975961332",
    "tests/cross_family_views_v3/recipes.jsonl": "010ae0d7b908d8a43ef42e1146768e08f2ad88f39001722b52d225e38156e969",
    "tests/cross_family_views_v3/model.py": "a37c04a5c1cf92d724e9e518b81de2674e036476f4acff55a8064a21f4a44dbb",
    "tests/cross_family_views_v3/custody.py": "07b84d83dc4a82243bb2bf9f68c42c9acb59d5d1a1c5fc2d2ff724df646a5797",
    "tests/cross_family_views_v3/reference_binding.py": "89ebfd9c9890024d5f6510fb965fdb526fc0d669da477f384756c2d367fa977a",
    "tests/cross_family_views_v3/gradient_observer.py": "657529c786f0d3c776fada749c69174ed2a6877c89581885556b8fde343d5c77",
    "tests/cross_family_views_v3/observer223.py": "f27796861d7983f611af1c0411c86832a54845584092aa049dcd5eecfcc98e35",
    "tests/cross_family_views_v3/scope.py": "a53e12ac4226afcb4e87d6143a0e7d587574afeea614ccc272c42b3870ed6786",
    "tests/cross_family_views_v3/gate.py": "e3bb83f900765621f3dd4ecd24163a9cfe0477d6fcc57fa17e6c41e2c653fa3a",
    "tests/cross_family_views_v3/artifact_adapter.py": "8fbec66b45e9b436e17722055566227cecb32db52036af3361592ee912520859",
    "tests/cross_family_views_v3/build_binding.py": "2846ac8d32a14faff68eb42baf83a67bd32199e2863f2ef403709d92b9121c12",
    "tests/cross_family_views_v3/execution_support.py": "7e6bfaaa147711f9193507628737010a9a6725806b8c1c624b6d94edbe9bfa9e",
    "tests/cross_family_views_v3/execution_adapter.py": "d1121da86dc2ff841c2ec98478e8a8a97a9cf9c417f789620a3a7b9340ea4aa6",
    "tests/cross_family_views_v3/qualify.py": "a6e3f94c5dba92a821246aa68d9dc1eea9f1d2e779410ebf4cdd3a18168de344",
    "tests/cross_family_views_v3/read_record.py": "aa2f716e26aa4b159c8e123ceb8b68d7e2082d4a8758e66eb84a7b6d885fdac4",
    "tests/cross_family_views_v3/run.py": "65de6afe7c95d2650169dd9ca3e6035bbffd69fda97752f9d8e22e5fd1bf5525",
    "tests/cross_family_views_v3/frozen/model221.py": "b2f4fd370a2b9916535be493b9708cf20d3573e9dfe9eaf55d7cd7bf912db87c",
    "tests/cross_family_views_v3/frozen/gate221.py": "6dcf557df0225bf24b45bfab1b2981d1b0d7bc212ebfc47f983b13dea639bb73",
    "tests/cross_family_views_v3/frozen/observer221.py": "f2315daaa3018aae680ca1150893c6e5b71aa09526adeffb561d4d4006bd1ec1",
    "tests/cross_family_views_v3/frozen/artifact_reader.py": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
    "tests/cross_family_views_v3/frozen/qualify221.py": "262c1a4078a34237f193d73ac3d59ea2d2ad16a3e76b6dcc0d582dabb6db6609",
    "tests/cross_family_views_v3/frozen/read_record221.py": "928c52c7ed650c464b24f651242233259a20728cc180b18f418088010c0fb62f",
    "tests/cross_family_views_v3/frozen/run221.py": "5056c4206bd8cfa1209b6dca5235a3a66bc9ca87b42f91485204943720979cd9",
    "tests/cross_family_views_v3/frozen/build_binding_v2.py": "93e01e1abec4173aefa28d2d70b0b516d124ff234337a741712093ff976e39fe",
    "tests/cross_family_views_v3/frozen/execution_support_v2.py": "0afa747da3922c10290e77f23eb9926bb0614935476001d21b571a6eb9594138",
    "tests/scoped_complete2487_v1/admission.py": "255adeff1f404c88beef8e314d1b07b35f1d88914ea03856bbf454c4e9aea2de"
}
LOCAL_SOURCES = [
    "common.py",
    "producer-edits.json",
    "construct.py",
    "guarded_reference.py",
    "collect.py",
    "reference_custody.py",
    "parent_boundaries.py",
    "run.py",
    "check.py",
    "qualify.py",
    "source-edits.json",
    "README.md",
    "workflow-edits.json",
    "receiving-edits.json"
]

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
    paths = [ROOT / name for name in sorted(ORIGINAL_PINS)]
    paths.extend(HERE / name for name in LOCAL_SOURCES)
    need(len(paths) == len(set(paths)), "complete distinct current controls producer paths")
    return tuple(paths)
