"""Typed, conservative audit SSA dataflow; this never executes native code.

Every callee has an explicit effect contract. Counter values cannot branch,
escape, or become addresses. Memory separation and trap freedom stay explicit.
"""
import collections,itertools,json
def need(x,m):
    if not x:raise ValueError('audit phase projection: '+m)
def atom(*x):return frozenset((tuple(x),))
def const(x):return atom('constant',x)
def plain(t='u64'):return atom('plain',t)
BUF=atom('buffer');COUNTER=atom('counter');BOOL=plain('bool')
def normalize(values):
    values=set(values)
    if not values:return frozenset()
    if ('plain','u64') in values:
        values={x for x in values if x[0]!='constant' or type(x[1]) is bool}
    elif len([x for x in values if x[0]=='constant' and type(x[1]) is int])>16:
        values={x for x in values if x[0]!='constant' or type(x[1]) is bool};values.add(('plain','u64'))
    if ('plain','bool') in values:values={x for x in values if x[0]!='constant' or type(x[1]) is not bool}
    for role in ('descriptor','owner','data'):
        offsets={x[1] for x in values if x[0]==role}
        if None in offsets or len(offsets)>16:
            values={x for x in values if x[0]!=role};values.add((role,None))
    return frozenset(values)
def join(*values):return normalize(set().union(*values))
def has_counter(x):return any(a[0]=='counter' for a in x)
def isconst(x,v):return x==const(v)
def scalar(op,args):
    if op=='bool.and':
        if any(isconst(x,False) for x in args):return const(False)
        if isconst(args[0],True):return args[1]
        if isconst(args[1],True):return args[0]
    if op=='bool.or':
        if any(isconst(x,True) for x in args):return const(True)
        if isconst(args[0],False):return args[1]
        if isconst(args[1],False):return args[0]
    if has_counter(join(*args)):
        need(op=='int.add.wrap' and len(args)==2 and isconst(args[1],1),'counter used only by explicit +1');return COUNTER
    if all(all(v[0]=='constant' for v in a)for a in args):
        values=[]
        for combo in itertools.product(*args):
            v=[x[1]for x in combo]
            if op.startswith('compare.'):
                p=op[8:];x,y=v;z={'eq':x==y,'ne':x!=y,'lt':x<y,'le':x<=y,'gt':x>y,'ge':x>=y}[p]
            elif op=='bool.and':z=all(v)
            elif op=='bool.or':z=any(v)
            elif op=='bool.not':z=not v[0]
            elif op=='int.add.wrap':z=(v[0]+v[1])&((1<<64)-1)
            elif op=='int.sub.wrap':z=(v[0]-v[1])&((1<<64)-1)
            elif op=='int.mul.wrap':z=(v[0]*v[1])&((1<<64)-1)
            elif op=='bit.and':z=v[0]&v[1]
            elif op=='bit.or':z=v[0]|v[1]
            elif op=='int.shr.checked':need(v[1]<64,'checked shift');z=v[0]>>v[1]
            elif op=='int.shl.checked':need(v[1]<64 and v[0]<<v[1]<(1<<64),'checked shift');z=v[0]<<v[1]
            else:raise ValueError('unsupported phase operation '+op)
            values.append(('constant',z))
        return normalize(values)
    if op.startswith('compare.') or op.startswith('bool.'):return BOOL
    if op=='int.add.wrap':
        values=[]
        for x,y in itertools.product(*args):
            if x[0]=='constant':x,y=y,x
            if x[0]in('descriptor','owner','data'):
                k=(x[1]+y[1])&((1<<64)-1)if x[1]is not None and y[0]=='constant' else None;values.append((x[0],k))
            else:values.append(('plain','u64'))
        return normalize(values)
    return plain()

class Projection:
    def __init__(self,a,P,contracts):
        self.a=a;self.P=P;self.contracts=contracts
        self.definitions={('actual',n):b for n,b in a.items()}

    def run(self,root,*,entry=None,incoming=None,terminal=()):
        P=self.P;name,start,params,blocks=P.body_parse(self.a[root]);need(name==root,'complete declaration')
        entry=entry or start;terminal=set(terminal);resolutions={}
        for label,(_,lines) in blocks.items():
            for line in lines:
                m=P.ASSIGN.fullmatch(line)
                if m and m[2]=='call':
                    callee=json.loads(m[4])['function'];need(callee in self.a,'whole resolved callee')
                    resolutions[(('actual',root),callee)]=('actual',callee)
        typed=P.type_proof(('actual',root),self.a[root],self.definitions,resolutions)
        seed=incoming or tuple(BUF if t.endswith('buf') else plain(t)for _,t in blocks[entry][0])
        need(len(seed)==len(blocks[entry][0]),'exact entry role arity')
        states={entry:tuple(seed)};todo=collections.deque([entry]);iterations=0
        all_events={};all_returns={};cuts={};reads=set();writes=set();call_sites=set()

        def call(label,pos,callee,av):
            need(not any(has_counter(x)for x in av)or callee=='putw','counter cannot escape into a callee')
            if callee=='dptr':
                need(av[0]==BUF,'descriptor state origin');return atom('descriptor',0)
            if callee=='getw':
                need(av[0]==BUF,'word state origin');out=[]
                for v in av[1]:
                    if v[0]=='descriptor':
                        need(v[1]is not None and 0<=v[1]<=664 and v[1]%8==0,'complete fixed descriptor field read')
                        reads.add((label,pos,'descriptor',v[1]))
                        if v[1]==616:out.append(('counter',))
                        elif v[1]==576:out.extend(('constant',x)for x in range(4))
                        elif v[1]==0:out.extend(('constant',x)for x in range(5))
                        else:out.append(('plain','u64'))
                    elif v[0]=='data':
                        reads.add((label,pos,'saved-data',v[1]));out.append(('plain','u64'))
                    elif v[0]=='constant':
                        need(v[1]in(8,4088),'only declared immutable state header fields')
                        reads.add((label,pos,'state-header',v[1]));out.append(('constant',0)if v[1]==4088 else('plain','u64'))
                    else:raise ValueError('unclassified getw address '+repr(v))
                return normalize(out)
            if callee=='so_uget':
                need(av[0]==BUF and all(x[0]in('owner','constant')for x in av[1]),'owner rows have a separate assumed address region')
                reads.add((label,pos,'owner-region',None));return plain()
            if callee=='putw':
                need(av[0]==BUF and av[1]==atom('descriptor',616)and av[2]==COUNTER,'only explicit descriptor counter increment is written')
                writes.add((label,pos,'descriptor',616));return const(0)
            need(callee in self.contracts,'unadmitted callee '+callee)
            spec=self.contracts[callee];call_sites.add((label,pos,callee))
            need(spec['effects']in('readonly','counter-increments-and-error9','error9','version-live-readonly'),'explicit effect contract')
            if callee=='terror':need(av==(BUF,const(9)),'only exact error9 writer')
            role=spec['result']
            if role=='zero':return const(0)
            if role=='status09':return join(const(0),const(9))
            if role=='descriptor':return atom('descriptor',0)
            if role=='owner':return atom('owner',0)
            if role=='data':return atom('data',0)
            need(role=='word','known scalar contract result');return plain()

        def evaluate(label,values):
            bp,lines=blocks[label];env={v:x for(v,t),x in zip(bp,values)};events=[];relations={}
            for pos,line in enumerate(lines):
                j=P.JUMP.fullmatch(line);b=P.BRANCH.fullmatch(line);r=P.RET.fullmatch(line)
                if j:
                    vals=tuple(env[x]for x in P.words(j[2]));need(not any(has_counter(x)for x in vals),'counter escapes increment block')
                    return [(j[1],vals)],None,events
                if b:
                    cond=env[b[1]];need(not has_counter(cond),'phase branch inspects scratch')
                    edges=[]
                    for truth,dest,args in((True,b[2],b[3]),(False,b[4],b[5])):
                        if isconst(cond,not truth):continue
                        refined=dict(env)
                        if b[1]in relations:
                            op,left,right=relations[b[1]];x=env[left];y=env[right]
                            if len(y)==1 and next(iter(y))[0]=='constant' and type(next(iter(y))[1])is int:
                                k=next(iter(y))[1]
                                if all(v[0]=='constant' and type(v[1])is int for v in x):
                                    refined[left]=frozenset(v for v in x if isconst(scalar(op,(frozenset((v,)),y)),truth))
                                elif x==plain() and truth and op=='compare.lt' and 0<k<=16:
                                    refined[left]=normalize(('constant',v)for v in range(k))
                                elif x==plain() and truth and op=='compare.eq':refined[left]=const(k)
                                if not refined[left]:continue
                        vals=tuple(refined[x]for x in P.words(args));need(not any(has_counter(x)for x in vals),'counter escapes branch')
                        edges.append((dest,vals))
                    events.append(dict(position=pos,instruction=line,guarded_edges=[dict(target=d,arguments=[sorted(x,key=repr)for x in v])for d,v in edges]))
                    return edges,None,events
                if r:
                    vals=tuple(env[x]for x in P.words(r[1]));need(not any(has_counter(x)for x in vals),'phase result depends on counter')
                    return [],vals,events
                m=P.ASSIGN.fullmatch(line);out,op=m[1],m[2];av=tuple(env[x]for x in P.words(m[3]));extra=json.loads(m[4])if m[4]else{}
                if op=='const':value=const(extra['value'])
                elif op=='call':value=call(label,pos,extra['function'],av)
                elif op=='select':
                    need(not has_counter(av[0]),'counter selects a value')
                    value=av[1]if isconst(av[0],True)else av[2]if isconst(av[0],False)else join(av[1],av[2])
                elif op=='int.cast':
                    need(len(P.params(out))==1 and P.params(out)[0][1]in('u64','usize'),'only identity-width phase casts')
                    value=av[0]
                else:value=scalar(op,av)
                outputs=P.params(out)if out!='_'else()
                need(len(outputs)==1,'one scalar result in selected phases')
                if op.startswith('compare.'):
                    names=P.words(m[3]);relations[outputs[0][0]]=(op,names[0],names[1])
                env[outputs[0][0]]=value
                events.append(dict(position=pos,instruction=line,arguments=[sorted(x,key=repr)for x in av],result=sorted(value,key=repr)))
            raise ValueError('missing phase terminator')

        while todo:
            label=todo.popleft();iterations+=1;need(iterations<=20000,'independent finite lattice budget')
            if label in terminal:cuts[label]=states[label];continue
            edges,ret,events=evaluate(label,states[label]);all_events[label]=events
            if ret is not None:all_returns[label]=ret
            for dest,values in edges:
                need(dest in blocks and len(values)==len(blocks[dest][0]),'whole actual edge')
                old=states.get(dest);new=values if old is None else tuple(join(x,y)for x,y in zip(old,values))
                if old!=new:states[dest]=new;todo.append(dest)
        need(all_returns or cuts,'complete return or explicit phase boundary')
        all_events={};all_returns={};cuts={}
        for label,values in states.items():
            if label in terminal:cuts[label]=values;continue
            edges,ret,events=evaluate(label,values);all_events[label]=events
            if ret is not None:all_returns[label]=ret
            for dest,actual in edges:
                need(all(join(x,y)==y for x,y in zip(actual,states[dest])),'every edge belongs to final invariant')
        def serial(values):return [sorted(v,key=repr)for v in values]
        return dict(status='PASS_COMPLETE_TYPED_PHASE_COUNTER_NONINTERFERENCE',function=root,
            body=P.pin(self.a[root]),entry=entry,terminal_blocks=sorted(terminal),
            iterations=iterations,whole_type_map=typed,
            reachable_blocks={k:dict(incoming=serial(states[k]),instructions=all_events.get(k,[]))for k in sorted(states)},
            returns={k:serial(v)for k,v in sorted(all_returns.items())},
            phase_boundaries={k:serial(v)for k,v in sorted(cuts.items())},
            all_reads=[list(x)for x in sorted(reads,key=repr)],
            direct_counter_writes=[list(x)for x in sorted(writes,key=repr)],
            callee_contract_sites=[dict(block=b,position=p,callee=c,contract=self.contracts[c])for b,p,c in sorted(call_sites)],
            original_guard_untouched=True,native_executed=False,
            required_address_invariant='Distinct descriptor fields, saved-data allocations, owner rows and command error word do not alias; all reached loads are valid.',
            required_callee_contracts_discharged_here=False)
