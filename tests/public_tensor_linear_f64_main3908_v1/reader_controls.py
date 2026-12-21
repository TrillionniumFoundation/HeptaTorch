"""Named NON_NATIVE models of the new saved Generator/refusal bindings."""
import copy


def verify(C, R):
    checks=[]
    def need(value,label):
        C.need(value,"Linear saved-reader SOURCE control: "+label)
        checks.append(dict(label=label,passed=True))
    def reject(label,call):
        try:
            call()
        except (ValueError,KeyError,TypeError,IndexError):
            checks.append(dict(label=label,rejected=True,passed=True))
            return
        raise ValueError("Linear saved-reader accepted invalid NON_NATIVE model: "+label)
    root="NON_NATIVE_ORIGINAL_OWNER_MODEL"
    generator=(3<<32)|(7<<24)|1
    other_generator=(4<<32)|(7<<24)|2
    tensor=(5<<32)|(1<<24)|3
    state=bytes((index*19+7)%256 for index in range(5056))
    def command(op,handle=0):
        return (op,handle,0,0,0,0,0,0)
    def record(op,value,payload=b""):
        return dict(opcode=op,value=value,payload=payload)
    def frame(commands,records,status=0):
        return dict(commands=commands,records=records,status=status,
            request=dict(bytes=32+64*len(commands),sha256="NON_NATIVE_REQUEST"),
            response=dict(bytes=32+sum(32+len(row["payload"]) for row in records),
                          sha256="NON_NATIVE_RESPONSE"))
    def model():
        row=dict(kind="CPU_GENERATOR_BYTES",owner_root=root,query_first_frame=1,
            query_last_frame=1,generator_identity=str(generator),bytes=5056,state_hex=state.hex())
        owners={root:dict(rows=[frame([command(63,generator)],
            [record(63,5056,state)])])}
        return row,owners
    row,owners=model()
    result=R.bind_generator_state(C,row,owners)
    need(result["complete_state_identity"]==C.identity(state)
         and result["generator_handle"]==str(generator),"complete5056-state original-byte binding")
    row,owners=model()
    owners[root]["rows"][0]=frame(
        [command(41,tensor),command(66,other_generator),command(63,generator)],
        [record(41,1),record(66,1),record(63,5056,state)])
    need(R.bind_generator_state(C,row,owners)["complete_state_identity"]==C.identity(state),
         "verified Tensor41 and Generator66 deferred releases remain admissible")
    for label,mutate in (
        ("different complete state byte",lambda row,owners:row.update(state_hex=(state[:-1]+bytes([state[-1]^1])).hex())),
        ("different actual Generator handle",lambda row,owners:owners[root]["rows"][0]["commands"].__setitem__(0,command(63,other_generator))),
        ("duplicate complete state response",lambda row,owners:(
            owners[root]["rows"][0]["commands"].append(command(63,generator)),
            owners[root]["rows"][0]["records"].append(record(63,5056,state)))),
        ("Generator release with Tensor-kind capability",lambda row,owners:(
            owners[root]["rows"][0]["commands"].insert(0,command(66,tensor)),
            owners[root]["rows"][0]["records"].insert(0,record(66,1)))),
        ("failed state observation frame",lambda row,owners:owners[root]["rows"][0].update(status=5)),
        ("unbounded saved query interval",lambda row,owners:row.update(query_last_frame=2)),
        ("short state body despite declared5056",lambda row,owners:owners[root]["rows"][0]["records"][0].update(payload=state[:-1])),
        ("wrong declared state length",lambda row,owners:row.update(bytes=5055)),
    ):
        row,owners=model();mutate(row,owners)
        reject(label,lambda row=row,owners=owners:R.bind_generator_state(C,row,owners))
    def refusal(status,op):
        row=dict(native_status=status,native_opcodes=[op],
            complete_native_failure_window=dict(owner_root=root,first_frame=1,last_frame=2))
        owners={root:dict(rows=[
            frame([command(13,tensor)],[record(13,tensor,bytes(128))]),
            frame([command(op,tensor)],[],status)])}
        return row,owners
    for status,op,label in ((5,68,"ordinary uniform grad refusal"),(6,57,"Saved-version backward refusal")):
        row,owners=refusal(status,op)
        result=R.bind_expected_native_error(C,row,owners)
        need(result["native_status"]==status and result["native_opcodes"]==[op]
             and len(result["complete_frame_identities"])==2,label+" entire actual interval")
    for label,mutate in (
        ("wrong refusal opcode",lambda row,owners:row.update(native_opcodes=[999])),
        ("earlier failure hidden inside interval",lambda row,owners:owners[root]["rows"][0].update(status=5)),
        ("refusal with trial records",lambda row,owners:owners[root]["rows"][1]["records"].append(record(68,1))),
        ("unexpected native refusal category",lambda row,owners:(
            row.update(native_status=7),owners[root]["rows"][1].update(status=7))),
    ):
        row,owners=refusal(5,68);mutate(row,owners)
        reject(label,lambda row=row,owners=owners:R.bind_expected_native_error(C,row,owners))
    need(len(checks)==16,"four accepted and twelve rejected explicit new-interface models")
    return dict(schema="heptatorch.linear.saved-reader-NON_NATIVE-controls.v1",
        status="PASS_NAMED_SAVED_READER_SOURCE_MODELS_ONLY",
        complete_checks=checks,accepted=4,rejected=12,
        actual_native=False,actual_Torch=False,actual_saved_result_read=False,
        real_Owner_or_session_constructed=False,original_wire_reader_changed=False)
