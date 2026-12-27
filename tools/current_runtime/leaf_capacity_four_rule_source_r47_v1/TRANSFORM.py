"""Exact scalar source compression. No function ABI, memory operation, call, checked arithmetic, or floating arithmetic is removed."""
import re
import json
NAME=r'[A-Za-z_][A-Za-z_0-9]*'
SCALAR={'u8','u16','u32','u64','usize','i8','i16','i32','i64','isize','bool','f32','f64'}
INTEGER=SCALAR-{'bool','f32','f64'}
PURE_WRAP={'int.add.wrap','int.sub.wrap','int.mul.wrap'}
PURE_BIT={'bit.and','bit.or','bit.xor','bit.not'}
PURE_BOOL={'bool.and','bool.or','bool.xor','bool.not'}
PURE_CMP={'compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'}
def args(raw):
 if not raw:return []
 result=raw.split(',')
 assert all(re.fullmatch(NAME,x) for x in result),raw
 return result
def params(raw):
 if not raw:return []
 result=[]
 for x in raw.split(','):
  m=re.fullmatch('('+NAME+'):('+NAME+')',x)
  assert m,x
  result.append((m[1],m[2]))
 assert len({x[0] for x in result})==len(result)
 return result
def parse(body):
 assert body.endswith('end\n')
 lines=body.splitlines(keepends=True)
 head=lines[0]; mh=re.fullmatch(r'fn ('+NAME+r')\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(('+NAME+r')\)\n',head)
 assert mh,head
 blocks=[]
 for line in lines[1:-1]:
  m=re.fullmatch(r'block ('+NAME+r')\(([^\n]*)\)\n',line)
  if m:blocks.append({'name':m[1],'params':params(m[2]),'items':[]});continue
  assert blocks and line.startswith('  '),line
  mi=re.fullmatch(r'  (.+) = ('+NAME+r'(?:\.'+NAME+r')*)\(([^()\n]*)\)( \{[^\n]*\})?\n',line)
  if mi:
   lhs=mi[1]; pr=params(lhs[1:-1] if lhs.startswith('(') and lhs.endswith(')') else lhs) if lhs!='_' else []
   blocks[-1]['items'].append({'kind':'ins','lhs':lhs,'outputs':pr,'op':mi[2],'args':args(mi[3]),'attrs':mi[4] or ''})
   continue
  mr=re.fullmatch(r'  ret\(([^()\n]*)\)\n',line)
  if mr:blocks[-1]['items'].append({'kind':'ret','args':args(mr[1])});continue
  mj=re.fullmatch(r'  jump ('+NAME+r')\(([^()\n]*)\)\n',line)
  if mj:blocks[-1]['items'].append({'kind':'jump','edges':[(mj[1],args(mj[2]))]});continue
  mb=re.fullmatch(r'  branch ('+NAME+r') ('+NAME+r')\(([^()\n]*)\) ('+NAME+r')\(([^()\n]*)\)\n',line)
  if mb:blocks[-1]['items'].append({'kind':'branch','condition':mb[1],'edges':[(mb[2],args(mb[3])),(mb[4],args(mb[5]))]});continue
  raise AssertionError('unparsed line '+line)
 assert blocks and mh[5] in {b['name'] for b in blocks} and len({b['name'] for b in blocks})==len(blocks),(mh[1],mh[5])
 obj={'head':head,'function':mh[1],'entry':mh[5],'function_params':params(mh[2]),'function_results':mh[3].split(',') if mh[3] else [],'blocks':blocks}
 validate(obj)
 assert render(obj)==body
 return obj
def uses(item):
 if item['kind']=='ins' or item['kind']=='ret':return item['args']
 return ([item['condition']] if item['kind']=='branch' else [])+[x for _,a in item['edges'] for x in a]
def validate(obj):
 targets={b['name']:b['params'] for b in obj['blocks']}
 assert [t for _,t in obj['function_params']]==[t for _,t in targets[obj['entry']]]
 for block in obj['blocks']:
  live=dict(block['params'])
  assert block['items'] and block['items'][-1]['kind']!='ins'
  for pos,item in enumerate(block['items']):
   assert all(x in live for x in uses(item)),(obj['function'],block['name'],'unbound',uses(item),live)
   if item['kind']=='ins':
    assert pos<len(block['items'])-1
    for n,t in item['outputs']:
     assert n not in live,(obj['function'],block['name'],'redefinition',n)
     live[n]=t
   elif item['kind'] in ('branch','jump'):
    assert pos==len(block['items'])-1
    if item['kind']=='branch':assert live[item['condition']]=='bool'
    for target,a in item['edges']:
     assert target in targets and len(a)==len(targets[target]),(target,a,targets.get(target))
     assert [live[x] for x in a]==[t for _,t in targets[target]],(obj['function'],target,'edge types')
   else:
    assert pos==len(block['items'])-1
    assert [live[x] for x in item['args']]==obj['function_results'],(obj['function'],'return types')
def render(obj):
 out=[obj['head']]
 for b in obj['blocks']:
  out.append('block '+b['name']+'('+','.join(n+':'+t for n,t in b['params'])+')\n')
  for x in b['items']:
   if x['kind']=='ins':out.append('  '+x['lhs']+' = '+x['op']+'('+','.join(x['args'])+')'+x['attrs']+'\n')
   elif x['kind']=='ret':out.append('  ret('+','.join(x['args'])+')\n')
   elif x['kind']=='jump':out.append('  jump '+x['edges'][0][0]+'('+','.join(x['edges'][0][1])+')\n')
   else:out.append('  branch '+x['condition']+' '+' '.join(t+'('+','.join(a)+')' for t,a in x['edges'])+'\n')
 out.append('end\n');return ''.join(out)
def integer_constant(item):
 if item['kind']!='ins' or item['op']!='const' or len(item['outputs'])!=1 or item['args']:return False
 t=item['outputs'][0][1]
 if t not in INTEGER|{'bool'}:return False
 try:value=json.loads(item['attrs'])
 except (ValueError,TypeError):return False
 if not isinstance(value,dict) or set(value)!={'value'}:return False
 return type(value['value']) is (bool if t=='bool' else int)
def eligible(item,types):
 if item['kind']!='ins' or len(item['outputs'])!=1:return False
 op=item['op']; outtype=item['outputs'][0][1]; a=item['args']; ts=[types[x] for x in a]
 if op=='const':return integer_constant(item)
 if op in PURE_WRAP:return len(a)==2 and outtype in INTEGER and all(t==outtype for t in ts) and not item['attrs']
 if op in PURE_BIT:return len(a)==(1 if op=='bit.not' else 2) and outtype in INTEGER and all(t==outtype for t in ts) and not item['attrs']
 if op in PURE_BOOL:return len(a)==(1 if op=='bool.not' else 2) and outtype=='bool' and all(t=='bool' for t in ts) and not item['attrs']
 if op in PURE_CMP:return len(a)==2 and outtype=='bool' and ts[0]==ts[1] and ts[0] in INTEGER|{'bool'} and not item['attrs']
 if op=='select':return len(a)==3 and outtype in INTEGER|{'bool'} and ts==['bool',outtype,outtype] and not item['attrs']
 if op=='int.cast':return len(a)==1 and outtype in INTEGER and ts[0] in INTEGER and item['attrs'] in (' {"mode":"wrap"}',' {"mode": "wrap"}')
 return False
def cse(obj):
 trace=[]
 for b in obj['blocks']:
  available={}; aliases={}; live=dict(b['params']); keep=[]
  for item in b['items']:
   k=item['kind']
   if k in ('ins','ret'):item['args']=[aliases.get(x,x) for x in item['args']]
   else:
    item['edges']=[(n,[aliases.get(x,x) for x in a]) for n,a in item['edges']]
    if k=='branch':item['condition']=aliases.get(item['condition'],item['condition'])
   if k=='ins':
    if eligible(item,live):
     key=(item['op'],tuple(t for _,t in item['outputs']),tuple(item['args']),item['attrs'])
     n,t=item['outputs'][0]
     if key in available:
      aliases[n]=available[key];live[n]=t
      trace.append({'block':b['name'],'remove':n,'keep':available[key],'op':item['op']});continue
     available[key]=n
    for n,t in item['outputs']:live[n]=t
   keep.append(item)
  b['items']=keep
 return trace
def dead_constants(obj):
 trace=[]
 for b in obj['blocks']:
  used={x for item in b['items'] for x in uses(item)}
  result=[]
  for item in b['items']:
   if item['kind']=='ins' and item['op']=='const' and len(item['outputs'])==1 and item['outputs'][0][1] in SCALAR and item['outputs'][0][0] not in used:
    trace.append({'block':b['name'],'remove':item['outputs'][0][0]});continue
   result.append(item)
  b['items']=result
 return trace
def dead_parameters(obj):
 rounds=[]
 while True:
  remove={}
  for b in obj['blocks']:
   if b['name']==obj['entry']:continue
   used={x for item in b['items'] for x in uses(item)}
   indices=[i for i,(n,t) in enumerate(b['params']) if t in SCALAR and n not in used]
   if indices:remove[b['name']]=indices
  if not remove:break
  trace={'parameters':[],'edge_arguments':0}
  for b in obj['blocks']:
   if b['name'] in remove:
    pos=remove[b['name']]
    trace['parameters'].append({'block':b['name'],'removed':[{'position':i,'name':b['params'][i][0],'type':b['params'][i][1]} for i in pos]})
    b['params']=[p for i,p in enumerate(b['params']) if i not in pos]
   for item in b['items']:
    if item['kind'] in ('branch','jump'):
     out=[]
     for n,a in item['edges']:
      if n in remove:
       trace['edge_arguments']+=len(remove[n]);a=[x for i,x in enumerate(a) if i not in remove[n]]
      out.append((n,a))
     item['edges']=out
  rounds.append(trace)
 return rounds
def constant_return_key(block):
 items=block['items']
 if len(items)<2 or items[-1]['kind']!='ret':return None
 # Only complete integer-constant blocks. Every parameter must remain unread.
 env={}; serial=[]
 for item in items[:-1]:
  if not integer_constant(item) or item['outputs'][0][1] not in INTEGER:return None
  n,t=item['outputs'][0]
  env[n]=len(serial)
  serial.append((t,item['op'],item['attrs']))
 if any(n not in env for n in items[-1]['args']):return None
 if {n for n,_ in block['params']} & {x for item in items for x in uses(item)}:return None
 return (tuple(t for _,t in block['params']),tuple(serial),tuple(env[n] for n in items[-1]['args']))
def share_constant_returns(obj):
 first={}; aliases={}; trace=[]
 for block in obj['blocks']:
  if block['name']==obj['entry']:continue
  key=constant_return_key(block)
  if key is None:continue
  if key not in first:
   first[key]=block['name'];continue
  representative=first[key]
  aliases[block['name']]=representative
  trace.append({'remove':block['name'],'keep':representative,
                'parameter_types':list(key[0]),'removed_instructions':len(block['items'])-1})
 if aliases:
  obj['blocks']=[b for b in obj['blocks'] if b['name'] not in aliases]
  for block in obj['blocks']:
   for item in block['items']:
    if item['kind'] in ('jump','branch'):
     item['edges']=[(aliases.get(n,n),a) for n,a in item['edges']]
 return trace
RULES=(
 ('integer_pure_cse',cse),
 ('unused_scalar_constants',dead_constants),
 ('integer_constant_return_sharing',share_constant_returns),
 ('unused_nonentry_scalar_parameters',dead_parameters),
)
def forward(body):
 obj=parse(body); stages=[]
 for rule,apply in RULES:
  before=render(obj)
  trace=apply(obj)
  validate(obj)
  after=render(obj)
  stages.append({'rule':rule,'whole_before':before,'whole_after':after,'trace':trace})
 return render(obj),stages
