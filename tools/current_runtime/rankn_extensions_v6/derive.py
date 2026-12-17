"""Append mixed comparisons with complete inverses to the frozen v5 and v4 builders."""
import hashlib
import importlib.util
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
PREVIOUS_HELPER = HERE.parent / 'rankn_extensions_v5/derive.py'
PREVIOUS_WRAPPER = HERE.parent / 'rankn_extensions_v5/build.py'
ORIGINAL_BUILDER = HERE.parent / 'rankn_extensions_v4/build.py'
PINS = {
    PREVIOUS_HELPER: '8a8249b3a352cef535070b2623415e61f25c1f57e29384d715120faa28e64ac9',
    PREVIOUS_WRAPPER: 'bfc7440a9b63135a200d48fd0461a462174a3f1bfda2a155dcdb7505d7a284ae',
    ORIGINAL_BUILDER: 'ed8099f8e3c8148657931647df19807291187f5fc41fb90214b10516f6c32619',
}
PREVIOUS_BODY_SHA256 = 'a4509d6029b5a4bac24093fb461053fb25fa7fd5e49a763c9faefd82315b2717'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'complete regular builder input: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    keys = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in keys),
         'builder input unchanged during complete read')
    return raw

def derive():
    originals = {path: read(path) for path in PINS}
    need(all(hashlib.sha256(originals[path]).hexdigest() == pin for path, pin in PINS.items()),
         'all complete frozen predecessor builder sources')
    spec = importlib.util.spec_from_file_location('hia_extensions_v6_complete_previous', PREVIOUS_HELPER)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    original, previous_proof = previous.derive()
    need(hashlib.sha256(original).hexdigest() == PREVIOUS_BODY_SHA256
         and previous_proof['complete_original_inverse'] is True, 'complete original v5 body and v4 inverse')
    edits = (
        (b'Build cumulative HIA arithmetic, layout AD, CloneBackward and noAD minimum/maximum.',
         b'Build cumulative HIA arithmetic, layout AD, CloneBackward, minimum/maximum and mixed comparisons.', 1,
         'describe the added native Bool-output comparison family'),
        (b'"schema": "heptatorch.rankn-extensions.build.v5",',
         b'"schema": "heptatorch.rankn-extensions.build.v6",', 1, 'explicit eleven-stage successor schema'),
        (b'"chained_layout", "clone_autograd", "minmax"],',
         b'"chained_layout", "clone_autograd", "minmax", "mixed_compare"],', 1,
         'declare the eleventh original source composition'),
        (b'                           ("minmax", "rankn_minmax_v1")])',
         b'                           ("minmax", "rankn_minmax_v1"),\n                           ("mixed_compare", "rankn_mixed_compare_v1")])', 1,
         'append the native mixed comparison composition after exact2527'),
        (b'base["functions"] + 113', b'base["functions"] + 123', 1,
         'include the ten additional native functions'),
        (b'"rankn-extensions-v5"', b'"rankn-extensions-v6"', 1, 'name the successor build package'),
        (b'"hiaextensions5"', b'"hiaextensions6"', 1, 'isolate the successor native unit names'),
    )
    body = original
    for before, after, count, reason in edits:
        need(body.count(before) == count and after not in body, 'exact builder edit context: ' + reason)
        body = body.replace(before, after)
    inverse = body
    for before, after, count, reason in reversed(edits):
        need(inverse.count(after) == count, 'exact builder inverse context: ' + reason)
        inverse = inverse.replace(after, before)
    need(inverse == original and all(read(path) == raw for path, raw in originals.items()),
         'complete original v5 body and all predecessor files restored unchanged')
    proof = dict(schema='heptatorch.rankn-extensions.builder-inverse.v6',
        previous_sha256=PREVIOUS_BODY_SHA256, previous_complete_derivation=previous_proof,
        derived_sha256=hashlib.sha256(body).hexdigest(), original_bytes=len(original), derived_bytes=len(body),
        complete_original_inverse=True, predecessor_source_pins={str(p.relative_to(HERE.parent)): v for p, v in PINS.items()},
        edits=[dict(before=b.decode(), after=a.decode(), count=n, reason=r) for b, a, n, r in edits],
        ancestry_toolchain_process_and_input_checks_unchanged=True, runtime_qualification_transferred=False)
    return body, proof

def execute(namespace):
    body, proof = derive()
    namespace.update(BUILDER_DERIVATION=proof,
        BUILDER_INPUTS=(Path(__file__).resolve(), PREVIOUS_HELPER, PREVIOUS_WRAPPER, ORIGINAL_BUILDER))
    exec(compile(body, str(HERE / 'build.py') + ':complete-v5-and-v4-inverses', 'exec',
                 dont_inherit=True, optimize=0), namespace)
