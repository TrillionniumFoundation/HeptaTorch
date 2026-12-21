"""Independent IEEE-component comparison and complete native frame reader."""
import argparse,hashlib,json,math,stat,struct,sys,time,types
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
            scalar_raw=bytes.fromhex(spec["complex_words"])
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

def classify(raw):
    width=len(raw);bits=int.from_bytes(raw,"little")
    fraction_bits,exponent_bits=(23,8)if width==4 else(52,11)
    exponent=(bits>>fraction_bits)&((1<<exponent_bits)-1);fraction=bits&((1<<fraction_bits)-1)
    negative=bool(bits>>(width*8-1))
    kind=("nan"if fraction else"infinity")if exponent==(1<<exponent_bits)-1 else("zero"if exponent==fraction==0 else"finite")
    result=dict(word=raw.hex(),kind=kind,negative=negative)
    if kind=="finite":result["hex_float"]=struct.unpack("<f"if width==4 else"<d",raw)[0].hex()
    return result

def descriptors(observation):
    raw=bytes.fromhex(observation["words"])
    width=4 if observation["dtype"]in("float32","complex64")else 8
    assert len(raw)==width*(2 if observation["dtype"].startswith("complex")else 1)
    result=[classify(raw[i:i+width])for i in range(0,len(raw),width)]
    assert result==observation["components"]
    return result

def compare_component(actual,wanted):
    reason=None;ulps=None
    if actual["kind"]!=wanted["kind"]:
        reason="classification"
    elif wanted["kind"]!="nan":
        if actual["negative"]!=wanted["negative"]:
            reason="sign"
        elif wanted["kind"]=="finite":
            ulps=abs(int.from_bytes(bytes.fromhex(actual["word"]),"little")-int.from_bytes(bytes.fromhex(wanted["word"]),"little"))
            if ulps>4:reason="finite_ulp_distance"
    return dict(passed=reason is None,reason=reason,ulps=ulps,exact_word_equal=actual["word"]==wanted["word"],actual=actual,reference=wanted)

def main():
    args_parser=argparse.ArgumentParser(allow_abbrev=False)
    args_parser.add_argument("--torch",type=Path,required=True)
    args_parser.add_argument("--native",type=Path,required=True)
    args_parser.add_argument("--output",type=Path,required=True)
    args=args_parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not args.output.exists()
    root=Path(__file__).resolve().parent;reader=Reader();reader.read(Path(__file__).resolve())
    plan=reader.json(root/"frozen-plan.json")
    assert plan["status"]=="FROZEN_BEFORE_REFERENCE_AND_NATIVE_OBSERVATIONS"
    fixture=reader.json(root/"cases-v1.json",plan["fixture"])
    reader.read(root/"run_ieee.py",plan["worker"])
    assert len(fixture["cases"])==640 and fixture["schema"]=="heptatorch.complex-ieee640.frozen.v1"
    assert fixture["comparison_policy"]==dict(version="frozen-before-observation-v1",component_class_exact=True,signed_zero_exact=True,
        infinity_sign_exact=True,finite_sign_exact=True,finite_max_ulps=4,nan_payload_compared=False,nan_sign_compared=False,
        nan_words_retained=True,finite_word_equality_reported_separately=True)
    sources={}
    subject=reader.json(root/"subject-binding.json")
    assert subject["schema"]=="heptatorch.complex-ieee640.new-subject.v1"
    assert subject["fixture"]==plan["fixture"] and subject["parent_native_image"]==fixture["native_image"]
    assert subject["parent_source_sha256"]==fixture["source_sha256"] and subject["parent_bindings"]==fixture["bindings"]
    assert subject["source_sha256"]=="cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764"
    assert subject["native_image"]["sha256"]=="4de6e917abca1e8b339dd472034342b2e2d6c18e12ebad04943dea745430057c"
    assert subject["comparer"]==dict(bytes=len(reader.read(Path(__file__).resolve())),sha256=hashlib.sha256(reader.read(Path(__file__).resolve())).hexdigest())
    reader.read(root/"run_native_subject.py",subject["worker"])
    for backend,folder in(("torch",args.torch),("native",args.native)):
        report=reader.json(folder/"report.json");sources[backend]=reader.json(folder/"cases-result.json")
        assert report["backend"]==backend and report["status"]=="PASS_COMPLETE_CAPTURE"
        assert report["cases"]==report["captured"]==640 and not report["failures"]and not report["semantic_qualification"]
        assert report["fixture"]==plan["fixture"]and report["source_sha256"]==(subject["source_sha256"]if backend=="native"else fixture["source_sha256"])
        before=reader.json(folder/"inputs-before.json");after=reader.json(folder/"inputs-after.json");assert before==after
        reader.read(folder/"executed-source/run_ieee.py",subject["worker"]if backend=="native"else plan["worker"])
        reader.read(folder/"executed-source/cases-v1.json",plan["fixture"])
        if backend=="native":
            assert reader.json(folder/"executed-source/subject-binding.json")==subject
            assert report["native_image"]==subject["native_image"]and report["native_executed"]and not report["torch_executed"]
            registered={Path(p).name:{k:row[k]for k in("bytes","sha256")}for p,row in before.items()if "/bindings/python/heptatorch/"in p}
            assert registered==subject["bindings"]and len(before)==15
            for name,pinned in subject["bindings"].items():reader.read(folder/"executed-source/bindings"/name,pinned)
            assert sum({k:row[k]for k in("bytes","sha256")}==subject["native_image"]for row in before.values())==1
        else:
            assert report["torch_executed"]and not report["native_executed"]and len(before)==5
            fingerprints=[{k:row[k]for k in("bytes","sha256")}for row in before.values()]
            assert dict(bytes=fixture["reference"]["interpreter_bytes"],sha256=fixture["reference"]["interpreter_sha256"])in fingerprints
            assert sum(row["sha256"]==fixture["reference"]["torch_init_sha256"]for row in fingerprints)==1
            assert sum(row["sha256"]==fixture["reference"]["torch_C_sha256"]for row in fingerprints)==1
    native_source=args.native/"executed-source/bindings/_native.py"
    parser=types.ModuleType("complex_ieee_recorded_native_parser");parser.__file__=str(native_source);sys.modules[parser.__name__]=parser
    exec(compile(reader.read(native_source,subject["bindings"]["_native.py"]),str(native_source),"exec"),parser.__dict__)
    details=[];terminals=[];groups={};metadata_checks=component_checks=exact_components=0
    started=time.monotonic();ids=set()
    for spec,actual,reference in zip(fixture["cases"],sources["native"],sources["torch"],strict=True):
        identifier=spec["id"];assert identifier not in ids;ids.add(identifier)
        assert actual["id"]==reference["id"]==identifier and actual["status"]==reference["status"]=="CAPTURED"
        assert actual==reader.json(args.native/"cases"/identifier/"observation.json")
        assert reference==reader.json(args.torch/"cases"/identifier/"observation.json")
        assert spec["shape"]==[]and not spec["requires_grad"]
        for row in(actual,reference):
            assert row["input_before"]==row["input_after"]and row["input_unchanged"]and row["output_aliases_input"]is False
            assert row["input_before"]["words"]==spec["real_words"]and row["scalar_words"]==spec["complex_words"]
            assert row["output"]["storage_key"]!=row["input_before"]["storage_key"]
        assert actual["released_and_audited"]
        for side in("input_before","input_after","output"):
            left=actual[side];right=reference[side]
            descriptors(left);descriptors(right)
            for key in("shape","strides","numel","dtype","requires_grad","is_leaf","storage_offset"):
                assert left[key]==right[key],(identifier,side,key,left[key],right[key]);metadata_checks+=1
        components=[compare_component(a,b)for a,b in zip(descriptors(actual["output"]),descriptors(reference["output"]),strict=True)]
        assert len(components)==2
        component_checks+=2;exact_components+=sum(row["exact_word_equal"]for row in components)
        passed=all(row["passed"]for row in components)
        row=dict(id=identifier,passed=passed,family=spec["family"],dtype=spec["dtype"],direction=spec["direction"],op=spec["op"],
            input_tokens=spec["input_tokens"],real_words=spec["real_words"],complex_words=spec["complex_words"],
            native_output=actual["output"]["words"],reference_output=reference["output"]["words"],components=components)
        details.append(row)
        group=spec["dtype"]+"/"+spec["direction"]+"/"+spec["op"]
        bucket=groups.setdefault(group,dict(cases=0,passed=0,failed=0));bucket["cases"]+=1;bucket["passed"]+=passed;bucket["failed"]+=not passed
        framed={**spec,"view":None}
        terminals.append(check_frames(reader,args.native/"cases"/identifier,parser,dict(image=subject["native_image"]),framed,spec["direction"],
            [actual[name]for name in("input_before","output","input_after")]))
    assert len(ids)==len(details)==len(terminals)==640 and component_checks==1280
    assert terminals==reader.json(args.native/"terminals.json")
    native_report=reader.json(args.native/"report.json");frames=sum(row["frames"]for row in terminals)
    assert native_report["sessions"]==640 and native_report["frames"]==frames
    reader.finish();args.output.mkdir(parents=True,exist_ok=False)
    failed=[row["id"]for row in details if not row["passed"]]
    result=dict(schema="heptatorch.complex-ieee640.independent-differential.v1",status="FAIL_DIFFERENTIAL"if failed else"PASS_DIFFERENTIAL",
        cases=640,passed=640-len(failed),failed=len(failed),failed_ids=failed,groups=groups,components=1280,
        exact_component_words=exact_components,finite_max_ulps=4,signed_zero_checked=True,nonfinite_classes_checked=True,
        nan_payload_compared=False,nan_payload_preserved=True,native_sessions=640,raw_frames=frames,
        observations_bound_to_native_words=1920,metadata_comparisons=metadata_checks,checked_inputs=len(reader.inputs),
        all_reader_inputs_physically_unchanged=True,image=subject["native_image"],source_sha256=subject["source_sha256"],reference_source_sha256=fixture["source_sha256"],explicit_new_subject=True,
        original_capture_records_unchanged=True,native_executed=False,torch_executed=False,source33_qualified=False,
        original35_qualified=False,default_promoted=False,full_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
    (args.output/"checked-inputs.json").write_bytes(encode(reader.inputs))
    (args.output/"case-comparisons.json").write_bytes(encode(details))
    (args.output/"report.json").write_bytes(encode(result))
    print(json.dumps({k:v for k,v in result.items()if k not in("groups","failed_ids")},sort_keys=True),flush=True)
    return int(bool(failed))

if __name__=="__main__":raise SystemExit(main())
