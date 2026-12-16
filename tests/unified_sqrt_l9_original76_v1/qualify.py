#!/usr/bin/env python3
"""Read the complete original76 result, all wire frames and all retained Owner bytes."""
import argparse
import importlib.util
import json
import lzma
import struct
import sys
import traceback
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(HERE))
from binding import Inputs,bind_build,SOURCE,IMAGE,dump,require,sha
from verify_successor import verify
from observer_binding import verify_executed
from original_qualifier import verify_original_qualifier,qualify_legacy
SUITES=(("view26",26),("scalar32",32),("view14",14),("input4",4))
TOTALS=("assertions","frames","exact_words","full_rng_bytes","rollback_bytes")
PROTOCOL_SHA="7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
CLIENT_SHA="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"

def child(root,name):
    relative=Path(name)
    require(not relative.is_absolute() and ".." not in relative.parts,"only retained relative child paths")
    path=root/relative
    require(path.resolve().is_relative_to(root.resolve()),"child remains in its retained directory")
    return path

def frames(raw,magic):
    at=0;result=[]
    while at<len(raw):
        require(at+16<=len(raw),"complete outer frame header")
        tag,size=struct.unpack_from("<8sQ",raw,at);at+=16
        require(tag==magic and 32<=size<=1<<20 and at+size<=len(raw),"complete bounded original frame")
        result.append(raw[at:at+size]);at+=size
    require(at==len(raw),"no trailing outer frame bytes")
    return result

def wire(request_raw,response_raw,transport,parse):
    requests=frames(request_raw,b"HTOWNR01");responses=frames(response_raw,b"HTOWNS01")
    require(len(requests)==len(responses)==transport["frames"]==len(transport["rows"])>0,
            "every actual request has exactly one complete response")
    require(type(transport["pid"]) is int and transport["pid"]>0 and transport["exit_code"]==0
            and transport["responses_before_stdin_eof"] is True
            and transport["executable_sha256"]==IMAGE,"original actual native transport identity and EOF")
    refusals=partial=records=0
    for index,(request,response,row) in enumerate(zip(requests,responses,transport["rows"]),1):
        tag,count,size,reserved=struct.unpack_from("<8s3Q",request)
        require(tag==b"HTORCH03" and size==len(request) and reserved==0
                and 32+64*count<=len(request),"complete original command table")
        commands=[struct.unpack_from("<8Q",request,32+64*i) for i in range(count)]
        status,actual=parse(response)
        require(row==dict(frame=index,pid=transport["pid"],response_bytes=len(response),stdin_open=True),
                "complete recorded response-before-stdin-EOF order")
        if status:
            refusals+=1
            require(not actual,"the unchanged original parser rejects records on refusal")
        else:
            require(len(actual)==count and [r["opcode"] for r in actual]==[c[0] for c in commands],
                    "every response record matches its original command ordinal")
            records+=len(actual)
            for record in actual:
                if record["opcode"]==58:
                    require(len(record["payload"])==32,"entire recorded partial backward payload")
                    fields=struct.unpack("<4Q",record["payload"])
                    require(fields[0]==record["value"],"original partial backward status consistency")
                    partial+=fields[0]!=0
    return dict(frames=len(requests),response_records=records,frame_refusals=refusals,
                partial_backward_responses=partial,request_bytes=len(request_raw),response_bytes=len(response_raw))

def readback(directory,build,expected,inputs):
    inverse=verify();qualifier=verify_original_qualifier()
    for path in sorted(HERE.iterdir()):
        if path.suffix in (".py",".json"):inputs.bind(path)
    admitted,bodies=bind_build(build,expected,inputs)
    require(len(bodies)==2662 and admitted["complete_build_proof"]["counts"]==dict(native_products=320,native_processes=104,coordinator_processes=4),
            "whole current build and every ancestor remain admitted")
    protocol=ROOT/"tests/differentiable_view_native_review/protocol.py"
    raw=inputs.bind(protocol,PROTOCOL_SHA)
    inputs.bind(protocol.with_name("owner_client.py"),CLIENT_SHA)
    spec=importlib.util.spec_from_file_location("original76_unchanged_protocol",protocol)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(protocol),"exec",dont_inherit=True,optimize=0),module.__dict__)
    report=json.loads(inputs.bind(directory/"report.json"))
    counts=qualify_legacy(report,expected)
    require(report["source_sha256"]==SOURCE and report["native_sha256"]==IMAGE
            and report["functions"]==2662 and report["native_units"]==51
            and report["torch_executed"] is False and report["assertions_or_expectations_modified"] is False,
            "exact current image and original historical-reference scope")
    for path,row in report["inputs"].items():
        data=inputs.bind(Path(path),row["sha256"])
        require(len(data)==row["bytes"],"all original wrapper input bytes retained unchanged")
    intent=json.loads(inputs.bind(ROOT/"continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json",
        "2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8"))
    config=json.loads(intent["source_payloads"]["configuration.json"]["text"])
    require([(r["name"],r["cases"]) for r in config["suites"]]==list(SUITES),"the complete fixed original suite denominator")
    for name,row in intent["source_payloads"].items():
        data=inputs.bind(directory/"frozen"/name,row["sha256"])
        require(data==row["text"].encode() and len(data)==row["size"],"every original frozen reader byte is unchanged")
    source_binding=json.loads(inputs.bind(directory/"source-bindings.json"))
    require(source_binding["all_original_payloads_byte_identical"] is True
            and source_binding["comparison_readers_modified"] is False
            and source_binding["assertions_or_expectations_modified"] is False
            and source_binding["observer_whole_inverse_exact"] is True
            and source_binding["old_pass_transferred"] is False,"whole original frozen-reader inverse")
    observer=inputs.bind(directory/"native_observer_bool700_legacy.py",source_binding["observer_sha256"])
    frozen=intent["source_payloads"]["native_observer_integral_legacy.py"]["text"].encode()
    for old,new in ((b"HTSINT01",b"HTSINT02"),(b"HTOSIN01",b"HTOSIN02")):
        require(frozen.count(old)==1 and new not in frozen,"exact original Owner format identity substitution")
        frozen=frozen.replace(old,new,1)
    require(observer==frozen,"whole observer unchanged outside its two declared format identities")
    require(inputs.bind(directory/"profile/actual-build.json",expected)==inputs.bind(build/"build.json",expected),
            "the complete original build receipt was copied without changing a field")
    observer_binding=verify_executed(directory,inputs)
    totals={k:0 for k in TOTALS}
    totals.update(cases=0,native_sessions=0,response_records=0,frame_refusals=0,
                  partial_backward_responses=0,request_bytes=0,response_bytes=0,
                  owner_records=0,owner_blobs=0,owner_blob_bytes=0,reference_events=0,input_copies=0)
    suites=[]
    for binding,original,(name,number) in zip(report["native_suites"],config["suites"],SUITES):
        current=directory/name
        for channel in ("stdout","stderr"):
            data=inputs.bind(directory/(name+"."+channel),binding[channel+"_sha256"])
            if channel=="stderr":
                require(len(data)==binding["stderr_bytes"]==0,"complete original child stderr is empty")
        data=inputs.bind(current/"report.json",binding["report_sha256"])
        result=json.loads(data)
        require(result["status"]=="PASS" and result["cases"]==result["passed_cases"]==number
                and result["failed_cases"]==0 and result.get("blocked_cases",0)==0
                and result["all_inputs_unchanged"] is True
                and result.get("all_sessions_eof_exit_zero",result.get("all_executed_sessions_eof_exit_zero")) is True,
                "every original child passed with actual terminal sessions")
        require(result["source_sha256"]==SOURCE and result["native_sha256"]==IMAGE
                and result["functions"]==2662 and result["native_units"]==51
                and result["torch_executed_here"] is False,"current native image and immutable reference identity")
        for kind,basename in (("reference","actual.json"),("probe","probe.py")):
            refraw=inputs.bind(directory/"reference"/name/basename,original[kind]["sha256"])
            require(len(refraw)==original[kind]["bytes"],"full original reference or probe")
            if kind=="reference":reference=json.loads(refraw)
        require(len(reference["rows"])==number and reference["cases"]==number,"all original reference rows")
        custody=json.loads(inputs.bind(current/"input-custody.json"))
        require(set(custody)==set(result["inputs_sha256"]),"every executed child input has a retained copy")
        for path,row in custody.items():
            copied=inputs.bind(child(current,row["copy"]),row["sha256"])
            require(len(copied)==row["bytes"] and row["sha256"]==result["inputs_sha256"][path],
                    "entire original child input copy")
        totals["input_copies"]+=len(custody)
        rows=result["rows"]
        require(len(rows)==number and [r["index"] for r in rows]==list(range(number)),
                "all original case ordinals without omissions")
        aggregate={k:0 for k in TOTALS};cases=[]
        for row,expected_row in zip(rows,reference["rows"]):
            index=row["index"];case_dir=current/("case-%02d"%index)
            case=json.loads(inputs.bind(case_dir/"report.json"))
            require(case["index"]==expected_row["index"]==index and case["name"]==expected_row["name"]==row["name"]
                    and case["status"]=="PASS" and case["exit_code"]==0
                    and case["error"] is None and case["mismatches"]==[],
                    "the complete original case passes under its exact reference identity")
            require(all(case[k]==v for k,v in row.items()),"whole original case summary matches its retained report")
            require(case["reference_event_count"]==len(expected_row["events"])==len(case["operations"]),
                    "every original reference event was executed")
            transport=json.loads(inputs.bind(case_dir/"raw/transport.json"))
            measured=wire(inputs.bind(case_dir/"raw/requests.frames.bin"),
                          inputs.bind(case_dir/"raw/responses.frames.bin"),transport,module.parse)
            require(measured["frames"]==case["frames"],"raw frame count equals the original live case count")
            blobs=case["owner_blobs"];records=case["owner_records"]
            require(blobs and records,"complete retained Owner snapshots")
            referenced=set();owner_bytes=0
            for digest,blob in blobs.items():
                require(blob["sha256"]==digest,"Owner blob identity")
                compressed=inputs.bind(child(case_dir,blob["path"]),blob["compressed_sha256"])
                require(len(compressed)==blob["compressed_bytes"],"entire compressed Owner bytes")
                decompressor=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                owner=decompressor.decompress(compressed)
                require(decompressor.eof and decompressor.unused_data==b"" and sha(owner)==digest
                        and len(owner)==blob["bytes"],"every byte of every decompressed Owner snapshot")
                owner_bytes+=len(owner)
            previous=0
            for record in records:
                require(type(record["frame"]) is int and previous<=record["frame"]<=case["frames"]
                        and record["sha256"] in blobs and record["length"]==blobs[record["sha256"]]["bytes"]
                        and (record["pointer"]==0)==(record["length"]==0),"ordered complete Owner snapshot identities")
                previous=record["frame"];referenced.add(record["sha256"])
            require(referenced==set(blobs),"no missing or unreferenced retained Owner snapshot")
            for snapshot in case["snapshots"]:
                require(snapshot["owner_sha256"] in blobs and any(
                    r["sha256"]==snapshot["owner_sha256"] and r["frame"]==snapshot["frame"] for r in records),
                    "every original numerical snapshot binds its raw Owner bytes at its actual frame")
            for key in TOTALS:
                require(type(case[key]) is int and case[key]>=0,"original nonnegative case counters")
                aggregate[key]+=case[key]
            for key in measured:
                if key!="frames":totals[key]+=measured[key]
            totals["owner_records"]+=len(records);totals["owner_blobs"]+=len(blobs)
            totals["owner_blob_bytes"]+=owner_bytes;totals["reference_events"]+=case["reference_event_count"]
            totals["native_sessions"]+=1;totals["cases"]+=1
            cases.append(dict(index=index,name=case["name"],**measured,owner_records=len(records),
                              owner_blobs=len(blobs),owner_blob_bytes=owner_bytes))
        for key in TOTALS:
            require(aggregate[key]==result[key]==binding[key],"all retained case counters equal the child aggregate")
            totals[key]+=aggregate[key]
        suites.append(dict(name=name,cases=number,counts=aggregate,case_readbacks=cases,
                           original_reference_sha256=original["reference"]["sha256"],
                           original_probe_sha256=original["probe"]["sha256"]))
    for key in TOTALS:require(totals[key]==report[key],"all complete child aggregates equal the original wrapper")
    require(totals["cases"]==totals["native_sessions"]==counts["cases"]==76
            and counts["frames"]==totals["frames"] and counts["assertions"]==totals["assertions"],
            "full original76 numerical execution and raw-custody denominator")
    return dict(status="PASS_COMPLETE_ORIGINAL76_EXPLICIT_GRADFN_RESULT_AND_RAW_CUSTODY",source_inverse=inverse,
        original_qualifier=qualifier,executed_observer_binding=observer_binding,source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=expected,
        counts=totals,suites=suites,complete_build_admission=admitted,
        original_numeric_and_Owner_predicates_executed_unchanged=True,
        full_raw_frame_parser_executed=True,all_retained_Owner_bytes_read=True,
        independent_full_Owner_semantic_replay=False,live_reference_executed_here=False,
        original_historical_references_byte_identical=True,full_original35_group_corpus_qualified=False,
        full_pytorch_rewrite_complete=False)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv);require(not sys.flags.optimize,"all original assertions remain enabled")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs();report={}
    try:report=readback(a.directory.resolve(),a.build_directory.resolve(),a.expected_build_sha256,inputs)
    except BaseException as error:
        report=dict(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    changed=inputs.recheck();report.update(changed_inputs=changed,inputs=inputs.records)
    if changed:report["status"]="FAIL"
    dump(output/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k in ("status","counts","error_type","error","changed_inputs")},sort_keys=True))
    return 0 if report["status"]=="PASS_COMPLETE_ORIGINAL76_EXPLICIT_GRADFN_RESULT_AND_RAW_CUSTODY" else 1
if __name__=="__main__":raise SystemExit(main())
