"""Closed source call/SSA provenance census, with all unknown values retained."""
from pathlib import Path
import collections,json,re,types
S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
N=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0/runtime.hepta')
O=Path('/run/heptatorch-ng3951-command-domain-v1/kind-values-census-v2.json')
api=types.ModuleType('ng_value_census_api');api.__file__=str(P/'api.py')
exec(compile((P/'api.py').read_bytes(),api.__file__,'exec',dont_inherit=True,optimize=0),api.__dict__)
M,C,G,_=api.load();bodies=C.functions(N.read_bytes());data={};callers=collections.defaultdict(list)
for name,body in bodies.items():
    _,entry,blocks=G.parse(body);defs={};parameters={};incoming=collections.defaultdict(list);returns=[]
    for block,(params,lines)in blocks.items():
        for i,v in enumerate(params):
            assert v not in parameters,(name,v)
            parameters[v]=(block,i)
        for line in lines:
            edge=G.EDGE.fullmatch(line)
            if edge:
                pairs=[(edge[1],edge[2])]if edge[1]else[(edge[4],edge[5]),(edge[6],edge[7])]
                for target,args in pairs:incoming[target].append(tuple(x for x in args.split(',')if x))
            ret=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',line)
            if ret:returns.append(ret[1])
            m=G.ASSIGN.fullmatch(line)
            if m:
                args=tuple(x for x in m[4].split(',')if x);extra=json.loads(m[5])if m[5]else{}
                defs[m[1]]=(m[3],args,extra,block,line)
                if m[3]=='call':callers[extra['function']].append((name,block,args,line))
    data[name]=(entry,defs,parameters,incoming,returns,blocks)

memo={};visits=0;dependencies=set();edges=[];excluded=[];contexts={};context_ids={};tainted=set()
def context(caller,args,parent):
    key=(caller,args,parent)
    if key not in context_ids:
        index=len(context_ids)+1;context_ids[key]=index;contexts[index]=key
    return context_ids[key]
def union(items):
    out=set()
    for row in items:
        out.update(row)
        if len(out)>512:return {('UNKNOWN','origin-set-bound')}
    return out
def walk(name,v,ctx=0,stack=(),operations=()):
    global visits
    visits+=1;dependencies.add(name);key=(name,v,ctx)
    if key in stack:
        tainted.update(stack)
        at=stack.index(key)
        return {('UNKNOWN','nonidentity-cycle',name,v)}if any(x=='arithmetic'for x in operations[at:])else set()
    if len(stack)>400:return {('UNKNOWN','depth',name,v)}
    if visits>2000000:return {('UNKNOWN','analysis-bound')}
    if key in memo:return memo[key]
    entry,defs,parameters,incoming,returns,blocks=data[name]
    if v in parameters:
        block,i=parameters[v]
        if block==entry:
            origins=[]
            if ctx:
                caller,args,parent=contexts[ctx]
                origins.append(walk(caller,args[i],parent,stack+(key,),operations+('argument',)))
            else:
                for caller,at,args,line in callers[name]:
                    if caller=='scanad3845_make':
                        excluded.append(dict(caller=caller,callee=name,argument=i,instruction=line,premise='complete original command route excludes both scan constructor entries'))
                        continue
                    edges.append(dict(caller=caller,callee=name,argument=i,instruction=line))
                    origins.append(walk(caller,args[i],0,stack+(key,),operations+('argument',)))
            result=union(origins)if origins else {('UNKNOWN','external-argument',name,i)}
        else:result=union(walk(name,args[i],ctx,stack+(key,),operations+('phi',))for args in incoming[block])
    elif v in defs:
        op,args,extra,block,line=defs[v]
        if op=='const':result={('CONST',extra['value'])}
        elif op=='call':
            callee=extra['function']
            if callee in('getw','getr','so_uget'):result={('READ',name,block,callee,args[-1])}
            elif callee=='dptr':result={('DESCRIPTOR_POINTER',name,v)}
            else:
                child=context(name,args,ctx)
                result=union(walk(callee,x,child,stack+(key,),operations+('call',))for x in data[callee][4])
        elif op=='int.cast':result=walk(name,args[0],ctx,stack+(key,),operations+('cast',))
        elif op=='select':result=union(walk(name,x,ctx,stack+(key,),operations+('select',))for x in args[1:])
        elif op in('int.add.wrap','int.sub.wrap','int.mul.wrap','bit.or','bit.and'):
            xs,ys=walk(name,args[0],ctx,stack+(key,),operations+('arithmetic',)),walk(name,args[1],ctx,stack+(key,),operations+('arithmetic',));result=set()
            for x in xs:
                for y in ys:
                    if x[0]=='CONST'and y[0]=='CONST':
                        z={'int.add.wrap':lambda:x[1]+y[1],'int.sub.wrap':lambda:x[1]-y[1],'int.mul.wrap':lambda:x[1]*y[1],'bit.or':lambda:x[1]|y[1],'bit.and':lambda:x[1]&y[1]}[op]()&G.U64_MAX
                        result.add(('CONST',z))
                    else:result.add(('UNKNOWN',op,name,v,str(x),str(y)))
                    if len(result)>512:result={('UNKNOWN','arithmetic-set-bound',name,v)};break
                if len(result)==1 and next(iter(result))[1]=='arithmetic-set-bound':break
        else:result={('UNKNOWN',op,name,v)}
    else:result={('UNKNOWN','undefined',name,v)}
    if key not in tainted:memo[key]=result
    return result

roots={}
for name in('record_body','f64mmad2806_record_body','halfmmad2962_record_body','ranknmmad3128_record_body'):
    param=data[name][5][data[name][0]][0][2];values=walk(name,param)
    roots[name]=dict(values=sorted(values,key=repr))
report=dict(status='DEVELOPMENT_NOT_PROOF',roots=roots,dependencies={n:api.sha(bodies[n])for n in sorted(dependencies)},all_caller_edges=edges,excluded_scan_constructor_edges=excluded,visits=visits)
O.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps(dict(roots=roots,dependencies=len(dependencies),edges=len(edges),excluded=len(excluded),visits=visits),sort_keys=True))
