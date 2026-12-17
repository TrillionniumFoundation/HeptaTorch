"""One actual joint build plus the six complete original builds; the real composer parent remains2712."""
import hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2763_f64_seed_boundaries_v1/admission.py"
ORIGINAL_SHA="fa810a26bc9d5429c82103390e911fdf9d88cc445b44033ff64951e876d87f47"
PARENT="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
SOURCE="d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(path.read_bytes()==raw,"whole source unchanged on import")
    return value
def derive():
    raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,"complete frozen2763 source-only admission wrapper")
    previous=module(ORIGINAL,"final_original_full2763_source_admission")
    original,prior=previous.derive()
    edits=[
      ('PACKAGE = ROOT / "tools/current_runtime/common2712_clone_union_v1"',
       'PACKAGE = ROOT / "tools/current_runtime/common2712_clone_union_v2"',1),
      ('SOURCE = "3adb0043d0a77b380db8ba6db16cf1b0040e19b97a50ec9d0abfae3eb44e90ce"','SOURCE = "'+SOURCE+'"',1),
      ('value["functions"] == 2763','value["functions"] == 2764',1),
      ('result["functions"] == 2763','result["functions"] == 2764',1),
      ('"heptatorch.common2763.build.v1"','"heptatorch.common2764.build.v1"',1),
      ('outer["functions"] == 2763','outer["functions"] == 2764',1),
    ]
    source=original.decode()
    for before,after,count in edits:
        need(source.count(before)==count and after not in source,"whole final admission edit: "+before)
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"whole final admission inverse cardinality")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==original and ORIGINAL.read_bytes()==raw,"entire original seven-build admission byte inverse")
    compile(source,str(ORIGINAL)+":final-seven-builds","exec",dont_inherit=True,optimize=0)
    return source.encode(),dict(schema="heptatorch.common2764.complete-admission-inverse.v1",
        original_wrapper_sha256=ORIGINAL_SHA,original_effective_sha256=sha(original),effective_sha256=sha(source.encode()),
        frozen2763_source_only_admission_inverse=prior,whole_original_effective_file_inverse=True,
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        actual_composer_parent_is2712=True,independent2713_baseline_is_not_a_fabricated_parent=True,
        original2763_is_not_a_native_baseline=True,
        all_seven_complete_source_object_process_input_predicates_preserved=True,
        previous_numerical_qualification_transferred=False)
def load():
    raw,proof=derive();support=module(HERE/"union_source.py","joint_complete_source_inventory")
    value=types.ModuleType("joint_full_seven_build_admission");value.__file__=str(Path(__file__).resolve())
    value.__dict__["_UNION_SOURCE_PATHS"]=support.source_paths
    exec(compile(raw,str(ORIGINAL)+":common2763","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,proof
