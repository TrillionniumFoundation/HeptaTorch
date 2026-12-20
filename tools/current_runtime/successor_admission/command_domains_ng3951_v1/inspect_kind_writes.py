"""Exploratory complete SSA origin census; unknown origins remain explicit."""
from pathlib import Path
import json,re,types

S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
N=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0/runtime.hepta')
O=Path('/run/heptatorch-ng3951-command-domain-v1/kind-writes-census-v1.json')
api=types.ModuleType('ng_kind_census_api');api.__file__=str(P/'api.py')
exec(compile((P/'api.py').read_bytes(),api.__file__,'exec',dont_inherit=True,optimize=0),api.__dict__)
M,C,G,_=api.load();bodies=C.functions(N.read_bytes())

def one(name,raw):
    _,entry,blocks=G.parse(raw);defs={};parameters={};incoming={n:[]for n in blocks}
    for block,(params,lines)in blocks.items():
        for i,v in enumerate(params):parameters[v]=(block,i)
        for line in lines:
            edge=G.EDGE.fullmatch(line)
            if edge:
                pairs=[(edge[1],edge[2])]if edge[1]else[(edge[4],edge[5]),(edge[6],edge[7])]
                for target,args in pairs:incoming[target].append(tuple(x for x in args.split(',')if x))
            m=G.ASSIGN.fullmatch(line)
            if m:defs[m[1]]=(m[3],tuple(x for x in m[4].split(',')if x),json.loads(m[5])if m[5]else{},block,line)
    def union(items):
        result=set()
        for values in items:
            result.update(values)
            if len(result)>256:return {('UNKNOWN','large-origin-set')}
        return result
    def add(x,y):
        if x[0]=='CONST'and y[0]=='CONST':return ('CONST',(x[1]+y[1])&G.U64_MAX)
        if y[0]=='CONST':
            if x[0]=='DESC':return ('DESC',(x[1]+y[1])&G.U64_MAX)
            if x[0]=='PARAM':return ('PARAM',x[1],(x[2]+y[1])&G.U64_MAX)
            if x[0]=='CALL':return ('CALL',x[1],(x[2]+y[1])&G.U64_MAX)
        if x[0]=='CONST':return add(y,x)
        return ('UNKNOWN','add')
    memo={};visits=0
    def origin(v,stack=()):
        nonlocal visits
        visits+=1
        if v in memo:return memo[v]
        if visits>50000:return {('UNKNOWN','analysis-bound')}
        result=uncached(v,stack)
        memo[v]=result
        return result
    def uncached(v,stack):
        if v in stack:return {('UNKNOWN','loop-'+v)}
        if len(stack)>64:return {('UNKNOWN','origin-depth')}
        if v in parameters:
            block,i=parameters[v]
            if block==entry:return {('PARAM',i,0)}
            return union(origin(args[i],stack+(v,))for args in incoming[block])
        if v not in defs:return {('UNKNOWN','undefined-'+v)}
        op,args,extra,block,line=defs[v]
        if op=='const':return {('CONST',extra['value'])}
        if op=='call':
            callee=extra['function']
            if callee=='dptr':return {('DESC',0)}
            if callee=='getw':return {('READ',x)for x in origin(args[1],stack+(v,))}
            return {('CALL',callee,0)}
        if op=='int.cast':return origin(args[0],stack+(v,))
        if op=='select':return union(origin(x,stack+(v,))for x in args[1:])
        if op=='int.add.wrap':return {add(x,y)for x in origin(args[0],stack+(v,))for y in origin(args[1],stack+(v,))}
        return {('UNKNOWN',op)}
    rows=[]
    for variable,(op,args,extra,block,line)in defs.items():
        if op=='call'and extra['function']=='putw':
            target=origin(args[1]);value=origin(args[2]);rows.append(dict(function=name,block=block,instruction=line,address=sorted(target,key=repr),value=sorted(value,key=repr)))
    return rows

rows=[]
for name,body in bodies.items():rows.extend(one(name,body))
direct=[r for r in rows if ['DESC',40]in [list(x)for x in r['address']]]
maybe=[r for r in rows if any(x[0]=='UNKNOWN'or(x[0]in('PARAM','CALL')and x[-1]==40)for x in r['address'])]
report=dict(schema='heptatorch.ng-kind-source-origin-census-development.v1',source_sha256=api.sha(N.read_bytes()),functions=len(bodies),putw_calls=len(rows),direct_descriptor40=len(direct),unresolved_or_parameter40=len(maybe),direct=direct,unresolved=maybe,all_putw=rows,classification='DEVELOPMENT_CENSUS_NOT_DOMAIN_PROOF')
O.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in report.items()if k not in('direct','unresolved','all_putw')},sort_keys=True))
