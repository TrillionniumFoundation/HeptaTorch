"""Whole frozen2712 admission plus the exact source-only2713 successor build layer."""
import hashlib
import importlib.util
from pathlib import Path
import types
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2712_f64_factory_successor_v1/admission.py"
ORIGINAL_SHA="7512c39026da605b47081e94780f9b4effa79ba5a34be3db4f61e022e3d3a07a"
PARENT="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
SOURCE="450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,"whole frozen2712 admission wrapper")
    spec=importlib.util.spec_from_file_location("seed_layout_complete_original2712_admission",ORIGINAL)
    original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
    source,prior=original.derive()
    edits=[
      ('PACKAGE = ROOT / "tools/current_runtime/f64_leaf_seed_version_v1"',
       'PACKAGE = ROOT / "tools/current_runtime/f64_leaf_seed_layout_v1"',1),
      ('PARENT = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"',
       'PARENT = "'+PARENT+'"',1),
      ('SOURCE = "'+PARENT+'"','SOURCE = "'+SOURCE+'"',1),
      ('BASE = ROOT / "tests/rankn_clone_leaf_overlap_v1/binding.py"',
       'BASE = ROOT / "tests/common2712_f64_factory_successor_v1/admission.py"',1),
      ('BASE_SHA = "1d9c0bc0488d2238991387fba0411935de9e36bfa2f4072642093813729209e9"',
       'BASE_SHA = "'+ORIGINAL_SHA+'"',1),
      ('parent = load(BASE, "overlap_complete_parent2699_admission")',
       'parent = load(BASE, "seed_layout_complete_parent2712_admission").load()[0]',1),
      ('value["functions"] == 2712','value["functions"] == 2713',1),
      ('         ancestor_source, ancestor_build_report):',
       '         ancestor_source, ancestor_build_report, seed_parent_source, seed_parent_build_report):',1),
      ('    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]),\n'
       '                           ancestor_source, ancestor_build_report, donor_parent_source,\n'
       '                           typed_build_report, common_build_report)',
       '    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]),\n'
       '                           seed_parent_source, seed_parent_build_report, donor_parent_source,\n'
       '                           typed_build_report, common_build_report, ancestor_source, ancestor_build_report)',1),
      ('result["functions"] == 2712','result["functions"] == 2713',1),
      ('"heptatorch.common2712.build.v1"','"heptatorch.common2713.build.v1"',1),
      ('outer["functions"] == 2712','outer["functions"] == 2713',1),
      ('complete_original_common2711_admission=baseline','complete_original_common2712_admission=baseline',1),
    ]
    value=source.decode()
    for before,after,count in edits:
        need(value.count(before)==count and after not in value,"exact whole2713 admission edit: "+before)
        value=value.replace(before,after)
    inverse=value
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"complete2713 admission inverse cardinality")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==source and ORIGINAL.read_bytes()==raw,"all original2712 admission bytes restored")
    compile(value,str(ORIGINAL)+":six-cold-builds","exec",dont_inherit=True,optimize=0)
    return value.encode(),dict(schema="heptatorch.common2713.complete-admission-inverse.v1",
        original_wrapper_sha256=ORIGINAL_SHA,original_effective_sha256=sha(source),
        effective_sha256=sha(value.encode()),whole_original_effective_file_inverse=True,
        original2712_whole_admission_inverse=prior,
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        all_six_complete_source_object_process_input_predicates_preserved=True,
        previous_numerical_qualification_transferred=False)
def load():
    raw,proof=derive();value=types.ModuleType("seed_layout_complete_six_build_admission")
    value.__file__=str(Path(__file__).resolve())
    exec(compile(raw,str(ORIGINAL)+":common2713","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,proof
