"""Exact2713 source and actually observed ELF; retain the entire five-parent build chain."""
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="450cdd7401a5801e2181397a6c0f17df46c9d05bfabe76dc93d6920c6cd828d8"
NATIVE=None
ORIGINAL=ROOT/"tests/common2712_f64_factory_successor_v1/binding.py"
ORIGINAL_SHA="8d73ad79b87e619634ab4e7f372e71f3c31a6db49bcdbbfdfd5b9c5fb024dcfd"
OWN=("binding.py","admission.py","adapter.py","model.py","engine.py","reference_read.py",
     "run.py","check.py","observe_build.py","inputs-lock.json","source-derivation.json","execution-lock.json")
def _original():
    import hashlib,importlib.util
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("complete frozen2712 F64 binding")
    spec=importlib.util.spec_from_file_location("layout_full_original2712_binding",ORIGINAL)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    if ORIGINAL.read_bytes()!=raw:raise ValueError("frozen binding changed while loaded")
    return result
original=_original()
need,sha,identity,bytes_identity,save,load,Inputs,census=(getattr(original,k) for k in
    ("need","sha","identity","bytes_identity","save","load","Inputs","census"))
def fixed_inputs():
    lock=json.loads((HERE/"inputs-lock.json").read_bytes())
    need(lock["schema"]=="heptatorch.common2713.f64-direct-boundaries.inputs-lock.v1","explicit2713 full source profile")
    paths=[]
    for relative,expected in lock["fixed_sources"].items():
        path=ROOT/relative;actual=identity(path)
        need({k:actual[k] for k in ("bytes","sha256")}==expected,"whole frozen inherited producer: "+relative)
        paths.append(path)
    return paths
def admitted():
    fixed_inputs()
    return load(HERE/"admission.py","layout_full_six_build_admission").load()
def source_paths():
    value,unused=admitted()
    return sorted(set(original.source_paths()+value.source_paths()+fixed_inputs()+[HERE/n for n in OWN]))
def execution():
    value=load(HERE/"admission.py","layout_execution_observation").load()[0].execution()
    need(value["functions"]==2713 and value["source_sha256"]==SOURCE,"actual2713 complete cold observation")
    return value
def model_source_contract(source_path,parent_path,ancestor_path):
    baseline=original.model_source_contract(parent_path,ancestor_path)
    composer=load(ROOT/"tools/current_runtime/f64_leaf_seed_layout_v1/compose.py","layout_model_complete_inverse")
    raw=Path(source_path).read_bytes();parent=Path(parent_path).read_bytes()
    need(sha(raw)==SOURCE and composer.inverse(raw)==parent,"whole2713 to2712 source inverse")
    lock=json.loads((HERE/"inputs-lock.json").read_bytes())
    bodies={m.group(1):m.group(0).encode() for m in re.finditer(
        r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?(?=^fn |\Z)',raw.decode(),re.M|re.S)}
    need(len(bodies)==2713,"entire2713 descriptor/owner source population")
    for name,expected in lock["complete_capacity_source_bodies"].items():
        need(bytes_identity(bodies[name])==expected,"whole actual allocation-capacity body: "+name)
    need(Path(source_path).read_bytes()==raw and Path(parent_path).read_bytes()==parent,"whole model source remains unchanged")
    return dict(complete_original2712_contract=baseline,complete_source_inverse=bytes_identity(parent),
        actual_source=bytes_identity(raw),capacity_source_bodies=lock["complete_capacity_source_bodies"],
        logical_storage_bytes_separate_from_align16_allocation_capacity=True,
        no_padding_value_zero_assumption=True,all84_descriptor_words_and_all8_live_tables_required=True)
def bind(a):
    global NATIVE
    module,proof=admitted()
    result=module.bind(a.build_report,a.binary,a.parent_source,a.parent_build_report,
        a.donor_parent_source,a.base_build_report,a.common_build_report,a.ancestor_source,
        a.ancestor_build_report,a.seed_parent_source,a.seed_parent_build_report)
    observed=execution();NATIVE=observed["native_sha256"]
    need(result["source_sha256"]==SOURCE and result["native_sha256"]==NATIVE,"same actually observed2713 source and ELF")
    result["complete2713_admission_source_inverse"]=proof
    result["explicit_f64_factory_model_source_contract"]=model_source_contract(
        Path(a.build_report).resolve().parent.parent/"aggregate.hepta",a.parent_source,a.ancestor_source)
    result["actual_execution_lock"]=observed
    return result
