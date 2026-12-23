"""Versioned metadata10 product binding; every original predicate is retained."""
import ast
import hashlib
import json
from pathlib import Path

ROOT64_SOURCE = "9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324"
ROOT64_IMAGE = "d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a"
ROOT64_MANIFEST = "b2cbedf5f26275ab28222dae3fc163ff6d177eb47cb17f4b400a26997ee969c5"
ORIGINAL_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ORIGINAL_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
ORIGINALS = {
 "common.py": (12102, "0684b2cd764ea61de02079d1cdc7be65d9ac3ba1ecbf8e81eef4d1e098156d6b"),
 "source.json": (3217, "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18"),
 "worker.py": (16471, "3ae9a9e0dc9a603d1cabf20af40bc9b662867a8024b6a9b010f5cc4baecbf858"),
 "qualify.py": (18286, "a37ec19494d624e36f01014eb9761dff200da99e15bbb2e79a70b0c5ba7ee5c9"),
 "readback.py": (16418, "e6204f409cb153a64f165aa150bc3c2f0c225e6eb05dc9715e4e1a53ec8a2b59"),
 "frozen/native_v2.py": (13483, "8d001a8d44c353e186204146c9e5e030a23e0b1959f5a0e045a61a0cb021bef6"),
}
PRODUCTS = {
 "runtime.hepta": (13116878, ROOT64_SOURCE),
 "heptatorch": (15040512, ROOT64_IMAGE),
 "manifest.json": (7983, ROOT64_MANIFEST),
}
PARAMETER_QUALIFIER = (13310, "e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def checked(inputs, path, expected):
    raw = inputs.bind(path, expected[1])
    assert len(raw) == expected[0]
    return raw


def derive(consumer, native, output, inputs):
    assert not output.exists()
    output.mkdir(parents=True)
    for name, expected in PRODUCTS.items():
        checked(inputs, native / name, expected)
    original = {name: checked(inputs, consumer / "tests/current_runtime_metadata10" / name, expected)
                for name, expected in ORIGINALS.items()}
    source = original["source.json"]
    changes = []
    for before, after in ((ORIGINAL_SOURCE, ROOT64_SOURCE), (ORIGINAL_IMAGE, ROOT64_IMAGE)):
        a, b = before.encode(), after.encode()
        assert source.count(a) == 1 and b not in source
        source = source.replace(a, b, 1)
        changes.append(dict(before=before, after=after, count=1))
    inverse = source
    for edit in reversed(changes):
        assert inverse.count(edit["after"].encode()) == 1
        inverse = inverse.replace(edit["after"].encode(), edit["before"].encode(), 1)
    assert inverse == original["source.json"]
    previous, current = json.loads(inverse), json.loads(source)
    assert set(current) == set(previous)
    assert {k for k in current if current[k] != previous[k]} == {"source_sha256", "native_sha256"}
    common_before = ("SOURCE_MANIFEST = '" + ORIGINALS["source.json"][1] + "'").encode()
    common_after = ("SOURCE_MANIFEST = '" + sha(source) + "'").encode()
    common = original["common.py"]
    assert common.count(common_before) == 1 and common_after not in common
    common = common.replace(common_before, common_after, 1)
    assert common.replace(common_after, common_before, 1) == original["common.py"]
    actual = dict(original)
    actual.update({"common.py": common, "source.json": source})
    records = {}
    for name, raw in actual.items():
        if name.endswith(".py"):
            ast.parse(raw)
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        destination.chmod((consumer / "tests/current_runtime_metadata10" / name).stat().st_mode & 0o777)
        assert inputs.bind(destination) == raw
        records[name] = dict(original=pin(original[name]), current=pin(raw),
                             changed=original[name] != raw, whole_original_inverse_exact=True)
    assert sum(row["changed"] for row in records.values()) == 2
    build = inputs.bind(native / "build.json")
    report = dict(schema="heptatorch.root64.metadata10.explicit-product-binding.v1",
                  status="PASS_EXACT_PRODUCT_BINDING_ONLY",
                  inputs=records, manifest_edits=changes,
                  common_manifest_literal=dict(before=common_before.decode(), after=common_after.decode(), count=1),
                  actual_build_sha256=sha(build), actual_source_sha256=ROOT64_SOURCE,
                  actual_native_sha256=ROOT64_IMAGE, actual_manifest_sha256=ROOT64_MANIFEST,
                  all_other_manifest_fields_unchanged=True,
                  original_native_observer_entire_bytes_unchanged=True,
                  original_worker_qualifier_readback_entire_bytes_unchanged=True,
                  original_common_predicates_unchanged=True,
                  original_compare_cleanup_and_reference_unchanged=True,
                  native_execution_performed=False, numerical_qualification=False,
                  default_promotion_qualified=False)
    return report
