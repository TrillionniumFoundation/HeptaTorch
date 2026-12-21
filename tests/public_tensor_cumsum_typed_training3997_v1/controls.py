"""Actual F64 Owner and typed seed refusals, separate from the fixed92 comparison cases."""
def run(C,B):
    C.need(B.kind=="native","native-only controls are never synthesized in Torch")
    runtime=B.runtime;foreign=B._new_owner();objects=[];result=[]
    first=runtime._session.frames;foreign_first=foreign._session.frames
    def literal(owner,raw,shape,code,tracked=False):
        dtype=owner.dtypes.float64 if code==4 else owner.dtypes.float32
        value=owner.from_bytes(raw,shape,dtype=dtype,requires_grad=tracked)
        objects.append(value);return value
    primary=None
    try:
        x=literal(runtime,b"\0"*16,[2],4,True);y=x.cumsum(0);objects.append(y)
        other=literal(foreign,b"\0"*16,[2],4)
        wrong_dtype=literal(runtime,b"\0"*8,[2],0)
        wrong_shape=literal(runtime,b"\0"*8,[1],4)
        before=B.snapshot(x)
        def expect(name,call,kind,status,opcodes):
            start=runtime._session.frames
            try:
                call()
            except BaseException as error:
                stop=runtime._session.frames
                C.need(type(error).__name__==kind and getattr(error,"status",None)==status,
                       "exact typed refusal category and original status "+name)
                C.need((status is None and start==stop) or
                       (status is not None and list(error.opcodes)==opcodes and stop>start),
                       "whole refusal belongs to the expected original Owner call "+name)
                result.append(dict(name=name,status="OBSERVED_EXACT_REFUSAL",
                    first_frame=start,last_frame=stop,complete_error=C.error(error),
                    native_status=status,native_opcodes=opcodes,
                    owner_root=str(B.output/"owner-0")))
            else:
                raise ValueError("missing actual typed refusal "+name)
        expect("foreign-F64-Owner-seed",lambda:y.backward(other,retain_graph=True),"ValueError",None,None)
        expect("wrong-seed-dtype",lambda:y.backward(wrong_dtype,retain_graph=True),"NativeError",2,[57])
        expect("wrong-seed-shape",lambda:y.backward(wrong_shape,retain_graph=True),"NativeError",2,[57])
        def bad_retain():
            with runtime._lock:
                runtime._check_open();runtime._drain_locked();runtime._require_tensor(y)
                runtime._exchange_locked([(93,y._handle,2)])
        expect("non-boolean-native-retain-flag",bad_retain,"NativeError",4,[93])
        after=B.snapshot(x)
        C.need(before["complete_native_metadata"]==after["complete_native_metadata"]
               and before["logical_hex"]==after["logical_hex"],
               "all exact refusals preserve complete source bytes/layout/Version/AD metadata")
        C.need(x.grad is None,"wrong seed and retain refusals publish no source gradient")
        return dict(schema="heptatorch.cumsum-typed.actual-native-controls.v1",
            status="OBSERVED_FOUR_EXACT_TYPED_CONTROLS",complete_controls=result,
            complete_source_before=before,complete_source_after=after,
            main_first=first,main_last=runtime._session.frames,
            foreign_first=foreign_first,foreign_last=foreign._session.frames,
            tracked_rank5_scope="NOT_EXECUTED_PUBLIC_RANK0_TO4_GATE")
    except BaseException as error:
        primary=error;raise
    finally:
        errors=[]
        for value in reversed(objects):
            try:
                value.close()
            except BaseException as error:
                errors.append(error)
                if primary is not None:
                    primary.add_note("typed refusal cleanup also failed: "+repr(error))
        if errors and primary is None:
            first_error=errors[0]
            for extra in errors[1:]:
                first_error.add_note("other typed refusal cleanup failure: "+repr(extra))
            raise first_error
