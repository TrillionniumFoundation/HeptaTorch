#!/usr/bin/env python3
"""Prepare actual972 original35 observers with complete original206 inverses."""
import argparse,hashlib,importlib.util,json,os,shutil,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
C6=B/"canonical933-original35-v6/candidate"
C7=B/"canonical972-original35-v1/candidate"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
BUILD="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
ROUTES="51495142b18a824d200b461bf14391c2c97ea6bccaf190edb457bd42cd67af1d"
ORIGINAL_RUNTIME="faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233"
SEMANTIC_API="3e9b7d43b322669641e1a2d2de3882b270a1985771f236e5873771c8b758cc5d"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def encoded(obj):return (json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(path,expected=None):
    path=Path(path).absolute()
    need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"physical ordinary input: "+str(path))
    raw=path.read_bytes()
    need(expected is None or sha(raw)==expected,"exact source input: "+str(path))
    return raw
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def write_new(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
def copy_new(source,target):
    raw=read(source);write_new(target,raw);os.chmod(target,source.stat().st_mode&0o777)
    need(read(target)==raw,"complete copied helper")
    return sha(raw)
def stage(derived,proofs,relative,edits,label):
    before=derived[relative];value=before
    for row in edits:
        a,b=row["before"].encode(),row["after"].encode()
        need(row["count"]==1 and value.count(a)==1 and b not in value,"one unique source stage anchor: "+label)
        value=value.replace(a,b,1)
    restored=value
    for row in reversed(edits):
        a,b=row["before"].encode(),row["after"].encode()
        need(restored.count(b)==1,"one complete inverse stage anchor")
        restored=restored.replace(b,a,1)
    need(restored==before,"whole source stage inverse")
    compile(value,relative,"exec",dont_inherit=True,optimize=0)
    entry=proofs["files"].setdefault(relative,dict(original_sha256=sha(before),stages=[]))
    entry["stages"].append(dict(schema="heptatorch.canonical972.explicit-observer-stage.v1",
       label=label,original_sha256=sha(before),derived_sha256=sha(value),
       replacements=edits,whole_file_inverse_exact=True,native_execution_performed=False))
    entry["derived_sha256"]=sha(value);derived[relative]=value
    return value

def prepare(output):
    output=Path(output).absolute()
    need(not sys.flags.optimize and sys.flags.isolated and not output.exists(),"unoptimized isolated preparation in a new directory")
    output.mkdir(parents=True)
    oldhere=C6/"tools/current_runtime/canonical933_admission"
    actualhere=C7/"tools/current_runtime/canonical933_admission"
    oldconfigraw=read(oldhere/"run-config.json");oldconfig=json.loads(oldconfigraw)
    need(read(oldhere/"runtime.py",ORIGINAL_RUNTIME)==read(actualhere/"runtime.py"),
         "C7 begins with the complete frozen C6 runtime, never a prior failed mutation")
    for relative,pin in oldconfig["helper_inputs"].items():
        need(read(C6/relative,pin)==read(C7/relative,pin),"all old helper bytes remain exact")
    for name in ("run-config.json","actual-profile.json","derivations.json","source-transition.json",
                 "delta.hepta","source-inverse.json","semantic-native-policy.json","runtime.py","preflight.py"):
        origin=actualhere/name
        if origin.exists():copy_new(origin,output/"historical-C6-admission"/name)
    copy_report=json.loads(read(C7.parent/"copy-only.json"))
    need(copy_report["metadata_still_historical933"] is True,"explicit copy-only historical preparation")
    draft=json.loads(read(B/"audit/canonical972-c7-source-draft-v2.json"))
    need(draft["status"]=="SOURCE_DERIVED_ALL_INVERSES_EXACT_NATIVE_AND_TORCH_NOT_RUN"
         and draft["new_control_sites"]==14,"complete new source derivation")
    helper_inputs=dict(oldconfig["helper_inputs"])
    for spelling,row in draft["files"].items():
        source=HERE/spelling
        raw=read(source,row["sha256"]);need(len(raw)==row["bytes"],"complete new preparation source")
        relative=Path("tools/current_runtime/canonical972_admission")/spelling
        helper_inputs[relative.as_posix()]=copy_new(source,C7/relative)
    own_relative=Path("tools/current_runtime/canonical972_admission/isolate972.py")
    helper_inputs[own_relative.as_posix()]=copy_new(Path(__file__).resolve(),C7/own_relative)
    for name in ("compat_runtime.py","preflight972.py"):
        target=actualhere/("runtime.py" if name=="compat_runtime.py" else "preflight.py")
        target.write_bytes(read(HERE/name))
        helper_inputs[target.relative_to(C7).as_posix()]=sha(read(target))
    # The immutable external actual972 reader and all its physical source ancestry.
    actualrt=load(HERE/"runtime.py","canonical972_prepare_actual_physical_reader")
    inputs=actualrt.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE/"routes.py",ROUTES)
    profile=actualrt.profile(inputs.bind)
    native=Path(profile["build_directory"])
    need((profile["source_sha256"],profile["native_sha256"],profile["build_sha256"],profile["functions"],profile["units"])==
         (SOURCE,IMAGE,BUILD,972,21),"explicit actual972 profile")
    built,reader_derivation=actualrt.bind_actual_build(native,inputs)
    source=inputs.bind(native/"runtime.hepta",SOURCE)
    canonical,ancestry=actualrt.source_ancestry(source,inputs)
    original_repository=Path(oldconfig["original_repository"])
    need(canonical==read(original_repository/"tools/current_runtime/source/runtime.hepta"),"true original800 source bytes")

    metadata=load(HERE/"metadata/prepare.py","canonical972_complete_metadata_plan")
    old,inventory=metadata.originals(original_repository)
    ctor=load(C7/"tools/current_runtime/canonical933_constructor_admission/project.py","canonical972_old_exact_constructor_projector")
    old=metadata.constructor_originals(old,original_repository,ctor)
    # C7 retains all copied source producers before any metadata transformation.
    for relative in old:
        need(read(C7/relative)==read(C6/relative),"the candidate starts at its documented immutable C6 input")
    sys.path.insert(0,str(C7/"tests"))
    companion=load(C7/"tests/public_f64_sqrt_controls/cases.py","canonical972_strict2_preparation_producers")
    import pinned_reference_custody as custody
    strict=B/"strict-oracle-v1/bin/python"
    reference_paths=companion.producer_files(C7,str(strict.resolve(strict=True)))+custody.source_files(C7)
    producer_pins={str(Path(p).resolve(strict=True)):sha(read(Path(p).resolve(strict=True))) for p in reference_paths}

    derived,proofs,profile=metadata.plan(old,inventory,profile,structural=True)
    semantic=load(C7/"tools/current_runtime/canonical927_integration/semantic_adapter.py","canonical972_frozen_semantic_controls")
    semantic_manifest=json.loads(read(C7/"tools/current_runtime/canonical927_integration/semantic-api.json",SEMANTIC_API))
    derived,proofs=metadata.semantic_plan(derived,proofs,semantic,semantic_manifest)
    f64=load(actualhere/"recipes_f64_controls.py","canonical972_frozen_F64_Half_controls")
    derived,proofs=metadata.f64_control_plan(derived,proofs,f64)
    typed=load(actualhere/"recipes_typed_controls.py","canonical972_frozen_typed10_controls")
    derived,proofs=metadata.typed_control_plan(derived,proofs,typed)
    derived,proofs=metadata.constructor_plan(derived,proofs,ctor)
    sqrt=load(C7/"tools/current_runtime/canonical972_admission/recipes_f64_sqrt_controls.py","canonical972_strict2_sqrt_source_successors")
    sqrt_proofs={}
    for relative in sqrt.TARGETS:
        before=derived[relative];after,proof=sqrt.apply(relative,before)
        restored,inverse=sqrt.restore(relative,after)
        need(restored==before and inverse==proof,"complete explicit F64sqrt successor")
        edits=[dict(before=x["before"],after=x["after"],count=x["expected_count"],
                    label="F64sqrt:"+x["function"]) for x in proof["unique_replacement_sites"]]
        need(stage(derived,proofs,relative,edits,"F64sqrt strict2 control successor")==after,"full declared source stage")
        sqrt_proofs[relative]=proof
    relative="tests/current_runtime_original35/observer.py"
    before='ROOT / "tools/current_runtime/canonical933_constructor_admission/project.py"'
    after='Path('+repr(str(HERE/"routes.py"))+')'
    edits=[dict(before=before,after=after,count=1,label="actual972 complete constructor and actual build source admission"),
           dict(before='"current35_explicit933_constructor_admission"',after='"current35_explicit972_constructor_admission"',
                count=1,label="explicit successor constructor module identity")]
    stage(derived,proofs,relative,edits,"actual972 constructor source proof")
    proofs.update(f64_sqrt_successor_files=2,f64_sqrt_successor_sites=14,
        f64_sqrt_successor_source_proofs=sqrt_proofs,strict_f64_sqrt_reference_rows_required=2,
        actual_function_count=972,actual_object_count=21,original_native_PASS_transferred=False)
    metadata.verify_derivations(old,derived,proofs)
    for relative,raw in derived.items():
        spelled=str((C7/relative).resolve(strict=True))
        if spelled in producer_pins:
            need(sha(raw)==producer_pins[spelled],"a bound strict2 producer cannot change during/reference after capture")
    # Every file below is an explicit full206 inverse from the physical original.
    for relative,raw in derived.items():(C7/relative).write_bytes(raw)
    actual_policy=load(C7/"tools/current_runtime/canonical972_admission/source_policy972.py","canonical972_actual125127_policy")
    native_policy=actual_policy.verify_policy(source,C7,inputs.bind)

    generated={"actual-profile.json":encoded(profile),"derivations.json":encoded(proofs),
       "source-transition.json":encoded(dict(schema="heptatorch.canonical972.actual-original800-transition.v1",
           actual_source_sha256=SOURCE,actual_native_sha256=IMAGE,actual_build_sha256=BUILD,
           actual_functions=972,actual_units=21,ancestry=ancestry,
           actual_native_PASS_transferred=False)),
       "source-inverse.json":encoded(ancestry),"semantic-native-policy.json":encoded(native_policy)}
    for name,raw in generated.items():(actualhere/name).write_bytes(raw)
    if (actualhere/"delta.hepta").exists():(actualhere/"delta.hepta").unlink()
    components=dict(oldconfig["component_admission_inputs"])
    integration=load(ROOT/"tools/current_runtime/canonical972_integration/project.py","canonical972_complete_component_inventory")
    for spelling,pin in integration.input_inventory().items():
        need(spelling not in components or components[spelling]==pin,"old/new component input identity disagreement")
        components[spelling]=pin
    for name in ("runtime.py","prepare.py","qualification.py","qualification-original933.py",
                 "qualification-derivation.json","admission-contract.json","actual-profile.json","routes.py"):
        p=HERE/name;components[str(p)]=sha(read(p))
    for name in ("project.py","source-contract.json"):
        p=ROOT/"tools/current_runtime/canonical972_integration"/name;components[str(p)]=sha(read(p))
    for name in sqrt.COMPANION_FILES:
        relative=Path("tests/public_f64_sqrt_controls")/name
        helper_inputs[relative.as_posix()]=sha(read(C7/relative))
    def external(name):
        p=HERE/name;data=read(p)
        return dict(path=str(p),bytes=len(data),sha256=sha(data))
    config=dict(schema="heptatorch.canonical-current-isolated-admission.v1",
       original_repository=str(original_repository),original_commit=oldconfig["original_commit"],
       original_preparation_source_repository=str(C6),original_preparation_config_sha256=sha(oldconfigraw),
       actual_profile_sha256=sha(generated["actual-profile.json"]),
       derivations_sha256=sha(generated["derivations.json"]),
       source_transition_sha256=sha(generated["source-transition.json"]),
       runtime_implementation_sha256=sha(read(actualhere/"runtime.py")),
       derived_qualification_sha256=profile["derived_qualification_sha256"],
       helper_inputs=helper_inputs,component_admission_inputs=components,
       additional_original_inputs=proofs["additional_original_inputs"],
       actual972_runtime=external("runtime.py"),actual972_routes=external("routes.py"),
       explicit_actual_functions=972,explicit_actual_units=21,
       all_original206_source_inverses_verified=True,
       native_execution_performed_by_preparation=False,whole_pytorch_rewrite_complete=False)
    (actualhere/"run-config.json").write_bytes(encoded(config))
    for path,pin in producer_pins.items():need(sha(read(Path(path)))==pin,"all strict2 producer bytes remain immutable")
    for relative,pin in helper_inputs.items():need(sha(read(C7/relative))==pin,"every copied helper byte remains immutable")
    for path,pin in components.items():need(sha(read(Path(path)))==pin,"every physical component source remains immutable")
    metadata.verify_derivations(old,{p:read(C7/p) for p in old},proofs)
    need(inputs.recheck(),"all actual build/source readback inputs remain unchanged")
    result=dict(schema="heptatorch.canonical972.original35-physical-preparation.v1",
       status="PREPARED_ACTUAL972_ALL206_INVERSES_SOURCE_GATES_AND_NUMERICS_NOT_RUN",
       repository=str(C7),original_repository=str(original_repository),actual_build_directory=str(native),
       source_sha256=SOURCE,native_sha256=IMAGE,build_sha256=BUILD,functions=972,units=21,
       original_files=205,additional_original_files=1,whole_file_inverse_files=206,
       derived_files=len(proofs["files"]),replacement_sites=sum(len(s["replacements"]) for r in proofs["files"].values() for s in r["stages"]),
       original_groups=35,original_cases=16365,additional_f64_cases=1124,additional_f64_sessions=1175,
       strict_semantic_reference_rows=16,strict_F64_Half_reference_rows=2,strict_typed_reference_rows=10,
       strict_F64_sqrt_reference_rows=2,original_Half_typed_and_F64_successors_preserved=True,
       original31_source_gates_retained=True,additional_source_gates=2,
       actual_parameter_source_policy=native_policy,actual_complete_build_reader_derivation=reader_derivation,
       full_actual_source_ancestry=ancestry,reference_producers_unchanged=producer_pins,
       run_config_sha256=sha(encoded(config)),native_execution_performed=False,Torch_execution_performed=False,
       numerical_qualification_transferred=False,full_project_status="HOLD",
       helper_inputs=helper_inputs,component_admission_inputs=components)
    write_new(output/"report.json",encoded(result))
    print(json.dumps({k:result[k] for k in ("status","functions","units","whole_file_inverse_files","derived_files","replacement_sites")}),flush=True)
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    prepare(p.parse_args().output)
if __name__=="__main__":main()
