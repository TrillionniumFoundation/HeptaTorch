"""Offline full raw-response/control/rollback joins over completed div48 captures.
No runtime process, debugger, Torch import, or numerical kernel is used.
"""
import ast
import hashlib
from pathlib import Path
import struct

PROTOCOL = dict(bytes=4215, sha256="7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9")
REFUSAL = dict(bytes=9561, sha256="347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
PARSE_FUNCTION = "20b0c8f423351cc82956ebcf4e306f64549312a346dc52862a95ff25e005aa0e"
REFUSAL_FUNCTION = "0f677a5cb2a8d97eb8fde30cfb978f8008d47acc3e60994a7df451d6a0784a7f"

def need(ok, why):
    if not ok:
        raise ValueError(why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def function_bytes(raw, name):
    text=raw.decode()
    nodes=[node for node in ast.parse(text).body
           if isinstance(node,ast.FunctionDef) and node.name==name]
    need(len(nodes)==1,"one complete original function: "+name)
    node=nodes[0]
    return ("\n".join(text.splitlines()[node.lineno-1:node.end_lineno])+"\n").encode()

def verify_basis(protocol, refusal):
    need(pin(protocol)==PROTOCOL and pin(refusal)==REFUSAL,
         "both whole original decoder and refusal-predicate source modules")
    need(pin(function_bytes(protocol,"parse"))["sha256"]==PARSE_FUNCTION
         and pin(function_bytes(refusal,"refusal"))["sha256"]==REFUSAL_FUNCTION,
         "whole original parser and complete refusal function")
    need(function_bytes(Path(__file__).read_bytes(),"parse")==function_bytes(protocol,"parse"),
         "complete response parser is copied unchanged, without importing the live client")

def parse(raw):
    assert len(raw) >= 32
    magic, version, count, status = struct.unpack_from('<8s3Q', raw)
    assert magic == b'HTORSP03' and version == 3
    if status:
        assert count == 0 and len(raw) == 32
        return status, []
    result = []; at = 32
    for _ in range(count):
        assert at + 32 <= len(raw)
        opcode, error, value, size = struct.unpack_from('<4Q', raw, at); at += 32
        assert error == 0 and at + size <= len(raw)
        result.append({'opcode': opcode, 'value': value, 'payload': raw[at:at + size]})
        at += size
    assert at == len(raw)
    return 0, result

def verify(sample, reference, result, requests, responses, endpoints, mappings,
           read_map, observations, owners):
    parsed=[parse(raw) for raw in responses]
    rejected=[(frame,request,response,end,parsed[frame-1][0])
              for frame,(request,response,end) in enumerate(zip(requests,responses,endpoints),1)
              if parsed[frame-1][0] != 0]
    controls=result["controls"]
    need(len(rejected)==len(controls),"every actual rejected frame corresponds to one original control")
    error_events=[(index,event) for index,event in enumerate(reference["results"])
                  if event["status"]=="error"]
    error_index=0
    map_index=0
    joined=[]
    statuses={}
    for control,(frame,request,response,endpoint,status) in zip(controls,rejected):
        need(set(control)=={"label","status","request_bytes","request_sha256",
                             "complete_owner_rollback","complete_mapping_rollback"},
             "whole original control record")
        need(pin(request)==dict(bytes=control["request_bytes"],sha256=control["request_sha256"])
             and control["status"]==status and status in (1,4,5,6),
             "all original control requests and exact response status, in order")
        need(parse(response)==(status,[]) and len(response)==32,
             "complete original rejection response contains zero records")
        need(control["complete_owner_rollback"] is True and endpoint["before"]==endpoint["after"],
             "all original complete Owner metadata and bytes are unchanged")
        magic,count,total,reserved=struct.unpack_from("<8s3Q",request)
        need(magic==b"HTORCH03" and total==len(request) and reserved==0
             and count>0 and 32+64*count<=len(request),"whole original control request envelope")
        map_pair=None
        if control["complete_mapping_rollback"]:
            need(map_index+2<=len(mappings),"both original mapping captures exist")
            before,after=mappings[map_index:map_index+2]
            map_index+=2
            need(before["frame"]==frame-1 and after["frame"]==frame,
                 "original mapping snapshots immediately bracket this rejected frame")
            left,right=read_map(before),read_map(after)
            need(left==right,"all original complete mapping rollback bytes")
            map_pair=dict(before=before,after=after,whole_bytes=pin(left))
        else:
            need(control["complete_mapping_rollback"] is False and status==1,
                 "only original stale-reference checks omit the mapping predicate")
        actual_event=None
        if status==4:
            need(control["complete_mapping_rollback"] is True
                 and request[32+64*(count-1):32+64*count]==struct.pack("<8Q",(1<<64)-1,0,0,0,0,0,0,0),
                 "original allocated-prefix refusal retains its complete unknown command")
        if status in (5,6):
            need(error_index<len(error_events),"one actual fixed error event for this frame")
            event_index,event=error_events[error_index];error_index+=1
            action=event["action"]
            need(action==("backward_saved_error" if status==6 else "backward_freed_error")
                 and control["label"]=="actual complete "+action
                 and event["exception_type"]=="RuntimeError"
                 and event["before"]==event["after"]
                 and control["complete_mapping_rollback"] is True,
                 "same complete actual Saved/freed event and strict rollback predicate")
            records=[row for row in observations if row["label"]=="complete actual event%d"%event_index]
            need(len(records)==1,"one complete original post-error observation")
            record=records[0]
            need(record["owner_sha256"]==endpoint["after"]["sha256"],
                 "the whole post-error Owner equals the raw rejected-frame endpoint")
            memory=owners(record["owner_sha256"])
            nodes=memory.verify_record(record)
            seed=nodes["seed%d"%event["seed_index"]][24]
            expected=(57,nodes["target"][24],seed,int(event["retain_graph"]),0,0,0,0)
            need(count==1 and len(request)==96
                 and request[32:]==struct.pack("<8Q",*expected),
                 "whole actual backward request names the physically decoded target and seed")
            actual_event=dict(index=event_index,action=action,native_status=status,
                              reference_exception_type=event["exception_type"],
                              reference_message=event["message"],whole_state_unchanged=True)
        statuses[str(status)]=statuses.get(str(status),0)+1
        joined.append(dict(frame=frame,label=control["label"],status=status,
                           request=pin(request),response=pin(response),owner=endpoint["after"],
                           full_owner_rollback=True,mapping_pair=map_pair,actual_fixed_error_event=actual_event))
    need(map_index==len(mappings),"every original mapping read belongs to one complete rollback pair")
    need(error_index==len(error_events)==sample["error_events"]==result["genuine_saved_errors"],
         "all genuine actual Saved/freed errors are joined without omission")
    need(statuses.get("4",0)==result["successful_prefix_rollbacks"],
         "all original allocated-prefix control counts")
    return dict(status="PASS_ALL_COMPLETE_RAW_CONTROL_RESPONSES_AND_OWNER_MAPPING_ROLLBACKS",
                controls=joined,status_counts=statuses,whole_response_frames_parsed=len(parsed),
                complete_unchanged_original_response_parser=True,
                every_original_mapping_capture_joined=True,
                interior_frame_family_invariance_claimed=False)
