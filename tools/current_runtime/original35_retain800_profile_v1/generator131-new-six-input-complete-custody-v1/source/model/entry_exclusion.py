"""Fixed-source entry exclusion with admitted read summaries; unresolved paths stay unclassified.

This is an exclusion proof for the admitted 31 units. It does not execute Core
tensor kernels, assume allocation success, or establish general runtime ability.
"""
from dataclasses import dataclass
import hashlib,json,re,stat
from pathlib import Path
import source_graph
if not __debug__:raise RuntimeError('assertion-enabled entry exclusion is required')

UNKNOWN=object()
MANIFEST_SHA='320fd46c5fe4125954bf19d3978a6fe0c16a1d7e6c15159fd9642accc61db31b'
NO_CALL_OPS=frozenset('bit.and bit.or bit.xor bool.and bool.not bool.or borrow.mut borrow.read buffer.copy_range buffer.fill_range buffer.len buffer.load buffer.move_within buffer.store buffer.try_new compare.eq compare.ge compare.gt compare.le compare.lt compare.ne const int.add.checked int.add.wrap int.cast int.div.checked int.mul.checked int.mul.wrap int.rem.checked int.shl.checked int.shr.checked int.sub.wrap loan.end owner.drop select'.split())
PURE_OPS=NO_CALL_OPS-{'buffer.copy_range','buffer.fill_range','buffer.move_within','buffer.store','buffer.try_new','owner.drop'}
class Hold(ValueError):pass
class Uncertain(ValueError):pass
@dataclass(frozen=True)
class Ref:
 identifier:int

def read_stable(path):
 assert path.absolute()==path.resolve(strict=True)
 before=path.lstat();assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
 raw=path.read_bytes();after=path.lstat()
 fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 a=tuple(getattr(before,k) for k in fields);assert a==tuple(getattr(after,k) for k in fields)
 return raw,a

class Classifier:
 def __init__(self,directory,manifest):
  self.directory=Path(directory).absolute();manifest=Path(manifest).absolute()
  raw,physical=read_stable(manifest);assert len(raw)==253644 and hashlib.sha256(raw).hexdigest()==MANIFEST_SHA
  source_manifest=json.loads(raw)
  rows=[r for r in source_manifest['members'] if '/current-source/' in r['path'] and r['path'].endswith('.hepta')]
  expected={Path(r['path']).name:r for r in rows};assert len(rows)==len(expected)==31
  assert {p.name for p in self.directory.glob('*.hepta')}==set(expected)
  before={};receipts=[]
  for name,row in sorted(expected.items()):
   data,physical=read_stable(self.directory/name);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
   before[name]=physical;receipts.append({'path':name,'bytes':len(data),'sha256':row['sha256'],'original_member':row['path'],'original_mode':row['mode'],'copy_mode':stat.S_IMODE(physical[3])})
  self.program=source_graph.derive(self.directory)
  from read_primitives import ReadPrimitives
  self.read_primitives=ReadPrimitives(self.program)
  from zero_pair_runs import ZeroPairRuns
  self.zero_pair_runs=ZeroPairRuns(self.program)
  for unit in self.program['units']:
   row=expected[unit['file']];assert (unit['bytes'],unit['sha256'])==(row['bytes'],row['sha256'])
  for name,row in expected.items():
   data,physical=read_stable(self.directory/name);assert physical==before[name] and hashlib.sha256(data).hexdigest()==row['sha256']
  self.entry=self.program['exports']['entry'];self.root=self.program['exports']['step']
  assert len(self.program['definitions'])==3660 and len(self.program['exports'])==3643
  assert all(set(d['operators'])<=NO_CALL_OPS|{'call'} for d in self.program['definitions'].values())
  reverse={k:set() for k in self.program['definitions']}
  for parent,children in self.program['graph'].items():
   for child in children:reverse[child].add(parent)
  self.may_entry={self.entry};pending=[self.entry]
  while pending:
   child=pending.pop()
   for parent in reverse[child]-self.may_entry:self.may_entry.add(parent);pending.append(parent)
  self.pure={k for k,d in self.program['definitions'].items() if set(d['operators'])<=PURE_OPS|{'call'} and k not in self.may_entry}
  while True:
   bad={k for k in self.pure if not set(self.program['graph'][k])<=self.pure}
   if not bad:break
   self.pure-=bad
  self.parsed={};self.source_receipts=receipts
  self.source_summary={'source_manifest_sha256':MANIFEST_SHA,'source_files':receipts,'definitions':3660,'exports':3643,'core_entry':self.entry,'owner_step':self.root,'source_program_bytes':sum(r['bytes'] for r in receipts),'classification_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
  self.source_summary['read_primitives']=self.read_primitives.receipt
  self.source_summary['zero_pair_runs']=self.zero_pair_runs.receipt
 def resolve(self,identifier,name):
  unit=self.program['modules'][self.program['definitions'][identifier]['module']]
  return unit['definitions'][name]['id'] if name in unit['definitions'] else self.program['exports'][name]
 def blocks(self,identifier):
  if identifier in self.parsed:return self.parsed[identifier]
  d=self.program['definitions'][identifier];blocks={};current=None
  for off,line in enumerate(d['source'].splitlines()[1:-1],1):
   block=re.fullmatch(r'block ([A-Za-z0-9_]+)\((.*)\)',line)
   if block:
    name,params=block.groups();assert name not in blocks
    ps=[tuple(x.split(':')) for x in params.split(',')] if params else [];assert all(len(x)==2 for x in ps)
    current=[];blocks[name]=(ps,current);continue
   assert current is not None
   node={'line':d['line']+off}
   op=source_graph.OP.fullmatch(line)
   if op:
    outputs,operation,args,meta=op.groups();node.update(kind='op',outputs=[tuple(x.split(':')) if x!='_' else ('_',None) for x in outputs.split(',')],op=operation,args=args.split(',') if args else [],meta=json.loads(meta) if meta else {})
   elif line.startswith('  ret('):
    match=re.fullmatch(r'  ret\((.*)\)',line);assert match;node.update(kind='ret',args=match[1].split(',') if match[1] else [])
   elif line.startswith('  jump '):
    match=re.fullmatch(r'  jump ([A-Za-z0-9_]+)\((.*)\)',line);assert match;node.update(kind='jump',target=match[1],args=match[2].split(',') if match[2] else [])
   else:
    match=re.fullmatch(r'  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\((.*)\) ([A-Za-z0-9_]+)\((.*)\)',line);assert match,line
    node.update(kind='branch',condition=match[1],yes=(match[2],match[3].split(',') if match[3] else []),no=(match[4],match[5].split(',') if match[5] else []))
   current.append(node)
  assert d['entry'] in blocks
  for params,nodes in blocks.values():
   assert nodes and nodes[-1]['kind'] in ('ret','jump','branch') and all(n['kind']=='op' for n in nodes[:-1])
  self.parsed[identifier]=blocks;return blocks
 def analyze(self,body,owner,capacity):
  if type(body) is not bytes or type(owner) is not bytes or not (capacity is None or type(capacity) is int and 0<=capacity<1<<64):raise ValueError('exact request/owner bytes and unsigned capacity or None required')
  vm=Explorer(self);heap={0:(body,len(body)),1:(None,capacity),2:(owner,len(owner)),3:(None,None)}
  try:
   outcomes=vm.walk(self.root,(Ref(0),Ref(1),Ref(2),Ref(3)),heap,0,False)
   if not outcomes:raise Hold('no complete path outcome')
   possible=any(kind=='entry' for kind,values,h in outcomes)
   status='HOLD_ENTRY_OR_ALLOCATION_PATH' if possible else 'PROVED_NO_CORE_ENTRY'
   error=None
  except Hold as exc:status='HOLD_SOURCE_INTERPRETATION';possible=None;error=str(exc)
  return {'schema':'heptatorch.generator131.source-entry-exclusion.v3','status':status,'reached_entry':False if status=='PROVED_NO_CORE_ENTRY' else None,'core_entry_possible_in_overapproximation':possible,'source_manifest_sha256':MANIFEST_SHA,'steps':vm.steps,'source_read_primitive_calls':dict(sorted(vm.primitive_calls.items())),'source_zero_pair_runs':vm.zero_pair_runs,'step_budget_unit':'SSA nodes, admitted read summaries, and proved zero table runs','max_steps':4096,'max_depth':128,'functions_interpreted':sorted(vm.visited),'entry_free_callee_roots':sorted(vm.free_calls),'allocation_sites':[{'function':f,'line':n,'amount':a} for f,n,a in sorted(vm.allocations,key=str)],'uncertainties':sorted(vm.uncertainties),'error':error,'allocation_success_assumed':False,'native_or_Torch_executed':False,'classification_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
 def classify(self,body,owner,capacity=None):
  result=self.analyze(body,owner,capacity)
  if result['status']!='PROVED_NO_CORE_ENTRY':raise Hold('strict original-reader classification remains unresolved: '+result['status'])
  return result

class Explorer:
 def __init__(self,classifier):
  self.c=classifier;self.steps=0;self.visited=set();self.free_calls=set();self.allocations=set();self.uncertainties=set();self.next_ref=4;self.primitive_calls={};self.zero_pair_runs=[];self.force_interpret=frozenset()
 def tick(self):
  self.steps+=1
  if self.steps>4096:raise Hold('4096-node proof budget including read and zero-table-run summaries reached')
 def fresh(self,heap,length=None):
  ref=Ref(self.next_ref);self.next_ref+=1;heap[ref.identifier]=(None,length);return ref
 def allocation_result(self,identifier,node,args,heap):
  return (self.fresh(heap),UNKNOWN)
 def bind(self,env,outputs,values):
  if outputs==[('_',None)]:return
  if len(outputs)!=len(values):raise Hold('exact SSA result arity required')
  for (name,kind),value in zip(outputs,values):
   if name in env:raise Hold('duplicate SSA definition')
   env[name]=value
 def operation(self,node,args,heap):
  op=node['op'];meta=node['meta'];kind=node['outputs'][0][1]
  if op=='const':
   if args or set(meta)!={'value'} or type(meta['value']) is not int or kind not in ('u8','u32','u64','usize'):raise Uncertain('unadmitted constant')
   width={'u8':8,'u32':32,'u64':64,'usize':64}[kind]
   if not 0<=meta['value']<1<<width:raise Uncertain('constant range')
   return (meta['value'],)
  if op in ('borrow.mut','borrow.read'):
   if len(args)!=1 or not isinstance(args[0],Ref) or meta:raise Uncertain('explicit buffer loan')
   return args
  if op=='loan.end':return (None,)
  if op=='buffer.len':
   if len(args)!=1 or not isinstance(args[0],Ref) or meta:raise Uncertain('explicit buffer length')
   value=heap[args[0].identifier][1];return (UNKNOWN if value is None else value,)
  if op=='buffer.load':
   if len(args)!=2 or not isinstance(args[0],Ref) or kind!='u8' or meta:raise Uncertain('only exact byte loads admitted')
   data,length=heap[args[0].identifier];offset=args[1]
   if offset is UNKNOWN or data is None:return (UNKNOWN,)
   if type(offset) is not int or not 0<=offset<len(data):raise Uncertain('byte load outside admitted original bytes')
   return (data[offset],)
  if any(value is UNKNOWN for value in args):return (UNKNOWN,)
  if op.startswith('compare.'):
   if len(args)!=2 or meta or type(args[0]) is not type(args[1]) or type(args[0]) not in (int,bool):raise Uncertain('explicit comparison operands')
   a,b=args;values={'eq':a==b,'ne':a!=b,'lt':a<b,'le':a<=b,'gt':a>b,'ge':a>=b};return (values[op[8:]],)
  if op in ('bool.and','bool.or','bool.not'):
   if meta or not all(type(x) is bool for x in args):raise Uncertain('boolean operands')
   if op=='bool.not' and len(args)==1:return (not args[0],)
   if len(args)!=2:raise Uncertain('boolean arity')
   return (all(args) if op=='bool.and' else any(args),)
  if op=='select':
   if len(args)!=3 or type(args[0]) is not bool or meta:raise Uncertain('explicit select')
   return (args[1] if args[0] else args[2],)
  if op=='int.cast':
   if len(args)!=1 or type(args[0]) is not int or meta!={'mode':'wrap'} or kind not in ('u8','u32','u64','usize'):raise Uncertain('unsigned wrapping cast')
   return (args[0]&((1<<{'u8':8,'u32':32,'u64':64,'usize':64}[kind])-1),)
  if len(args)!=2 or meta or kind not in ('u64','usize') or not all(type(x) is int and 0<=x<(1<<64) for x in args):raise Uncertain('unadmitted unsigned arithmetic')
  a,b=args;mask=(1<<64)-1
  if op=='int.add.wrap':return ((a+b)&mask,)
  if op=='int.sub.wrap':return ((a-b)&mask,)
  if op=='int.mul.wrap':return ((a*b)&mask,)
  if op=='bit.and':return (a&b,)
  if op=='bit.or':return (a|b,)
  if op=='bit.xor':return (a^b,)
  if op in ('int.shl.checked','int.shr.checked'):
   if b>=64 or op=='int.shl.checked' and (a<<b)>mask:raise Uncertain('checked shift outside admitted nonoverflowing range')
   return ((a<<b) if op=='int.shl.checked' else (a>>b),)
  if op in ('int.div.checked','int.rem.checked'):
   if not b:raise Uncertain('checked division outside nonzero domain')
   return (a//b if op=='int.div.checked' else a%b,)
  if op in ('int.add.checked','int.mul.checked'):
   value=a+b if op=='int.add.checked' else a*b
   if value>mask:raise Uncertain('checked arithmetic outside nonoverflowing domain')
   return (value,)
  raise Uncertain('unadmitted operation '+op)
 def walk(self,identifier,arguments,heap,depth,pure):
  if depth>=128:raise Hold('unchanged 128-depth interpretation bound reached')
  self.visited.add(identifier);d=self.c.program['definitions'][identifier]
  if self.c.read_primitives.handles(identifier):
   self.tick();self.primitive_calls[identifier]=self.primitive_calls.get(identifier,0)+1
   return [('return',(self.c.read_primitives.evaluate(identifier,arguments,heap),),heap)]
  blocks=self.c.blocks(identifier)
  def enter(block,values,h):
   params,nodes=blocks[block]
   if len(params)!=len(values):raise Hold('exact block argument arity required')
   return block,0,{name:value for (name,kind),value in zip(params,values)},h
  pending=[enter(d['entry'],arguments,heap)];outcomes=[]
  while pending:
   block,position,env,h=pending.pop()
   if position==0:
    proof=self.c.zero_pair_runs.fold(identifier,block,env,h)
    if proof is not None:
     self.tick();self.zero_pair_runs.append(proof);env=dict(env);env['v180']=proof['stop']
   nodes=blocks[block][1]
   while position<len(nodes):
    node=nodes[position];self.tick();kind=node['kind']
    if kind=='ret':outcomes.append(('return',tuple(env[a] for a in node['args']),h));break
    if kind=='jump':pending.append(enter(node['target'],tuple(env[a] for a in node['args']),h));break
    if kind=='branch':
     condition=env[node['condition']]
     if condition is UNKNOWN:
      if pure:raise Uncertain('undecided read-only branch')
      self.uncertainties.add(identifier+':'+str(node['line'])+':undecided-branch');edges=[node['yes'],node['no']]
     elif type(condition) is bool:edges=[node['yes'] if condition else node['no']]
     else:raise Hold('exact Boolean branch required')
     for target,names in edges:pending.append(enter(target,tuple(env[a] for a in names),dict(h)))
     break
    args=tuple(env[a] for a in node['args']);op=node['op']
    if op=='call':
     target=self.c.resolve(identifier,node['meta']['function'])
     if target==self.c.entry:
      if pure:raise Uncertain('Core entry is outside read-only interpretation')
      outcomes.append(('entry',(),h));break
     if target not in self.c.may_entry and target not in self.force_interpret:
      self.free_calls.add(target);returns=self.c.program['definitions'][target]['signature']['returns'];values=None
      if target in self.c.pure:
       try:
        r=self.walk(target,args,dict(h),depth+1,True)
        if len(r)!=1 or r[0][0]!='return':raise Uncertain('one read-only return')
        values=r[0][1]
       except Uncertain as exc:self.uncertainties.add(target+':'+str(exc))
      if values is None:
       if pure:raise Uncertain('callee not concretely interpreted')
       if target not in self.c.pure:
        for arg,typ in zip(args,self.c.program['definitions'][target]['signature']['params']):
         if isinstance(arg,Ref) and typ in ('mutbuf','buffer'):
          data,length=h[arg.identifier];h[arg.identifier]=(None,length if typ=='mutbuf' else None)
       values=tuple(self.fresh(h) if typ=='buffer' else UNKNOWN for typ in returns)
      self.bind(env,node['outputs'],values);position+=1;continue
     if pure:raise Uncertain('entry-reachable callee outside read-only interpretation')
     for result,values,returned_heap in self.walk(target,args,dict(h),depth+1,False):
      if result=='entry':outcomes.append((result,values,returned_heap))
      else:
       returned_env=dict(env);self.bind(returned_env,node['outputs'],values);pending.append((block,position+1,returned_env,returned_heap))
     break
    if op=='buffer.try_new':
     if pure:raise Uncertain('allocation never assumed by read-only interpretation')
     amount=args[0] if len(args)==1 and type(args[0]) is int else 'unknown'
     self.allocations.add((identifier,node['line'],amount));self.bind(env,node['outputs'],self.allocation_result(identifier,node,args,h));position+=1;continue
    if op=='owner.drop':
     if pure:raise Uncertain('owner mutation outside read-only interpretation')
     if len(args)!=1 or not isinstance(args[0],Ref):raise Hold('explicit owner drop')
     h[args[0].identifier]=(None,None);position+=1;continue
    try:values=self.operation(node,args,h)
    except Uncertain as exc:
     if pure:raise
     raise Hold(identifier+':'+str(node['line'])+':'+str(exc)) from exc
    self.bind(env,node['outputs'],values);position+=1
   else:raise Hold('missing complete block terminator')
  return outcomes
