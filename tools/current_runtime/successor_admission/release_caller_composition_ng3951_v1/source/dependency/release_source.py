"""Exact typed transitions for the four loops of so_extent_release.

The contracts describe an admitted sorted free list and an owned released
interval.  The source's range checks do not themselves establish ownership.
"""
import copy
import hashlib
import json
import address_word_derivation as E
import allocator_loop_derivation as L

C, add, sub, mul = E.constant, E.add, E.subtract, E.multiply
need = E.need

def bounded(name, lo, hi):
    return E.V('u64', ('var', name), lo, hi)

def physical(a):
    return add(C(E.H), a)

def base(s):
    return add(C(128), mul(C(512), s))

def row(s, j):
    return add(base(s), mul(C(16), j))

class Summary:
    def __call__(self, name, args, memory):
        if name == 'so_uget':
            return memory.read(args[0], physical(args[1]))
        if name == 'so_uput':
            memory.write(args[0], physical(args[1]), C(8), ('word', args[2].term), name)
            return C(0)
        if name == 'so_extent_remove':
            owner, index = args
            slots = memory.read(owner, physical(C(16)))
            count = memory.read(owner, physical(C(32)))
            memory.write(owner, physical(row(slots, index)), mul(C(16), sub(count, index)),
                         ('delete_extent_suffix', index.term, count.term),
                         'so_extent_remove:conditional-enclosing-footprint')
            memory.write(owner, physical(C(32)), C(8), ('word', sub(count, C(1)).term),
                         'so_extent_remove:conditional-count-postword')
            return C(0)
        raise ValueError('unmodeled callee '+name)

SUMMARY = Summary()

class Spec:
    def __init__(self, initial):
        self.memory=L.Memory(initial)
        self.events=[]
        self.guards=[]
    def call(self, name, *args):
        value=SUMMARY(name, args, self.memory)
        self.events.append(dict(callee=name, arguments=args, result=value))
        return value
    def branch(self, condition, truth):
        if E.is_constant(condition):
            need(condition.term[1] is truth, 'consistent constant specification guard')
            return
        if not any(L.normal(g)==L.normal(condition.term) and t==truth for g,t in self.guards):
            self.guards.append((condition.term, truth))
    def fork(self):
        return copy.deepcopy(self)
    def end(self, value=None, target=None, args=()):
        out=dict(kind='return' if target is None else 'cut', guards=self.guards,
                 events=self.events, writes=self.memory.writes)
        if target is None:out['value']=value
        else:out.update(target=target,arguments=tuple(args))
        return out

def prove(bodies):
    source=bodies['so_extent_release']
    signatures=L.callsignatures(bodies)
    w=E.variable('owner','mutbuf')
    S=bounded('slots',4,65536)
    P=bounded('pool',16,1<<30)
    F=bounded('free_count',0,65537)
    J=bounded('index',0,65537)
    need(F.lo == 0 and F.hi == S.hi + 1, 'free-count domain covers S+1')
    need(J.lo == 0 and J.hi >= F.hi, 'scan-index domain includes the maximum exhausted counter')
    Q=bounded('release_offset',0,1<<30)
    N=bounded('release_length',16,1<<30)
    EQ=bounded('extent_offset',0,1<<30)
    EN=bounded('extent_length',16,1<<30)
    NQ=bounded('next_extent_offset',0,1<<30)
    NN=bounded('next_extent_length',16,1<<30)
    PREQ=bounded('previous_extent_offset',0,1<<30)
    PREN=bounded('previous_extent_length',16,1<<30)
    KEEP=bounded('continue_insertion',0,1)
    B=base(S)
    initial=[(w,physical(C(16)),S),(w,physical(C(24)),P),(w,physical(C(32)),F),
             (w,physical(row(S,J)),EQ),(w,physical(add(row(S,J),C(8))),EN),
             (w,physical(row(S,add(J,C(1)))),NQ),
             (w,physical(add(row(S,add(J,C(1))),C(8))),NN),
             (w,physical(row(S,sub(J,C(1)))),PREQ),
             (w,physical(add(row(S,sub(J,C(1))),C(8))),PREN)]
    results={}
    def check(label,args,expected,*,start=None,cuts=()):
        actual=L.segment(source,args,signatures,SUMMARY,start=start,cuts=cuts,initial=initial)
        L.match(actual,expected,label)
        results[label]=actual

    # The entry is checked for all unsigned input q/n. Admitted successful
    # paths derive q+n <= P and alignment before any free-list mutation.
    QR=bounded('release_offset',0,E.MAX)
    NR=bounded('release_length',0,E.MAX)
    z=Spec(initial);z.branch(E.compare('eq',NR,C(0)),True)
    nz=Spec(initial);nz.branch(E.compare('eq',NR,C(0)),False)
    p=nz.call('so_uget',w,C(24))
    invalid=E.bool_or(E.bool_or(E.bool_or(E.compare('gt',QR,p),
                 E.compare('gt',NR,sub(p,QR))),
                 E.compare('ne',E.bit_and(QR,C(15)),C(0))),
                 E.compare('ne',E.bit_and(NR,C(15)),C(0)))
    bad=nz.fork();bad.branch(invalid,True)
    good=nz.fork();good.branch(invalid,False)
    good.call('so_uget',w,C(16));good.call('so_uget',w,C(32))
    check('entry',[w,QR,NR],[z.end(C(0)),bad.end(C(9)),
          good.end(target='b5',args=[w,QR,NR,B,F,C(0)])],cuts=['b5'])

    # First scan: disallow overlap with every existing free extent.
    exhausted=Spec(initial);exhausted.branch(E.compare('lt',J,F),False)
    present=Spec(initial);present.branch(E.compare('lt',J,F),True)
    present.call('so_uget',w,row(S,J));present.call('so_uget',w,add(row(S,J),C(8)))
    intersects=L.bool_and(E.compare('lt',Q,add(EQ,EN)),E.compare('lt',EQ,add(Q,N)))
    overlap=present.fork();overlap.branch(intersects,True)
    apart=present.fork();apart.branch(intersects,False)
    check('overlap-loop',[w,Q,N,B,F,J],[
          exhausted.end(target='b10',args=[w,Q,N,B,F,C(0)]),overlap.end(C(9)),
          apart.end(target='b5',args=[w,Q,N,B,F,add(J,C(1))])],start='b5',cuts=['b5','b10'])

    # Second scan: coalesce left/right adjacency or start ordered insertion.
    exhausted=Spec(initial);exhausted.branch(E.compare('lt',J,F),False)
    exhausted.call('so_uget',w,C(16))
    full=exhausted.fork();full.branch(E.compare('ge',F,add(S,C(1))),True)
    room=exhausted.fork();room.branch(E.compare('ge',F,add(S,C(1))),False)
    paths=[full.end(C(9)),room.end(target='b24',args=[w,Q,N,B,F,F,C(1)])]
    present=Spec(initial);present.branch(E.compare('lt',J,F),True)
    present.call('so_uget',w,row(S,J));present.call('so_uget',w,add(row(S,J),C(8)))
    left=present.fork();left.branch(E.compare('eq',add(EQ,EN),Q),True)
    noleft=present.fork();noleft.branch(E.compare('eq',add(EQ,EN),Q),False)
    right=noleft.fork();right.branch(E.compare('eq',add(Q,N),EQ),True)
    right.call('so_uput',w,row(S,J),Q)
    right.call('so_uput',w,add(row(S,J),C(8)),add(EN,N))
    paths.append(right.end(C(0)))
    neither=noleft.fork();neither.branch(E.compare('eq',add(Q,N),EQ),False)
    paths.append(neither.end(target='b10',args=[w,Q,N,B,F,add(J,C(1))]))
    last=left.fork();last.branch(E.compare('lt',add(J,C(1)),F),False)
    last.call('so_uput',w,add(row(S,J),C(8)),add(EN,N))
    paths.append(last.end(C(0)))
    nextrow=left.fork();nextrow.branch(E.compare('lt',add(J,C(1)),F),True)
    nextrow.call('so_uget',w,row(S,add(J,C(1))))
    leftonly=nextrow.fork();leftonly.branch(E.compare('eq',add(Q,N),NQ),False)
    leftonly.call('so_uput',w,add(row(S,J),C(8)),add(EN,N))
    paths.append(leftonly.end(C(0)))
    both=nextrow.fork();both.branch(E.compare('eq',add(Q,N),NQ),True)
    both.call('so_uget',w,add(row(S,add(J,C(1))),C(8)))
    both.call('so_extent_remove',w,add(J,C(1)))
    both.call('so_uput',w,add(row(S,J),C(8)),add(add(EN,N),NN))
    paths.append(both.end(C(0)))
    check('adjacency-loop',[w,Q,N,B,F,J],paths,start='b10',cuts=['b10','b24'])

    # Backward insertion retains all untouched rows and shifts a suffix.
    enter=L.bool_and(E.compare('gt',J,C(0)),E.compare('eq',KEEP,C(1)))
    done=Spec(initial);done.branch(enter,False)
    done.call('so_uput',w,row(S,J),Q)
    done.call('so_uput',w,add(row(S,J),C(8)),N)
    done.call('so_uput',w,C(32),add(F,C(1)))
    move=Spec(initial);move.branch(enter,True)
    move.call('so_uget',w,row(S,sub(J,C(1))))
    stop=move.fork();stop.branch(E.compare('lt',PREQ,Q),True)
    shift=move.fork();shift.branch(E.compare('lt',PREQ,Q),False)
    shift.call('so_uput',w,row(S,J),PREQ)
    shift.call('so_uget',w,add(row(S,sub(J,C(1))),C(8)))
    shift.call('so_uput',w,add(row(S,J),C(8)),PREN)
    check('insertion-loop',[w,Q,N,B,F,J,KEEP],[done.end(target='b30',args=[w,B,C(0)]),
          stop.end(target='b24',args=[w,Q,N,B,F,J,C(0)]),
          shift.end(target='b24',args=[w,Q,N,B,F,sub(J,C(1)),KEEP])],start='b24',cuts=['b24','b30'])

    # Final forward coalescing decreases F-I on both transitions.
    stage=Spec(initial);stage.call('so_uget',w,C(32))
    end=stage.fork();end.branch(E.compare('lt',add(J,C(1)),F),False)
    pair=stage.fork();pair.branch(E.compare('lt',add(J,C(1)),F),True)
    pair.call('so_uget',w,row(S,J));pair.call('so_uget',w,add(row(S,J),C(8)))
    pair.call('so_uget',w,row(S,add(J,C(1))))
    separate=pair.fork();separate.branch(E.compare('eq',add(EQ,EN),NQ),False)
    merge=pair.fork();merge.branch(E.compare('eq',add(EQ,EN),NQ),True)
    merge.call('so_uget',w,add(row(S,add(J,C(1))),C(8)))
    merge.call('so_uput',w,add(row(S,J),C(8)),add(EN,NN))
    merge.call('so_extent_remove',w,add(J,C(1)))
    check('coalescing-loop',[w,B,J],[end.end(C(0)),
          separate.end(target='b30',args=[w,B,add(J,C(1))]),
          merge.end(target='b30',args=[w,B,J])],start='b30',cuts=['b30'])

    _,_,_,blocks=E.parse(source)
    expected={(label,i)for label,(_,instructions)in blocks.items()for i in range(len(instructions))}
    visited={tuple(p)for result in results.values()for p in result['visited']}
    need(visited==expected,'every complete release source instruction is covered')
    return dict(schema='heptatorch.extent-release.typed-source-transitions.v2',
        status='PASS_CONDITIONAL_COMPLETE_RELEASE_TRANSITIONS',
        source=dict(bytes=len(source),sha256=hashlib.sha256(source).hexdigest()),
        complete_blocks=len(blocks),complete_instructions=len(expected),
        complete_segments=L.payload(results),all_typed_source_instructions_covered=True,
        four_loop_cutpoints=['b5','b10','b24','b30'],
        induction_domains=dict(slots=[S.lo,S.hi],free_count=[F.lo,F.hi],generic_counter=[J.lo,J.hi],
            scan='0 <= j <= F <= S+1; includes j=F=65537 exhaustion',
            accessed_free_row='j < F implies j <= S',
            insertion='0 <= j <= F <= S',coalescing='0 <= j < F <= S+1'),
        source_transition_step_budget=4096,source_guard_depth_budget=128,
        modular_contracts=['eight-byte little-endian so_uget/so_uput at H+offset',
                           'valid-index so_extent_remove: ordered suffix deletion, count decrement, bounded metadata writes'],
        global_premises=['admitted stable owner layout: S in [4,65536], P in [16,2^30], F in [0,S+1]',
                         'free extents positive, 16-byte aligned, within P, sorted and pairwise disjoint',
                         'released positive interval is exclusively owned or newly added pool tail',
                         'caller removes the released interval from live/pending reservations upon success',
                         'all accessed metadata bytes belong to the admitted owner'],
        native_executed=False,source33_admitted=False,whole_original35_qualified=False,
        global_memory_induction_complete=False)
