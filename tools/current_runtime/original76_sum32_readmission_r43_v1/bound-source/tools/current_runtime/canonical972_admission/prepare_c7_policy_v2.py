#!/usr/bin/env python3
"""Create a new C7 checkout for one explicit pure Half-control admission successor."""
from pathlib import Path
import ast
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import sys

HERE=Path(__file__).resolve().parent
B=HERE.parents[3]
OLD=B/"canonical972-original35-v1/candidate"
NEW=B/"canonical972-original35-v2/candidate"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
PREFLIGHT="2656ebee5562add68ed7c981d6eb83b33074192d149126f92418a913e792edb9"
HELPER="tools/current_runtime/canonical972_admission/f64_half_policy972.py"
RUNTIME="tools/current_runtime/canonical933_admission"
RUN_BEFORE="    original['f64_half_controls_source_admission'] = half_controls.admit(inputs)\n"
RUN_AFTER=("    actual_half_admission = module(ROOT / 'tools/current_runtime/canonical972_admission/f64_half_policy972.py',\n"
           "        'f64_half_controls_complete_actual972_admission', inputs.bind)\n"
           "    original['f64_half_controls_source_admission'] = actual_half_admission.admit(ROOT, inputs)\n")
PRE_BEFORE="    stage('actual972-original125-127-parameter-policy', actual_parameter_policy)\n"
PRE_AFTER=PRE_BEFORE+"""
    def actual_f64_half_control_helper():
        path = ROOT / 'tools/current_runtime/canonical972_admission/f64_half_policy972.py'
        inputs.bind(path)
        helper = load(path, 'canonical972_actual_F64_Half_control_admission')
        proof = helper.admit(ROOT, inputs)
        assert proof['actual_source_functions'] == 972
        assert proof['pure_admission_derivation']['whole_file_inverse_exact']
        assert proof['pure_admission_derivation']['changed_definitions'] == ['admit']
        assert proof['original_helper_physical_bytes_unchanged'] is True
        return proof

    stage('actual972-F64-Half-control-source-helper', actual_f64_half_control_helper)
"""
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
    path=Path(path);stat=path.lstat()
    need(path.is_file() and not path.is_symlink(),"regular fixed preparation input: "+str(path))
    raw=path.read_bytes()
    after=path.lstat()
    need((stat.st_dev,stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"unchanged complete read")
    need(expected is None or sha(raw)==expected,"exact preparation input: "+str(path))
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    sys.modules[name]=value;spec.loader.exec_module(value);return value
def defs(raw):
    return {node.name:ast.get_source_segment(raw.decode(),node) for node in ast.parse(raw).body
            if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
def replace(raw,before,after,label,changed=None):
    a,b=before.encode(),after.encode()
    need(raw.count(a)==1 and b not in raw,"one exact metadata admission anchor: "+label)
    new=raw.replace(a,b,1)
    need(new.count(b)==1 and new.replace(b,a,1)==raw,"complete metadata admission inverse: "+label)
    compile(new,label,"exec",dont_inherit=True,optimize=0)
    oldfn,newfn=defs(raw),defs(new)
    names=[n for n in oldfn if n in newfn and oldfn[n]!=newfn[n]]
    if changed is not None:
        need(list(oldfn)==list(newfn) and names==changed,"only declared pure source-admission caller changed")
    return new,dict(original_sha256=sha(raw),derived_sha256=sha(new),
        replacements=[dict(before=before,after=after,count=1)],whole_file_inverse_exact=True,
        changed_definitions=names,unchanged_definition_sha256={n:sha(oldfn[n].encode()) for n in oldfn if n in newfn and oldfn[n]==newfn[n]},
        numeric_expected_values_changed=False,native_execution_performed=False)
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    output=parser.parse_args().output.absolute()
    need(sys.flags.isolated and not sys.flags.optimize and not NEW.exists() and not output.exists(),
         "fresh isolated preparation and retained immutable C7 v1")
    output.mkdir(parents=True);(output/"original-frozen-inputs").mkdir()
    oldconfigraw=read(OLD/RUNTIME/"run-config.json");oldconfig=json.loads(oldconfigraw)
    oldderivation=read(OLD/RUNTIME/"derivations.json",oldconfig["derivations_sha256"])
    for rel,pin in oldconfig["helper_inputs"].items():read(OLD/rel,pin)
    for name in ("runtime.py","run-config.json","actual-profile.json","derivations.json","preflight.py"):
        write(output/"original-frozen-inputs"/name,read(OLD/RUNTIME/name))
    inventory=[]
    for path in sorted(OLD.rglob("*")):
        need(not path.is_symlink(),"no implicit link substitution in copied checkout")
        if path.is_file():inventory.append(dict(relative=path.relative_to(OLD).as_posix(),bytes=path.stat().st_size,mode=path.stat().st_mode&0o777))
    NEW.parent.mkdir(parents=True,exist_ok=False)
    shutil.copytree(OLD,NEW,copy_function=shutil.copy2)
    copied=[]
    for item in inventory:
        rel=item["relative"];a,b=read(OLD/rel),read(NEW/rel)
        need(a==b and (OLD/rel).stat().st_ino!=(NEW/rel).stat().st_ino,"physical independent exact copied file: "+rel)
        copied.append(dict(item,sha256=sha(a)))
    write(output/"copied-inventory.json",encoded(copied))
    # Mutable reference locators are preserved as history, never reused as this checkout's references.
    locators=[]
    for path in sorted((NEW/"build").glob("canonical*-reference.json")):
        raw=read(path);rel=path.relative_to(NEW).as_posix()
        write(output/"historical-reference-locators"/path.name,raw)
        path.unlink();locators.append(dict(path=rel,bytes=len(raw),sha256=sha(raw),old_reference_not_reused=True))
    write(output/"historical-reference-locators.json",encoded(locators))
    helper_source=read(HERE/"f64_half_policy972.py")
    write(NEW/HELPER,helper_source)
    prep_rel="tools/current_runtime/canonical972_admission/prepare_c7_policy_v2.py"
    write(NEW/prep_rel,read(Path(__file__).resolve()))
    runrel="tests/f64_view/run.py";runold=read(NEW/runrel)
    runnew,runproof=replace(runold,RUN_BEFORE,RUN_AFTER,"pure actual972 F64 Half admission caller",["references"])
    (NEW/runrel).write_bytes(runnew)
    preold=read(NEW/RUNTIME/"preflight.py",PREFLIGHT)
    prenew,preproof=replace(preold,PRE_BEFORE,PRE_AFTER,"mandatory actual Half-control helper source preflight",["main"])
    (NEW/RUNTIME/"preflight.py").write_bytes(prenew)
    derivations=json.loads(oldderivation)
    row=derivations["files"][runrel]
    need(row["derived_sha256"]==sha(runold),"the previous complete run source is frozen")
    row["stages"].append(dict(runproof,schema="heptatorch.canonical972.explicit-observer-stage.v1",
                             label="pure972 F64 Half control source admission callback"))
    row["derived_sha256"]=sha(runnew)
    newderivation=encoded(derivations);(NEW/RUNTIME/"derivations.json").write_bytes(newderivation)
    helper=load(NEW/HELPER,"canonical972_new_pure_admission_derivation")
    adapted,helperproof=helper.derive(read(NEW/"tests/f64_half_controls/native.py",helper.ORIGINAL))
    proof=dict(schema="heptatorch.canonical972.c7-f64-policy-successor.v1",
        status="SOURCE_SUCCESSOR_ONLY_NUMERICS_NOT_RUN",previous_checkout=str(OLD),repository=str(NEW),
        original_config_sha256=sha(oldconfigraw),source_sha256=SOURCE,
        pure_control_helper_derivation=helperproof,observer_caller_derivation=runproof,preflight_derivation=preproof,
        previous33_gates_preserved=True,required_source_gates=34,
        original1124_cases_and1175_sessions_preserved=True,original19_positions_preserved=True,
        original_numeric_owner_reference_and_transport_predicates_unchanged=True,
        previous_zero_frame_failure_preserved=True,native_execution_performed=False,
        numerical_qualification_transferred=False,full_project_status="HOLD")
    proofrel="tools/current_runtime/canonical972_admission/c7-f64-policy-successor.json"
    write(NEW/proofrel,encoded(proof))
    config=dict(oldconfig);helpers=dict(config["helper_inputs"])
    for rel in (HELPER,prep_rel,proofrel,RUNTIME+"/preflight.py"):
        helpers[rel]=sha(read(NEW/rel))
    config.update(helper_inputs=helpers,derivations_sha256=sha(newderivation),
        previous_frozen_checkout=str(OLD),previous_run_config_sha256=sha(oldconfigraw),
        actual972_f64_half_policy_successor=dict(path=proofrel,sha256=sha(encoded(proof))),
        mandatory_source_preflight_count=34)
    (NEW/RUNTIME/"run-config.json").write_bytes(encoded(config))
    for rel,pin in helpers.items():read(NEW/rel,pin)
    for spelling,pin in config["component_admission_inputs"].items():read(Path(spelling),pin)
    sys.path.insert(0,str(NEW/"tests"))
    runtime=load(NEW/RUNTIME/"runtime.py","canonical972_fresh_policy_runtime")
    from numeric_predicates.run import Inputs
    inputs=Inputs();inputs.bind(Path(__file__).resolve())
    configuration,original=runtime.configuration(inputs.bind)
    registered=runtime.original_source_pins(configuration,original)
    need(len(registered)==206,"the entire original source domain is retained")
    inverse={}
    for rel,pin in registered.items():
        actual=inputs.bind(NEW/rel)
        if rel in derivations["files"]:
            restored,item=runtime.restore_observer(rel,actual,inputs.bind);need(sha(restored)==pin,"complete original206 observer")
            inverse[rel]=item
        else:need(sha(actual)==pin,"unchanged complete original source")
    admission=helper.admit(NEW,inputs)
    need(admission["actual_source_functions"]==972 and admission["pure_admission_derivation"]==helperproof,
         "the actual native-control caller now executes the complete972 source policy")
    inputs.recheck()
    result=dict(proof,status="PREPARED_C7_V2_ALL206_INVERSES_AND_ACTUAL_HALF_POLICY_SOURCE_ONLY",
        whole_original_files=206,derived_files=len(inverse),mandatory_source_gates=34,
        actual_half_admission=admission,complete_observer_inverse_proofs=inverse,inputs=inputs.records,
        all_inputs_unchanged=True,reference_locators_removed=locators,
        copy_inventory_sha256=sha((output/"copied-inventory.json").read_bytes()),
        helper_inputs=helpers,run_config_sha256=sha(encoded(config)))
    write(output/"report.json",encoded(result))
    print(json.dumps({k:result[k] for k in ("status","whole_original_files","derived_files","mandatory_source_gates","source_sha256")}),flush=True)
if __name__=="__main__":main()
