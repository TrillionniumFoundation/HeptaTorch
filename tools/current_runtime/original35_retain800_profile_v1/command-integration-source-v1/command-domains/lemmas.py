"""Complete read-only source postconditions; original actual tests still required."""
import hashlib
import itertools
import json
import re

def need(value,message):
    if not value:raise ValueError('current command source lemma: '+message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def readonly_closure(bodies,root,G):
    allowed={'const','call','compare.eq','compare.ne','compare.lt','compare.le',
             'compare.gt','compare.ge','bool.or','bool.and','bool.not','select',
             'int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or',
             'int.cast','int.div.checked','int.rem.checked','int.shl.checked',
             'int.shr.checked','buffer.load'}
    pending=[root];seen={};loads=[];calls={}
    while pending:
        name=pending.pop()
        if name in seen:continue
        need(name in bodies,'every complete transitive callee supplied')
        actual,entry,blocks=G.parse(bodies[name]);need(actual==name,'complete declaration')
        seen[name]=dict(bytes=len(bodies[name]),sha256=sha(bodies[name]));calls[name]=[]
        for label,(_,lines)in blocks.items():
            for index,line in enumerate(lines):
                if G.EDGE.fullmatch(line)or re.fullmatch(r'  ret\([A-Za-z_][A-Za-z0-9_]*\)\n',line):
                    need(index==len(lines)-1,'final terminator');continue
                match=G.ASSIGN.fullmatch(line);need(match is not None,'every SSA instruction parsed')
                op=match[3];need(op in allowed,'read-only operation: '+op)
                extra=json.loads(match[5])if match[5]else{}
                if op=='buffer.load':
                    need(name in('getw','so_uget'),'only complete primitive loads memory')
                    loads.append(dict(function=name,block=label,instruction=line))
                if op=='call':
                    need(set(extra)=={'function'},'one static callee')
                    callee=extra['function'];calls[name].append(callee);pending.append(callee)
    done=set()
    def acyclic(name,stack):
        need(name not in stack,'acyclic transitive calls')
        if name in done:return
        for child in calls[name]:acyclic(child,stack+(name,))
        done.add(name)
    acyclic(root,())
    return dict(root=root,complete_function_count=len(seen),complete_functions=seen,
                all_instructions_parsed=True,only_memory_operation='buffer.load',
                no_state_error_write_allocation_or_tensor_kernel=True,
                acyclic_static_call_graph=True,primitive_loads=loads,
                actual_memory_trap_numeric_and_resource_observations_still_required=True)

class Unknown:
    def __init__(self,name):self.name=name

def f64_geometry_excludes_original_dtypes(bodies,G,root='f64ad_geometry'):
    allowed=('f64ad_geometry','halfad2774_geometry','ranknmmad3128_basic','owned_rankn_adam_basic','ranknf64suffix_basic')
    need(root in allowed,'explicit complete typed predicate')
    closure=readonly_closure(bodies,root,G)
    name,entry,blocks=G.parse(bodies[root])
    need(name==root and set(blocks) in ({'start','inline','no'},{'start','metadata','no'}),'complete typed predicate blocks')
    first=G.ASSIGN.fullmatch(blocks['start'][1][0]);need(first is not None and first[3]=='call','complete structural prerequisite')
    structural=json.loads(first[5])['function']
    dtypes=range(4)if root in allowed[:2]else(1,2,3)
    _,_,other=G.parse(bodies[structural]);returns=[]
    for label,(_,lines)in other.items():
        if not lines[-1].startswith('  ret('):continue
        ret=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',lines[-1])[1]
        literal=re.fullmatch(r'  '+re.escape(ret)+r':u64 = const\(\) \{"value":([01])\}\n',lines[-2])
        need(literal is not None,'all structural returns explicit zero or one');returns.append(int(literal[1]))
    need(set(returns)=={0,1},'entire structural return partition');cases=[]
    for dtype,result in itertools.product(dtypes,(0,1)):
        state=Unknown('state');node=Unknown('node');block=entry;incoming=(state,node);path=[];reads=[];steps=0
        while block is not None:
            params,lines=blocks[block];need(len(params)==len(incoming),'block arity')
            env=dict(zip(params,incoming));path.append(block)
            for position,line in enumerate(lines):
                steps+=1;need(steps<=4096,'original finite path bound')
                ret=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',line)
                if ret:
                    need(position==len(lines)-1 and env[ret[1]]==0,'zero for arbitrary other descriptor and version words')
                    cases.append(dict(dtype=dtype,structural_result=result,blocks=path,steps=steps,reads=reads,result=0));block=None;break
                edge=G.EDGE.fullmatch(line)
                if edge:
                    need(position==len(lines)-1,'complete edge')
                    if edge[1]:target,spelling=edge[1],edge[2]
                    else:
                        condition=env[edge[3]];need(type(condition)is bool,'no unresolved branch may be guessed')
                        target,spelling=(edge[4],edge[5])if condition else(edge[6],edge[7])
                    block,incoming=target,tuple(env[x]for x in spelling.split(',')if x);break
                m=G.ASSIGN.fullmatch(line);need(m is not None,'complete SSA')
                target,kind,op=m[1],m[2],m[3];args=tuple(env[x]for x in m[4].split(',')if x);extra=json.loads(m[5])if m[5]else{}
                if op=='const':value=extra['value']
                elif op=='call':
                    callee=extra['function']
                    if callee==structural:need(args==(state,node),'structural arguments');value=result
                    elif callee=='dptr':need(args==(state,node),'descriptor origin');value=('descriptor',0)
                    elif callee=='getw':
                        need(args[0]is state and type(args[1])is tuple and args[1][0]=='descriptor','actual descriptor read')
                        offset=args[1][1];reads.append(offset);value=dtype if offset==576 else Unknown('field-'+str(offset))
                    elif callee=='so_version_live':
                        need(args[0]is state and isinstance(args[1],Unknown)and args[1].name=='field-224','version arguments');value=Unknown('version-result')
                    elif callee=='ranknmmad3128_dtype':
                        need(args==(dtype,),'exact dtype predicate argument')
                        evaluator=G.GuardVM(bodies,inline={callee});value=evaluator.run(callee,args)
                    elif callee in('native_softmin_protocol_public_count','owned_rankn_adam_counts'):
                        need(callee in closure['complete_functions'],'complete read-only callee verified');value=Unknown('arbitrary-'+callee+'-result')
                    else:raise ValueError('unproved callee: '+callee)
                elif op=='int.add.wrap':
                    need(type(args[0])is tuple and args[0][0]=='descriptor'and type(args[1])is int,'constant descriptor offset')
                    value=('descriptor',(args[0][1]+args[1])&G.U64_MAX)
                elif op.startswith('compare.'):
                    need(len(args)==2 and not extra,'pure comparison')
                    value=Unknown('comparison')if any(isinstance(x,Unknown)for x in args)else G.compare(op[8:],*args)
                elif op in('bool.and','bool.or'):
                    need(len(args)==2 and all(type(x)is bool or isinstance(x,Unknown)for x in args),'three-valued Boolean operands')
                    if op=='bool.and':value=False if any(x is False for x in args)else True if all(x is True for x in args)else Unknown('conjunction')
                    else:value=True if any(x is True for x in args)else False if all(x is False for x in args)else Unknown('disjunction')
                elif op=='bit.or':
                    need(len(args)==2 and all(type(x)is int or isinstance(x,Unknown)for x in args),'arbitrary unsigned words for pure or')
                    value=args[0]|args[1]if all(type(x)is int for x in args)else Unknown('arbitrary-word-or')
                elif op=='select':
                    need(type(args[0])is bool or isinstance(args[0],Unknown),'sound select condition')
                    value=(args[1]if args[0]else args[2])if type(args[0])is bool else Unknown('arbitrary-selected-word')
                else:raise ValueError('unadmitted geometry operation: '+op)
                env[target]=value
            else:raise ValueError('missing terminator')
    need(len(cases)==len(dtypes)*2,'every declared old dtype and every structural outcome')
    return dict(status='PASS_COMPLETE_NON_F64_READ_ONLY_GEOMETRY_POSTCONDITION',
                root=root,geometry_sha256=sha(bodies[root]),structural_returns=returns,
                all_other_descriptor_and_version_words_arbitrary=True,
                complete_read_only_closure=closure,cases=cases,
                actual_error_trap_resource_observations_still_required=True,numeric_qualification_transferred=False)
