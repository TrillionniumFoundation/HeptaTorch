#!/usr/bin/env python3
"""Strict complete readback for four unchanged original Wide405 F64 unary inputs."""
import hashlib,json,stat
from pathlib import Path
import pinned_reference_custody as custody
from original35_wide_unary_controls4.cases import CASES,CASE_SHA256,LOCATOR
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ROLE="tests/original35_wide_unary_controls4/reference.py"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
PACKAGE_FILES=["basis-half2/__init__.py","basis-half2/cases.py","basis-half2/reference.py","basis-half2/reader.py","basis-half2/run.py","basis-half2/basis/reference.py","basis-half2/basis/reader.py","basis-half2/basis/run.py","basis-half2/native.py","basis-half2/source-contract.json","basis-half2/check_source.py","basis-half2/derivation.json","basis-half2/basis/f64-factory-cases.py","basis-half2/basis/f64-factory-source-contract.json","basis-half2/basis/numeric-predicates-native.py","basis-half2/basis/typed-relu-controls.py","basis-half2/basis/half_neg/cases.py","basis-half2/basis/half_neg/run.py","basis-half2/basis/half_neg/reference.py","basis-half2/basis/wide_neg/cases.py","basis-half2/basis/wide_neg/run.py","basis-half2/basis/wide_neg/reference.py","basis-half2/README.md","basis-half2/source-lock.json","__init__.py","cases.py","reference.py","reader.py","run.py","check_source.py","source-contract.json","basis-wide-neg-cases.py","reference-inverse.json","run-inverse.json","README.md","source-lock.json"]
def need(ok,message):
    if not ok:raise ValueError(message)
def read_reference(directory,execution,inputs):
    directory,execution=Path(directory),Path(execution)
    raw=inputs.bind(directory/"report.json");report=json.loads(raw)
    need(report["schema"]=="heptatorch.original35.wide-f64-unary-reference.v1"
         and report["status"]=="OBSERVED_EXPLICIT_WIDE_F64_UNARY_SUCCESSORS4"
         and report["expected_cases"]==report["cases"]==len(report["rows"])==4
         and report["case_sha256"]==CASE_SHA256 and report["failures"]==[]
         and report["Torch_executed"]is True and report["native_executed"]is report["compiler_executed"]is False
         and report["host_expected_values_computed"]is False and report["production_oracle_qualified"]is True
         and report["allow_unverified_local"]is False and report["reference_observations_only"]is True
         and report["inputs_unchanged"]is report["rng_unchanged"]is True
         and report["cpu_capability"]=="AVX2" and report["torch_threads"]==1
         and report["requested_cpu_capability"]==report["cpu_environment"]=="avx2"
         and report["full_project_status"]=="HOLD" and report["full_pytorch_rewrite_complete"]is False,
         "all four actual fixed-wheel observations with original finite scope")
    proof=custody.read(ROOT,directory,execution,report,inputs.bind,ROLE,allow=False)
    need(proof["original_eleven_checks_recomputed_from_raw_inputs"]is True,
         "all original eleven fixed-wheel custody predicates")
    files=[HERE/"reference.py",HERE/"__init__.py",HERE/"cases.py",ROOT/"tests/numeric_predicates/reference.py",
        ROOT/"tests/numeric_predicates/cases.py",ROOT/"tests/numeric_predicates/__init__.py",
        ROOT/"tests/pytorch_oracle.py",ROOT/"compatibility/pytorch-oracle-lock.json",ROOT/"compatibility/upstream-lock.json",
        ROOT/"build/pytorch-install.json",ROOT/"build/pytorch-reference-support-install.json",
        ROOT/"tests/pinned_reference_custody.py",ROOT/"compatibility/pytorch-reference-requirements.txt",
        Path(report["actual_process"]["python"]["path"]),ROOT/"tests/wide_neg/cases.py"]
    files+=custody.source_files(ROOT)
    need(set(report["inputs"])=={str(path.resolve(strict=True))for path in files},"complete exact original producer input inventory")
    for spelling,pin in report["inputs"].items():
        path=Path(spelling);data=inputs.bind(path,pin["sha256"])
        need(pin==dict(path=str(path),bytes=len(data),sha256=sha(data),mode=stat.S_IMODE(path.stat().st_mode)),
             "complete actual original input bytes and mode")
    def blob(item):
        need(set(item)=={"path","bytes","sha256"}and item["path"]=="blobs/"+item["sha256"]+".bin","canonical full observed blob")
        value=inputs.bind(directory/item["path"],item["sha256"]);need(len(value)==item["bytes"],"complete actual blob extent");return value
    for index,(spec,row)in enumerate(zip(CASES,report["rows"])):
        need(row==json.loads(inputs.bind(directory/("case%d.json"%index)))and
             all(row[key]==value for key,value in spec.items())and row["Torch_accepted"]is True and
             row["all_public_handles_released"]is True and row["host_expected_values_computed"]is False,
             "complete original literal request and actual unary outcome")
        labels=["base","apply-unary","release-public-root","release-public-result"]
        public=[{"root"},{"root","result"},{"result"},set()]
        living=[{"root":True},{"root":True,"result":True},{"root":False,"result":True},{"root":False,"result":False}]
        need(len(row["stages"])==4,"input, unary result and both real releases")
        previous={}
        for at,stage in enumerate(row["stages"]):
            need(set(stage)=={"label","tensors","aliases","gradient_is_none","actual_Torch_Tensor_liveness"}
                 and stage["label"]==labels[at]and set(stage["tensors"])==set(stage["aliases"])==
                 set(stage["gradient_is_none"])==public[at]and stage["actual_Torch_Tensor_liveness"]==living[at],
                 "every public Tensor, true weak lifetime and release")
            for name,value in stage["tensors"].items():
                need(value["dtype"]=="torch.float64"and value["element_size"]==8 and value["shape"]==[2]
                     and value["strides"]==[1]and value["numel"]==2 and value["storage_offset"]==0
                     and value["storage_bytes"]==16 and value["version"]==0 and value["is_leaf"]is True
                     and value["requires_grad"]is value["is_view"]is value["history_present"]is value["retains_grad"]is False
                     and stage["gradient_is_none"][name]is True,"whole no-grad F64 geometry and AD metadata")
                logical,storage=blob(value["logical"]),blob(value["storage"])
                need(logical==storage and len(logical)==16,"every actual logical and Storage byte")
                if name=="root":need(logical==bytes.fromhex(spec["input"]["raw_hex"]),"unchanged original input including signed zero")
                need(stage["aliases"][name]==dict(shared_original_storage=name=="root",original_root_base=name=="root"),
                     "actual independent result Tensor and Storage identity")
                if name in previous:need(value==previous[name],"input unchanged and result survives source release")
                previous[name]=value
    return dict(report=report,report_sha256=sha(raw),blob=blob,custody=proof,case_sha256=CASE_SHA256)
def read_locator(repository,inputs):
    need(Path(repository).resolve(strict=True)==ROOT,"actual independently owned reference repository")
    lock=json.loads(inputs.bind(HERE/"source-lock.json"))
    need(set(PACKAGE_FILES)=={row["path"]for row in lock["files"]}|{"source-lock.json"},"complete frozen package population")
    for row in lock["files"]:
        path=HERE/row["path"];raw=inputs.bind(path,row["sha256"])
        need(len(raw)==row["bytes"]and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole original source-package bytes and mode")
    raw=inputs.bind(ROOT/LOCATOR);locator=json.loads(raw)
    need(locator["schema"]=="heptatorch.original35.wide-f64-unary-reference-locator.v1"
         and locator["status"]=="OBSERVED_STRICT_WIDE_F64_UNARY_CONTROLS4_ONLY"and locator["cases"]==4
         and locator["case_sha256"]==CASE_SHA256 and locator["native_execution_performed"]is False,
         "independent complete four-case locator without native credit")
    directory=Path(locator["reference_directory"]).resolve(strict=True)
    execution=Path(locator["reference_execution"]).resolve(strict=True)
    reference=read_reference(directory,execution,inputs)
    need(reference["report_sha256"]==locator["reference_sha256"]and sha(inputs.bind(execution/"process.json"))==locator["process_sha256"]
         and sha(inputs.bind(HERE/"run.py"))==locator["runner_sha256"],"complete original reference producer and supervisor identity")
    return dict(reference,locator_sha256=sha(raw),locator=locator)
