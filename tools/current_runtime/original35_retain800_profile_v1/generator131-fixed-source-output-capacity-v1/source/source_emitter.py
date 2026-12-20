"""Bounded, typed interpretation of the complete original four-function prefix emitter.

This reads source and emits data. It never executes native instructions, a linker,
the application, Torch, or a Core tensor function.
"""
import hashlib,json,re,struct

ORIGINAL_SHA='7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34'
ORIGINAL_BYTES=307121
FN=re.compile(r'^fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)\n.*?^end\n',re.M|re.S)
BLOCK=re.compile(r'block (\w+)\(([^()]*)\)')
OP=re.compile(r'  (.+?) = ([a-z0-9_.]+)\(([^()]*)\)(?: (\{.*\}))?')
CALL=re.compile(r'(\w+)\(([^()]*)\)')
WIDTH={'u8':8,'u32':32,'u64':64,'usize':64}
SELECTED={'f6','f13','f14','f15'}
def need(ok,why):
 if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def parameters(raw):
 if not raw:return []
 rows=[tuple(x.split(':')) for x in raw.split(',')]
 need(all(len(x)==2 and re.fullmatch(r'\w+',x[0]) and x[1] in {*WIDTH,'bool','mutbuf'} for x in rows),'typed parameter list')
 need(len({n for n,t in rows})==len(rows),'unique parameters');return rows

class Memory:
 def __init__(self,size,name):
  need(type(size) is int and 0<=size<=65536,'bounded emitter memory');self.size=size;self.name=name;self.values={};self.writes=[]
 def load(self,index):
  need(type(index) is int and 0<=index<self.size,'emitter load bounds');need(index in self.values,'uninitialized emitter load');return self.values[index]
 def store(self,index,value,origin=None):
  need(type(index) is int and 0<=index<self.size,'emitter store bounds');need(type(value) is int and 0<=value<=255,'emitter byte value');self.values[index]=value
  if origin is not None:self.writes.append(dict(offset=index,value=value,origin=origin))
 def put_u64(self,index,value):
  need(type(value) is int and 0<=value<1<<64,'workspace u64')
  for i,c in enumerate(struct.pack('<Q',value)):self.store(index+i,c)
 def complete(self):
  need(set(self.values)==set(range(self.size)),'every emitted byte initialized');return bytes(self.values[i] for i in range(self.size))

class Emitter:
 def __init__(self,raw,budget=65536):
  need(__debug__,'assertion-enabled source-emitter verification')
  need(identity(raw)==dict(bytes=ORIGINAL_BYTES,sha256=ORIGINAL_SHA),'whole original entropy source identity')
  text=raw.decode('utf-8');matches=list(FN.finditer(text));need(len(matches)==44 and len({m[1] for m in matches})==44,'complete unique original function population')
  need(text[:matches[0].start()]=='hia-asm.v1 hepta.hia.program.v8 cpu_generator_entropy_linker\nexports(f0)\n' and text[:matches[0].start()]+''.join(m[0] for m in matches)==text,'complete source byte coverage')
  self.source=identity(raw);self.functions={};self.steps=0;self.budget=budget;self.stack=[];self.visits={};self.call_records=[]
  for m in matches:
   if m[1] not in SELECTED:continue
   body=m[0];blocks={};current=None
   for line in body.splitlines()[1:-1]:
    h=BLOCK.fullmatch(line)
    if h:
     need(h[1] not in blocks,'unique emitter block');current=dict(params=parameters(h[2]),ops=[],terminator=None);blocks[h[1]]=current;continue
    need(current is not None and current['terminator'] is None,'instruction before entry or after terminator')
    op=OP.fullmatch(line)
    if op:
     outputs=[] if op[1]=='_' else parameters(op[1]);args=op[3].split(',') if op[3] else [];meta=json.loads(op[4]) if op[4] else {}
     current['ops'].append(dict(outputs=outputs,op=op[2],args=args,metadata=meta,line=line));continue
    need(line.startswith(('  jump ','  branch ','  ret(')),'unsupported complete emitter line');current['terminator']=line
   need(m[5] in blocks and all(v['terminator'] for v in blocks.values()),'all emitter blocks terminated')
   self.functions[m[1]]=dict(params=parameters(m[2]),returns=m[3].split(','),entry=m[5],blocks=blocks,identity=identity(body.encode()))
  need(set(self.functions)==SELECTED,'entire selected emitter closure')
  calls={op['metadata']['function'] for f in self.functions.values() for b in f['blocks'].values() for op in b['ops'] if op['op']=='call'}
  need(calls=={'f13','f14','f15'},'closed complete source callees')
 def tick(self):
  self.steps+=1;need(self.steps<=self.budget,'bounded emitter instruction budget')
 def typed(self,value,kind):
  if kind in WIDTH:need(type(value) is int and 0<=value<1<<WIDTH[kind],'typed unsigned scalar')
  elif kind=='bool':need(type(value) is bool,'strict source predicate')
  elif kind=='mutbuf':need(isinstance(value,Memory),'explicit bounded source memory')
  else:raise ValueError('unsupported emitter type')
  return value
 def run(self,name,args):
  need(name in self.functions and len(self.stack)<16,'bounded declared emitter call')
  f=self.functions[name];need(len(args)==len(f['params']),'emitter call arity')
  for x,(_,t) in zip(args,f['params']):self.typed(x,t)
  self.stack.append(name);self.visits[name]=self.visits.get(name,0)+1;block=f['entry'];values=args
  try:
   while True:
    b=f['blocks'][block];need(len(values)==len(b['params']),'block arity');env={n:self.typed(v,t) for (n,t),v in zip(b['params'],values)}
    for row in b['ops']:
     self.tick();op=row['op'];a=[env[x] for x in row['args']];meta=row['metadata'];outputs=row['outputs'];need(all(n not in env for n,t in outputs),'SSA destination is fresh')
     if op=='const':
      need(not a and set(meta)=={'value'} and len(outputs)==1,'typed constant');result=[meta['value']]
     elif op=='int.cast':
      need(len(a)==1 and type(a[0]) is int and meta=={'mode':'wrap'} and len(outputs)==1 and outputs[0][1] in WIDTH,'unsigned wrapping cast');result=[a[0]% (1<<WIDTH[outputs[0][1]])]
     elif op in ('int.add.wrap','int.sub.wrap','int.mul.wrap','int.shl.checked','int.shr.checked','bit.or','bit.and','compare.lt'):
      need(not meta and len(a)==2 and all(type(x) is int for x in a),'concrete unsigned binary operation');x,y=a
      if op=='int.add.wrap':v=(x+y)%(1<<64)
      elif op=='int.sub.wrap':v=(x-y)%(1<<64)
      elif op=='int.mul.wrap':v=(x*y)%(1<<64)
      elif op=='int.shl.checked':need(0<=y<64,'checked left shift');v=(x<<y)%(1<<64)
      elif op=='int.shr.checked':need(0<=y<64,'checked right shift');v=x>>y
      elif op=='bit.or':v=x|y
      elif op=='bit.and':v=x&y
      else:v=x<y
      result=[v]
     elif op=='buffer.load':
      need(not meta and len(a)==2 and isinstance(a[0],Memory),'explicit source load');result=[a[0].load(a[1])]
     elif op=='buffer.store':
      need(not meta and len(a)==3 and isinstance(a[0],Memory) and not outputs,'explicit source store');a[0].store(a[1],a[2],list(self.stack));result=[]
     elif op=='call':
      need(set(meta)=={'function'} and meta['function'] in SELECTED,'declared source call only');target=meta['function']
      if name=='f6':self.call_records.append(dict(line=row['line'],target=target,arguments=[dict(memory=x.name,capacity=x.size) if isinstance(x,Memory) else x for x in a]))
      result=self.run(target,a)
     else:raise ValueError('unsupported original emitter operation: '+op)
     need(len(result)==len(outputs),'instruction result arity')
     for (n,t),v in zip(outputs,result):env[n]=self.typed(v,t)
    self.tick();term=b['terminator']
    if term.startswith('  ret('):
     need(term.endswith(')'),'return syntax');names=term[6:-1].split(',') if term[6:-1] else [];ret=[env[n] for n in names];need(len(ret)==len(f['returns']),'return arity');return [self.typed(v,t) for v,t in zip(ret,f['returns'])]
    if term.startswith('  jump '):target=term[7:]
    else:
     m=re.fullmatch(r'  branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))',term);need(m is not None,'complete source branch');condition=env[m[1]];need(type(condition) is bool,'no unknown branch coercion');target=m[2] if condition else m[3]
    m=CALL.fullmatch(target);need(m is not None and m[1] in f['blocks'],'declared block target');block=m[1];values=[env[x] for x in m[2].split(',')] if m[2] else []
  finally:self.stack.pop()

def emit(raw,workspace_values):
 need(set(workspace_values)=={64,88,96,104},'all four explicit relocation and image operands')
 workspace=Memory(112,'linker_workspace');output=Memory(1485,'emitted_native_prefix')
 for off,value in workspace_values.items():workspace.put_u64(off,value)
 vm=Emitter(raw);result=vm.run('f6',[output,workspace]);need(result==[0] and set(vm.visits)==SELECTED,'complete original emission returned')
 return output.complete(),dict(source=vm.source,functions={n:f['identity'] for n,f in vm.functions.items()},instruction_count=vm.steps,maximum_instruction_count=vm.budget,function_calls=vm.visits,workspace_values=workspace_values,complete_byte_coverage=1485,writes=len(output.writes),all_top_level_source_calls=vm.call_records)
