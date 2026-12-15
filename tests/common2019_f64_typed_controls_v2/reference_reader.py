"""Read every new typed-control observation with the unchanged complete original custodian."""
import hashlib
import json
from pathlib import Path
import sys
import types

from contract import PACKAGE, require

CUSTODY_SHA = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
OBSERVE_SHA = "399b812669e22cf6283a1375d695e73de68b50b5dcbe424b90e8a414b388440c"
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def load(path, name, inputs, expected=None):
    raw=inputs.bind(path,expected)
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def read(repository, directory, execution, inputs):
    root,directory,execution=map(lambda p:Path(p).resolve(strict=True),(repository,directory,execution))
    custody=load(root/"tests/pinned_reference_custody.py","typed_control_exact_custody",inputs,CUSTODY_SHA)
    report=json.loads(inputs.bind(directory/"report.json"))
    require(report["schema"]=="heptatorch.common2019.f64-typed-control.reference.v1"
        and report["status"]=="OBSERVED_TWO_LITERAL_TYPED_VIEW_CONTROL_SUCCESSORS"
        and report["expected_cases"]==report["cases"]==len(report["rows"])==2
        and report["Torch_executed"] is True and report["native_executed"] is False
        and report["host_expected_values_computed"] is False and report["allow_unverified_local"] is False
        and report["production_oracle_qualified"] is True and report["inputs_unchanged"] is True
        and report["rng_unchanged"] is True and report["no_AD_only"] is True
        and report["original1124_reference_replaced"] is False
        and report["original_observe_case_body_sha256"]==OBSERVE_SHA
        and report["whole_original_observe_case_body_unchanged"] is True
        and report["cpu_capability"]=="AVX2" and report["torch_threads"]==1,
        "complete actual two-case reference and original unchanged lifetime observer")
    require(json.loads(inputs.bind(directory/"oracle-provenance.json"))==report["oracle_provenance"],
            "whole retained actual original eleven-check provenance object")
    proof=custody.read(root,directory,execution,report,inputs.bind,PACKAGE+"/reference.py",allow=False)
    require(proof["original_eleven_checks_recomputed_from_raw_inputs"] is True
        and proof["full_installation_provenance_verified"] is True
        and proof["complete_official_wheel_archive_verified"] is True
        and proof["complete_installed_raw_snapshot_verified"] is True
        and proof["all_actual_installed_inputs_unchanged"] is True
        and proof["actual_mapped_torch_cpu_code_verified"] is True
        and all(proof["original_checks"].values()) and len(proof["original_checks"])==11,
        "all unchanged actual private-installation and mapped-code predicates")
    for spelling,pin in report["inputs"].items():
        raw=inputs.bind(Path(spelling),pin["sha256"])
        require(len(raw)==pin["bytes"] and Path(spelling).stat().st_mode&511==pin["mode"],
                "whole exact original/new reference producer input")
    payloads={}
    rows={}
    for index,(row,code,dtype) in enumerate(zip(report["rows"],(5,6),("float16","bfloat16"))):
        spec=dict(base=dict(dtype=dtype,shape=[1]),operations=[
            dict(operation="view",name="view",source="root",shape=[1],strides=[1],offset=0),
            dict(operation="release",name="root"),dict(operation="release",name="view")])
        require(row==json.loads(inputs.bind(directory/("case-%d.json"%code)))
            and row["index"]==index and row["native_dtype"]==code and row["spec"]==spec
            and row["accepted"] is True and row["all_Torch_Tensors_released"] is True
            and row["host_expected_values_computed"] is False and row["rng_unchanged"] is True
            and len(row["stages"])==4 and len(row["events"])==3
            and row["explicit_mutations_observed"] is True
            and set(row)=={"index","spec","accepted","stages","events","all_Torch_Tensors_released",
                          "explicit_mutations_observed","rng_unchanged","host_expected_values_computed","native_dtype"},
            "one complete actual literal input and all four real lifetime stages")
        require(row["events"]==[
            dict(operation=spec["operations"][0],fresh_Tensor=True,shared_Storage=True,
                 original_root_base=True,prior_aliases_unchanged=True),
            dict(operation=spec["operations"][1],public_Tensor_reference_released=True),
            dict(operation=spec["operations"][2],public_Tensor_reference_released=True)],
            "every actual original creation/release event and all event fields")
        for stage_index,(stage,names,alive) in enumerate(zip(row["stages"],
                (("root",),("root","view"),("view",),()),
                (dict(root=True),dict(root=True,view=True),dict(root=True,view=True),dict(root=False,view=False)))):
            require(set(stage)=={"label","tensors","aliases","actual_Torch_Tensor_liveness"}
                and stage["label"]==("base","00-view-view","01-release-root","02-release-view")[stage_index]
                and set(stage["tensors"])==set(names) and stage["actual_Torch_Tensor_liveness"]==alive
                and set(stage["aliases"])==set(names), "all actual public/private Tensor lifetimes")
            for name,value in stage["tensors"].items():
                expected=dict(dtype="torch."+dtype,shape=[1],strides=[1],numel=1,element_size=2,
                    storage_bytes=2,storage_offset=0,version=0,requires_grad=False,is_leaf=True,
                    is_view=name!="root",history_present=False,retains_grad=False)
                require({k:v for k,v in value.items() if k not in ("logical","storage")}==expected,
                        "entire observed typed geometry, flags and Version")
                for field in ("logical","storage"):
                    b=value[field]
                    require(set(b)=={"path","bytes","sha256"} and b["path"]=="blobs/"+b["sha256"]+".bin"
                        and b["bytes"]==2,"complete canonical literal raw blob")
                    data=inputs.bind(directory/b["path"],b["sha256"])
                    require(data==b"\0\0","observed bytes exactly equal original literal typed input")
                    payloads[b["path"]]=data
                require(stage["aliases"][name]==dict(shared_original_storage=True,original_root_base=True),
                        "same original Storage and actual true root")
        rows[code]=row
    require(set(rows)=={5,6} and {p.name for p in (directory/"blobs").iterdir()}
            =={Path(p).name for p in payloads},"all observed blobs consumed with no extra physical blob")
    require({p.name for p in directory.iterdir()}=={"blobs","reference-custody","oracle-provenance.json",
            "case-5.json","case-6.json","report.json"},"complete typed-control reference file census")
    inputs.recheck()
    return dict(rows=rows,payloads=payloads,report=report,custody=proof,
                report_sha256=sha(inputs.bind(directory/"report.json")))
