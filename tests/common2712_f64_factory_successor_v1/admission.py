"""Whole original2711 admission, with the additional actual2712 build layer."""
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_clone_leaf_overlap_v1/binding.py"
ORIGINAL_SHA = "1d9c0bc0488d2238991387fba0411935de9e36bfa2f4072642093813729209e9"
PARENT = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
SOURCE = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "complete original2711 admission source")
    edits = (
        ('PACKAGE = ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1"',
         'PACKAGE = ROOT / "tools/current_runtime/f64_leaf_seed_version_v1"', 1),
        ('PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"',
         'PARENT = "' + PARENT + '"', 1),
        ('SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"',
         'SOURCE = "' + SOURCE + '"', 1),
        ('BASE = ROOT / "tests/unified_retained_leaf_layout_v1/binding.py"',
         'BASE = ROOT / "tests/rankn_clone_leaf_overlap_v1/binding.py"', 1),
        ('BASE_SHA = "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf"',
         'BASE_SHA = "' + ORIGINAL_SHA + '"', 1),
        ('value["functions"] == 2711', 'value["functions"] == 2712', 1),
        ('         donor_parent_source, typed_build_report, common_build_report):',
         '         donor_parent_source, typed_build_report, common_build_report,\n'
         '         ancestor_source, ancestor_build_report):', 1),
        ('    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]), PARENT,\n'
         '                           Path(parent_outer["parent"]["path"]), donor_parent_source,\n'
         '                           typed_build_report, common_build_report)',
         '    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]),\n'
         '                           ancestor_source, ancestor_build_report, donor_parent_source,\n'
         '                           typed_build_report, common_build_report)', 1),
        ('result["functions"] == 2711', 'result["functions"] == 2712', 1),
        ('"heptatorch.common2711.build.v1"', '"heptatorch.common2712.build.v1"', 1),
        ('outer["functions"] == 2711', 'outer["functions"] == 2712', 1),
        ('complete_original_common2699_admission=baseline',
         'complete_original_common2711_admission=baseline', 1),
    )
    derived = original
    records = []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(derived.count(a) == count and b not in derived,
             "exact complete admission specialization site: " + before)
        derived = derived.replace(a, b)
        records.append(dict(before=before, after=after, occurrences=count))
    recovered = derived
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(recovered.count(b) == count, "complete admission inverse site")
        recovered = recovered.replace(b, a)
    need(recovered == original and ORIGINAL.read_bytes() == original,
         "every original2711 admission byte restored")
    compile(derived, str(ORIGINAL) + ":common2712", "exec", dont_inherit=True, optimize=0)
    return derived, dict(schema="heptatorch.common2712.whole-build-admission-inverse.v1",
        original=dict(bytes=len(original), sha256=sha(original)),
        derived=dict(bytes=len(derived), sha256=sha(derived)), edits=records,
        whole_original_file_inverse=True,
        all_original_native_object_stream_input_and_source_predicates_preserved=True,
        entire_original2711_2699_2678_2671_admission_called=True,
        parent_numerical_qualification_transferred=False)


def load():
    derived, proof = derive()
    module = types.ModuleType("f64_seed_version_whole_common2712_admission")
    module.__file__ = str(Path(__file__).resolve())
    exec(compile(derived, str(ORIGINAL) + ":common2712", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module, proof
