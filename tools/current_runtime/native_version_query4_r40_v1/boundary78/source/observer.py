"""Version-query behavior and packet boundary observations; no numerical fallback."""
import struct
def observe(api,s,c):
    owned=[];checks=[];cleanup=[];steps=[]
    def keep(t):owned.append(t);return t
    def need(x,m):
        if not x:raise AssertionError(m)
    def audit(stage):checks.append({"stage":stage,"audit":s.audit()})
    def version(t):
        v=t._version
        need(type(v) is int and 0<=v<(1<<64),"unsigned native version")
        return v
    status="CAPTURED";error=None
    try:
        dtype=getattr(api,c.get("dtype","float32"))
        if c["kind"]=="owned":
            t=keep(s.full(tuple(c["shape"]),1,dtype=dtype))
            raw=t.to_bytes();v=version(t);need(v==0,"fresh tensor starts at version zero")
            direct=s.native.command(96,s._handle(t),4)
            need(direct.value==v and direct.payload==b"","exact scalar response")
            need(version(t)==v,"repeated query preserves version")
            with api.no_grad():ng=version(t)
            need(ng==v and api.is_grad_enabled(),"no_grad query and restoration")
            need(t.to_bytes()==raw and version(t)==v,"queries preserve complete tensor bytes and version")
            steps.append({"kind":"owned","shape":c["shape"],"dtype":c["dtype"],"versions":[v,direct.value,ng],"data_hex":raw.hex()})
        elif c["kind"]=="alias":
            t=keep(s.full((2,3),1,dtype=dtype));v=keep(t.transpose(0,1));before=[version(t),version(v)]
            need(before==[0,0],"new aliases share zero version")
            target=t if c["target"]=="base" else v
            with api.no_grad():same=target.fill_(2)
            after=[version(t),version(v)]
            need(same is target and after==[1,1],"in-place mutation increments shared version once")
            raw=[t.to_bytes().hex(),v.to_bytes().hex()]
            need([version(t),version(v)]==after,"value reads preserve version")
            with api.no_grad():target.fill_(3)
            twice=[version(t),version(v)];need(twice==[2,2],"second mutation increments shared version once")
            steps.append({"kind":"alias","target":c["target"],"dtype":c["dtype"],"before":before,"after":after,"twice":twice,"data_hex_after_first_fill":raw})
        elif c["kind"]=="packet":
            t=keep(s.full((2,3),1,dtype=dtype));h=s._handle(t);raw=t.to_bytes();v=version(t)
            body=bytearray(api.encode_packet([(96,h,4)]))
            need(bytes(body[:8])==b"HTINSP01" and len(body)==96,"query4 encoder has explicit inspection frame")
            name=c["mutation"]
            if name=="legacy":body[:8]=b"HTORCH03";struct.pack_into("<Q",body,24,0)
            elif name=="unknown_magic":body[:8]=b"HTBAD001"
            elif name=="version_zero":struct.pack_into("<Q",body,24,0)
            elif name=="version_two":struct.pack_into("<Q",body,24,2)
            elif name=="count_zero":struct.pack_into("<Q",body,8,0)
            elif name=="count_two":
                body.extend(body[32:96]);struct.pack_into("<Q",body,8,2);struct.pack_into("<Q",body,16,len(body))
            elif name=="short_header":body=body[:31]
            elif name=="short_record":body=body[:95];struct.pack_into("<Q",body,16,95)
            elif name=="extra_byte":body.extend(b"\0");struct.pack_into("<Q",body,16,97)
            elif name=="wrong_extent":struct.pack_into("<Q",body,16,104)
            elif name.startswith("mode_"):struct.pack_into("<Q",body,48,int(name[5:]))
            elif name.startswith("word_"):struct.pack_into("<Q",body,32+8*int(name[5:]),1)
            elif name.startswith("opcode_"):struct.pack_into("<Q",body,32,int(name[7:]))
            elif name=="handle_zero":struct.pack_into("<Q",body,40,0)
            elif name=="handle_max":struct.pack_into("<Q",body,40,(1<<64)-1)
            else:raise AssertionError("unknown fixed packet mutation")
            try:
                answer=s.native.exchange(bytes(body))
            except api.NativeError as exc:
                need(type(exc.status) is int and exc.status!=0,"explicit native refusal")
                refusal={"status":"REJECTED","native_status":exc.status}
            else:
                refusal={"status":"ACCEPTED","rows":[{"opcode":r.opcode,"value":r.value,"payload":r.payload.hex()} for r in answer]}
            need(version(t)==v and t.to_bytes()==raw,"invalid query preserves live tensor state")
            steps.append({"mutation":name,"request_hex":bytes(body).hex(),"result":refusal,"version_before":v,"version_after":version(t)})
            need(refusal["status"]=="REJECTED","malformed or unsupported query must be atomically refused")
        else:raise AssertionError("unknown case kind")
        audit("live")
    except Exception as exc:
        status="RAISED";error={"class":type(exc).__name__,"message":str(exc)}
        try:audit("after_error")
        except Exception as a:checks.append({"stage":"after_error","audit":False,"error":str(a)})
    for t in reversed(owned):
        h=t._handle
        try:
            t.release();cleanup.append({"handle":h,"status":"RELEASED"})
            try:s.native.command(96,h,4)
            except api.NativeError as exc:checks.append({"stage":"released_handle","status":"REJECTED","native_status":exc.status})
            else:checks.append({"stage":"released_handle","status":"ACCEPTED"})
            try:unused=t._version
            except api.ProtocolError:pass
            else:raise AssertionError("released Python Tensor must reject version access")
            audit("release")
        except Exception as exc:
            cleanup.append({"handle":h,"status":"FAILED","error":type(exc).__name__+": "+str(exc)})
    return {"case_id":c["id"],"semantic":{"status":status,"steps":steps,"error":error},"native_checks":checks,"cleanup":cleanup}
