#!/usr/bin/env python3
"""Exact old admission and source capture for separately scoped resource-only qualification."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TOOLS=ROOT/"tools/current_runtime"
ORACLE=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python")
ORACLE_LOCK=ORACLE.parents[2]/"strict-oracle.lock"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
NATIVE=None
FUNCTIONS=1247
INPUT="8babe0b1b89eb8e76ccef7a17d2cb438a24f6480bdcff2c465a4ba264514c12f"
REFERENCE_INPUT="d129919152666937376fef4d54f9d22249cff78e9d2b5b4647fd245bad73ae29"
ORIGINAL={
 "rsqrt":dict(directory="softmax_exact1247_rsqrt_qualification_recovery_v2",source_contract_sha256="0165be19c22bd94022e94709f8b56b09f937e989a70fe81d108e251f88312771",qualifier_sha256="0c7cfd3e5a3a7c3759238bb3395c46bc9362f768e624e4d02c2496fe3079a1ed")}
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def need(value,message):
    if not value:raise AssertionError(message)

def stable(path,pin=None):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"complete regular source/evidence")
    raw=path.read_bytes();z=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable complete source/evidence identity")
    return raw

def load(path,name,pin):
    raw=stable(path,pin);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def fixture(pin):
    contract=json.loads(stable(HERE/"source-contract.json",pin))
    need(contract["schema"]=="heptatorch.rsqrt-f32.capacity-resource-fixture.v1"
         and contract["native_source_sha256"]==SOURCE and contract["native_sha256"]==NATIVE
         and contract["functions"]==FUNCTIONS and contract["resource_cases_per_operator"]==4
         and contract["operators"]==["rsqrt"]
         and contract["labels"]==["C","F"] and contract["input_contract_sha256"]==INPUT
         and contract["reference_input_contract_sha256"]==REFERENCE_INPUT
         and contract["external_actual_native_sha256_required"] is True
         and contract["fixed_capacity_algorithm_unchanged"] is True
         and contract["budget_adaptive_retries_allowed"] is False
         and contract["original_13276_and42_gate_unchanged"] is True
         and contract["oracle_python"]==str(ORACLE) and contract["oracle_lock"]==str(ORACLE_LOCK)
         and contract["original_fixed_65536_window_changed"] is True
         and contract["original_success_or_failure_reclassified"] is False,
         "explicit new four-resource scope per operator without qualification transfer")
    for name,pin in contract["local_inputs"].items():
        need(Path(name).name==name and name!="source-contract.json","flat complete local source role")
        stable(HERE/name,pin)
    for operator,row in ORIGINAL.items():
        directory=TOOLS/row["directory"]
        original=json.loads(stable(directory/"source-contract.json",row["source_contract_sha256"]))
        need(original["local_inputs"]["qualify.py"]==row["qualifier_sha256"]
             and original["candidate_source_sha256"]==SOURCE and original["candidate_functions"]==FUNCTIONS,
             "complete immutable original source candidate")
        for name,pin in original["local_inputs"].items():stable(directory/name,pin)
    return contract

def original(operator):
    need(operator in ORIGINAL,"only the explicitly frozen resource operators")
    row=ORIGINAL[operator];directory=TOOLS/row["directory"]
    contract=json.loads(stable(directory/"source-contract.json",row["source_contract_sha256"]))
    return directory,contract,load(directory/"qualify.py",operator+"_capacity_original_admit",row["qualifier_sha256"])

def bind_extra(output,sources):
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True);raw=stable(path,expected);digest=sha(raw)
        row=dict(bytes=len(raw),sha256=digest,snapshot="source-inputs/"+digest+".bin",mode=stat.S_IMODE(path.stat().st_mode))
        need(str(path) not in sources or sources[str(path)]==row,"one unchanged complete executed source identity")
        target=output/row["snapshot"]
        if target.exists():need(stable(target)==raw,"whole repeated captured source")
        else:
            with target.open("xb") as stream:stream.write(raw)
            target.chmod(0o400)
        sources[str(path)]=row
        return raw
    return bind

def modes(operator):
    need(operator in ORIGINAL,"known exact operator")
    return [("C","C"),("F","F")]

def references(state,operator):
    need(operator=="rsqrt","only four declared Rsqrt C/F recovery roles")
    return state["resource_reference"]["resources"]


def restore_initial(name,raw,bind=stable):
    proof=json.loads(bind(HERE/"derivation.json"))
    need(proof["schema"]=="heptatorch.rsqrt-f32.capacity-resource-whole-file-derivation.v1"
         and proof["budget_algorithm_changed"] is False and len(proof["files"])==3,
         "the entire frozen capacity and resource adaptation")
    selected=[row for row in proof["files"] if row["derived"]==name]
    need(len(selected)==1,"one whole original resource file role")
    row=selected[0];need(sha(raw)==row["derived_sha256"],"complete derived resource file")
    text=raw.decode("utf-8")
    for change in reversed(row["edits"]):
        need(text.count(change["after"])==change.get("count",1),"exact whole resource reverse transform")
        text=text.replace(change["after"],change["before"])
    restored=text.encode("utf-8")
    need(sha(restored)==row["original_sha256"] and restored==bind(Path(row["original_path"]),row["original_sha256"]),
         "all original resource and capacity bytes restored")
    ancestor_path=TOOLS/"expm1_f32_preserve_resource_v1/support.py"
    ancestor_pin="14a584fde06912b44d60524560aeb6cc6762c0a4c9ad92d78d947ee64fd14623"
    bind(ancestor_path,ancestor_pin)
    ancestor=load(ancestor_path,"rsqrt_resource_complete_original_ancestor",ancestor_pin)
    return ancestor.restore_initial(name,restored,bind)

def restore_framework(name,raw,bind=stable):
    proof=json.loads(bind(HERE/"framework-derivation.json"))
    need(proof["schema"]=="heptatorch.rsqrt-f32.resource-framework-whole-inverse.v1","explicit whole-file framework inverse")
    row=proof["files"][name]
    need(sha(raw)==row["derived_sha256"],"whole derived framework source bytes")
    text=raw.decode("utf-8")
    for edit in reversed(row["edits"]):
        need(text.count(edit["after"])==edit["count"],"unique reverse framework transform")
        text=text.replace(edit["after"],edit["before"])
    restored=text.encode("utf-8")
    need(sha(restored)==row["original_sha256"] and restored==bind(Path(row["original_path"]),row["original_sha256"]),
         "entire exact original framework byte inverse")
    ancestor_path=TOOLS/"expm1_f32_preserve_resource_v1/support.py"
    ancestor_pin="14a584fde06912b44d60524560aeb6cc6762c0a4c9ad92d78d947ee64fd14623"
    bind(ancestor_path,ancestor_pin)
    ancestor=load(ancestor_path,"rsqrt_resource_complete_original_ancestor",ancestor_pin)
    return ancestor.restore_framework(name,restored,bind)

def resource_reference(bind,directory,expected_report_sha256):
    directory=Path(directory).resolve(strict=True)
    catalog=json.loads(bind(HERE/"fixed-resource-reference-files.json"))
    need(catalog["schema"]=="heptatorch.rsqrt-f32.four-resource-reference-census.v1"
         and directory==Path(catalog["directory"]) and catalog["report_sha256"]==expected_report_sha256,
         "complete fixed resource reference directory and externally pinned report")
    actual=[]
    for p in sorted(directory.rglob("*")):
        need(not p.is_symlink() and (p.is_dir() or p.is_file()),"no unlisted or special reference evidence")
        if p.is_file():actual.append(p.relative_to(directory).as_posix())
    need(actual==catalog["paths"] and set(catalog["files"])==set(actual),"entire four-resource premeasurement census")
    values={}
    for name,row in catalog["files"].items():
        relative=Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts,"bounded whole reference evidence path")
        p=directory/relative;raw=bind(p,row["sha256"]);st=p.lstat()
        need(len(raw)==row["bytes"] and stat.S_IMODE(st.st_mode)==row["mode"] and st.st_nlink==1,
             "all original resource reference bytes and physical modes")
        if name=="report.json":values[name]=raw
    raw=values["report.json"];need(sha(raw)==expected_report_sha256,"entire four-resource report")
    result=json.loads(raw)
    need(result["schema"]=="heptatorch.rsqrt-f32.capacity-resource-reference.v1"
         and result["status"]=="PASS_FOUR_DECLARED_C_F_RESOURCE_REFERENCES_ONLY"
         and result["resource_cases"]==4 and result["labels"]==["C","F"]
         and result["directions"]==["forward","backward"] and result["input_contract_sha256"]==REFERENCE_INPUT
         and result["old_native_image_executed"] is result["native_executed"] is False
         and result["resource_limits_changed"] is result["resource_qualification_transferred"] is False
         and result["Torch_executed"] is result["all_inputs_unchanged"] is True
         and result["full13276_or42_reexecuted"] is False,
         "reference-only premeasurement without native or resource qualification")
    custody=result["reference_custody"]
    need(custody["installed_before_members"]==custody["installed_after_members"]==12567
         and len(custody["original_eleven_checks"])==11
         and all(v is True for v in custody["original_eleven_checks"].values()),
         "all eleven strict reference provenance checks and whole official wheel before/after")
    inputs=json.loads(bind(HERE/"input-contract.json",INPUT))
    original_inputs=json.loads(bind(HERE/"original-input-contract.json",REFERENCE_INPUT))
    restored_inputs=dict(inputs);restored_inputs["local_inputs"]=dict(inputs["local_inputs"])
    for name in ("capacity.py","derivation.json"):
        need(inputs["local_inputs"][name]==sha(bind(HERE/name)),"actual derived source metadata pin")
        restored_inputs["local_inputs"][name]=original_inputs["local_inputs"][name]
    need(json.dumps(restored_inputs,sort_keys=True,allow_nan=False)==json.dumps(original_inputs,sort_keys=True,allow_nan=False),"all original reference fixtures and only two declared source-identity changes")
    need(set(result["resources"])=={"C","F"},"all and only two fixed seed layouts")
    for label in ("C","F"):
        need(set(result["resources"][label])=={"forward","backward"},"both fixed recovery directions")
        for direction in ("forward","backward"):
            observed=result["resources"][label][direction];declared=inputs["fixtures"][direction]
            need(observed["seed_layout"]==label and observed["shape"]==declared["shape"]
                 and observed["strides"]==declared["input_strides"] and observed["extent"]==declared["extent"]
                 and observed["seed_strides"]==declared["seed_strides"][label]
                 and observed["output_shape"]==declared["shape"]
                 and observed["source_hex"]=="0000003f"*declared["extent"]
                 and observed["seed_raw_hex"]=="0000803f"*declared["elements"],
                 "all complete fixed input and seed words, layouts and sizes")
    return result

def dump(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
