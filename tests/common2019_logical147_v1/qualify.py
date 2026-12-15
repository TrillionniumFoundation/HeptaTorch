#!/usr/bin/env python3
"""Run the full original logical qualifier and read every retained wire/Owner byte."""
import argparse,importlib.util,json,lzma,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_original35_v1.binding import Inputs,bind_build,SOURCE,IMAGE,dump,require,sha
from common2019_original76_v1.qualify import wire,frames
from common2019_logical147_v1.verify_migration import verify
from common2019_logical147_v1.original_qualifier import qualify_logical,verify_original_qualifier

def readback(directory,build,expected,inputs):
    source_inverse=verify();original_qualifier=verify_original_qualifier()
    for path in sorted(HERE.iterdir()):
        if path.suffix in (".py",".json"):inputs.bind(path)
    admitted,bodies=bind_build(build,expected,inputs)
    require(len(bodies)==2019 and len(admitted["complete_native_artifacts"]["artifacts"])==117,"entire actual common2019 build")
    report=json.loads(inputs.bind(directory/"report.json"))
    counts=qualify_logical(report,expected,directory,inputs)
    for path,row in report["inputs"].items():
        data=inputs.bind(Path(path),row["sha256"])
        require(len(data)==row["bytes"] and inputs.records[str(Path(path).absolute())]["mode"]==row["mode"],
                "all original wrapper input bytes and modes")
    for channel in ("stdout","stderr"):
        raw=inputs.bind(directory/("runner."+channel),report["runner"][channel+"_sha256"])
        require(len(raw)==report["runner"][channel+"_bytes"],"complete original actual native stream")
    protocol=ROOT/"tests/differentiable_view_native_review/protocol.py"
    raw=inputs.bind(protocol,"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
    inputs.bind(protocol.with_name("owner_client.py"),"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b")
    spec=importlib.util.spec_from_file_location("logical147_unchanged_wire",protocol)
    module=importlib.util.module_from_spec(spec);exec(compile(raw,str(protocol),"exec",dont_inherit=True,optimize=0),module.__dict__)
    native=json.loads(inputs.bind(directory/"native/report.json",report["native_report_sha256"]))
    for path,digest in native["inputs"].items():inputs.bind(Path(path),digest)
    reference=json.loads(inputs.bind(directory/"reference.json",report["reference_sha256"]))
    require(len(reference["rows"])==len(native["rows"])==147,"all original observed case rows")
    folders=[("case-%03d"%i,row) for i,row in enumerate(native["rows"])]
    folders += [("packet-controls",native["packet_controls"])]
    folders += [("allocation-%d"%r["opcode"],r) for r in native["allocation_controls"]]
    require(len(folders)==150 and set(p.parent.parent.name for p in (directory/"native").glob("*/raw/transport.json"))
            ==set(name for name,_ in folders),"exactly all original native session directories")
    aggregate=dict(native_sessions=0,frames=0,response_records=0,frame_refusals=0,partial_backward_responses=0,
                   request_bytes=0,response_bytes=0,owner_journal_entries=0,owner_blobs=0,owner_blob_bytes=0,
                   full_owner_rollback_entries=0,original_checks=0)
    sessions=[]
    for index,(name,expected_row) in enumerate(folders):
        base=directory/"native"/name
        transport=json.loads(inputs.bind(base/"raw/transport.json"))
        observed=json.loads(inputs.bind(base/"observations.json"))
        requests=inputs.bind(base/"raw/requests.frames.bin");responses=inputs.bind(base/"raw/responses.frames.bin")
        actual=wire(requests,responses,transport,module.parse)
        require(observed["exit_code"]==0 and observed["stdout_EOF"] is True and observed["stderr_EOF"] is True
                and observed["frames"]==actual["frames"]==expected_row["frames"]
                and observed["checks"]==expected_row["checks"],"every original observed native session and aggregate")
        if index<147:
            case=json.loads(inputs.bind(base/"report.json"))
            require(case==expected_row and case["status"]=="PASS" and case["name"]==reference["rows"][index]["spec"]["name"],
                    "every original native case ordinal and exact reference name")
        req=frames(requests,b"HTOWNR01");res=frames(responses,b"HTOWNS01")
        frame_ids=[(sha(a),sha(b)) for a,b in zip(req,res)]
        blobs={};blob_bytes=0
        for path in sorted(base.glob("*.owner.xz")):
            compressed=inputs.bind(path)
            decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);data=decoder.decompress(compressed)
            digest=sha(data)
            require(decoder.eof and decoder.unused_data==b"" and path.name==digest+".owner.xz"
                    and digest not in blobs,"complete uniquely named original compressed Owner bytes")
            blobs[digest]=data;blob_bytes+=len(data)
        require(blobs and observed["journal"],"all original logical transactions retain their actual Owner endpoints")
        cursor=0;referenced=set();rollback=0
        for row in observed["journal"]:
            wanted=(row["request_sha256"],row["response_sha256"])
            matches=[i for i in range(cursor,len(frame_ids)) if frame_ids[i]==wanted]
            require(matches,"actual journal request/response appears in the complete ordered raw stream")
            position=matches[0];cursor=position+1
            status,_=module.parse(res[position])
            require(status==row["status"],"actual original journal status")
            before=row["owner_before_sha256"];after=row["owner_after_sha256"]
            require(before in blobs and after in blobs,"both original recorded Owner endpoints are complete")
            referenced.update((before,after))
            if status:
                require(row["complete_owner_rollback"] is True and blobs[before]==blobs[after],
                        "the complete retained Owner bytes are unchanged on every refused transaction")
                rollback+=1
        require(referenced==set(blobs),"no missing or unreferenced original Owner blob")
        aggregate["native_sessions"]+=1
        for key,value in actual.items():aggregate[key]+=value
        aggregate["owner_journal_entries"]+=len(observed["journal"]);aggregate["owner_blobs"]+=len(blobs)
        aggregate["owner_blob_bytes"]+=blob_bytes;aggregate["full_owner_rollback_entries"]+=rollback
        aggregate["original_checks"]+=observed["checks"]
        sessions.append(dict(name=name,**actual,owner_journal_entries=len(observed["journal"]),
                             owner_blobs=len(blobs),owner_blob_bytes=blob_bytes,rollback_entries=rollback))
    require(aggregate["native_sessions"]==counts["native_sessions"]==150
            and aggregate["frames"]==counts["frames"]
            and aggregate["original_checks"]==counts["assertions"],"complete native, frame and original numerical/control check denominator")
    return dict(status="PASS_COMPLETE_ORIGINAL_LOGICAL147_AND_RAW_CUSTODY",
        source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=expected,
        source_inverse=source_inverse,original_qualifier=original_qualifier,
        counts=dict(**counts,**{k:v for k,v in aggregate.items() if k not in counts}),
        sessions=sessions,complete_build_admission=admitted,
        original_live_numeric_Owner_and_resource_predicates_unchanged=True,
        complete_retained_raw_frames_and_Owner_bytes_read=True,independent_full_Owner_semantic_replay=False,
        actual_fresh_Torch_reference=False,original_frozen_reference_used=True,
        full_original35_group_corpus_qualified=False,full_pytorch_rewrite_complete=False)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True);p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();require(not sys.flags.optimize,"all original assertions remain enabled")
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);inputs=Inputs();report={}
    try:report=readback(a.directory.resolve(),a.build_directory.resolve(),a.expected_build_sha256,inputs)
    except BaseException as error:
        report=dict(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    changed=inputs.recheck();report.update(changed_inputs=changed,inputs=inputs.records)
    if changed:report["status"]="FAIL"
    dump(out/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k in ("status","counts","error_type","error","changed_inputs")},sort_keys=True))
    return 0 if report["status"]=="PASS_COMPLETE_ORIGINAL_LOGICAL147_AND_RAW_CUSTODY" else 1
if __name__=="__main__":raise SystemExit(main())
