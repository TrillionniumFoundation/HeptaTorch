"""Check the complete finite complex-scalar observations and recorded public frames.

This reader starts neither HIA nor Torch. Exact input words and geometry are
checked separately from the explicitly bounded floating-point output comparison.
"""
import argparse,hashlib,json,math,stat,struct,sys,time,types
from fractions import Fraction
from pathlib import Path

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def physical(path):
    s=path.lstat()
    assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),str(path)
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

class Reader:
    def __init__(self):
        self.inputs={}
    def read(self,path,wanted=None):
        path=Path(path);before=physical(path);raw=path.read_bytes()
        assert before==physical(path),str(path)
        identity=pin(raw)
        if wanted is not None:
            assert identity==wanted,(str(path),identity,wanted)
        row={**identity,"physical":before}
        assert str(path) not in self.inputs or self.inputs[str(path)]==row
        self.inputs[str(path)]=row
        return raw
    def json(self,path,wanted=None):
        return json.loads(self.read(path,wanted))
    def finish(self):
        for path,row in self.inputs.items():
            p=Path(path)
            assert physical(p)==row["physical"] and pin(p.read_bytes())["sha256"]==row["sha256"],path

FIELDS=("shape","strides","numel","dtype","requires_grad","is_leaf","incarnation",
        "storage_key","version_id","version","storage_offset","storage_bytes","words")
DTYPES={0:("float32",4,"f"),4:("float64",8,"d"),7:("complex64",8,"f"),8:("complex128",16,"d")}

def observation_key(row):
    return json.dumps({key:row[key] for key in FIELDS},sort_keys=True,separators=(",",":"))

def decoded_words(row):
    dtype=row["dtype"];complex_value=dtype.startswith("complex")
    fmt="f" if dtype in ("float32","complex64") else "d"
    raw=bytes.fromhex(row["words"]);n=row["numel"]*(2 if complex_value else 1)
    assert row["numel"]==math.prod(row["shape"])
    assert len(row["shape"])==len(row["strides"])<=4 and len(raw)==n*struct.calcsize("<"+fmt)
    values=list(struct.unpack("<"+str(n)+fmt,raw))
    assert all(math.isfinite(value) for value in values)
    decoded=[values[i:i+2] for i in range(0,len(values),2)] if complex_value else values
    assert decoded==row["values"]
    return decoded

def check_frames(reader,folder,parser,expected,spec,direction,observations):
    transport=reader.json(folder/"transport.json")
    assert transport["exit_code"]==0 and transport["clean_eof"] and transport["process_stopped"]
    assert transport["cleanup_errors"]==[] and transport["error"] is None and not transport["automatic_request_retry"]
    assert transport["binary_before"]==transport["binary_after"]==expected["image"]
    parts={name:reader.read(folder/name,transport[name])
           for name in ("frames.jsonl","requests.frames.bin","responses.frames.bin")}
    for filename,key in (("stderr.bin","stderr"),("stdout-after-responses.bin","stdout_after_responses")):
        assert reader.read(folder/filename,transport[key])==b""
    frames=[json.loads(line) for line in parts["frames.jsonl"].splitlines()]
    assert len(frames)==transport["attempted_frames"]==transport["completed_frames"]
    request_offset=response_offset=0;metadata={};observed=set();binary_frames=audits=releases=0
    for ordinal,frame in enumerate(frames,1):
        assert frame["frame"]==ordinal and frame["status"]==0 and "transport_error" not in frame
        nq=frame["request"]["bytes"];nr=frame["response"]["bytes"]
        request=parts["requests.frames.bin"][request_offset:request_offset+nq]
        response=parts["responses.frames.bin"][response_offset:response_offset+nr]
        request_offset+=nq;response_offset+=nr
        assert pin(request)==frame["request"] and pin(response)==frame["response"]
        assert request[:8]==b"HTOWNR01" and struct.unpack_from("<Q",request,8)[0]+16==nq
        assert response[:8]==b"HTOWNS01" and struct.unpack_from("<Q",response,8)[0]+16==nr
        body=request[16:];magic,count,extent,version=struct.unpack_from("<8s3Q",body)
        assert magic==b"HTORCH03" and extent==len(body) and version==0 and 32+64*count<=extent
        commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
        rows=parser._parse_response(response[16:])
        assert tuple(row.opcode for row in rows)==tuple(command[0] for command in commands)
        if [command[0] for command in commands]==[97,2,41]:
            binary_frames+=1
            literal,binary,release=commands
            code=7 if spec["dtype"]=="float32" else 8;fmt="f" if code==7 else "d"
            assert literal[1]==code and literal[2]==224
            config=struct.unpack_from("<8Q",body,literal[2])
            scalar_raw=struct.pack("<2"+fmt,*[float(Fraction(x)) for x in spec["scalar"]])
            assert config==(0,0,0,0,0,0,288,len(scalar_raw))
            assert body[288:]==scalar_raw
            assert binary[1]=={"add":1,"sub":2,"mul":3,"div":4}[spec["op"]]
            assert binary[2 if direction=="reverse" else 3]==0xFE000001
            assert release[1]==0xFE000001
        for i,(command,row) in enumerate(zip(commands,rows,strict=True)):
            if command[0]==13:
                assert i+1<len(commands) and commands[i+1][:3]==(96,command[1],0)
                typed=rows[i+1];assert row.value==command[1]
                assert len(row.payload)==128 and len(typed.payload)==32
                words=struct.unpack("<16Q",row.payload);code,width,incarnation,leaf=struct.unpack("<4Q",typed.payload)
                dtype,wanted_width,_=DTYPES[code]
                assert typed.value==code
                rank,n,requires=words[:3]
                assert rank<=4 and width==wanted_width and incarnation and requires in (0,1) and leaf in (0,1)
                assert math.prod(words[3:3+rank])==n and words[14]%width==0
                metadata[command[1]]=dict(shape=list(words[3:3+rank]),strides=list(words[7:7+rank]),numel=n,dtype=dtype,
                    requires_grad=bool(requires),is_leaf=bool(leaf),incarnation=incarnation,storage_key=words[11],
                    version_id=words[12],version=words[13],storage_offset=words[14]//width,storage_bytes=words[15])
            elif command[0]==98:
                meta=metadata[command[1]]
                assert command[2]==0 and command[3]==row.value==meta["numel"]
                width=next(v[1] for v in DTYPES.values() if v[0]==meta["dtype"])
                assert len(row.payload)==row.value*width
                observed.add(observation_key({**meta,"words":row.payload.hex()}))
            elif command[0]==53:
                assert row.value==1 and row.payload==b"";audits+=1
            elif command[0]==41:
                releases+=1
    assert request_offset==len(parts["requests.frames.bin"]) and response_offset==len(parts["responses.frames.bin"])
    assert binary_frames==1 and audits==3 and releases==(3 if spec["view"] is None else 4)
    for observation in observations:
        assert observation_key(observation) in observed,("observation absent from native response words",spec["id"])
    return dict(id=spec["id"],exit_code=0,clean_eof=True,frames=len(frames))

def verify(package,matrix,bindings,output):
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not output.exists(),"Choose a new verification output directory"
    started=time.monotonic();reader=Reader();expected=reader.json(package/"expected.json")
    assert expected["schema"]=="heptatorch.complex-scalar.fixed-expectations.v1"
    reader.read(Path(__file__).resolve())
    binding_root=bindings/"heptatorch"
    for name,wanted in expected["bindings"].items():
        reader.read(binding_root/name,wanted)
    assert len(expected["bindings"])==10
    parser=types.ModuleType("complex_recorded_native_parser")
    parser.__file__=str(binding_root/"_native.py");sys.modules[parser.__name__]=parser
    exec(compile(reader.read(binding_root/"_native.py",expected["bindings"]["_native.py"]),parser.__file__,"exec"),parser.__dict__)
    ids=set();total_frames=total_comparisons=0;all_terminals=[]
    for direction in ("forward","reverse"):
        pins=expected[direction];frozen=package/"frozen"/direction;directory=matrix/direction
        fixture=reader.json(frozen/"cases-v1.json",pins["fixture"])
        reader.read(frozen/"run_native_v1.py",pins["runner"])
        reference_root=package/"torch-reference"/direction
        for name,wanted in pins["reference_files"].items():
            reader.read(reference_root/name,wanted)
        reference=reader.json(reference_root/"cases-result.json",pins["reference"])
        ref_report=reader.json(reference_root/"report.json")
        assert ref_report["status"]=="PASS" and ref_report["cases"]==ref_report["passed"]==32 and ref_report["failures"]==[]
        assert ref_report["reference_version"]==expected["reference_provenance"]["torch_version"]
        assert ref_report["reference_git_version"]==expected["reference_provenance"]["torch_git_version"]
        assert ref_report["fixture"]==pins["fixture"] and ref_report["all_declared_inputs_physically_unchanged"]
        assert not ref_report["native_executed"] and not ref_report["complete_installed_distribution_qualified"]
        assert reader.json(reference_root/"inputs-before.json")==reader.json(reference_root/"inputs-after.json")
        report=reader.json(directory/"report.json");cases=reader.json(directory/"cases-result.json")
        assert report["status"]=="PASS" and report["cases"]==report["passed"]==report["sessions"]==32 and not report["failures"]
        assert report["image"]==expected["image"] and report["fixture"]==pins["fixture"] and report["reference"]==pins["reference"]
        assert report["native_executed"] and not report["Torch_executed"] and report["all_declared_inputs_physically_unchanged"]
        assert not report["source33_qualified"] and not report["original35_qualified"] and not report["default_promoted"]
        assert not report["full_rewrite_complete"] and not report["original_rejection_fixture_edited"] and report["transport_original_unchanged"]
        before=reader.json(directory/"inputs-before.json")
        assert before==reader.json(directory/"inputs-after.json") and len(before)==15
        registered={Path(row["path"]).name:{k:row[k] for k in ("bytes","sha256")}
                    for row in before if "/bindings/python/heptatorch/" in row["path"]}
        assert registered==expected["bindings"]
        for name,wanted in [("run_native_v1.py",pins["runner"]),("cases-v1.json",pins["fixture"])]:
            matches=[row for row in before if Path(row["path"]).name==name]
            assert len(matches)==1 and {k:matches[0][k] for k in ("bytes","sha256")}==wanted
            reader.read(directory/"executed-source"/name,wanted)
        reference_rows=[row for row in before if {k:row[k] for k in ("bytes","sha256")}==pins["reference"]]
        image_rows=[row for row in before if {k:row[k] for k in ("bytes","sha256")}==expected["image"]]
        assert len(reference_rows)==len(image_rows)==1
        reader.read(directory/"executed-source"/Path(reference_rows[0]["path"]).name,pins["reference"])
        for name,wanted in expected["bindings"].items():
            reader.read(directory/"executed-source/bindings"/name,wanted)
        assert len(cases)==len(reference)==len(fixture["cases"])==32
        terminals=[];comparisons=0
        for actual,wanted,spec in zip(cases,reference,fixture["cases"],strict=True):
            identifier=spec["id"]
            assert actual["id"]==wanted["id"]==identifier and identifier not in ids
            ids.add(identifier)
            assert actual["status"]==wanted["status"]=="PASS"
            assert actual==reader.json(directory/"cases"/identifier/"observation.json")
            assert actual["legacy_control_id"]==spec["legacy_control_id"]
            observations=[actual[k] for k in ("base_before","input_before","output","base_after","input_after")]
            for observation in observations:
                decoded_words(observation)
            for side in ("base_before","input_before"):
                for key in ("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset","words"):
                    assert actual[side][key]==wanted[side][key],(identifier,side,key)
                    comparisons+=1
            for key in ("shape","strides","storage_offset"):
                assert actual["input_before"][key]==spec["input_geometry"][key]
            out=actual["output"];ref=wanted["output"]
            for key,value in (("shape",spec["expected_shape"]),("strides",spec["output_strides"]),
                              ("dtype",spec["expected_dtype"]),("storage_offset",0),("requires_grad",False),("is_leaf",True)):
                assert out[key]==value==ref[key],(identifier,key)
                comparisons+=2
            assert len(out["values"])==len(ref["values"])==len(spec["expected_values"])
            tolerance=spec["comparison_tolerance"]
            fixed=3e-6 if spec["dtype"]=="float32" else 1e-13
            assert tolerance==dict(atol=fixed,rtol=fixed)
            for pair,reference_pair,exact_pair in zip(out["values"],ref["values"],spec["expected_values"],strict=True):
                assert len(pair)==len(reference_pair)==len(exact_pair)==2
                for value,oracle,exact in zip(pair,reference_pair,exact_pair,strict=True):
                    assert math.isfinite(value) and math.isfinite(oracle)
                    assert math.isclose(value,oracle,rel_tol=fixed,abs_tol=fixed)
                    assert math.isclose(value,float(Fraction(exact)),rel_tol=fixed,abs_tol=fixed)
                    comparisons+=2
            assert actual["output_aliases_base"] is spec["expected_output_aliases_base"] is wanted["output_aliases_base"] is False
            assert out["storage_key"]!=actual["base_before"]["storage_key"]
            assert actual["base_after"]==actual["base_before"] and actual["input_after"]==actual["input_before"]
            assert actual["inputs_unchanged"] and actual["released_and_audited"] and actual["audit"]
            terminals.append(check_frames(reader,directory/"cases"/identifier,parser,expected,spec,direction,observations))
        assert terminals==reader.json(directory/"terminals.json")
        assert sum(row["frames"] for row in terminals)==report["frames"]==1560
        assert comparisons==report["comparisons"]==1152
        total_frames+=report["frames"];total_comparisons+=comparisons;all_terminals+=terminals
    assert len(ids)==len(all_terminals)==64 and total_frames==3120 and total_comparisons==2304
    reader.finish();output.mkdir(parents=True,exist_ok=False)
    (output/"checked-inputs.json").write_bytes(encode(reader.inputs))
    result=dict(schema="heptatorch.complex-scalar.independent-comparison.v1",
                status="PASS_FINITE_COMPLEX_WORDS_GEOMETRY_AND_TOLERANCES",
                image=expected["image"],source_sha256=expected["source_sha256"],
                cases=64,native_sessions=64,raw_frames=total_frames,comparisons=total_comparisons,
                tensor_observations=320,observations_bound_to_response_words=True,
                f32_atol=3e-6,f32_rtol=3e-6,f64_atol=1e-13,f64_rtol=1e-13,
                binding_files=10,bindings_equal_recorded_inputs=True,checked_inputs=len(reader.inputs),
                all_inputs_physically_unchanged=True,native_executed=False,torch_executed=False,
                source33_qualified=False,original35_qualified=False,default_promoted=False,
                full_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
    (output/"report.json").write_bytes(encode(result));return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--matrix",type=Path,required=True)
    parser.add_argument("--bindings",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=verify(Path(__file__).resolve().parent,args.matrix,args.bindings,args.output)
    print(json.dumps(result,sort_keys=True))
