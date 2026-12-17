"""One actual joint build plus the six complete original builds; the real composer parent remains2712."""
import hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2713_f64_seed_boundaries_v1/admission.py"
ORIGINAL_SHA="c83685a43edf80d7c8b4e75569a0c81480d325f68aa4e10d5294a890099a0cc2"
PARENT="5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
SOURCE="3adb0043d0a77b380db8ba6db16cf1b0040e19b97a50ec9d0abfae3eb44e90ce"
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    need(path.read_bytes()==raw,"whole source unchanged on import")
    return value
def derive():
    raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,"complete frozen2713 admission wrapper")
    previous=module(ORIGINAL,"joint_original_full2713_admission")
    original,prior=previous.derive()
    old_base_sha=previous.ORIGINAL_SHA
    edits=[
      ('PACKAGE = ROOT / "tools/current_runtime/f64_leaf_seed_layout_v1"',
       'PACKAGE = ROOT / "tools/current_runtime/common2712_clone_union_v1"',1),
      ('SOURCE = "450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8"','SOURCE = "'+SOURCE+'"',1),
      ('BASE = ROOT / "tests/common2712_f64_factory_successor_v1/admission.py"',
       'BASE = ROOT / "tests/common2713_f64_seed_boundaries_v1/admission.py"',1),
      ('BASE_SHA = "'+old_base_sha+'"','BASE_SHA = "'+ORIGINAL_SHA+'"',1),
      ('composer.source_paths()','_UNION_SOURCE_PATHS()',1),
      ('value["functions"] == 2713','value["functions"] == 2763',1),
      ('         ancestor_source, ancestor_build_report, seed_parent_source, seed_parent_build_report):',
       '         ancestor_source, ancestor_build_report, seed_parent_source, seed_parent_build_report, layout_build_report):',1),
      ('    baseline = parent.bind(parent_build_report, Path(parent_outer["native"]["path"]),\n'
       '                           seed_parent_source, seed_parent_build_report, donor_parent_source,\n'
       '                           typed_build_report, common_build_report, ancestor_source, ancestor_build_report)',
       '    layout_root = Path(layout_build_report).resolve().parent.parent\n'
       '    layout_outer_raw = reader.read(layout_root / "build.json")\n'
       '    layout_outer = json.loads(layout_outer_raw)\n'
       '    need(Path(layout_outer["native_build"]["path"]).resolve() == Path(layout_build_report).resolve(),\n'
       '         "explicit actual2713 baseline, distinct from the actual2712 composer parent")\n'
       '    baseline = parent.bind(layout_build_report, Path(layout_outer["native"]["path"]),\n'
       '                           parent_source, parent_build_report, donor_parent_source, typed_build_report,\n'
       '                           common_build_report, ancestor_source, ancestor_build_report,\n'
       '                           seed_parent_source, seed_parent_build_report)\n'
       '    need(baseline["source_sha256"] == "450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8"\n'
       '         and reader.read(layout_root / "build.json") == layout_outer_raw,\n'
       '         "the entire actual2713 six-build baseline remains unchanged")',1),
      ('result["functions"] == 2713','result["functions"] == 2763',1),
      ('"heptatorch.common2713.build.v1"','"heptatorch.common2763.build.v1"',1),
      ('outer["functions"] == 2713','outer["functions"] == 2763',1),
      ('complete_original_common2712_admission=baseline','complete_original_common2713_admission=baseline',1),
      ('and reader.read(parent_root / "build.json") == parent_outer_raw, "all original/current build receipts unchanged")',
       'and reader.read(parent_root / "build.json") == parent_outer_raw\n'
       '         and reader.read(layout_root / "build.json") == layout_outer_raw, "all original/current build receipts unchanged")',1),
    ]
    source=original.decode()
    for before,after,count in edits:
        need(source.count(before)==count and after not in source,"whole joint admission edit: "+before)
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"whole joint admission inverse cardinality")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==original and ORIGINAL.read_bytes()==raw,"entire original six-build admission byte inverse")
    compile(source,str(ORIGINAL)+":seven-builds","exec",dont_inherit=True,optimize=0)
    return source.encode(),dict(schema="heptatorch.common2763.complete-admission-inverse.v1",
        original_wrapper_sha256=ORIGINAL_SHA,original_effective_sha256=sha(original),effective_sha256=sha(source.encode()),
        original_six_build_admission=prior,whole_original_effective_file_inverse=True,
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        actual_composer_parent_is2712=True,independent2713_baseline_is_not_a_fabricated_parent=True,
        all_seven_complete_source_object_process_input_predicates_preserved=True,
        previous_numerical_qualification_transferred=False)
def load():
    raw,proof=derive();support=module(HERE/"union_source.py","joint_complete_source_inventory")
    value=types.ModuleType("joint_full_seven_build_admission");value.__file__=str(Path(__file__).resolve())
    value.__dict__["_UNION_SOURCE_PATHS"]=support.source_paths
    exec(compile(raw,str(ORIGINAL)+":common2763","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value,proof
