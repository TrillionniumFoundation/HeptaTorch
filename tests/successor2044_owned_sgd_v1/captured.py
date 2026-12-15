"""Original SGD replay over fully retained native frames and eight Owner tables."""
import itertools
import struct
import types
import traceback

from common import HERE, module, need, sha, write
from failure_capture import preserve as preserve_failure

PINS = {
    'support/native.py':'42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883',
    'support/arena.py':'9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45',
    'controls-original.py':'43fbb5a3abb62125191266f7eec9d020717ae9f6388c171edbda6957dda255a8',
    'replay-original.py':'ea748d4100b539e0144f032ca301b4886d0f9520c36676c980279e0bbc9bc034',
}

def framework():
    loaded={name:module(HERE/name,'owned_sgd_'+name.replace('/','_').replace('.','_').replace('-','_'),pin)
            for name,pin in PINS.items()}
    native=loaded['support/native.py']
    wire,observer=native.framework()
    class LimitedSession(wire.Session):
        def __init__(self,binary,**kwargs):
            need('address_limit' not in kwargs,'single original64MiB address limit')
            super().__init__(binary,address_limit=64<<20,**kwargs)
        def read_exact(self,fd,count,timeout=10):
            # Preserve the original optimizer OwnerSession10-second read budget.
            return super().read_exact(fd,count,timeout=timeout)
    bounded=types.SimpleNamespace(**vars(wire))
    bounded.Session=LimitedSession
    return types.SimpleNamespace(native=native,wire=bounded,observer=observer,
        arena=loaded['support/arena.py'],codec=loaded['controls-original.py'],
        Replay=loaded['replay-original.py'].Replay)


def physical_query(context, state, request, result):
    """Independently cross-check ordinary F32 replies against complete Owner bytes."""
    if not state['bytes']:
        return None
    memory=context.observer.Memory(state['bytes'])
    arena=context.arena.inspect(memory)
    tables=context.arena.live_tables(memory)
    proof=dict(owner_sha256=sha(state['bytes']),owner_bytes=len(state['bytes']),
        arena=arena,live_tables={kind:{str(k):list(v)for k,v in rows.items()}for kind,rows in tables.items()})
    if len(result)!=1:
        return proof
    count=struct.unpack_from('<Q',request,8)[0]
    if count!=1:
        return proof
    op,token,*_=struct.unpack_from('<8Q',request,32)
    if op not in (10,13):
        return proof
    public=memory.row(1,token)
    node=memory.node(public[6])
    need(node[24]==token and node[25]>0 and node[30]==node[38]==1,'live actual public descriptor')
    need(node[0]<=4 and node[72]==0,'selected ordinary F32 rank0..4 query')
    storage,data=memory.storage(node[27])
    version=memory.row(3,node[28])
    if op==13:
        expected=(node[0],node[1],node[4],*node[12:16],*node[16:20],node[27],node[28],version[2],node[29],len(data))
        need(struct.unpack('<16Q',result[0]['payload'])==expected,'wire metadata equals all sixteen actual descriptor/Storage/Version fields')
    else:
        logical=bytearray()
        shape=node[12:12+node[0]]
        strides=node[16:16+node[0]]
        for index in itertools.product(*(range(size)for size in shape)):
            offset=node[29]+4*sum(i*s for i,s in zip(index,strides))
            need(0<=offset<=len(data)-4,'complete logical scalar address')
            logical.extend(data[offset:offset+4])
        need(result[0]['payload']==logical and result[0]['value']==node[1], 'raw numeric wire payload equals actual complete logical Storage read')
    proof['ordinary_query']=dict(token=token,node=public[6],incarnation=node[40],
        descriptor=list(node),storage=list(storage),version=list(version),opcode=op)
    return proof


class SessionAdapter:
    def __init__(self,context,record):
        self.context,self.record=context,record
        self.active=None
        self.owner_reads=0

    def __getattr__(self,name):
        return getattr(self.record.session,name)

    def owner(self):
        self.owner_reads+=1
        return self.record.owner('original-rollback-owner-'+str(self.owner_reads),True)

    def exchange(self,request):
        need(self.active is not None,'every original exchange has a fixed command/status context')
        label,expected,commands=self.active
        converted=[tuple(self.context.wire.Payload(v.data)if isinstance(v,self.context.codec.Blob)else v
                         for v in command)for command in commands]
        need(request==self.context.wire.packet(converted),'original full packet equals independent retained wire encoder')
        frame=self.record.session.frames+1
        before=self.record.owner('frame-'+str(frame)+'-before',True)
        response=self.record.session.exchange(request)
        observed,legacy=self.context.codec.decode(response)
        modern_status,modern=self.context.wire.parse(response)
        need(observed==modern_status and legacy==[dict(code=x['opcode'],value=x['value'],payload=x['payload'])for x in modern], 'both complete original protocol decoders agree')
        after=self.record.owner('frame-'+str(frame)+'-after',True)
        entry=dict(frame=frame,label=label,expected_status=expected,observed_status=observed,
            commands=len(commands),request_sha256=sha(request),response_sha256=sha(response),
            owner_before_sha256=sha(before['bytes']),owner_after_sha256=sha(after['bytes']))
        if expected:
            need(before==after and not legacy and observed==expected,'entire original committed Owner unchanged on rejected frame')
            self.record.rollback_bytes+=before['length']
            entry.update(rollback=True,owner_length=before['length'])
        self.record.frames.append(entry)
        physical=physical_query(self.context,after,request,modern if not observed else [])
        if physical is not None:
            physical.update(frame=frame,phase='after-frame')
            self.record.structural.append(physical)
        return response


def new_case(context,binary,directory,*,replay_session=None):
    record=context.native.CapturedRun(context.wire,context.observer,binary,directory,
        session=replay_session,persist=replay_session is None)
    session=SessionAdapter(context,record)
    class Check(context.codec.Check):
        def run(self,commands,status=0,label=''):
            need(session.active is None,'no nested mutable frame context')
            session.active=(label,status,commands)
            try:
                return super().run(commands,status,label)
            finally:
                session.active=None
    check=Check(session)
    return record,check,context.Replay(check,context.codec,'optimizer')


def tensor_public_count(memory,token,row):
    node=memory.node(row[6])
    need(node[24]==token and node[38]==1,'live Tensor row binds its actual descriptor')
    raw=node[25]
    if raw in(0,1):
        return raw
    count=raw&0xffffffff
    need(raw>>32==1 and count>=2,'exact native_softmin_protocol_public_count encoding')
    return count


def public_release_tokens(context,memory,kind):
    """Match actual public_saved/public_hold roles, never release graph internals."""
    rows=context.arena.live_tables(memory)[str(kind)]
    selected=[];internal=[]
    for token,row in sorted(rows.items()):
        if kind==1:
            if tensor_public_count(memory,token,row)==0:
                internal.append(token)
                continue
        elif kind==5:
            # The real public_saved gate requires row+56 to own a private
            # 128-byte Saved description. Internal graph Saved rows have0.
            if row[7]==0:
                internal.append(token)
                continue
            hold=memory.row(6,row[7])
            storage,payload=memory.storage(hold[2])
            need(hold[3]==1 and storage[3]==len(payload)==128,
                 'the actual public Saved128 metadata owner, not an internal graph Saved')
        elif kind==6:
            # public_hold accepts only row+24==0; descriptor/geometry/graph
            # private Holds retain1 and are released by their actual owners.
            need(row[3]in(0,1),'exact public/private Hold role')
            if row[3]!=0:
                internal.append(token)
                continue
            memory.storage(row[2])
        selected.append(token)
    return selected,internal


def reclaim(context,record,check):
    """Drop only real public objects, then require all eight tables reclaimed."""
    phases=[]
    for kind,command in ((8,78),(5,48),(6,45),(4,44),(1,41)):
        state=record.owner('reclaim-kind-'+str(kind)+'-inventory',True)
        if not state['bytes']:
            continue
        memory=context.observer.Memory(state['bytes'])
        tokens,internal=public_release_tokens(context,memory,kind)
        for token in tokens:
            current=record.owner('reclaim-token-'+str(token)+'-precondition',True)
            current_memory=context.observer.Memory(current['bytes'])
            live,_=public_release_tokens(context,current_memory,kind)
            need(token in live,'an actual public token is released exactly once')
            count=tensor_public_count(current_memory,token,current_memory.row(1,token))if kind==1 else 1
            for occurrence in range(count):
                check.one(command,token,label='complete public kind'+str(kind)+' release')
                if kind==1:
                    observed=record.owner('reclaim-token-'+str(token)+'-released-'+str(occurrence+1),True)
                    memory_after=context.observer.Memory(observed['bytes'])
                    tensors=context.arena.live_tables(memory_after)['1']
                    remaining=tensor_public_count(memory_after,token,tensors[token])if token in tensors else 0
                    need(remaining==count-occurrence-1,'one real public reference released; private owners remain independent')
        phases.append(dict(kind=kind,opcode=command,public_tokens=tokens,
                           internal_tokens_left_for_actual_owner_release=internal))
    check.audit()
    last=record.owner('complete-final-eight-table-reclamation',True)
    memory=context.observer.Memory(last['bytes'])
    identity=context.arena.inspect(memory,reclaimed=True)
    return dict(phases=phases,final_owner_sha256=sha(last['bytes']),final_owner_bytes=len(last['bytes']),
                complete_eight_tables_reclaimed=True,persistent_arena=identity)


def run_original(context,binary,directory,index,reference,*,replay_session=None):
    record,check,replay=new_case(context,binary,directory,replay_session=replay_session)
    row=dict(case=reference['case'],original_index=index,status='RUNNING',
             original_recipe_and_comparison_body_unchanged=True,Version_exceptions_allowed=0)
    try:
        row['details']=replay.optimizer_case(index,reference['observation'])
        row['reclamation']=reclaim(context,record,check)
        record.finish()
        row['status']='PASS_REAL_OWNED_SGD_ORIGINAL_RECIPE'
    except BaseException as error:
        row.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        if replay_session is None:
            try:
                row['failure_child_receipt']=preserve_failure(record)
            except BaseException as closing:
                row['failure_capture_error']=repr(closing)
        raise
    finally:
        row.update(frames=len(check.frames),original_frames=check.frames,exact_comparisons=check.comparisons,
            rollback_bytes=check.rollback_bytes,full_owner_captures=len(record.owners),
            full_owner_objects=len(record.owner_objects),structural_frames=len(record.structural))
        if replay_session is None:
            write(directory/'case-report.json',row)
    return row,record
