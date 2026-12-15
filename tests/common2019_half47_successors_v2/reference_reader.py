"""Read all ten retained actual outcomes and four alias-version probes, argv/PID, source and raw blobs."""
import hashlib,json,stat,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_half47_successors_v2.cases import CASES,CASE_SHA256,DTYPES,raw_input,require,source_contract
PACKAGES=("common2019_half47_successors_v2","typed_relu","half_neg","numeric_predicates","half_logical")
DIRECTORY=Path("/data/heptatorch-1b03-half47-ten-control-reference-run-v1/reference")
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
    require(report["schema"]=="heptatorch.half47.ten-control.reference.v1"
        and report["status"]=="OBSERVED_COMPLETE_HALF47_TEN_SUCCESSORS"
        and report["cases"]==report["expected_cases"]==len(report["rows"])==len(CASES)==10
        and report["case_sha256"]==CASE_SHA256 and report["failures"]==[]
        and report["Torch_executed"]is True and report["native_executed"]is False
        and report["host_expected_values_computed"]is False and report["inputs_unchanged"]is True
        and report["rng_unchanged"]is True and report["original_shared4066_changed"]is False
        and report["requested_cpu_capability"]==report["cpu_environment"]=="avx2"
        and report["cpu_capability"]=="AVX2"and report["torch_threads"]==1,
        "complete fresh fixed-Torch ten-control observation")
    require(report["original_Half47_reference_changed"]is False and report["original_controls"]==source_contract(),
        "exact entire original239 source and unchanged original47 observations")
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
    require(argv==[str(PYTHON),"-B",str(ROOT/"tests/common2019_half47_successors_v2/reference.py"),"--output",str(directory)]
        and interpreter==PYTHON.resolve(strict=True)and report["actual_process"]["argv"]==argv
        and report["actual_process"]["pid"]==process["pid"],"exact actual interpreter argv and PID")
    for channel in("stdout","stderr"):
        stream=inputs.bind(execution/("runner."+channel),process[channel+"_sha256"])
        require(len(stream)==process[channel+"_bytes"],"every original full oracle stream byte")
    require(inputs.bind(execution/"runner.stderr")==b"","zero complete oracle stderr")
    require(json.loads(inputs.bind(execution/"runner.stdout"))==dict(
        status="OBSERVED_COMPLETE_HALF47_TEN_SUCCESSORS",cases=10,expected_cases=10,error=None),
        "whole exact oracle stdout")
    expected={str(p.resolve(strict=True))for group in PACKAGES for p in(ROOT/"tests"/group).rglob("*.py")}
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
            "canonical complete reference content-addressed blob")
        raw=inputs.bind(directory/item["path"],item["sha256"]);require(len(raw)==item["bytes"],"entire blob extent")
        seen.add(item["path"]);return raw
    controls={}
    for index,(row,spec)in enumerate(zip(report["rows"],CASES)):
        view=spec["kind"]in("view","factory-view");alias=spec["kind"]in("detach","data");dtype=spec["base"]["dtype"];literal=raw_input(spec)
        require(row==json.loads(inputs.bind(directory/("case-%03d.json"%index)))and row["index"]==index
            and row["spec"]==spec and row["accepted"]is True and row["input_unchanged"]is True
            and row["rng_unchanged"]is True and row["fresh_tensor"]is True
            and row["all_Torch_Tensors_released"]is True
            and row["shared_storage"]is(view or alias)and row["retained_true_root"]is view,
            "every exact original literal operation and actual retained/released root")
        metadata=dict(dtype="torch."+DTYPES[dtype],shape=[2],strides=[1],numel=2,element_size=2,
            storage_bytes=4,storage_offset=0,version=0,requires_grad=False,is_leaf=True,
            is_view=False,history_present=False,retains_grad=False)
        for kind in("input","result"):
            value=row[kind];wanted=dict(metadata,is_view=view if kind=="result"else False)
            require(set(value)==set(wanted)|{"logical","storage"}and all(value[k]==v for k,v in wanted.items()),
                "all actual two-byte tensor metadata fields")
            logical,storage=blob(value["logical"]),blob(value["storage"])
            require(len(logical)==len(storage)==4 and logical==storage,"every complete logical and storage byte")
            if kind=="input"or view or alias:require(logical==literal,"exact original operand and unchanged alias bits")
        require(row["source_after_result_release"]==row["input"]and
            row["stages"]==[dict(tensors={"root":row["input"]}),dict(tensors={"root":row["input"],
                "view"if view else"result":row["result"]})],"complete source preserved across allocation and result release")
        if alias:
            probe=row["version_probe"]
            require(set(probe)=={"input","alias_before","source_after_alias_fill","alias_after_fill",
                "alias_after_source_release","fill_value","shared_version","source_Tensor_released_while_alias_survives",
                "both_Torch_Tensors_released","all_source_and_alias_bytes_observed"},"whole actual alias probe")
            require(probe["input"]==probe["alias_before"]==row["input"]and probe["fill_value"]==1.0
                and probe["shared_version"]is(spec["kind"]=="detach")
                and probe["source_Tensor_released_while_alias_survives"]is True
                and probe["both_Torch_Tensors_released"]is True
                and probe["all_source_and_alias_bytes_observed"]is True,"full actual alias lifecycle and Version distinction")
            filled=struct.pack("<2H",0x3c00 if dtype==5 else 0x3f80,0x3c00 if dtype==5 else 0x3f80)
            for key,version in(("source_after_alias_fill",1 if spec["kind"]=="detach"else 0),
                ("alias_after_fill",1),("alias_after_source_release",1)):
                value=probe[key];wanted=dict(metadata,version=version)
                require(set(value)==set(wanted)|{"logical","storage"}and all(value[k]==v for k,v in wanted.items()),
                    "all actual alias-probe metadata including exact Version")
                require(blob(value["logical"])==blob(value["storage"])==filled,"entire actual typed fill bytes")
            require(probe["alias_after_source_release"]==probe["alias_after_fill"],"alias survives actual source Tensor release unchanged")
        else:require("version_probe"not in row,"no undeclared alias probe")
        require(spec["legacy_label"]not in controls,"no repeated successor");controls[spec["legacy_label"]]=row
    required=seen|{"report.json","oracle-provenance.json"}|{"case-%03d.json"%i for i in range(10)}
    actual={str(p.relative_to(directory))for p in directory.rglob("*")if p.is_file()or p.is_symlink()}
    require(actual==required and not any(p.is_symlink()for p in directory.rglob("*")),"entire exact reference file census")
    require(json.loads(inputs.bind(directory/"oracle-provenance.json"))==provenance,"whole original oracle provenance")
    return dict(report=report,blob=blob,report_sha256=sha(inputs.bind(directory/"report.json")),
        process_sha256=sha(inputs.bind(execution/"process.json")),controls=controls)
