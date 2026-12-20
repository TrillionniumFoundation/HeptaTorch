"""Verify all selection observations and exception classes against frozen Torch.
This reader consumes recorded native traffic; it starts no native or Torch process.
"""
import argparse,hashlib,json,stat,struct,sys,time,types
from pathlib import Path

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def physical(path):
    info=path.lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_nlink==1 and not path.is_symlink(),str(path)
    return [info.st_dev,info.st_ino,info.st_mode,info.st_nlink,info.st_size,info.st_mtime_ns,info.st_ctime_ns]

class Reader:
    def __init__(self):
        self.inputs={}
    def read(self,path,expected=None):
        path=Path(path)
        before=physical(path)
        data=path.read_bytes()
        assert physical(path)==before
        identity={"bytes":len(data),"sha256":digest(data)}
        if expected is not None:
            assert identity==expected,("input identity",str(path),identity,expected)
        row={**identity,"physical":before}
        if str(path) in self.inputs:
            assert self.inputs[str(path)]==row
        self.inputs[str(path)]=row
        return data
    def json(self,path,expected=None):
        return json.loads(self.read(path,expected))
    def finish(self):
        for path,row in self.inputs.items():
            p=Path(path)
            assert physical(p)==row["physical"] and digest(p.read_bytes())==row["sha256"],path

def geometry(value):
    if value is None:
        return None
    if isinstance(value,list):
        return [geometry(item) for item in value]
    fields=("dtype","shape","strides","storage_offset","requires_grad","is_leaf","words")
    assert all(field in value for field in fields)
    return {field:value[field] for field in fields}

def verify(package,matrix,bindings,output):
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert not output.exists(),"Choose a new verification output directory"
    at=time.monotonic()
    reader=Reader()
    expected=reader.json(package/"expected.json")
    assert expected["schema"]=="heptatorch.functional-selection.fixed-expectations.v1"
    fixture=reader.json(package/"frozen/cases-v1.json",expected["fixture"])
    reader.read(package/"frozen/run_selection.py",expected["runner"])
    reader.read(Path(__file__).resolve())
    for name,pin in expected["bindings"].items():
        reader.read(bindings/name,pin)
    assert len(expected["bindings"])==10
    reference={}
    for name,pin in expected["reference_files"].items():
        reference[name]=reader.json(package/"torch-reference"/name,pin)
    ref_report=reference["report.json"]
    assert ref_report["status"]=="PASS" and ref_report["passed_cases"]==ref_report["cases"]==114
    assert ref_report["passed_controls"]==ref_report["controls"]==29
    assert ref_report["torch_version"]==expected["reference_provenance"]["torch_version"]
    assert ref_report["torch_git_version"]==expected["reference_provenance"]["torch_git_version"]
    assert reference["inputs-before.json"]==reference["inputs-after.json"]
    report=reader.json(matrix/"report.json")
    assert report["status"]=="PASS" and report["backend"]=="native"
    assert report["cases"]==report["passed_cases"]==114 and report["controls"]==report["passed_controls"]==29
    assert report["failures"]==[] and report["native_image"]==expected["image"] and report["fixture"]==expected["fixture"]
    assert report["all_inputs_physically_unchanged"]
    before=reader.json(matrix/"inputs-before.json")
    assert before==reader.json(matrix/"inputs-after.json") and len(before)==15
    registered={Path(row["path"]).name:{"bytes":row["bytes"],"sha256":row["sha256"]}
                for row in before if "/bindings/python/heptatorch/" in row["path"]}
    assert registered==expected["bindings"],"Recorded run did not use these ten binding files"
    for filename,pin in [("run_selection.py",expected["runner"]),("cases-v1.json",expected["fixture"])]:
        matches=[row for row in before if Path(row["path"]).name==filename]
        assert len(matches)==1 and {key:matches[0][key] for key in ("bytes","sha256")}==pin
    cases=reader.json(matrix/"cases-result.json")
    controls=reader.json(matrix/"controls-result.json")
    assert len(cases)==len(reference["cases-result.json"])==len(fixture["cases"])==114
    assert len(controls)==len(reference["controls-result.json"])==len(fixture["controls"])==29
    identifiers=[];comparisons=0;tensors=0;tensor_bytes=0
    for actual,wanted,spec in zip(cases,reference["cases-result.json"],fixture["cases"],strict=True):
        identifier=actual["id"]
        assert identifier==wanted["id"]==spec["id"] and actual["status"]==wanted["status"]=="PASS"
        assert actual==reader.json(matrix/"cases"/identifier/"observation.json")
        for key in ("base_before","input_before","outputs","base_gradient","retained_gradients"):
            left=geometry(actual.get(key));right=geometry(wanted.get(key))
            assert left==right,(identifier,key,left,right)
            for item in (left if isinstance(left,list) else [left]):
                if item is not None:
                    tensors+=1;tensor_bytes+=len(bytes.fromhex(item["words"]));comparisons+=7
        assert actual["audit"] and actual["all_outputs_alias_base"] and actual["base_and_outputs_unchanged"]
        base=actual["base_before"]
        assert actual["input_before"]["storage_key"]==base["storage_key"]
        for out in actual["outputs"]:
            assert out["storage_key"]==base["storage_key"] and out["version_key"]==base["version_key"]
        if spec["release_input"]:
            assert actual["intermediate_input_released"]
        if spec["requires_grad"] and actual["outputs"]:
            assert actual["seeds_unchanged"]
        identifiers.append(("cases",identifier))
    exception_types={}
    for actual,wanted,spec in zip(controls,reference["controls-result.json"],fixture["controls"],strict=True):
        identifier=actual["id"]
        assert identifier==wanted["id"]==spec["id"] and actual["status"]==wanted["status"]=="PASS"
        assert actual==reader.json(matrix/"controls"/identifier/"observation.json")
        assert actual["audit"]
        assert actual["outcome"]==wanted["outcome"]==spec["expected_outcome"]=="exception"
        assert actual["exception"]==wanted["exception"],(identifier,actual["exception"],wanted["exception"])
        exception_types[identifier]=actual["exception"]
        identifiers.append(("controls",identifier));comparisons+=2
    assert len({identifier for _,identifier in identifiers})==143
    parser=types.ModuleType("selection_recorded_native_parser")
    parser.__file__=str(bindings/"_native.py")
    sys.modules[parser.__name__]=parser
    exec(compile(reader.read(bindings/"_native.py",expected["bindings"]["_native.py"]),parser.__file__,"exec"),parser.__dict__)
    terminals=[];frame_count=0
    for group,identifier in identifiers:
        folder=matrix/group/identifier
        transport=reader.json(folder/"transport.json")
        assert transport["clean_eof"] and transport["exit_code"]==0 and transport["process_stopped"]
        assert transport["cleanup_errors"]==[] and not transport["automatic_request_retry"]
        assert transport["binary_before"]==transport["binary_after"]==expected["image"]
        parts={name:reader.read(folder/name,transport[name])
               for name in ("frames.jsonl","requests.frames.bin","responses.frames.bin")}
        assert reader.read(folder/"stderr.bin")==reader.read(folder/"stdout-after-responses.bin")==b""
        frames=[json.loads(line) for line in parts["frames.jsonl"].splitlines()]
        assert len(frames)==transport["attempted_frames"]==transport["completed_frames"]
        request_offset=response_offset=0
        for number,frame in enumerate(frames,1):
            assert frame["frame"]==number
            nq=frame["request"]["bytes"];nr=frame["response"]["bytes"]
            request=parts["requests.frames.bin"][request_offset:request_offset+nq]
            response=parts["responses.frames.bin"][response_offset:response_offset+nr]
            request_offset+=nq;response_offset+=nr
            assert len(request)==nq and digest(request)==frame["request"]["sha256"]
            assert len(response)==nr and digest(response)==frame["response"]["sha256"]
            assert request[:8]==b"HTOWNR01" and struct.unpack_from("<Q",request,8)[0]+16==nq
            assert response[:8]==b"HTOWNS01" and struct.unpack_from("<Q",response,8)[0]+16==nr
            try:
                parser._parse_response(response[16:])
                assert frame["status"]==0
            except parser.NativeError as error:
                assert error.status==frame["status"]
        assert request_offset==len(parts["requests.frames.bin"]) and response_offset==len(parts["responses.frames.bin"])
        terminals.append(dict(id=identifier,exit_code=0,clean_eof=True,frames=len(frames)))
        frame_count+=len(frames)
    assert report["terminals"]==terminals and report["sessions"]==len(terminals)==143
    assert report["frames"]==frame_count==3875
    reader.finish()
    output.mkdir(parents=True,exist_ok=False)
    (output/"checked-inputs.json").write_bytes(encode(reader.inputs))
    result=dict(schema="heptatorch.functional-selection.independent-comparison.v1",
                status="PASS_EXACT_TENSOR_METADATA_WORDS_AND_EXCEPTION_TYPES",
                native_image=expected["image"],source_sha256=expected["source_sha256"],
                cases=114,controls=29,exception_types=exception_types,
                tensor_observations=tensors,tensor_bytes=tensor_bytes,comparisons=comparisons,
                native_sessions=143,raw_frames=frame_count,
                binding_files=10,bindings_equal_recorded_inputs=True,
                checked_inputs=len(reader.inputs),all_inputs_physically_unchanged=True,
                native_executed=False,torch_executed=False,
                source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,
                elapsed_seconds=time.monotonic()-at)
    (output/"report.json").write_bytes(encode(result))
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--matrix",type=Path,required=True)
    parser.add_argument("--bindings",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=verify(Path(__file__).resolve().parent,args.matrix,args.bindings,args.output)
    print(json.dumps(result,sort_keys=True))

