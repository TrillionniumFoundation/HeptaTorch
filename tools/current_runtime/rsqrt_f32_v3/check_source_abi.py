"""Verify actual complete HIA function scopes and all native call/block interfaces."""
import json,re
def need(v,m):
 if not v:raise ValueError(m)
def signature(body):
 h=body.decode().splitlines()[0];m=re.fullmatch(r'fn (\w+)\((.*?)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)',h)
 need(m is not None,'complete HIA signature')
 args=[] if not m[2] else [tuple(x.split(':')) for x in m[2].split(',')]
 return m[1],args,m[3]
def observe(p,candidate):
 rows=p.bodies(candidate);results=[];total_calls=0
 for name in sorted(p.ADDED|p.CHANGED):
  body=rows[name];actual,args,entry=signature(body);need(actual==name,'actual function name')
  blocks={}
  for m in re.finditer(r'^block (\w+)\((.*?)\)\n(.*?)(?=^block |^end$)',body.decode(),re.M|re.S):
   need(m[1] not in blocks,'unique block name');blocks[m[1]]=([] if not m[2] else [tuple(x.split(':')) for x in m[2].split(',')],m[3].splitlines())
  need(entry in blocks and [t for n,t in args]==[t for n,t in blocks[entry][0]],'entry ABI')
  global_definitions=set()
  for label,(params,lines) in blocks.items():
   need(len(params)<=16,'fixed16 block parameter limit')
   for variable,kind in params:
    need(variable not in global_definitions,'global SSA block parameter uniqueness: '+name+' '+variable)
    global_definitions.add(variable)
   for line in lines:
    definition=re.match(r'  (\w+):\w+ = ',line)
    if definition:
     need(definition[1] not in global_definitions,'global SSA value uniqueness: '+name+' '+definition[1])
     global_definitions.add(definition[1])
  routes=0;calls=0
  for label,(params,lines) in blocks.items():
   scope=dict(params);need(len(scope)==len(params),'unique block parameters')
   for raw in lines:
    line=raw.strip();m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\((.*?)\)(?: (\{.*\}))?',line)
    if m:
     out,kind,op,operands,attributes=m.groups();values=[] if not operands else operands.split(',')
     need(out not in scope and all(v in scope for v in values),'defined operands and unique SSA result')
     if op=='call':
      called=json.loads(attributes)['function'];need(called in rows,'native call target exists')
      expected=signature(rows[called])[1]
      need([scope[v] for v in values]==[t for n,t in expected],'complete native call ABI: '+name+' -> '+called);calls+=1
     scope[out]=kind;continue
    if line.startswith('branch '):
     m=re.fullmatch(r'branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)',line)
     need(m is not None and scope.get(m[1])=='bool','typed conditional')
     targets=((m[2],m[3]),(m[4],m[5]))
    elif line.startswith('jump '):
     m=re.fullmatch(r'jump (\w+)\((.*?)\)',line);need(m is not None,'complete jump');targets=((m[1],m[2]),)
    elif line.startswith('ret('):need(scope.get(line[4:-1])=='u64','scalar return');continue
    else:need(not line,'all instructions parsed: '+line);continue
    for target,values in targets:
     values=[] if not values else values.split(',');need(target in blocks,'actual branch destination')
     need(len(values)==len(blocks[target][0]) and all(v in scope and scope[v]==t for v,(n,t) in zip(values,blocks[target][0])),'complete block ABI');routes+=1
  results.append(dict(function=name,blocks=len(blocks),routes=routes,calls=calls));total_calls+=calls
 return dict(status='PASS_COMPLETE_STATIC_HIA_INTERFACES_ONLY',functions=results,calls=total_calls,native_execution_performed=False)
