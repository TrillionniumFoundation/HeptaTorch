"""Read all eleven retained actual outcomes, argv/PID, source and raw blobs."""
import hashlib,json,stat,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_half_unary_v4.cases import CASES,CASE_SHA256,DTYPES,raw_input,require
PACKAGES=("common2019_half_unary_v4","typed_relu","half_neg","wide_neg","numeric_predicates","half_logical")
DIRECTORY=Path("/data/heptatorch-1b03-half-unary-control-reference-run-v2/reference")
EXECUTION=DIRECTORY.parent/"reference-execution"
PYTHON=Path("/data/heptatorch-1b03-original35/private-v2/bin/python3.12")
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def read_reference(repository,inputs,directory=DIRECTORY,execution=EXECUTION):
    root=Path(repository).resolve(strict=True)
    require(root==ROOT and sys.dont_write_bytecode and not sys.flags.optimize,"actual complete native source and enabled predicates")
    directory=Path(directory).resolve(strict=True);execution=Path(execution).resolve(strict=True)
    inputs.bind(Path(__file__).resolve())
    report=json.loads(inputs.bind(directory/"report.json"))
    process=json.loads(inputs.bind(execution/"process.json"))
    require(report["schema"]=="heptatorch.original-unary-controls.reference.v1"
        and report["status"]=="OBSERVED_COMPLETE_ORIGINAL_UNARY_CONTROL_SUCCESSORS"
        and report["cases"]==report["expected_cases"]==len(report["rows"])==len(CASES)==11
        and report["case_sha256"]==CASE_SHA256 and report["failures"]==[]
        and report["Torch_executed"]is True and report["native_executed"]is False
        and report["host_expected_values_computed"]is False and report["inputs_unchanged"]is True
        and report["rng_unchanged"]is True and report["original_shared4066_changed"]is False
        and report["requested_cpu_capability"]==report["cpu_environment"]=="avx2"
        and report["cpu_capability"]=="AVX2"and report["torch_threads"]==1,
        "complete fresh fixed-Torch eleven-control observation")
    provenance=report["oracle_provenance"]
    require(provenance["status"]=="PASS"and len(provenance["checks"])==11
        and all(v is True for v in provenance["checks"].values()),"all eleven original oracle provenance checks")
    require(process["started"]is True and process["exit_code"]==0
        and process["stdout_EOF"]is True and process["stderr_EOF"]is True
        and process["forced_cleanup"]is False and not process.get("timed_out")
        and not process.get("error")and not process.get("execution_error")
        and not process["cleanup_errors"]and not process["running_descendants_after_cleanup"]
        and not process["terminated_process_groups"],"actual clean complete oracle process")
    argv=process["argv"];interpreter=Path(argv[0]).resolve(strict=True)
    require(argv==[str(PYTHON),"-B",str(ROOT/"tests/common2019_half_unary_v4/reference.py"),"--output",str(directory)]
        and interpreter==PYTHON.resolve(strict=True)and report["actual_process"]["argv"]==argv
        and report["actual_process"]["pid"]==process["pid"],"exact actual interpreter argv and PID")
    for channel in("stdout","stderr"):
        stream=inputs.bind(execution/("runner."+channel),process[channel+"_sha256"])
        require(len(stream)==process[channel+"_bytes"],"every original full oracle stream byte")
    require(inputs.bind(execution/"runner.stderr")==b"","zero complete oracle stderr")
    require(json.loads(inputs.bind(execution/"runner.stdout"))==dict(
        status="OBSERVED_COMPLETE_ORIGINAL_UNARY_CONTROL_SUCCESSORS",cases=11,expected_cases=11,error=None),
        "whole exact oracle stdout")
    expected={str(p.resolve(strict=True))for group in PACKAGES for p in(ROOT/"tests"/group).glob("*.py")}
    expected|={str(ROOT/"tests/pytorch_oracle.py"),str(ROOT/"compatibility/pytorch-oracle-lock.json"),
        str(ROOT/"compatibility/upstream-lock.json"),str(ROOT/"build/pytorch-install.json"),str(interpreter)}
    require(set(report["inputs"])==expected,"complete exact original and new producer source inventory")
    for path,row in report["inputs"].items():
        raw=inputs.bind(path,row["sha256"])
        require(row==dict(path=str(Path(path).resolve(strict=True)),bytes=len(raw),sha256=sha(raw),
            mode=stat.S_IMODE(Path(path).stat().st_mode)),"whole original source bytes mode and path")
    require(report["actual_process"]["python"]==report["inputs"][str(interpreter)],"complete interpreter identity")
    seen=set()
    def blob(item):
        require(set(item)=={"path","bytes","sha256"}and item["path"]=="blobs/"+item["sha256"]+".bin",
            "canonical content-addressed complete reference blob")
        raw=inputs.bind(directory/item["path"],item["sha256"])
        require(len(raw)==item["bytes"],"complete reference blob extent")
        seen.add(item["path"]);return raw
    controls={}
    for index,(row,spec)in enumerate(zip(report["rows"],CASES)):
        require(row==json.loads(inputs.bind(directory/("case-%03d.json"%index)))and row["index"]==index
            and row["spec"]==spec and row["accepted"]is True and row["input_unchanged"]is True
            and row["rng_unchanged"]is True and row["fresh_tensor"]is True and row["fresh_storage"]is True,
            "every exact original control recipe and separately retained actual outcome")
        dtype=spec["input"]["dtype"];width=8 if dtype==4 else 2
        literal=raw_input(spec["input"])
        metadata=dict(dtype="torch."+DTYPES[dtype],shape=[2],strides=[1],numel=2,element_size=width,
            storage_bytes=2*width,storage_offset=0,version=0,requires_grad=False,is_leaf=True,
            is_view=False,history_present=False,retains_grad=False)
        for kind in("input","result"):
            value=row[kind]
            require(set(value)==set(metadata)|{"logical","storage"}
                and all(value[key]==v for key,v in metadata.items()),"complete actual control tensor metadata")
            logical,storage=blob(value["logical"]),blob(value["storage"])
            require(len(logical)==len(storage)==2*width and logical==storage,
                "all actual contiguous logical and physical result bytes")
            if kind=="input":require(logical==literal and len(literal)==spec["raw_input_bytes"]
                and sha(literal)==spec["raw_input_sha256"],"exact unchanged original operand bits")
        key=(dtype,spec["selector"]);require(key not in controls,"no duplicate newly supported control")
        controls[key]=row
    actual={str(p.relative_to(directory))for p in directory.rglob("*")if p.is_file()or p.is_symlink()}
    required=seen|{"report.json","oracle-provenance.json"}|{"case-%03d.json"%i for i in range(11)}
    require(actual==required and not any(p.is_symlink()for p in directory.rglob("*")),"entire reference file census without extras")
    require(json.loads(inputs.bind(directory/"oracle-provenance.json"))==provenance,
        "complete separately retained original oracle provenance equals observed report")
    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/"report.json")),
        process_sha256=sha(inputs.bind(execution/"process.json")),controls=controls)
