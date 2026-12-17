"""Read the actual durable h terminal and all stream bytes; never synthesize a process receipt."""
import json
from pathlib import Path

def need(value, message):
    if not value:
        raise ValueError(message)

def decoded(raw):
    value=json.loads(raw)
    need(value.get("isError") is False, "successful original h tool response")
    texts=[item["text"] for item in value["content"] if item["type"]=="text"]
    need(len(texts)==1, "one complete original JSON response")
    result=json.loads(texts[0])
    if value.get("structuredContent") is not None:
        need(value["structuredContent"]==result, "both original h response representations agree")
    need(result.get("audit_recorded") is True, "original audited h response")
    return result

def read(S, inputs, directory, suite_root, suite):
    directory=Path(directory)
    names={"launch.json","terminal.json","stream-pages.json","stdout.bin","stderr.bin"}
    need({p.name for p in directory.iterdir()}==names, "complete five-file durable h authority census")
    bodies={name:inputs.bind(directory/name) for name in sorted(names)}
    launch=decoded(bodies["launch.json"]);terminal=decoded(bodies["terminal.json"])
    pages=json.loads(bodies["stream-pages.json"])
    need(isinstance(pages,list) and pages, "all complete original stream responses")
    job=launch["job"]
    need(launch["launch"]["ok"] is True and job["launch_state"]=="launched"
         and job["launch_error"] is None and job["host"]=="desktop"
         and job["execution_mode"]=="operator" and job["env_keys"]==[]
         and job["executable"]=="/usr/bin/python3" and job["cwd"]=="/data",
         "the real unmodified desktop source launch")
    need(job["idempotency_key"]=="heptatorch-r3-desktop59-object-v5-original-full-pipeline-v1"
         and terminal["job_id"]==job["id"] and terminal["state"]=="succeeded"
         and terminal["exit_code"]==0 and terminal["automatic_retry"] is False
         and terminal["cancelled"] is False and terminal["timed_out"] is False
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["terminal_publication_confirmed"] is True
         and terminal["terminal_publication_protocol"]==1
         and terminal["at_unix_ms"]>=job["created_unix_ms"],
         "actual authoritative successful terminal, not a new fabricated supervisor receipt")
    whole={"stdout":bytearray(),"stderr":bytearray()}
    final={}
    for encoded in pages:
        page=decoded(json.dumps(encoded).encode())
        need(page["job_id"]==job["id"], "all stream pages belong to the same actual job")
        for name in whole:
            row=page[name];raw=bytes.fromhex(row["bytes_hex"])
            need(row["offset"]==len(whole[name]) and row["next_offset"]==row["offset"]+len(raw)
                 and row["size"]>=row["next_offset"] and row["text"].encode()==raw,
                 "complete sequential exact original h stream bytes")
            whole[name].extend(raw);final[name]=row
    for name, raw in whole.items():
        counts=terminal["log_bytes"][name]
        need(bytes(raw)==bodies[name+".bin"] and final[name]["eof"] is True
             and final[name]["size"]==final[name]["next_offset"]==len(raw)
             and counts["seen"]==counts["stored"]==len(raw)
             and terminal["log_synced"][name] is True
             and terminal["log_truncated"][name] is False
             and terminal["log_errors"][name] is None,
             "all actual terminal stream bytes, without truncation or invented EOF")
    need(not whole["stderr"], "successful desktop transport has its actual empty stderr")
    argv=[job["executable"],*job["args"]]
    need(argv==suite["actual_process"]["argv"] and argv[:4]==["/usr/bin/python3","-I","-S","-B"],
         "actual source sys.orig_argv and original h launch agree entirely")
    actual=suite["actual_process"]
    prefix="desktop-object-pid-%d-time-" % actual["pid"]
    need(isinstance(actual["pid"],int) and actual["pid"]>0
         and actual["execution_id"].startswith(prefix)
         and actual["execution_id"][len(prefix):].isdigit()
         and int(actual["execution_id"][len(prefix):])>0,
         "original source records its real os.getpid and execution identity")
    expected_tail=["--output",str(suite_root),"--source-manifest-sha256",
                   "6cf4080980071baf8a6fdd0f578cf49b1482b808fd35d1ab940551e8e68aaef1"]
    need(len(argv)==11 and argv[5]=="--previous" and argv[7:]==expected_tail,
         "whole actual source argument shape and fixed complete source index")
    last=bytes(whole["stdout"]).decode().splitlines()[-1]
    need(json.loads(last)=={key:suite[key] for key in ("status","original131_qualified","GitHub_CI_execution")},
         "last actual stdout report joins the same complete suite")
    return dict(argv=argv, authority=dict(kind="original_durable_h_authority",
        actual_job_id=job["id"],actual_source_pid=actual["pid"],
        PID_source="actual_frozen_source_os_getpid",whole_terminal=terminal,
        original_response_and_stream_inputs={name:S.pin(body) for name,body in bodies.items()},
        actual_complete_sys_orig_argv=argv,supervisor36_receipt_synthesized=False,
        unknown_job_restarted=False))
