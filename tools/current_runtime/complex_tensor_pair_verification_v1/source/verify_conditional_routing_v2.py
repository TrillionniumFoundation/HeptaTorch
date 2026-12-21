"""Independent pair reader v2: preserve frozen comparisons; distinguish pure-real probe dispatch."""
import argparse,collections,json,math,struct,sys,time,types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import DTYPES,FIELDS,SHARED_FIELDS,Reader,broadcast,compare_component,descriptors,encode,logical_words,observation_key,pin,save

OPS={"add":1,"sub":2,"mul":3,"div":4}
CODES={value[0]:(name,*value[1:]) for name,value in DTYPES.items()}

def stable(row):return {k:v for k,v in row.items() if k!="stage"}
def literals(spec):
    if spec["kind"]=="literal":
        return [(DTYPES[spec["dtype"]][0],tuple(spec["shape"]),int(spec["requires_grad"]),spec["words"])]
    if spec["kind"]=="view":return literals(spec["base"])
    return literals(spec["real"])+[(DTYPES[spec["dtype"]][0],(),0,spec["scalar_words"])]
def view_configs(spec):
    if spec["kind"]=="literal":return []
    if spec["kind"]=="view":
        return view_configs(spec["base"])+[(tuple(spec["shape"]),tuple(spec["strides"]),spec["offset"])]
    return view_configs(spec["real"])
def owned_specs(spec,label):
    if spec["kind"]=="literal":return [(label,spec)]
    if spec["kind"]=="view":return owned_specs(spec["base"],label+".base")+[(label,spec)]
    return owned_specs(spec["real"],label+".real")+[(label,spec)]

def wire(reader,folder,parser,profile,spec,actual):
    tr=reader.json(folder/"transport.json")
    assert tr["exit_code"]==0 and tr["clean_eof"] and tr["process_stopped"] and not tr["cleanup_errors"]
    assert tr["error"] is None and not tr["automatic_request_retry"]
    image={k:profile["image"][k] for k in ("bytes","sha256")}
    assert tr["binary_before"]==tr["binary_after"]==image
    data={name:reader.read(folder/name,tr[name]) for name in ("frames.jsonl","requests.frames.bin","responses.frames.bin")}
    assert reader.read(folder/"stderr.bin",tr["stderr"])==reader.read(folder/"stdout-after-responses.bin",tr["stdout_after_responses"])==b""
    frames=[json.loads(line) for line in data["frames.jsonl"].splitlines()]
    assert len(frames)==tr["attempted_frames"]==tr["completed_frames"]
    qr=rr=0;meta={};rankn={};seen=set();literal_requests=[];views=[];releases=[];audits=0
    main=[];probes=[];setup=[];errors=[]
    allowed_literals=collections.Counter(literals(spec["left"])+literals(spec["right"]))
    if actual.get("probe_input"):
        allowed_literals[(0,(1,),0,struct.pack("<f",2.0).hex())]+=1
    allowed_views=collections.Counter(view_configs(spec["left"])+view_configs(spec["right"]))
    for ordinal,event in enumerate(frames,1):
        assert event["frame"]==ordinal and "transport_error" not in event
        nq=event["request"]["bytes"];nr=event["response"]["bytes"]
        request=data["requests.frames.bin"][qr:qr+nq];response=data["responses.frames.bin"][rr:rr+nr];qr+=nq;rr+=nr
        assert pin(request)==event["request"] and pin(response)==event["response"]
        assert request[:8]==b"HTOWNR01" and struct.unpack_from("<Q",request,8)[0]+16==nq
        assert response[:8]==b"HTOWNS01" and struct.unpack_from("<Q",response,8)[0]+16==nr
        body=request[16:];magic,count,extent,version=struct.unpack_from("<8s3Q",body)
        assert extent==len(body) and 32+64*count<=extent
        assert (magic,version) in ((b"HTORCH03",0),(b"HTINSP01",1))
        commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
        if magic==b"HTINSP01":assert count==1 and commands[0][0]==96 and commands[0][2]==2
        raw=response[16:];rmagic,rversion,rcount,status=struct.unpack_from("<8s3Q",raw)
        assert rmagic==b"HTORSP03" and rversion==3 and status==event["status"]
        is_main=(len(commands)==1 and commands[0][0]==2 and
                 actual.get("operand_handles") is not None and
                 list(commands[0][2:4])==actual["operand_handles"])
        if is_main:
            assert commands[0][1]==OPS[spec["op"]]+profile["tensor_kind_bias"]
            main.append(dict(frame=ordinal,status=status))
        if status:
            assert rcount==0 and len(raw)==32
            try:parser._parse_response(raw)
            except parser.NativeError as error:assert error.status==status
            else:raise AssertionError("status frame did not produce NativeError")
            errors.append(dict(frame=ordinal,status=status,commands=[list(c) for c in commands]))
            continue
        rows=parser._parse_response(raw)
        assert len(rows)==count and tuple(r.opcode for r in rows)==tuple(c[0] for c in commands)
        for i,(command,row) in enumerate(zip(commands,rows,strict=True)):
            opcode=command[0]
            if opcode==97:
                code=command[1];assert code in CODES
                pos=command[2];assert pos==32+64*count
                config=struct.unpack_from("<8Q",body,pos);rank,requires=config[:2]
                assert rank<=4 and requires in (0,1) and config[2+rank:6]==(0,)*(4-rank)
                shape=tuple(config[2:2+rank]);offset,length=config[6:]
                assert offset==pos+64 and offset+length==len(body)
                assert length==math.prod(shape)*CODES[code][1]
                value=(code,shape,requires,body[offset:offset+length].hex())
                assert value in allowed_literals
                literal_requests.append(value)
                assert not row.payload and row.value>>32 and (row.value>>24)&255==1
            elif opcode==147 and command[1:3]==(1,1):
                pos,length,offset,n=command[3:7]
                config=struct.unpack_from("<"+str(length//8)+"Q",body,pos)
                code,rank,storage_offset,storage_elements=config[:4]
                assert code in CODES and rank<=64 and length==8*(4+2*rank)
                shape=tuple(config[4:4+rank]);strides=tuple(config[4+rank:])
                assert storage_offset==0 and storage_elements==math.prod(shape)
                current=1;wanted=[]
                for dim in reversed(shape):wanted.append(current);current*=max(1,dim)
                assert strides==tuple(reversed(wanted)) and offset+n==len(body)
                assert n==storage_elements*CODES[code][1]
                value=(code,shape,0,body[offset:offset+n].hex());assert value in allowed_literals;literal_requests.append(value)
                assert not row.payload and row.value>>32 and (row.value>>24)&255==1
            elif opcode==111:
                assert command[3]==80
                config=struct.unpack_from("<10Q",body,command[2]);rank=config[0]
                assert rank<=4 and config[1+rank:5]==(0,)*(4-rank) and config[5+rank:9]==(0,)*(4-rank)
                geometry=(tuple(config[1:1+rank]),tuple(config[5:5+rank]),config[9])
                assert geometry in allowed_views;views.append(geometry)
                assert not row.payload and row.value>>32 and (row.value>>24)&255==1
            elif opcode==2:
                if is_main:
                    if actual.get("output"):assert row.value==actual["output"]["handle"] and not row.payload
                elif len(commands)==3 and [c[0] for c in commands]==[97,2,41]:
                    assert command[1]==1 and command[3]==0xFE000001 and commands[2][1]==0xFE000001
                    setup.append(ordinal)
                else:
                    assert actual.get("probe_handles") is not None
                    handle,answer=actual["probe_handles"]
                    assert command[1]==1+profile.get("real_tensor_kind_bias",profile["tensor_kind_bias"]) and command[2:4]==(handle,handle)
                    assert row.value==answer and not row.payload;probes.append(ordinal)
            elif opcode==13:
                assert i+1<len(commands) and commands[i+1][:3]==(96,command[1],0)
                typed=rows[i+1];assert row.value==command[1] and len(row.payload)==128 and len(typed.payload)==32
                words=struct.unpack("<16Q",row.payload);code,width,incarnation,leaf=struct.unpack("<4Q",typed.payload)
                dtype,wanted_width,_,_=CODES[code];rank,n,requires=words[:3]
                assert typed.value==code and rank<=4 and width==wanted_width and incarnation and requires in (0,1) and leaf in (0,1)
                assert math.prod(words[3:3+rank])==n and words[14]%width==0
                meta[command[1]]=dict(shape=list(words[3:3+rank]),strides=list(words[7:7+rank]),numel=n,dtype=dtype,
                    requires_grad=bool(requires),is_leaf=bool(leaf),incarnation=incarnation,storage_key=words[11],
                    version_id=words[12],version=words[13],storage_offset=words[14]//width,storage_bytes=words[15])
            elif opcode==147 and command[1:3]==(1,2):
                assert row.value==command[3] and len(row.payload)>=112 and len(row.payload)%8==0
                words=struct.unpack("<"+str(len(row.payload)//8)+"Q",row.payload)
                version,code,rank,n,offset,elements,storage,vid,ver,requires,view,base,hold,gbytes=words[:14]
                assert version==1 and code in CODES and rank<=64 and len(words)==14+2*rank
                shape=words[14:14+rank];strides=words[14+rank:]
                assert math.prod(shape)==n and requires in (0,1) and view in (0,1) and storage and vid
                rankn[command[3]]=dict(shape=list(shape),strides=list(strides),numel=n,dtype=CODES[code][0],
                    requires_grad=bool(requires),storage_key=storage,version_id=vid,version=ver,
                    storage_offset=offset,storage_bytes=elements*CODES[code][1],rankn_view=view)
            elif opcode==96 and command[2]==2:
                assert len(row.payload)==40
                code,width,incarnation,leaf,view=struct.unpack("<5Q",row.payload);p=rankn[command[1]].copy()
                assert row.value==code and p["dtype"]==CODES[code][0] and width==CODES[code][1] and incarnation and leaf in (0,1)
                assert view==p.pop("rankn_view")
                p.update(incarnation=incarnation,is_leaf=bool(leaf));meta[command[1]]=p
            elif opcode==96 and command[2]==0:
                assert i>0 and commands[i-1][:2]==(13,command[1])
            elif opcode==98:
                p=meta[command[1]];width=DTYPES[p["dtype"]][1]
                assert command[2]==0 and command[3]==row.value==p["numel"] and len(row.payload)==p["numel"]*width
                seen.add(observation_key({**p,"words":row.payload.hex()}))
            elif opcode==147 and command[1:3]==(1,3):
                p=meta[command[3]];assert row.value==command[3] and len(row.payload)==p["numel"]*DTYPES[p["dtype"]][1]
                seen.add(observation_key({**p,"words":row.payload.hex()}))
            elif opcode==53:
                assert row.value==1 and not row.payload;audits+=1
            elif opcode==41 or opcode==147 and command[1:3]==(1,5):
                assert row.value==1 and not row.payload
                handle=command[1] if opcode==41 else command[3]
                if handle==0xFE000001:
                    assert i==2 and commands[0][0]==97 and len(commands)==3
                else:releases.append(handle)
            else:
                raise AssertionError(("unaccounted command",list(command)))
    assert qr==len(data["requests.frames.bin"]) and rr==len(data["responses.frames.bin"])
    observations=actual["observations"]
    for item in observations:
        assert descriptors(bytes.fromhex(item["words"]),item["dtype"])==item["components"]
        assert observation_key(item) in seen,("observation not in complete raw response",item["label"],item["stage"])
    assert seen=={observation_key(item) for item in observations}
    assert audits==len(actual["audits"])
    assert collections.Counter(releases)==collections.Counter(x["handle"] for x in actual["released_handles"])
    if actual["status"]!="ERROR":
        assert collections.Counter(literal_requests)==allowed_literals
        assert collections.Counter(views)==allowed_views
        assert len(main)==1
        if actual["negative_case"]:
            assert main[0]["status"]==spec["expected_native_status"] and len(errors)==1 and len(probes)==1
        else:assert main[0]["status"]==0 and not errors and not probes
        assert len(setup)==int(spec["left"]["kind"]=="scalar_result")+int(spec["right"]["kind"]=="scalar_result")
    return dict(id=spec["id"],frames=len(frames),exit_code=0,clean_eof=True,
                errors=errors,main_pair_frames=main,observations=len(observations),raw_response_values=len(seen))

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--frozen",type=Path,required=True);ap.add_argument("--plan-sha256",required=True)
    ap.add_argument("--torch",type=Path,required=True);ap.add_argument("--native",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    assert not args.output.exists()
    reader=Reader();root=Path(__file__).resolve().parent;current_reader=pin(reader.read(Path(__file__).resolve()));plan_raw=reader.read(args.frozen/"frozen-plan.json")
    assert pin(plan_raw)["sha256"]==args.plan_sha256
    plan=json.loads(plan_raw);assert plan["status"]=="FROZEN_BEFORE_ANY_PAIR_REFERENCE_OR_NATIVE_OBSERVATION"
    fixture=reader.json(args.frozen/"cases-v1.json",plan["fixture"])
    assert len(fixture["cases"])==640 and len(fixture["negative_cases"])==48
    assert fixture["comparison_policy"]==dict(version="frozen-before-observation-v1",component_class_exact=True,
        signed_zero_exact=True,infinity_sign_exact=True,finite_sign_exact=True,finite_max_ulps=4,
        nan_payload_compared=False,nan_sign_compared=False,nan_words_retained=True,finite_word_equality_reported_separately=True)
    for name,wanted in plan["source_files"].items():reader.read(root/name,wanted)
    sources={};reports={}
    for backend,folder in (("torch",args.torch),("native",args.native)):
        report=reader.json(folder/"report.json");reports[backend]=report;sources[backend]=reader.json(folder/"cases-result.json")
        assert report["backend"]==backend and report["fixture"]==plan["fixture"] and report["plan"]==pin(plan_raw)
        assert report["total_cases"]==len(sources[backend])==688
        assert report["native_executed"]==(backend=="native") and report["torch_executed"]==(backend=="torch")
        assert report["all_inputs_physically_unchanged"] and not report["semantic_qualification"]
        assert reader.json(folder/"inputs-before.json")==reader.json(folder/"inputs-after.json")
        for name,wanted in plan["source_files"].items():reader.read(folder/"executed-source"/name,wanted)
        reader.read(folder/"executed-source/cases-v1.json",plan["fixture"])
        reader.read(folder/"executed-source/frozen-plan.json",pin(plan_raw))
    assert reports["torch"]["status"]=="PASS_COMPLETE_CAPTURE"
    assert reports["torch"]["positive_captured"]==640 and reports["torch"]["negative_observed"]==48
    profile=reader.json(args.native/"executed-source/native-profile.json",reports["native"]["profile"])
    assert profile["schema"]=="heptatorch.complex-pair.native-profile.v1"
    for name,wanted in profile["bindings"]["files"].items():reader.read(args.native/"executed-source/bindings"/name,wanted)
    parser_path=args.native/"executed-source/bindings/_native.py";parser=types.ModuleType("pair_complete_native_parser")
    parser.__file__=str(parser_path);sys.modules[parser.__name__]=parser
    exec(compile(reader.read(parser_path,profile["bindings"]["files"]["_native.py"]),str(parser_path),"exec"),parser.__dict__)
    details=[];terminals=[];components=exact=metadata_checks=0;promotions={};start=time.monotonic()
    specs=fixture["cases"]+fixture["negative_cases"]
    for spec,actual,reference in zip(specs,sources["native"],sources["torch"],strict=True):
        assert actual["id"]==reference["id"]==spec["id"]
        assert actual==reader.json(args.native/"cases"/spec["id"]/"observation.json")
        assert reference==reader.json(args.torch/"cases"/spec["id"]/"observation.json")
        item=dict(id=spec["id"],family=spec["family"],op=spec["op"],negative_case=actual["negative_case"],passed=True,failures=[])
        def fail(reason):item["passed"]=False;item["failures"].append(reason)
        try:terminals.append(wire(reader,args.native/"cases"/spec["id"]/"trace",parser,profile,spec,actual))
        except Exception as error:fail(dict(kind="wire_verification",type=type(error).__name__,message=str(error)))
        if actual["status"]=="ERROR":fail(dict(kind="native_capture",exception=actual.get("exception"),message=actual.get("message")))
        expected_inputs=owned_specs(spec["left"],"left")+owned_specs(spec["right"],"right")
        try:
            for side in ("inputs_before","inputs_after"):
                assert len(actual[side])==len(reference[side])==len(expected_inputs)
                for (label,source),a,b in zip(expected_inputs,actual[side],reference[side],strict=True):
                    assert a["label"]==b["label"]==label
                    assert a["words"]==b["words"]==source["expected_words"]==logical_words(source).hex()
                    for key in SHARED_FIELDS:assert a[key]==b[key],(side,label,key,a[key],b[key]);metadata_checks+=1
            assert actual["inputs_unchanged"] and reference["inputs_unchanged"]
            assert [stable(x) for x in actual["inputs_before"]]==[stable(x) for x in actual["inputs_after"]]
        except Exception as error:fail(dict(kind="input_verification",type=type(error).__name__,message=str(error)))
        if actual["negative_case"]:
            try:
                assert actual["status"]=="PASS_NATIVE_REJECTION" and actual["native_rejection_status"]==5
                assert reference["status"]=="PASS_REFERENCE_BOUNDARY_OBSERVATION"
                assert actual["probe_output"]["words"]==struct.pack("<f",4.0).hex()
                assert [stable(x) for x in actual["inputs_before"]]==[stable(x) for x in actual["originals_after_probe"]]
                item["native_status"]=actual["native_rejection_status"]
                item["torch_boundary_result"]=reference["reference_boundary_result"]
                item["reference_boundary_error"]=reference.get("operation_error")
            except Exception as error:fail(dict(kind="ordinary_rejection_integrity",type=type(error).__name__,message=str(error)))
        else:
            try:
                assert actual["status"]==reference["status"]=="CAPTURED"
                assert actual["aliases"]==reference["aliases"] and not any(actual["aliases"].values())
                assert actual["output_valid_after_inputs_release"] and reference["output_valid_after_inputs_release"]
                assert stable(actual["output"])==stable(actual["output_after_inputs_release"])
                for key in SHARED_FIELDS:
                    assert actual["output"][key]==reference["output"][key],("output",key,actual["output"][key],reference["output"][key]);metadata_checks+=1
                assert actual["output"]["shape"]==broadcast(spec["left"]["shape"],spec["right"]["shape"])
                a=descriptors(bytes.fromhex(actual["output"]["words"]),actual["output"]["dtype"])
                b=descriptors(bytes.fromhex(reference["output"]["words"]),reference["output"]["dtype"])
                assert a==actual["output"]["components"] and b==reference["output"]["components"]
                checks=[compare_component(x,y) for x,y in zip(a,b,strict=True)]
                components+=len(checks);exact+=sum(x["exact_word_equal"] for x in checks)
                item["components"]=checks;item["native_words"]=actual["output"]["words"];item["reference_words"]=reference["output"]["words"]
                if not all(x["passed"] for x in checks):fail(dict(kind="component_comparison",failed=sum(not x["passed"] for x in checks)))
                key="/".join([spec["left"]["dtype"],str(len(spec["left"]["shape"])),spec["right"]["dtype"],str(len(spec["right"]["shape"]))])
                promotions.setdefault(key,set()).add(reference["output"]["dtype"])
            except Exception as error:fail(dict(kind="positive_result_verification",type=type(error).__name__,message=str(error)))
        details.append(item)
    assert len(details)==688
    native_terminals=reader.json(args.native/"terminals.json")
    if len(terminals)==688:
        assert [dict(id=t["id"],frames=t["frames"],exit_code=t["exit_code"],clean_eof=t["clean_eof"]) for t in terminals]==native_terminals
        assert reports["native"]["sessions"]==688 and reports["native"]["frames"]==sum(t["frames"] for t in terminals)
    reader.finish();args.output.mkdir(parents=True,exist_ok=False)
    failures=[x["id"] for x in details if not x["passed"]]
    result=dict(schema="heptatorch.complex-tensor-pair.independent-comparison.v1",status="FAIL_DIFFERENTIAL" if failures else "PASS_DIFFERENTIAL",
        positive_cases=640,negative_cases=48,positive_passed=sum(x["passed"] and not x["negative_case"] for x in details),
        negative_passed=sum(x["passed"] and x["negative_case"] for x in details),failed_ids=failures,
        components=components,exact_component_words=exact,metadata_comparisons=metadata_checks,
        complete_native_sessions_verified=len(terminals),complete_raw_frames_verified=sum(x["frames"] for x in terminals),
        checked_inputs=len(reader.inputs),all_reader_inputs_physically_unchanged=True,finite_max_ulps=4,
        nan_payload_compared=False,nan_words_retained=True,signed_zero_exact=True,infinity_sign_exact=True,
        source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,
        native_executed=False,torch_executed=False,original_capture_records_unchanged=True,
        profile=reports["native"]["profile"],fixture=plan["fixture"],reader_revision="conditional-real-routing-v2",reader_implementation=current_reader,elapsed_seconds=time.monotonic()-start)
    save(args.output/"checked-inputs.json",encode(reader.inputs));save(args.output/"case-comparisons.json",encode(details))
    save(args.output/"wire-verification.json",encode(terminals));save(args.output/"promotion-observations.json",encode({k:sorted(v) for k,v in promotions.items()}))
    save(args.output/"report.json",encode(result));print(json.dumps({k:v for k,v in result.items() if k!="failed_ids"},sort_keys=True),flush=True)
    return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
