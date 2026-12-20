import hashlib,json,re
from pathlib import Path
if not __debug__:raise RuntimeError('assertion-enabled source admission is required')

FN=re.compile(r'fn ([A-Za-z0-9_]+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) (?:entry\(([A-Za-z0-9_]+)\)|(external\(\)))$')
OP=re.compile(r'  (.+?) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (\{.*\}))?$')
def parse_unit(path):
 raw=path.read_bytes();text=raw.decode('utf-8');lines=text.splitlines(keepends=True)
 head=lines[0].rstrip('\n');assert re.fullmatch(r'hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z0-9_]+',head)
 module=head.split()[-1];assert lines[1].startswith('exports(') and lines[1].rstrip('\n').endswith(')')
 exports=lines[1].rstrip('\n')[8:-1].split(',');assert len(exports)==len(set(exports))
 defs={};externs={};i=2
 while i<len(lines):
  line=lines[i].rstrip('\n')
  if not line:i+=1;continue
  match=FN.fullmatch(line);assert match,(path.name,i+1,line)
  name,params,returns,effects,entry,external=match.groups();signature={'params':[p.split(':')[1] for p in params.split(',')] if params else [],'returns':returns.split(',') if returns else []}
  assert name not in defs and name not in externs
  if external:externs[name]=signature;i+=1;continue
  start=i;i+=1
  while i<len(lines) and lines[i]!='end\n':i+=1
  assert i<len(lines),(path.name,name,'missing end')
  body=''.join(lines[start:i+1]);calls=[];operators=[]
  for j,sline in enumerate(lines[start+1:i],start+2):
   s=sline.rstrip('\n')
   if not s or s.startswith(('block ','  branch ','  jump ','  ret(')):continue
   operation=OP.fullmatch(s);assert operation,(path.name,j,s)
   outputs,op,args,metadata=operation.groups();operators.append(op)
   meta=json.loads(metadata) if metadata else {}
   if op=='call':
    assert set(meta)=={'function'} and isinstance(meta['function'],str)
    calls.append({'name':meta['function'],'line':j,'args':args.split(',') if args else []})
   assert not op.startswith('call.')
  defs[name]={'id':module+'/'+name,'module':module,'name':name,'file':path.name,'line':start+1,'source':body,'bytes':len(body.encode()),'sha256':hashlib.sha256(body.encode()).hexdigest(),'signature':signature,'entry':entry,'calls':calls,'operators':sorted(set(operators))}
  i+=1
 assert set(exports)<=set(defs),(path.name,'undefined export',set(exports)-set(defs))
 return {'module':module,'file':path.name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'exports':exports,'definitions':defs,'externs':externs}
def derive(directory):
 units=[parse_unit(p) for p in sorted(Path(directory).glob('*.hepta'))];assert len(units)==31
 definitions={};exports={};modules={}
 for unit in units:
  assert unit['module'] not in modules;modules[unit['module']]=unit
  for d in unit['definitions'].values():assert d['id'] not in definitions;definitions[d['id']]=d
  for name in unit['exports']:
   assert name not in exports,('duplicate export',name)
   exports[name]=unit['definitions'][name]['id']
 graph={};unresolved=[]
 for identifier,d in definitions.items():
  unit=modules[d['module']];targets=[]
  for call in d['calls']:
   name=call['name']
   if name in unit['definitions']:target=unit['definitions'][name]['id']
   else:
    assert name in unit['externs'] and name in exports,(identifier,name,'unresolved external')
    target=exports[name];assert unit['externs'][name]==definitions[target]['signature'],(identifier,name,'signature mismatch')
   assert len(call['args'])==len(definitions[target]['signature']['params']),(identifier,name,'call arity')
   targets.append(target)
  graph[identifier]=sorted(set(targets))
 return {'units':units,'definitions':definitions,'exports':exports,'modules':modules,'graph':graph}
def closure(program,root):
 seen=set();pending=[root]
 while pending:
  n=pending.pop()
  if n in seen:continue
  assert n in program['definitions'];seen.add(n);pending.extend(program['graph'][n])
 return sorted(seen)
