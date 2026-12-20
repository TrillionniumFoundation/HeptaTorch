"""Exact public scalar97 words and complete saved public transport; no process entry."""
import hashlib
import struct

SOURCE={"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
REQUEST_BYTES=112
RESPONSE_BYTES=80
CASE_COUNT=97
TRANSPORT_KEYS={"pid","exit_code","stdin_closed_normally","stdout_EOF","stderr_EOF","stderr",
    "stdout_after_final_response","frames","native","requests","responses",
    "only_public_protocol_used","process_memory_accessed"}

def need(ok,reason):
    if not ok:raise ValueError(reason)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def word(value):
    return type(value) is int and 0<=value<(1<<32)

def branch(value):
    magnitude=value&0x7fffffff
    if magnitude>0x7f800000:return "nan"
    return "negative" if value&0x80000000 and magnitude else "nonnegative"

def fixtures(value):
    need(type(value) is dict and value["schema"]=="heptatorch.exp.production-scalar-word-fixture.v1"
         and value["source"]==SOURCE,"exact scalar fixture schema and current source")
    need(type(value["cases"]) is list and len(value["cases"])==value["case_count"]==97
         and value["exp_cases"]==70 and value["sigmoid_cases"]==27,"all97 fixed scalar cases")
    need(value["current_native_qualification"] is False and value["actual_native"] is False
         and value["actual_Torch"] is False and value["overall"]=="HOLD",
         "frozen expected words remain non-native source evidence")
    names=set();branches={"negative":0,"nonnegative":0,"nan":0}
    for index,row in enumerate(value["cases"]):
        op=9 if index<70 else 11
        need(type(row) is dict and row["index"]==index and type(row["index"]) is int,
             "complete scalar case order")
        need(row["wire_opcode"]==14 and row["scalar_operation"]==op
             and word(row["input_word"]) and word(row["expected_word"])
             and type(row["right_word"]) is int and row["right_word"]==0,
             "exact unsigned binary32 words and public scalar operation")
        label="exp" if op==9 else "sigmoid"
        need(row["input_hex"]==format(row["input_word"],"08x")
             and row["name"]=="wire14/"+label+"/"+row["input_hex"]
             and row["name"] not in names,"unique word-preserving scalar fixture")
        names.add(row["name"])
        need(row["actual_native"] is False and row["actual_Torch"] is False,
             "source expected word does not impersonate native or Torch observation")
        if op==11:
            selected=branch(row["input_word"])
            need(row["source_branch"]==selected,"complete sigmoid source branch")
            branches[selected]+=1
        else:need(row["source_branch"]=="scalar/b19 -> expf","direct public exp source site")
    need(branches==value["sigmoid_source_branches"]=={"negative":11,"nonnegative":13,"nan":3},
         "both exp-call branches plus separate canonical-NaN controls")
    return value["cases"]

def command(case):
    need(word(case["input_word"]) and case["scalar_operation"] in (9,11)
         and case["wire_opcode"]==14 and case["right_word"]==0,"fixed scalar command")
    return (14,case["scalar_operation"],case["input_word"],0)

def record(case,response,frame):
    need(type(response) is dict and set(response)=={"opcode","value","payload"}
         and type(response["opcode"]) is int and response["opcode"]==14
         and word(response["value"]) and response["payload"]==b"",
         "whole successful public scalar response, zero extra payload and upper word bits")
    need(response["value"]==case["expected_word"],"exact scalar expected word: "+case["name"])
    return {"index":case["index"],"name":case["name"],"frame":frame,
        "command":list(command(case)),"source_model_case":case,
        "actual_word":response["value"],"actual_hex":format(response["value"],"08x"),
        "source_determined_branch":case["source_branch"],
        "branch_instrumentation_performed":False,"scalar_word_equal":True}

def frame_at(raw,at,magic,minimum,maximum):
    need(type(raw) is bytes and at+16<=len(raw),"complete saved Owner frame header")
    actual,size=struct.unpack_from("<8sQ",raw,at)
    need(actual==magic and minimum<=size<=maximum and at+16+size<=len(raw),
         "complete exact saved Owner frame extent")
    return raw[at:at+16+size],raw[at+16:at+16+size],at+16+size

def replay(W,fixture,requests,responses,ledger,terminal,stderr,extra,native):
    cases=fixtures(fixture)
    need(type(ledger) is list and len(ledger)==97
         and type(terminal) is dict and set(terminal)==TRANSPORT_KEYS,
         "entire original frame ledger and original transport fields")
    need(type(terminal["pid"]) is int and terminal["pid"]>0
         and type(terminal["exit_code"]) is int and terminal["exit_code"]==0
         and terminal["stdin_closed_normally"] is True and terminal["stdout_EOF"] is True
         and terminal["stderr_EOF"] is True and terminal["only_public_protocol_used"] is True
         and terminal["process_memory_accessed"] is False,
         "one normal public process, original clean exit and both complete EOFs")
    need(type(stderr) is bytes and type(extra) is bytes and stderr==extra==b""
         and terminal["stderr"]==identity(stderr)
         and terminal["stdout_after_final_response"]==identity(extra),
         "complete original stderr and trailing stdout, including empty bytes")
    need(type(terminal["frames"]) is int and terminal["frames"]==97 and terminal["native"]==native
         and terminal["requests"]==identity(requests) and terminal["responses"]==identity(responses)
         and len(requests)==97*REQUEST_BYTES and len(responses)==97*RESPONSE_BYTES,
         "full current image and both complete saved byte streams")
    at=bt=0;rows=[]
    for index,case in enumerate(cases):
        request,body,at=frame_at(requests,at,b"HTOWNR01",96,96)
        response,reply,bt=frame_at(responses,bt,b"HTOWNS01",64,64)
        need(body==W.packet([command(case)]),"entire saved public request and exact word order")
        entry=ledger[index]
        need(type(entry) is dict and set(entry)=={"frame","pid","opcodes","request","response"}
             and type(entry["frame"]) is int and entry["frame"]==index+1
             and type(entry["pid"]) is int and entry["pid"]==terminal["pid"]
             and entry["opcodes"]==[14] and entry["request"]==identity(request)
             and entry["response"]==identity(response),"all original ledger fields and complete frame bytes")
        decoded=W.parse(reply)
        need(type(decoded) is list and len(decoded)==1,"exactly one public scalar record per frame")
        rows.append(record(case,decoded[0],index+1))
    need(at==len(requests) and bt==len(responses),"both saved streams end exactly after all97 frames")
    return {"schema":"heptatorch.exp.public-scalar97-saved-replay.v1",
        "status":"PASS_COMPLETE_SAVED_PUBLIC_SCALAR97_WORDS",
        "source":SOURCE,"native":native,"actual_pid":terminal["pid"],"cases":rows,
        "case_count":97,"exp_cases":70,"sigmoid_cases":27,
        "source_branch_counts":{"negative":11,"nonnegative":13,"nan":3},
        "complete_original_transport":terminal,"request_bytes":len(requests),"response_bytes":len(responses),
        "complete_requests":identity(requests),"complete_responses":identity(responses),
        "current_process_executed_here":False,"branch_instrumentation_performed":False,
        "Torch_executed_here":False,"private_helper_invoked":False,
        "all17site_qualification":False,"full_binary32_domain_qualification":False,
        "overall_qualification":"HOLD"}
