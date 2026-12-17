"""Exact2764 source and actually observed ELF; retain all six baseline builds and the real2712 composer parent."""
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
NATIVE=None
ORIGINAL=ROOT/"tests/common2713_f64_seed_boundaries_v1/binding.py"
ORIGINAL_SHA="2f0897bd56c6eac0bd7005f33df5c6b4928082cc3dd47a97c5f1b8896055be8f"
OWN=("binding.py","admission.py","adapter.py","model.py","engine.py","reference_read.py",
     "run.py","check.py","observe_build.py","inputs-lock.json","source-derivation.json","execution-lock.json","union_source.py")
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
    need(lock["schema"]=="heptatorch.common2764.f64-direct-boundaries.inputs-lock.v1","explicit2764 full source profile")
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
    need(value["functions"]==2764 and value["source_sha256"]==SOURCE,"actual2764 complete cold observation")
    return value
def model_source_contract(source_path,parent_path,ancestor_path,layout_path):
    baseline=original.model_source_contract(layout_path,parent_path,ancestor_path)
    support=load(HERE/"union_source.py","joint_complete_model_source_boundaries")
    proof=support.prove(source_path,parent_path,layout_path)
    return dict(complete_original2713_direct_owner_contract=baseline,
        complete_joint_source_and_explicit_model_function_inverses=proof,
        all84_descriptor_words_and_all8_live_tables_required=True,
        no_nonleaf_or_retained_state_projection=True,
        actual_direct10_native_and_full_raw_replay_still_required=True)

def bind(a):
    global NATIVE
    module,proof=admitted()
    result=module.bind(a.build_report,a.binary,a.parent_source,a.parent_build_report,
        a.donor_parent_source,a.base_build_report,a.common_build_report,a.ancestor_source,
        a.ancestor_build_report,a.seed_parent_source,a.seed_parent_build_report,a.layout_build_report)
    observed=execution();NATIVE=observed["native_sha256"]
    need(result["source_sha256"]==SOURCE and result["native_sha256"]==NATIVE,"same actually observed2764 source and ELF")
    result["complete2764_admission_source_inverse"]=proof
    result["explicit_f64_factory_model_source_contract"]=model_source_contract(
        Path(a.build_report).resolve().parent.parent/"aggregate.hepta",a.parent_source,a.ancestor_source,
        Path(a.layout_build_report).resolve().parent.parent/"aggregate.hepta")
    result["actual_execution_lock"]=observed
    return result
