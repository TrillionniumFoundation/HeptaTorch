import ast,re
HELPER="native_f32_graph_external_owner_r46_v1"
def external_owner(Base):
 C=Base.Code();G="r43_local_getw_scan3920v1_27"
 s,h=C.block("life_owner_start",[("los_s","mutbuf"),("los_h","u64")])
 n=C.call("rankn_previous_public_node",s,h);z=C.c(0);ok=C.op("bool","compare.ne",(n,z))
 C.branch(ok,"life_owner_holder",[s,n],"life_owner_zero",[])
 s,h=C.block("life_owner_holder",[("loh_s","mutbuf"),("loh_h","u64")]);p=C.call("dptr",s,h)
 kind=C.read(s,p,40,G);rank=C.read(s,p,0,G);dtype=C.read(s,p,576,G);z=C.c(0)
 ok=C.op("bool","bool.and",(C.op("bool","compare.eq",(kind,C.c(63325))),C.op("bool","bool.and",(C.op("bool","compare.eq",(rank,z)),C.op("bool","compare.eq",(dtype,z))))))
 C.branch(ok,"life_owner_parent",[s,h],"life_owner_bad",[s])
 s,h=C.block("life_owner_parent",[("lop_s","mutbuf"),("lop_h","u64")]);z=C.c(0)
 target=C.call("gradient_parent_at",s,h,z);ok=C.op("bool","compare.ne",(target,z))
 C.branch(ok,"life_owner_target",[s,target],"life_owner_bad",[s])
 s,n=C.block("life_owner_target",[("lot_s","mutbuf"),("lot_n","u64")]);p=C.call("dptr",s,n)
 rank=C.read(s,p,0,G);dtype=C.read(s,p,576,G);live=C.read(s,p,304,G);z=C.c(0);one=C.c(1);limit=C.call(G,s,C.c(8))
 checks=[C.op("bool","compare.le",(rank,C.c(4))),C.op("bool","compare.eq",(dtype,z)),C.op("bool","compare.eq",(live,one)),C.op("bool","compare.le",(limit,C.c(65536))),C.op("bool","compare.lt",(n,limit))]
 ok=checks[0]
 for v in checks[1:]:ok=C.op("bool","bool.and",(ok,v))
 C.branch(ok,"life_owner_loop",[s,n,p,limit,one,z,z],"life_owner_bad",[s])
 args=[("l_s","mutbuf"),("l_n","u64"),("l_p","u64"),("l_limit","u64"),("l_i","u64"),("l_raw","u64"),("l_enabled","u64")]
 def block(name):return C.block(name,[(name+"_"+k,t)for k,t in args])
 a=block("life_owner_loop");s,n,p,limit,i,raw,enabled=a
 more=C.op("bool","compare.lt",(i,limit))
 C.branch(more,"life_owner_scan",a,"life_owner_total",[s,n,p,raw,enabled])
 a=block("life_owner_scan");s,n,p,limit,i,raw,enabled=a
 ip=C.call("dptr",s,i);live=C.read(s,ip,304,G);kind=C.read(s,ip,40,G)
 selected=C.op("bool","bool.and",(C.op("bool","compare.eq",(live,C.c(1))),C.op("bool","compare.eq",(kind,C.c(63325)))))
 C.branch(selected,"life_owner_lease",a,"life_owner_next",a)
 a=block("life_owner_lease");s,n,p,limit,i,raw,enabled=a
 z=C.c(0);parent=C.call("graph_parent_at",s,i,z);same=C.op("bool","compare.eq",(parent,n))
 C.branch(same,"life_owner_count",a,"life_owner_next",a)
 a=block("life_owner_count");s,n,p,limit,i,raw,enabled=a
 flag=C.call("graph_edge_enabled",s,i,C.c(0));one=C.c(1);valid=C.op("bool","compare.le",(flag,one))
 rr=C.op("u64","int.add.wrap",(raw,one));ee=C.op("u64","int.add.wrap",(enabled,flag))
 C.branch(valid,"life_owner_next",[s,n,p,limit,i,rr,ee],"life_owner_bad",[s])
 a=block("life_owner_next");s,n,p,limit,i,raw,enabled=a
 nxt=C.op("u64","int.add.wrap",(i,C.c(1)));C.jump("life_owner_loop",[s,n,p,limit,nxt,raw,enabled])
 s,n,p,raw,enabled=C.block("life_owner_total",[("loz_s","mutbuf"),("loz_n","u64"),("loz_p","u64"),("loz_raw","u64"),("loz_enabled","u64")])
 kind=C.read(s,p,40,G);refs=C.read(s,p,208,G);leafrefs=C.read(s,p,88,G);z=C.c(0)
 leaf=C.op("bool","compare.eq",(kind,z));validrefs=C.op("bool","compare.ge",(refs,raw));validleaf=C.op("bool","compare.ge",(leafrefs,enabled))
 notleaf=C.op("bool","compare.ne",(kind,z));ok=C.op("bool","bool.and",(validrefs,C.op("bool","bool.or",(notleaf,validleaf))))
 C.branch(ok,"life_owner_class",[s,p,leaf,refs,leafrefs,raw,enabled],"life_owner_bad",[s])
 s,p,leaf,refs,leafrefs,raw,enabled=C.block("life_owner_class",[("loc_s","mutbuf"),("loc_p","u64"),("loc_leaf","bool"),("loc_refs","u64"),("loc_leafrefs","u64"),("loc_raw","u64"),("loc_enabled","u64")])
 C.branch(leaf,"life_owner_leaf",[leafrefs,enabled],"life_owner_nonleaf",[s,p,refs,raw])
 refs,leases=C.block("life_owner_leaf",[("lolf_refs","u64"),("lolf_leases","u64")])
 external=C.op("bool","compare.gt",(refs,leases));value=C.op("u64","select",(external,C.c(1),C.c(0)));C.term("ret("+value+")")
 s,p,refs,leases=C.block("life_owner_nonleaf",[("lon_s","mutbuf"),("lon_p","u64"),("lon_refs","u64"),("lon_leases","u64")])
 # 600 is never added to a logical leaf: it is accumulator->Variable ownership.
 # Nonleaf 208 follows graph_audit's raw/private/retained/accumulator census.
 word=C.read(s,p,200,G);public=C.call("native_softmin_protocol_public_count",word)
 native=C.op("bool","compare.gt",(refs,leases));published=C.op("bool","compare.gt",(public,C.c(0)));external=C.op("bool","bool.or",(native,published))
 value=C.op("u64","select",(external,C.c(1),C.c(0)));C.term("ret("+value+")")
 s,=C.block("life_owner_bad",[("lob_s","mutbuf")]);err=C.call("terror",s,C.c(9));C.term("ret("+err+")")
 C.block("life_owner_zero",[]);zero=C.c(0);C.term("ret("+zero+")")
 return "fn "+HELPER+"(los_s:mutbuf,los_h:u64) -> (u64) effects(read,write,trap) entry(life_owner_start)\n"+C.text()+"end\n"

def extend_query(Base,before):
 head,blocks=Base.split(before);C=Base.Code();G="r43_local_getw_scan3920v1_27"
 params=[tuple(x.split(":"))for x in head[head.index("(")+1:head.index(")")].split(",")]
 a=C.block("life_query_entry",params);r,o,s,w,at,reply,end=a
 action=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(24))))
 two=C.op("bool","compare.eq",(action,C.c(2)));three=C.op("bool","compare.eq",(action,C.c(3)));selected=C.op("bool","bool.or",(two,three))
 C.branch(selected,"life_query_validate",a,"real_graph_query_entry",a)
 a=C.block("life_query_validate",[("lqv_"+str(i),t)for i,(k,t)in enumerate(params)]);r,o,s,w,at,reply,end=a
 floor=C.call(G,s,C.c(8));z=C.c(0);handle=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(8))))
 mode=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(16))));action=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(24))))
 good=C.op("bool","compare.eq",(mode,C.c(7)))
 for off in(32,40,48,56):
  v=C.call("getr",r,C.op("u64","int.add.wrap",(at,C.c(off))));good=C.op("bool","bool.and",(good,C.op("bool","compare.eq",(v,z))))
 op=C.c(96)
 C.branch(good,"life_query_select",[o,s,reply,op,floor,handle,action],"gradfn_unsupported",[o,s,reply,op,floor])
 a=C.block("life_query_select",[("lqs_o","mutbuf"),("lqs_s","mutbuf"),("lqs_reply","u64"),("lqs_op","u64"),("lqs_floor","u64"),("lqs_handle","u64"),("lqs_action","u64")]);o,s,reply,op,floor,h,action=a
 two=C.op("bool","compare.eq",(action,C.c(2)))
 C.branch(two,"life_query_owned",a[:-1],"life_query_public",a[:-1])
 args=[("o","mutbuf"),("s","mutbuf"),("reply","u64"),("op","u64"),("floor","u64"),("handle","u64")]
 a=C.block("life_query_owned",[("lqo_"+k,t)for k,t in args]);o,s,reply,op,floor,h=a
 result=C.call(HELPER,s,h);z=C.c(0);C.jump("b84",[o,s,reply,op,result,z,floor])
 a=C.block("life_query_public",[("lqp_"+k,t)for k,t in args]);o,s,reply,op,floor,h=a
 # Physical public-row lookup only: no rankn_lookup/F64 geometry call is added.
 n=C.call("rankn_previous_public_node",s,h);z=C.c(0);ok=C.op("bool","compare.ne",(n,z))
 C.branch(ok,"life_query_public_type",[o,s,reply,op,floor,n],"b84",[o,s,reply,op,z,z,floor])
 a=C.block("life_query_public_type",[("lqpt_o","mutbuf"),("lqpt_s","mutbuf"),("lqpt_reply","u64"),("lqpt_op","u64"),("lqpt_floor","u64"),("lqpt_n","u64")]);o,s,reply,op,floor,n=a
 p=C.call("dptr",s,n);rank=C.read(s,p,0,G);dtype=C.read(s,p,576,G);z=C.c(0)
 f32=C.op("bool","compare.eq",(dtype,z));r4=C.op("bool","compare.le",(rank,C.c(4)));selected=C.op("bool","bool.and",(f32,r4))
 value=C.op("u64","select",(selected,C.c(1),z));C.jump("b84",[o,s,reply,op,value,z,floor])
 assert "life_query_entry"not in before
 after=head.replace("entry(real_graph_query_entry)","entry(life_query_entry)",1)+C.text()+"".join(blocks.values())+"end\n"
 assert all(Base.split(after)[1][k]==v for k,v in blocks.items())
 return after,{"all_old_blocks_byte_identical":list(blocks),"new_actions":{"2":"actual native external owner predicate","3":"physical public ordinary-F32 rank<=4 ownership eligibility"}}

CLIENT_SUPPORT = r'''
def _close_collected_tensor_session(native):
    """The registry owns only transport, which holds a weak owner reference."""
    if not native.closed:
        NativeSession.close(native)


class _OwnedGraphNativeSession(NativeSession):
    """Synchronize native Node preservation at every actual public mutation."""

    def __init__(self, owner, binary, **options):
        self._graph_owner = weakref.ref(owner)
        super().__init__(binary, **options)

    def _observed(self, operation, *args, **kwargs):
        owner = self._graph_owner()
        if owner is None:
            return operation(self, *args, **kwargs)
        with owner._gate:
            try:
                result = operation(self, *args, **kwargs)
            except BaseException:
                if self.closed:
                    owner._clear_native_graph_owners()
                raise
            if self.closed:
                owner._clear_native_graph_owners()
            elif not owner._closing_graph:
                owner._sync_native_graph_owners()
            return result

    def request(self, commands):
        # Always acquire the Session lock before NativeSession's transport lock,
        # including request()'s no_grad control-frame lock scope.
        return self._observed(NativeSession.request, commands)

    def exchange(self, body, *, expected_opcodes=None):
        return self._observed(NativeSession.exchange, body,
                              expected_opcodes=expected_opcodes)

    def _graph_probe(self, handle, action):
        # A read-only inspection uses the unchanged original transport directly.
        # It cannot create a holder and never changes thread/native grad mode.
        try:
            rows = NativeSession.exchange(
                self, encode_packet([(96, handle, 7, action)]),
                expected_opcodes=(96,))
        except BaseException:
            owner = self._graph_owner()
            if self.closed and owner is not None:
                owner._clear_native_graph_owners()
            raise
        if len(rows) != 1 or rows[0].payload or rows[0].value not in (0, 1):
            # A valid frame with an invalid ownership result is still a
            # protocol failure. Use the original abort path before discarding
            # preserved wrappers; no release command follows the closed pipe.
            try:
                with self._lock:
                    NativeSession._abort(self)
            finally:
                owner = self._graph_owner()
                if owner is not None:
                    owner._clear_native_graph_owners()
            raise ProtocolError("invalid native graph ownership response")
        return bool(rows[0].value)

    def close(self):
        owner = self._graph_owner()
        if owner is None:
            return NativeSession.close(self)
        with owner._gate:
            owner._closing_graph = True
            try:
                return NativeSession.close(self)
            finally:
                owner._clear_native_graph_owners()

    def __exit__(self, kind, error, traceback):
        owner = self._graph_owner()
        if owner is None:
            return NativeSession.__exit__(self, kind, error, traceback)
        with owner._gate:
            owner._closing_graph = True
            try:
                return NativeSession.__exit__(self, kind, error, traceback)
            finally:
                owner._clear_native_graph_owners()


'''

SESSION_METHODS = r'''    def _clear_native_graph_owners(self):
        self._closing_graph = True
        self._native_graph_owners.clear()
        finalizer = getattr(self, "_session_finalizer", None)
        if finalizer is not None:
            finalizer.detach()

    def _sync_native_graph_owners(self):
        if self._closing_graph or self.closed:
            self._clear_native_graph_owners()
            return
        if self._syncing_graph_owners:
            self._graph_sync_again = True
            return
        self._syncing_graph_owners = True
        try:
            while True:
                self._graph_sync_again = False
                nodes = list(self._grad_nodes.values())
                node = None
                try:
                    for node in nodes:
                        if node._lease is None:
                            continue
                        if self.native._graph_probe(node._lease, 2):
                            self._native_graph_owners[node._identity] = node
                        else:
                            self._native_graph_owners.pop(node._identity, None)
                finally:
                    # Drop temporary strong references inside the reentrancy
                    # guard. Their finalizers perform real native releases and
                    # request another pass when parent ownership then changes.
                    node = None
                    nodes.clear()
                if not self._graph_sync_again:
                    break
        finally:
            self._syncing_graph_owners = False
            if self.closed:
                self._clear_native_graph_owners()

    def _attach_native_tensor_finalizer(self, tensor):
        if tensor._graph_variable_finalizer is not None or tensor._rankn:
            return
        if self.native._graph_probe(tensor._handle, 3):
            tensor._graph_variable_finalizer = weakref.finalize(
                tensor, _release_native_graph_lease, weakref.ref(self),
                tensor._handle)

'''

def client_repair(Base,before):
 text=before;E=[]
 def change(old,new):
  nonlocal text
  text=Base.change(text,old,new,E)
 change("from ._native import MAX_BODY_BYTES, NativeError, NativeSession, Payload, ProtocolError, reference\n",
        "from ._native import MAX_BODY_BYTES, NativeError, NativeSession, Payload, ProtocolError, encode_packet, reference\n")
 change("self, _release_native_graph_lease, _session, _lease)",
        "self, _release_native_graph_lease, weakref.ref(_session), _lease)")
 change('''def _release_native_graph_lease(session, handle):
    with session._gate:
        if not session.closed:
            session._release_owned_public_reference(handle)
''','''def _release_native_graph_lease(session_ref, handle):
    session = session_ref()
    if session is None:
        return
    with session._gate:
        if not session.closed and not session._closing_graph:
            # Recheck the current descriptor at actual release time; a Tensor
            # may have changed its rank/type since it was first wrapped.
            if session.native._graph_probe(handle, 3):
                session._release_owned_public_reference(handle)
''')
 change('''            else:
                result._graph_variable_finalizer = weakref.finalize(
                    result, _release_native_graph_lease, session, row.value)
''','''            elif result._graph_variable_finalizer is None:
                raise ProtocolError("native accumulator variable has no admitted lifetime owner")
''')
 change('''            raise ProtocolError("native Node identity changed without a new generation")
        return result
''','''            raise ProtocolError("native Node identity changed without a new generation")
        session._sync_native_graph_owners()
        return result
''')
 change("class TensorSession:\n",CLIENT_SUPPORT+"class TensorSession:\n")
 change('''        self.native = NativeSession(binary, **options)
        self._gate = threading.RLock()
        self._tensors = weakref.WeakValueDictionary()
        self._grad_nodes = weakref.WeakValueDictionary()
        self._requires_partial_backward = False
''','''        self._gate = threading.RLock()
        self._tensors = weakref.WeakValueDictionary()
        self._grad_nodes = weakref.WeakValueDictionary()
        self._native_graph_owners = {}
        self._syncing_graph_owners = False
        self._graph_sync_again = False
        self._closing_graph = False
        self._requires_partial_backward = False
        self.native = _OwnedGraphNativeSession(self, binary, **options)
        self._session_finalizer = weakref.finalize(
            self, _close_collected_tensor_session, self.native)
''')
 change("    def get_deterministic_settings(self):\n",SESSION_METHODS+"    def get_deterministic_settings(self):\n")
 change('''        result._rankn = rankn
        self._tensors[handle] = result
        return result
''','''        result._rankn = rankn
        self._attach_native_tensor_finalizer(result)
        self._tensors[handle] = result
        return result
''')
 ast.parse(text)
 assert Base.inverse(text,E)==before
 return text,E

def apply(Base,bodies,tensor):
 target="native_f32_owned_graph_query_r46_v1"
 after,e=extend_query(Base,bodies[target])
 tensor_after,ce=client_repair(Base,tensor)
 return {target:after},{HELPER:external_owner(Base)},tensor_after,{"native_query":e,"client_edits":ce}
