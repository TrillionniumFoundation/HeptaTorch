#!/usr/bin/env python3
"""Fresh2154 Live32 replay against whole recorded Torch-compared2019 captures."""
import argparse,gzip,hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import archive
import readers

DUAL_BINDING="tests/dual_autograd_v1/binding.py"
DUAL_BINDING_SHA="627a5006947bf5c9490d86398bba3d3027a69b78677d8b91fd5ba845c626a073"
INPUTS_READER="tests/typed_chain2077_recovery_v1/archive_reference.py"
INPUTS_READER_SHA="bcdbc2289390eaf6a2aec7aa037149b74e3d3e3df14a2355c722df601ff210e1"
TRANSPORT="tools/ci/typed_view_chain218_2077_add_v1/native/support/wire/owner_client.py"
TRANSPORT_SHA="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"


def dump(path,value):
    with Path(path).open("x")as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")


def write(path,raw):
    with Path(path).open("xb")as stream:stream.write(raw)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def normalized(value):
    return json.loads(json.dumps(value,allow_nan=False))


def current_inputs():
    path=ROOT/INPUTS_READER
    raw=archive.stable_read(path,dict(sha256=INPUTS_READER_SHA))
    module=archive.load(path,raw,"legacy_live32_complete_input_reader")
    inputs=module.WholeInputs()
    inputs.read(path,dict(sha256=INPUTS_READER_SHA))
    for name in ("run.py","readers.py","archive.py"):inputs.read(HERE/name)
    path=ROOT/DUAL_BINDING
    raw=inputs.read(path,dict(sha256=DUAL_BINDING_SHA))
    binding=archive.load(path,raw,"legacy_live32_fixed_dual2154_binding")
    return inputs,binding


def bind_current(inputs,binding,build):
    proof,inverse,binary=binding.bind_build(ROOT,build,"dual2154",inputs)
    candidate=inputs.json(build.parent/"candidate.json")
    archive.need(candidate["status"]=="PASS_NATIVE_BUILD_ONLY" and candidate["functions"]==2154
        and candidate["source_sha256"]==proof["source_sha256"] and candidate["native_sha256"]==proof["native_sha256"]
        and candidate["units"]==39 and candidate["objects_reused"] is False,"complete fresh2154 build receipt")
    inputs.read(build/"build.json",candidate["actual_build"])
    inputs.read(build.parent/"composed/source-admission.json",candidate["source_admission"])
    inputs.read(build.parent/"donor/report.json",candidate["donor_reconstruction"])
    for path,pin in candidate["inputs"].items():inputs.read(path,pin)
    native=inputs.json(build/"build.json")
    for path,pin in native["inputs"].items():inputs.read(path,pin)
    for source in ("composed/source-admission.json","donor/report.json"):
        for path,pin in inputs.json(build.parent/source)["inputs"].items():inputs.read(path,pin)
    return proof,inverse,binary,candidate


def history_population(history):
    actual={str(p.relative_to(history.root))for p in history.root.rglob("*")if p.is_file()}
    archive.need(actual==set(history.rows),"complete exact historical file population")
    return history.recheck()


def old_observation(history,historical_inputs,readback,owner,frame,label):
    directory=history.root/archive.ORIGINAL
    observation=frame["owner_"+label]
    readback.owner_observation(directory,frame["directory"],label,observation,owner,historical_inputs)
    raw=gzip.decompress(history.read(archive.ORIGINAL+"/"+observation["raw"]["path"]))
    encoded=gzip.decompress(history.read(archive.ORIGINAL+"/"+observation["decoded"]["path"]))
    return raw,json.loads(encoded),observation


def current_observation(session,owner,frame_dir,label,old_raw,old_decoded,old_fact):
    state=session.owner()
    raw=state["bytes"]
    raw_path=frame_dir/(label+".owner.bin.gz")
    write(raw_path,gzip.compress(raw,compresslevel=6,mtime=0))
    fact=dict(label=label,error=None,passed=False,
        raw=dict(path=raw_path.name,pointer=state["pointer"],**archive.identity(raw)),
        historical_raw=old_fact["raw"],raw_memory_captured_before_decode=True)
    if raw!=old_raw:
        different=[i for i,(a,b)in enumerate(zip(old_raw,raw))if a!=b]
        dump(frame_dir/(label+".owner-difference.json"),dict(
            expected=archive.identity(old_raw),actual=archive.identity(raw),
            common_length_differing_bytes=len(different),first_differing_offsets=different[:64],
            first_differing_words=[dict(offset=i,old=struct.unpack_from("<Q",old_raw,i)[0],
                new=struct.unpack_from("<Q",raw,i)[0])for i in sorted({j//8*8 for j in different[:64]})
                if i+8<=min(len(raw),len(old_raw))],comparison_relaxed=False))
    try:
        decoded=owner.decode_owner(raw,state["pointer"])
        checked=normalized(owner.verify_snapshot(decoded))
        encoded=owner.canonical(decoded)
        decoded_path=frame_dir/(label+".owner.json.gz")
        write(decoded_path,gzip.compress(encoded,compresslevel=6,mtime=0))
        fact.update(decoded=dict(path=decoded_path.name,**archive.identity(encoded)),verification=checked)
        archive.need(raw==old_raw,"entire current relative-offset Owner differs from historical golden: "+label)
        archive.need(checked==old_fact["verification"] and checked["all_original_84Q_predicates_retained"] is True,
                     "complete current84Q/eight-table predicates and historical structural result")
        envelope=("profile","source_sha256","native_sha256","pointer")
        archive.need({k:v for k,v in decoded.items()if k not in envelope}==
                     {k:v for k,v in old_decoded.items()if k not in envelope},
                     "every decoded state field identical except explicit actual image/pointer envelope")
        archive.need(decoded["profile"]==owner.PROFILE and decoded["source_sha256"]==owner.SOURCE
            and decoded["native_sha256"]==owner.IMAGE and decoded["pointer"]==state["pointer"],
            "new observation explicitly bound to actual native image and child pointer")
        fact.update(passed=True,complete_raw_byte_identity=True,
                    decoded_state_equal_except_explicit_image_pointer_envelope=True)
    except BaseException as error:
        fact.update(error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        dump(frame_dir/(label+".owner-observation.json"),fact)
    return fact


def cleanup(session):
    """Stop only a failed child created by this runner; preserve every capture."""
    if session is None:return None
    fact=dict(pid=session.pid,forced=False,error=None)
    try:
        session.close_input()
        if session.poll() is None:
            fact["forced"]=True
            os.kill(session.pid,signal.SIGTERM)
            until=time.monotonic()+5
            while session.poll() is None and time.monotonic()<until:time.sleep(.001)
            if session.poll() is None:
                os.kill(session.pid,signal.SIGKILL)
                _,status=os.waitpid(session.pid,0);session.exit_code=os.waitstatus_to_exitcode(status)
        fact["exit_code"]=session.exit_code
        for field in ("input","output","stderr","marker","ack","read_control"):
            fd=getattr(session,field,None)
            if fd is not None:
                os.close(fd);setattr(session,field,None)
        for name in ("requests","responses"):
            stream=getattr(session,name,None)
            if stream is not None and not stream.closed:stream.close()
    except BaseException as error:
        fact["error"]=dict(type=type(error).__name__,message=str(error))
    return fact


def replay_child(index,old_child,history,historical_inputs,readback,old_owner,current_owner,
                 transport,binary,proof,output):
    name=old_child["case"]
    relative="native/"+f"{index:02d}-"+name
    archive.need(old_child["directory"]==relative and json.loads(history.read(
        archive.ORIGINAL+"/"+relative+"/transport.json"))==old_child,"whole original child transport")
    child_dir=output/relative;child_dir.mkdir(parents=True,exist_ok=False)
    result=dict(index=index,case=name,directory=relative,pid=None,started=False,frames=[],
        fresh_native_execution=True,fresh_Torch_execution=False,error=None,cleanup=None,
        historical_request_stream_sha256=old_child["request_stream_sha256"],
        historical_response_stream_sha256=old_child["response_stream_sha256"])
    request_hash,response_hash=hashlib.sha256(),hashlib.sha256()
    session=None
    try:
        session=transport.OwnerSession(binary,directory=child_dir/"wire",address_limit=1536*(1<<20))
        session.control_base()
        actual_executable=Path(f"/proc/{session.pid}/exe").read_bytes()
        archive.need(archive.identity(actual_executable)==proof["artifacts"]["heptatorch"],
            "actual own child executable whole-file identity")
        result.update(started=True,pid=session.pid,proc_exe=archive.identity(actual_executable))
        stream_offset=0
        for ordinal,old_frame in enumerate(old_child["frames"]):
            frame_relative=relative+f"/frame-{ordinal:05d}"
            origin=archive.ORIGINAL+"/"+frame_relative
            archive.need(old_frame["index"]==ordinal and old_frame["directory"]==frame_relative
                and old_frame["original_assertions_passed"] is True and old_frame["early_stdout_EOF"] is False
                and old_frame["error"] is None and json.loads(history.read(origin+"/transport.json"))==old_frame,
                "complete original ordered frame and assertions")
            request=history.read(origin+"/request.bin",dict(sha256=old_frame["request_sha256"]))
            golden=history.read(origin+"/response.bin",dict(sha256=old_frame["response_sha256"]))
            archive.need(len(request)==old_frame["request_bytes"] and len(golden)==old_frame["response_bytes"]
                and history.read(origin+"/attempted-request.bin")==request,"exact complete original byte streams")
            readback.read_frame(request,golden,old_frame)
            frame_dir=output/frame_relative;frame_dir.mkdir(exist_ok=False)
            fact=dict(index=ordinal,directory=frame_relative,error=None,passed=False,
                expected_transport_status=old_frame["expected_transport_status"],
                returned_records_override=old_frame["returned_records_override"],
                command_count=old_frame["command_count"],request=archive.identity(request),
                historical_response=archive.identity(golden))
            result["frames"].append(fact)
            try:
                old_raw,old_decoded,old_fact=old_observation(history,historical_inputs,readback,old_owner,old_frame,"before")
                fact["owner_before"]=current_observation(session,current_owner,frame_dir,"before",old_raw,old_decoded,old_fact)
                write(frame_dir/"attempted-request.bin",request)
                session.send(request)
                write(frame_dir/"request.bin",request)
                body=session.receive()
                with (child_dir/"wire/responses.frames.bin").open("rb")as stream:
                    stream.seek(stream_offset);actual=stream.read()
                archive.need(len(actual)==16+len(body) and actual[16:]==body,
                    "actual flushed transport bytes are retained; no synthesized response header")
                stream_offset+=len(actual)
                write(frame_dir/"response.bin",actual)
                fact["response"]=archive.identity(actual)
                old_raw,old_decoded,old_fact=old_observation(history,historical_inputs,readback,old_owner,old_frame,"after")
                fact["owner_after"]=current_observation(session,current_owner,frame_dir,"after",old_raw,old_decoded,old_fact)
                archive.need(actual==golden,"entire fresh native response differs from historical Torch-compared golden")
                readback.read_frame(request,actual,old_frame)
                request_hash.update(request);response_hash.update(actual)
                fact.update(passed=True,entire_response_byte_identical=True,
                    original_complete_frame_parser_passed=True,request_or_response_translation=False,
                    original_historical_owner_checks_repeated=2,current_full_owner_checks=2)
            except BaseException as error:
                fact["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                raise
            finally:dump(frame_dir/"transport.json",fact)
        archive.need(len(result["frames"])==old_child["frames_completed"]==session.frames,
            "every original child frame completed")
        for stream,hasher in (("requests",request_hash),("responses",response_hash)):
            raw=archive.stable_read(child_dir/"wire"/(stream+".frames.bin"))
            historical=old_child[("request"if stream=="requests"else"response")+"_stream_sha256"]
            archive.need(archive.identity(raw)["sha256"]==hasher.hexdigest()==historical,
                "whole actual continuous child stream identical to original")
        close=old_child["communications"][0]
        for stream in ("stdout","stderr"):
            raw=history.read(archive.ORIGINAL+"/"+relative+"/close-00."+stream,
                dict(sha256=close[stream+"_sha256"]))
            archive.need(len(raw)==close[stream+"_bytes"]==0,"complete historical normal-close stream")
        session.finish()
        result.update(frames_completed=len(result["frames"]),
            request_stream_sha256=request_hash.hexdigest(),response_stream_sha256=response_hash.hexdigest(),
            normal_close=dict(exit_code=session.exit_code,stdout_EOF=True,stderr_EOF=True,
                trailing_stdout_bytes=0,stderr_bytes=0,original_transport_finish_unchanged=True),
            all_frames_passed=True,forced_cleanup=False)
    except BaseException as error:
        result["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        result["cleanup"]=cleanup(session)
        raise
    finally:dump(child_dir/"transport.json",result)
    return result


def capture_manifest(output):
    rows={}
    for path in sorted((output/"native").rglob("*")):
        if path.is_file():rows[str(path.relative_to(output))]=archive.identity(archive.stable_read(path))
    for relative,pin in rows.items():archive.stable_read(output/relative,pin)
    archive.need(set(rows)=={str(p.relative_to(output))for p in(output/"native").rglob("*")if p.is_file()},
        "entire current capture population remains unchanged")
    return dict(schema="heptatorch.live32.successor-complete-capture-manifest.v1",files=rows,
        total_files=len(rows),total_bytes=sum(pin["bytes"]for pin in rows.values()),
        every_capture_read_and_rechecked=True,complete_native_subtree=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--historical",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    archive.need(sys.flags.isolated and sys.flags.dont_write_bytecode,"run using python -I -B")
    build=args.build.resolve(strict=True);output=args.output.resolve()
    archive.need(not output.exists(),"new exclusive execution capture directory")
    output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(1536*(1<<20),1536*(1<<20)))
    report=dict(schema="heptatorch.live32.successor2154-complete-historical-replay.v1",status="FAIL",
        error=None,children=[],fresh_native_execution=False,fresh_Torch_execution=False,
        Torch_executed=False,historical_Torch_compared_golden=True,
        historical_native_qualification_transferred=False,request_or_response_translation=False,
        full_private_allocation_transition_ledger_claimed=False,full_pytorch_rewrite_complete=False)
    started=time.monotonic()
    try:
        inputs,binding=current_inputs()
        proof,inverse,binary,candidate=bind_current(inputs,binding,build)
        report.update(build=proof,build_reader_inverse=inverse,
            source_sha256=proof["source_sha256"],native_sha256=proof["native_sha256"])
        transport_raw=inputs.read(ROOT/TRANSPORT,dict(sha256=TRANSPORT_SHA))
        transport=archive.load(ROOT/TRANSPORT,transport_raw,"legacy_live32_original_owner_transport")
        report["transport_source"]=archive.identity(transport_raw)
        history=archive.History(ROOT,args.historical.resolve(strict=True))
        report["complete_historical_input_before"]=history_population(history)
        original_raw=history.read(archive.ORIGINAL+"/report.json")
        old=json.loads(original_raw)
        archive.need(old["schema"]=="heptatorch.current701-original-live32.v1"
            and old["status"]=="PASS_CURRENT701_ORIGINAL_LIVE32" and old["error"] is None
            and old["source_sha256"]==archive.HISTORICAL_SOURCE and old["native_sha256"]==archive.HISTORICAL_IMAGE
            and old["expected_cases"]==old["cases"]==old["native_children"]==32
            and old["frames"]==2132 and old["exact_binary32_words"]==17455
            and old["serialized_state_bytes"]==1137600 and old["Torch_executed"] is True,
            "complete fixed historical Torch-compared execution report")
        report["historical_report"]=archive.identity(original_raw)
        runner,census=readers.load_historical_runner(history,old)
        report["historical_census_reader"]=census
        old_owner,current_owner,owner_proof=readers.derive_owner(history,old,output,proof["source_sha256"],proof["native_sha256"])
        inputs.read(output/"executed-owner2154.py",owner_proof["current"])
        report["owner_source_inverse"]=owner_proof
        report["current_owner_profile"]=current_owner.pin_profile(binary,build/"runtime.hepta")
        archive.need(old["owner_profile"]==dict(name=old_owner.PROFILE,source_sha256=old_owner.SOURCE,
            native_sha256=old_owner.IMAGE,state="HTSINT02",backing="HTOSIN02",descriptor_bytes=672),
            "historical owner metadata binding is explicit; old external binary is not read")
        readback,readback_proof=readers.load_readback(ROOT,inputs,runner)
        report["readback_source_inverse"]=readback_proof
        historical_inputs=readers.HistoricalInputs(history)
        report["historical_oracle_provenance"]=old["oracle_provenance"]
        report["case_plan"]=runner.PLAN
        for index,child in enumerate(old["native_children_actual"]):
            result=replay_child(index,child,history,historical_inputs,readback,old_owner,current_owner,
                transport,binary,proof,output)
            report["children"].append(result)
            print(json.dumps(dict(completed_children=index+1,case=child["case"],
                completed_frames=sum(c["frames_completed"]for c in report["children"]),status="PASS")),flush=True)
        children=report["children"];frames=[f for c in children for f in c["frames"]]
        partial=[dict(case=c["case"],frame=f["index"],records=f["returned_records_override"])
            for c in children for f in c["frames"]if f["returned_records_override"] is not None]
        refused=[dict(case=c["case"],frame=f["index"],status=f["expected_transport_status"])
            for c in children for f in c["frames"]if f["expected_transport_status"]]
        archive.need(len(children)==len({c["pid"]for c in children})==32 and len(frames)==2132
            and all(f["passed"] is True for f in frames) and len(partial)==4
            and [p["case"]for p in partial]==runner.PLAN[22:26] and all(p["records"]==2 for p in partial)
            and len(refused)==1 and refused[0]["case"]=="invalid-ordered-interval" and refused[0]["status"]==7,
            "all32 actual distinct children and2132 frames, four partial backward prefixes, one uniform refusal")
        counts=dict(native_children=32,frames=2132,historical_full_owner_checks=4264,current_full_owner_checks=4264,
            exact_binary32_words_in_reproduced_historical_golden=17455,
            serialized_state_bytes_in_reproduced_historical_golden=1137600,
            absolute_version_comparisons_in_reproduced_historical_golden=238,
            gradient_presence_comparisons_in_reproduced_historical_golden=166,
            entire_relative_offset_owner_bytes_equal=sum(f["owner_"+label]["raw"]["bytes"]for f in frames for label in("before","after")),
            original_partial_backward_prefixes=4,original_uniform_refusals=1)
        report.update(counts=counts,partial_backward_prefixes=partial,uniform_refusals=refused,
            fresh_native_execution=True,complete_original_request_response_streams_reproduced=True,
            all_original_frame_parser_predicates_retained=True,
            all_original84Q_and_eight_table_predicates_retained=True,
            all_current_relative_offset_owner_raw_bytes_identical_to_historical=True,
            old_absolute_build_and_Torch_binary_inputs_rechecked=False)
        after,inverse_after,_,_=bind_current(inputs,binding,build)
        archive.need(after==proof and inverse_after==inverse,"entire123 current build artifacts and complete tools unchanged")
        report["complete_historical_input_after"]=history_population(history)
        archive.need(report["complete_historical_input_after"]==report["complete_historical_input_before"],
            "all21806 historical members and archive/sidecar pins unchanged")
        manifest=capture_manifest(output)
        dump(output/"capture-manifest.json",manifest)
        report["capture_manifest"]=dict(path="capture-manifest.json",**archive.identity(archive.stable_read(output/"capture-manifest.json")),
            total_files=manifest["total_files"],total_bytes=manifest["total_bytes"])
        report["complete_current_inputs"]=inputs.recheck()
        report["status"]="PASS_FRESH_NATIVE2154_FULL_LIVE32_HISTORICAL_GOLDEN"
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        print(report["error"]["traceback"],file=sys.stderr,flush=True)
    finally:
        report["duration_seconds"]=round(time.monotonic()-started,6)
        dump(output/"report.json",report)
    print(json.dumps(dict(status=report["status"],counts=report.get("counts"),output=str(output))),flush=True)
    return 0 if report["error"] is None else 1


if __name__=="__main__":raise SystemExit(main())
