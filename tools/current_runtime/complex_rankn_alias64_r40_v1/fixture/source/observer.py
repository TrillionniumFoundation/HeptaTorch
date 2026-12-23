"""Native observations of frozen complex alias inputs; expected outputs are not computed here."""
import struct
import fixture_data
def observe(api,s,c):
    owned=[];checks=[];cleanup=[];steps=[]
    def need(v,m):
        if not v:raise AssertionError(m)
    def keep(t):owned.append(t);return t
    def audit(stage):checks.append({"stage":stage,"audit":s.audit()})
    def release(t):
        h=t._handle
        t.release();owned.remove(t);cleanup.append({"handle":h,"status":"RELEASED"})
        try:s.native.command(96,h,4)
        except api.NativeError as exc:checks.append({"stage":"released_handle","status":"REJECTED","native_status":exc.status})
        else:checks.append({"stage":"released_handle","status":"ACCEPTED"})
        try:t._version
        except api.ProtocolError:pass
        else:raise AssertionError("released Tensor version access must fail")
        audit("release")
    status="CAPTURED";error=None
    try:
        dtype=getattr(api,c["dtype"]);base_shape,shape,strides,offset=fixture_data.parameters(c)
        raw=fixture_data.input_bytes(c);base=keep(s.from_bytes(raw,base_shape,dtype=dtype))
        bm=base.metadata();before=base.to_bytes();version=base._version
        need(before==raw and version==0,"literal bytes and initial version")
        if c["kind"]=="positive":
            source=base
            if c["variant"]=="nested":
                source=keep(base.as_strided(base_shape,bm.strides,0))
                audit("first_alias")
            view=keep(source.as_strided(shape,strides,offset));audit("alias_created")
            if c["variant"]=="base_release_first":release(base)
            vm=view.metadata();values=view.to_bytes()
            need(view._version==version and vm.version==version,"alias reads preserve shared version")
            if base in owned:
                need(base.to_bytes()==before and base._version==version,"alias creation and reads preserve base")
            observation={"shape":list(vm.shape),"strides":list(vm.strides),"numel":vm.numel,"dtype":vm.dtype.name,
                "element_size":dtype.itemsize,"storage_offset":vm.storage_offset_bytes//dtype.itemsize,
                "storage_bytes":vm.storage_bytes,"requires_grad":vm.requires_grad,"is_leaf":vm.is_leaf,
                "version":vm.version,"shared_storage":vm.storage_id==bm.storage_id,
                "shared_version":vm.version_id==bm.version_id,"data_hex":values.hex()}
            need(vm.storage_offset_bytes%dtype.itemsize==0,"element aligned offset")
            need(vm.shape==shape and vm.strides==strides,"requested complete geometry")
            need(vm.storage_id==bm.storage_id and vm.version_id==bm.version_id,"aliases share storage and version")
            if c["variant"]=="chunk_read":need(len(values)>1<<20,"actual payload exceeds one transport request")
            steps.append({"kind":"positive","variant":c["variant"],"observation":observation})
        elif c["kind"]=="packet":
            handle=s._handle(base)
            geometry=struct.pack("<"+str(4+2*len(shape))+"Q",dtype.value,len(shape),offset,12,*shape,*strides)
            body=bytearray(api.encode_packet([(60014,1,1,handle,api.Payload(geometry),len(geometry))]))
            need(len(body)==96+len(geometry),"single alias command and complete geometry")
            gp=struct.unpack_from("<Q",body,64)[0];need(gp==96,"encoded payload offset")
            name=c["mutation"]
            def word(index,value):struct.pack_into("<Q",body,32+8*index,value)
            if name=="version_zero":word(1,0)
            elif name=="version_two":word(1,2)
            elif name=="action_zero":word(2,0)
            elif name=="action_two":word(2,2)
            elif name=="reserved_word6":word(6,1)
            elif name=="reserved_word7":word(7,1)
            elif name=="handle_zero":word(3,0)
            elif name=="handle_max":word(3,(1<<64)-1)
            elif name=="dtype_mismatch":struct.pack_into("<Q",body,gp,8 if dtype.value==7 else 7)
            elif name=="storage_mismatch":struct.pack_into("<Q",body,gp+24,13)
            elif name=="offset_oob":struct.pack_into("<Q",body,gp+16,13)
            elif name=="stride_oob":struct.pack_into("<Q",body,gp+8*(4+len(shape)),1<<63)
            elif name=="rank65":struct.pack_into("<Q",body,gp+8,65)
            elif name=="geometry_short":word(5,len(geometry)-8)
            elif name=="geometry_header":word(4,32)
            elif name=="stalehandle":release(base)
            else:raise AssertionError("unknown frozen mutation")
            try:answer=s.native.exchange(bytes(body))
            except api.NativeError as exc:
                need(type(exc.status) is int and exc.status!=0,"explicit native refusal")
                result={"status":"REJECTED","native_status":exc.status}
            else:
                result={"status":"ACCEPTED","rows":[{"opcode":r.opcode,"value":r.value,"payload":r.payload.hex()} for r in answer]}
                for row in answer:
                    if row.opcode==60014 and row.value:keep(s._wrap(row,rankn=True))
            if base in owned:need(base.to_bytes()==before and base._version==version,"refusal preserves complete live base")
            steps.append({"kind":"packet","mutation":name,"request_hex":body.hex(),"result":result})
            need(result["status"]=="REJECTED","malformed alias must be atomically refused")
        else:raise AssertionError("unknown frozen case kind")
        audit("live")
    except Exception as exc:
        status="RAISED";error={"class":type(exc).__name__,"message":str(exc)}
        try:audit("after_error")
        except Exception as a:checks.append({"stage":"after_error","audit":False,"error":str(a)})
    for t in list(reversed(owned)):
        try:release(t)
        except Exception as exc:cleanup.append({"handle":t._handle,"status":"FAILED","error":type(exc).__name__+": "+str(exc)})
    return {"case_id":c["id"],"semantic":{"status":status,"steps":steps,"error":error},"native_checks":checks,"cleanup":cleanup}
