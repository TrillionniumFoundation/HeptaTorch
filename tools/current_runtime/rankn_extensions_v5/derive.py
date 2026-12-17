"""Add one native minimum/maximum stage to the complete frozen v4 builder."""
import hashlib
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "rankn_extensions_v4/build.py"
PREVIOUS_SHA256 = "ed8099f8e3c8148657931647df19807291187f5fc41fb90214b10516f6c32619"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete regular builder input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "builder input unchanged during complete read")
    return raw


def derive():
    original = read(PREVIOUS)
    need(hashlib.sha256(original).hexdigest() == PREVIOUS_SHA256, "entire original v4 builder identity")
    edits = (
        (b"Build cumulative rank-N HIA arithmetic, chained-layout AD and CloneBackward.",
         b"Build cumulative HIA arithmetic, layout AD, CloneBackward and noAD minimum/maximum.", 1,
         "describe the additional explicitly nondifferentiable native operators"),
        (b'"schema": "heptatorch.rankn-extensions.build.v4",',
         b'"schema": "heptatorch.rankn-extensions.build.v5",\n        "builder_derivation": BUILDER_DERIVATION,', 1,
         "explicit successor schema and complete original builder inverse"),
        (b'"chained_layout", "clone_autograd"],',
         b'"chained_layout", "clone_autograd", "minmax"],', 1,
         "declare the tenth source composition"),
        (b'        bind(Path(__file__))\n',
         b'        bind(Path(__file__))\n        for derived_input in BUILDER_INPUTS:\n            bind(derived_input)\n', 1,
         "bind the complete predecessor builder and derivation helper before and after execution"),
        (b'                           ("clone_autograd", "rankn_clone_composed_v1")])',
         b'                           ("clone_autograd", "rankn_clone_composed_v1"),\n                           ("minmax", "rankn_minmax_v1")])', 1,
         "append the native minimum/maximum composition after exact2506"),
        (b'base["functions"] + 92', b'base["functions"] + 113', 1,
         "include the 21 new native functions in the complete census"),
        (b'"rankn-extensions-v4"', b'"rankn-extensions-v5"', 1,
         "name the new build package"),
        (b'"hiaextensions4"', b'"hiaextensions5"', 1,
         "isolate native unit names for the new build"),
    )
    derived = original
    for before, after, count, reason in edits:
        need(derived.count(before) == count and after not in derived, "exact builder edit context: " + reason)
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count, reason in reversed(edits):
        need(inverse.count(after) == count, "exact builder inverse context: " + reason)
        inverse = inverse.replace(after, before)
    need(inverse == original and read(PREVIOUS) == original, "complete original builder restored byte for byte")
    proof = dict(schema="heptatorch.rankn-extensions.builder-inverse.v5",
                 previous_sha256=PREVIOUS_SHA256,
                 derived_sha256=hashlib.sha256(derived).hexdigest(),
                 original_bytes=len(original), derived_bytes=len(derived), complete_original_inverse=True,
                 edits=[dict(before=before.decode(), after=after.decode(), count=count, reason=reason)
                        for before, after, count, reason in edits],
                 ancestry_toolchain_process_and_input_checks_unchanged=True,
                 runtime_qualification_transferred=False)
    return derived, proof


def execute(namespace):
    body, proof = derive()
    namespace.update(BUILDER_DERIVATION=proof,
                     BUILDER_INPUTS=(Path(__file__).resolve(), PREVIOUS))
    exec(compile(body, str(HERE / "build.py") + ":complete-v4-inverse", "exec",
                 dont_inherit=True, optimize=0), namespace)
