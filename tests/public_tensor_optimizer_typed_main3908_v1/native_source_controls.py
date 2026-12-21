"""Execute only bounded packet/metadata predicates; no Tensor, compiler or process calls."""
import copy
import struct
import tempfile
import types
from pathlib import Path


def run(C, inputs, spec):
    base=C.ROOT
    protocol_pin=spec["installed_package"]["heptatorch/_optimizer/protocol.py"]
    reader_path="tests/public_tensor_optimizer_typed_main3908_v1/readback.py"
    reader_pin=spec["production_files"][reader_path]
    P=inputs.module(C.relative(base,protocol_pin["path"]),protocol_pin,"optimizer3924_control_protocol")
    R=inputs.module(C.relative(base,reader_path),reader_pin,"optimizer3924_control_reader")
    rows=[]
    def positive(name, action, predicate=lambda value: True):
        value=action()
        C.need(predicate(value),"NON_NATIVE positive predicate: "+name)
        rows.append(dict(name=name,status="PASS",classification="NON_NATIVE_PROTOCOL_OR_SAVED_METADATA"))
        return value
    def reject(name, action):
        try:
            action()
        except (ValueError,TypeError) as error:
            rows.append(dict(name=name,status="EXPECTED_REFUSAL",error_type=type(error).__name__,
                complete_error=str(error),classification="NON_NATIVE_PROTOCOL_OR_SAVED_METADATA"))
        else:
            raise ValueError("missing explicit NON_NATIVE refusal: "+name)
    def changed(raw, offset, word):
        value=bytearray(raw);struct.pack_into("<Q",value,offset,word);return bytes(value)
    def decoded(raw):
        return R.decode_request(C,raw)
    def config(algorithm,groups=1):
        width=6 if algorithm==0 else 8
        raw=P.qwords([word for ordinal in range(groups) for word in (ordinal,*([0]*width))])
        return P.packet([(60201,123,algorithm,groups,P.Payload(raw),0,0,0)])
    def state(algorithm,mask,handles,occurrence=0):
        return P.packet([(60202,123,algorithm,0,occurrence,mask,P.Payload(P.qwords(handles)),0)])

    empty=struct.pack("<8s3Q",b"HTORCH03",0,32,0)
    empty_response=struct.pack("<8s3Q",b"HTORSP03",3,0,0)
    positive("exact-initial-empty-bootstrap",lambda:R.decode_request(
        C,empty,frame_index=0,response=empty_response),lambda value:value==([],[]))
    for name,request,ordinal,response in (
        ("empty-without-owner-context",empty,None,empty_response),
        ("empty-later-frame",empty,1,empty_response),
        ("empty-bool-frame-index",empty,False,empty_response),
        ("empty-wide-header",b"HTOPT067"+empty[8:],0,empty_response),
        ("empty-reserved-word",changed(empty,24,1),0,empty_response),
        ("empty-with-extra-body",changed(empty,16,40)+b"12345678",0,empty_response),
        ("empty-wrong-response-magic",empty,0,b"UNKNOWN!"+empty_response[8:]),
        ("empty-wrong-response-version",empty,0,changed(empty_response,8,2)),
        ("empty-refusal-response",empty,0,changed(empty_response,16,1)),
        ("empty-response-record",empty,0,changed(empty_response,24,1)),
        ("empty-response-tail",empty,0,empty_response+b"x")):
        reject(name,lambda request=request,ordinal=ordinal,response=response:
            R.decode_request(C,request,frame_index=ordinal,response=response))
    ordinary=P.packet([(73,123,0,0)])
    positive("ordinary-v3-record",lambda:decoded(ordinary),
        lambda value:value[0]==[(73,123,0,0,0,0,0,0)] and value[1]==[])
    for opcode in (71,72,79):
        raw=P.packet([(opcode,123,0,0)],versioned=True)
        positive("original-wide-"+str(opcode),lambda raw=raw:decoded(raw),
            lambda value,opcode=opcode:value[0][0][0]==opcode and not value[1])
    configurations=[config(0),config(2),config(0,2)]
    for index,raw in enumerate(configurations):
        positive("complete-config-"+str(index),lambda raw=raw:decoded(raw),
            lambda value:len(value[1])==1 and value[1][0]["opcode"]==60201)
    states=[state(0,0,[0,0,0,0]),state(0,1,[10,0,0,0]),
            state(2,0,[0,0,0,0]),state(2,14,[10,11,12,0]),
            state(2,30,[10,11,12,13])]
    for index,raw in enumerate(states):
        positive("complete-state-"+str(index),lambda raw=raw:decoded(raw),
            lambda value:len(value[1])==1 and value[1][0]["opcode"]==60202)
    combined=P.packet([
        (60202,123,2,0,0,0,P.Payload(P.qwords([0,0,0,0])),0),
        (60201,123,2,1,P.Payload(P.qwords([0]*9)),0,0,0),
        (60202,123,2,0,0,30,P.Payload(P.qwords([10,11,12,13])),0)])
    positive("clear-config-rebind-one-original-frame",lambda:decoded(combined),
        lambda value:[x["opcode"] for x in value[1]]==[60202,60201,60202])
    reject("boolean-word-refused",lambda:P.packet([(73,True)]))
    reject("negative-word-refused",lambda:P.packet([(73,-1)]))
    reject("overflow-word-refused",lambda:P.packet([(73,1<<64)]))
    reject("foreign-opcode-refused",lambda:P.packet([(99,1)]))
    reject("empty-command-population-refused",lambda:P.packet([]))
    reject("wide-two-records-refused",lambda:P.packet([(71,1),(71,2)],versioned=True))
    reject("wide-foreign-record-refused",lambda:P.packet([(73,1)],versioned=True))
    reject("wide-selector-not-bool-refused",lambda:P.packet([(71,1)],versioned=1))
    reject("one-MiB-payload-bound",lambda:P.packet([(71,P.Payload(b"x"*(1<<20)))],versioned=True))
    reject("request-not-bytes",lambda:decoded(bytearray(ordinary)))
    reject("short-header",lambda:decoded(ordinary[:31]))
    reject("unknown-header-magic",lambda:decoded(b"UNKNOWN!"+ordinary[8:]))
    reject("declared-size-mismatch",lambda:decoded(changed(ordinary,16,len(ordinary)+1)))
    reject("zero-command-count",lambda:decoded(changed(ordinary,8,0)))
    reject("record-population-exceeds-body",lambda:decoded(changed(ordinary,8,2)))
    reject("original-reserved-nonzero",lambda:decoded(changed(ordinary,24,1)))
    wide=P.packet([(71,123)],versioned=True)
    reject("wide-reserved-zero",lambda:decoded(changed(wide,24,0)))
    reject("wide-record-opcode-mismatch",lambda:decoded(changed(wide,32,73)))

    sg=configurations[0];ad=configurations[1]
    for name,raw,offset,value in (
        ("config-zero-handle",sg,40,0),("config-foreign-algorithm",sg,48,1),
        ("config-zero-count",sg,56,0),("config-over-count",sg,56,1025),
        ("config-count-extent",sg,56,2),("config-record-offset",sg,64,88),
        ("config-unaligned-offset",sg,64,97),("config-tail-extent",sg,64,len(sg)),
        ("config-first-group-not-zero",sg,96,1),("config-reserved-five",sg,72,1),
        ("config-reserved-six",sg,80,1),("config-reserved-seven",sg,88,1),
        ("config-second-group-order",configurations[2],152,0)):
        reject(name,lambda raw=raw,offset=offset,value=value:decoded(changed(raw,offset,value)))
    st=states[3]
    for name,raw,offset,value in (
        ("state-zero-handle",st,40,0),("state-foreign-algorithm",st,48,1),
        ("state-nonzero-native-group",st,56,1),("state-invalid-Adam-mask",st,72,1),
        ("state-unaligned-offset",st,80,97),("state-record-offset",st,80,88),
        ("state-tail-extent",st,80,len(st)),("state-reserved-word",st,88,1),
        ("state-missing-step-handle",st,96,0),("state-extra-max-handle",st,120,13),
        ("state-duplicate-field-handle",st,104,10),
        ("state-invalid-SGD-mask",states[1],72,2),
        ("state-SGD-extra-slot",states[1],104,11),
        ("state-clear-with-live-field",states[0],96,10)):
        reject(name,lambda raw=raw,offset=offset,value=value:decoded(changed(raw,offset,value)))

    frame=struct.pack("<8sQ",b"HTOWNR01",len(ordinary))+ordinary
    positive("whole-original-frame",lambda:R.frames(C,frame,b"HTOWNR01"),lambda value:value==[ordinary])
    reject("frame-truncated-header",lambda:R.frames(C,frame[:15],b"HTOWNR01"))
    reject("frame-wrong-magic",lambda:R.frames(C,frame,b"HTOWNS01"))
    reject("frame-truncated-body",lambda:R.frames(C,frame[:-1],b"HTOWNR01"))
    reject("frame-over-cap",lambda:R.frames(C,struct.pack("<8sQ",b"HTOWNR01",(1<<20)+1),b"HTOWNR01"))

    # This exercises the actual read_owner success branch, not a copied predicate.
    # Every byte/event below is artificial, explicitly NON_NATIVE and never sent.
    native_pin=C.identity(b"NON_NATIVE_SYNTHETIC_EXECUTABLE_ID")
    source_pin=spec["candidate_source"]
    response=b"NON_NATIVE_RESPONSE_BODY".ljust(32,b"\0")
    response_pin=C.identity(response)
    event=dict(opcodes=[73],ordinal=0,native_frame=1,response=response_pin,
               native_status=0,response_records=1,status="SUCCESS")
    event_raw=C.encode(dict(explicit_NON_NATIVE=True,complete_event=event))
    saved=dict(identity=C.identity(event_raw),started=1,finished=1,complete_request_events=[event])
    native=dict(complete_request_events=[event],status="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO",
        native_exit_code=0,closed=True,broken_transport=False,errors=[],native=native_pin,
        source=source_pin,native_frames=1)
    terminal=dict(status=native["status"])
    transport=dict(exit_code=0,executable_sha256=native_pin["sha256"],
        responses_before_stdin_eof=True,frames=1,pid=123,
        rows=[dict(frame=1,pid=123,response_bytes=len(response),stdin_open=True)])
    def owner_case(change=None,bootstrap=False):
        values=copy.deepcopy(dict(native=native,terminal=terminal,transport=transport,saved=saved,
                                   request=ordinary,response=response,event_raw=event_raw))
        if bootstrap:
            values["request"]=empty;values["response"]=empty_response
            event=dict(opcodes=[],ordinal=0,native_frame=1,response=C.identity(empty_response),
                       native_status=0,response_records=0,status="SUCCESS")
            values["saved"]["complete_request_events"]=[event]
            values["native"]["complete_request_events"]=[event]
            values["transport"]["rows"][0]["response_bytes"]=len(empty_response)
            values["event_raw"]=C.encode(dict(explicit_NON_NATIVE=True,complete_event=event))
            values["saved"]["identity"]=C.identity(values["event_raw"])
        if change:change(values)
        with tempfile.TemporaryDirectory(prefix="hepta-optimizer-NON_NATIVE-") as directory:
            root=Path(directory).resolve(strict=True)
            table={"runtime.json":C.encode(values["native"]),
                "runtime-state.json":C.encode(values["terminal"]),
                "session/transport.json":C.encode(values["transport"]),
                "request-events-readback.json":C.encode(values["saved"]),
                "request-events.jsonl":values["event_raw"],
                "session/requests.frames.bin":struct.pack("<8sQ",b"HTOWNR01",len(values["request"]))+values["request"],
                "session/responses.frames.bin":struct.pack("<8sQ",b"HTOWNS01",len(values["response"]))+values["response"]}
            class Bytes:
                def read(self,path,expected=None):
                    raw=table[Path(path).relative_to(root).as_posix()]
                    if expected is not None:
                        C.need(C.identity(raw)=={k:expected[k] for k in ("bytes","sha256")},
                               "synthetic whole stored metadata identity")
                    return raw
            def event_reader(path,expected,require_terminal):
                C.need(Path(path)==root/"request-events.jsonl" and require_terminal is True
                       and expected==values["saved"]["identity"],"synthetic original journal bridge")
                return values["saved"]
            def response_reader(raw):
                C.need(raw==values["response"],"synthetic complete response bridge")
                return 0,([] if bootstrap else [dict(opcode=73,value=123,payload=b"")])
            result=R.read_owner(C,Bytes(),types.SimpleNamespace(read_event_log=event_reader),
                types.SimpleNamespace(parse=response_reader),root,native_pin,source_pin)
            C.need(result["rows"][0]["commands"]==([] if bootstrap else [(73,123,0,0,0,0,0,0)])
                   and result["rows"][0]["status"]==0,"whole actual reader success path")
            return len(result["rows"])
    positive("original-saved-owner-success-branch",lambda:owner_case(),lambda value:value==1)
    positive("initial-empty-bootstrap-complete-saved-owner",lambda:owner_case(bootstrap=True),lambda value:value==1)
    reject("saved-owner-foreign-source",lambda:owner_case(
        lambda value:value["native"].update(source=C.identity(b"FOREIGN_SOURCE"))))
    reject("saved-owner-incomplete-exit",lambda:owner_case(
        lambda value:value["transport"].update(exit_code=1)))
    reject("saved-owner-broken-transport",lambda:owner_case(
        lambda value:value["native"].update(broken_transport=True)))
    reject("saved-owner-missing-frame",lambda:owner_case(
        lambda value:value["transport"].update(frames=0)))
    reject("saved-owner-wrong-frame-pid",lambda:owner_case(
        lambda value:value["transport"]["rows"][0].update(pid=124)))
    reject("saved-owner-malformed-command-header",lambda:owner_case(
        lambda value:value.update(request=changed(value["request"],16,1))))
    return dict(schema="heptatorch.optimizer3924.typed-state.protocol-source-controls.v1",
        status="PASS_EXPLICIT_NON_NATIVE_PROTOCOL_AND_SAVED_METADATA_CONTROLS",
        complete_controls=rows,controls=len(rows),
        actual_Python_SOURCE=True,actual_tensor_math=False,actual_compiler=False,
        actual_native=False,actual_Torch=False,actual_Owner_started=False,
        fixed_production_protocol=protocol_pin,fixed_production_reader=reader_pin,
        complete_inputs=inputs.rows,complete_inputs_after=inputs.recheck(),
        qualification_granted=False)
