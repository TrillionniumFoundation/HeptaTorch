"""Conservative typed origins. Unknown addresses never imply separation.

An origin names a source value occurrence, not an equal value across repeated
executions. No result identity, nontrapping or alias theorem is supplied here.
"""
import collections
import itertools
WIDTH={'u8':8,'u16':16,'u32':32,'u64':64,'usize':64,'bool':1}
CAP=32

def union(*values):
    if any(v is None for v in values):return None
    result=frozenset().union(*values)
    return result if len(result)<=CAP else None

def singleton(base,offset=0):return frozenset(((base,offset),))
def term_sort(term):return(term[0]is not None,term[0]or'',term[1])

def transfer(model,ident,states):
    node=model['nodes'][ident]
    if node['kind']in('entry','phi'):
        values=[states[r['source']]for r in node['incoming']]
        if node['kind']=='entry':values.append(singleton('parameter:'+ident))
        return union(*values)
    ins=model['instructions'][node['instruction_index']];op=ins['operation']
    args=[states[r]for r in ins['arguments']];opaque=singleton('result:'+ident)
    width=WIDTH.get(node['type']);mask=(1<<width)-1 if width is not None else None
    if op=='const':return singleton(None,int(ins['attributes']['value']))
    if op in('call','buffer.load','buffer.len','buffer.try_new'):return opaque
    if op in('borrow.mut','borrow.read'):return args[0]
    if op=='select':return union(args[1],args[2])
    if any(v is None for v in args):return None
    if any(not v for v in args):return frozenset()
    if op=='int.cast':
        source_width=WIDTH[ins['argument_types'][0]];result=frozenset()
        for base,offset in args[0]:
            value=singleton(None,offset&mask)if base is None else(singleton(base,offset)if source_width==width else opaque)
            result=union(result,value)
        return result
    if op.startswith('compare.')or op.startswith('bool.'):return opaque
    if len(args)!=2 or width is None:return opaque
    result=frozenset()
    for left,right in itertools.product(*args):
        lb,lv=left;rb,rv=right;value=opaque
        if op in('int.add.wrap','int.add.checked')and(lb is None or rb is None):
            if lb is None and rb is None:
                total=lv+rv;value=singleton(None,total&mask)if op.endswith('.wrap')or total<=mask else opaque
            else:
                base,offset=(rb,rv+lv)if lb is None else(lb,lv+rv)
                value=singleton(base,offset&mask)
        elif op=='int.sub.wrap'and rb is None:value=singleton(lb,(lv-rv)&mask)
        elif lb is None and rb is None:
            number=None
            if op=='int.mul.wrap':number=(lv*rv)&mask
            elif op=='int.mul.checked'and lv*rv<=mask:number=lv*rv
            elif op=='int.div.checked'and rv:number=lv//rv
            elif op=='int.rem.checked'and rv:number=lv%rv
            elif op=='int.shl.checked'and rv<width and lv<<rv<=mask:number=lv<<rv
            elif op=='int.shr.checked'and rv<width:number=lv>>rv
            elif op=='bit.and':number=lv&rv
            elif op=='bit.or':number=lv|rv
            elif op=='bit.xor':number=lv^rv
            if number is not None:value=singleton(None,number)
        result=union(result,value)
    return result

def compute(model):
    nodes=model['nodes'];states={n:frozenset()for n in nodes};dependents=collections.defaultdict(set)
    for ident,node in nodes.items():
        refs=[r['source']for r in node['incoming']]if node['kind']in('entry','phi')else model['instructions'][node['instruction_index']]['arguments']
        for ref in refs:dependents[ref].add(ident)
    queue=collections.deque(nodes);pending=set(nodes);updates=steps=0;widened=[]
    bound=len(nodes)+(CAP+1)*sum(len(v)for v in dependents.values())
    while queue:
        ident=queue.popleft();pending.remove(ident);steps+=1
        assert steps<=bound,'finite monotone origin lattice work bound'
        value=union(states[ident],transfer(model,ident,states))
        if value==states[ident]:continue
        if value is None and states[ident]is not None:widened.append(ident)
        states[ident]=value;updates+=1
        for successor in sorted(dependents[ident]):
            if successor not in pending:queue.append(successor);pending.add(successor)
    return states,dict(status='PASS_COMPLETE_MONOTONE_ORIGIN_FIXPOINT',nodes=len(nodes),processed=steps,
                       finite_work_bound=bound,updates=updates,widened_unknown_nodes=sorted(widened),expression_cap=CAP,
                       branch_reachability_pruning=False,repeated_dynamic_result_identity_assumed=False,
                       checked_operations_not_certified_nontrapping=True,protected_field_preservation_proved=False)

def describe(model,ref,value):
    if value is None:return dict(reference=ref,type=model['nodes'][ref]['type'],status='WIDENED_UNKNOWN',may_alias_protected_fields=True)
    if not value:return dict(reference=ref,type=model['nodes'][ref]['type'],status='UNRESOLVED_EQUATION',may_alias_protected_fields=True)
    terms=[]
    for base,offset in sorted(value,key=term_sort):
        row=dict(origin=base,offset_modulo_width=offset)
        if base and base.startswith('result:'):
            node=model['nodes'][base[7:]];ins=model['instructions'][node['instruction_index']]
            row.update(operation=ins['operation'],arguments=ins['arguments'])
            if 'resolved_target'in ins:row['resolved_target']=ins['resolved_target']
        terms.append(row)
    return dict(reference=ref,type=model['nodes'][ref]['type'],status='SOURCE_ORIGIN_EQUATIONS',terms=terms,may_alias_protected_fields=True)
