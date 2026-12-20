"""Finite original7 request opcode provenance through original Python sources.

This analyzer resolves only literal opcode and sequence-prefix dataflow. Every
unresolved binding, mutation, raw emitter or forwarding shape rejects. Native
values, numerical results and owner memory are deliberately outside its scope.
"""
import ast,json
from _heptatorch_original_command_v1_common import need,sha
MANIFEST='863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a'
BASE='tests/wrapped_scalar_resource_review/portable07b/case_transport.py'
SUPPORT='tests/wrapped_scalar_resource_review/portable07b/support.py'
PROTOCOL='tests/wrapped_scalar_resource_review/portable07b/protocol.py'
OWNER='tests/wrapped_scalar_resource_review/portable07b/owner_client.py'
RECIPES=['tests/wrapped_scalar_resource_review/portable07b/test_wrapped_scalar_resources.py','tests/wrapped_scalar_resource_review/original07b/test_wrapped_scalar_resources.py','tests/differentiable_view_preserve_resource_review/test_preserve_resources.py','tests/backward_private_cache_resource_review/driver.py']
CREATE='''def create_packet(dtype,shape,raw,requires=0,opcode=97):
    assert len(shape)<=4 and opcode in (97,110)
    config=struct.pack('<8Q',len(shape),requires,*shape,*([0]*(4-len(shape))),160,len(raw))
    return b'HTORCH03'+struct.pack('<3Q',1,160+len(raw),0)+struct.pack('<8Q',opcode,dtype,96,0,0,0,0,0)+config+raw
'''
FULL='''def full(shape, value, requires=0):
    return (38, len(shape), requires, *shape, *([0] * (4 - len(shape))), bits(value))
'''
ONE='''def one(self,label,*command):
    record,=self.s.run([command]);self.mark(label);return record
'''
BATCH='''def batch(self, label, commands):
    status, recs = self.w.parse(self.s.exchange(self.w.packet(commands)))
    self.check(label+' header', status, 0)
    self.check(label+' opcode sequence', [r['opcode'] for r in recs], [x[0] for x in commands])
    self.mark(label)
    return recs
'''

def walk_scope(root):
 yield root
 for child in ast.iter_child_nodes(root):
  if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda)):continue
  yield from walk_scope(child)
def target_path(target,name):
 if isinstance(target,ast.Name):return ()if target.id==name else None
 if isinstance(target,(ast.Tuple,ast.List)):
  for index,item in enumerate(target.elts):
   found=target_path(item,name)
   if found is not None:return(index,)+found
 return None

class Provenance:
 def __init__(self,raw,name):
  self.raw=raw;self.name=name;self.tree=ast.parse(raw);self.parents={c:n for n in ast.walk(self.tree)for c in ast.iter_child_nodes(n)};self.evidence=[];self.active=set()
 def scope(self,node):
  while not isinstance(node,ast.FunctionDef):node=self.parents[node]
  return node
 def bindings(self,name,scope,allow_append=False):
  rows=[]
  for node in walk_scope(scope):
   if isinstance(node,(ast.Assign,ast.AnnAssign)):
    for target in node.targets if isinstance(node,ast.Assign)else[node.target]:
     path=target_path(target,name)
     if path is not None:rows.append((node.value,path,node))
   elif isinstance(node,ast.For):
    path=target_path(node.target,name)
    if path is not None:
     for value in self.iter_values(node.iter,scope):rows.append((value,path,node))
   elif isinstance(node,ast.AugAssign)and isinstance(node.target,ast.Name)and node.target.id==name:
    need(allow_append and isinstance(node.op,ast.Add),'only separately admitted sequence suffix append preserves a head')
  return rows
 def component(self,node,path,scope):
  if not path:return node
  need(isinstance(node,(ast.Tuple,ast.List))and not any(isinstance(x,ast.Starred)for x in node.elts),'complete literal tuple binding')
  need(path[0]<len(node.elts),'tuple binding arity');return self.component(node.elts[path[0]],path[1:],scope)
 def iter_values(self,node,scope):
  if isinstance(node,(ast.List,ast.Tuple,ast.Set)):return node.elts
  if isinstance(node,ast.Name):
   values=[]
   for expr,path,site in self.bindings(node.id,scope):values.extend(self.iter_values(self.component(expr,path,scope),scope))
   need(values,'complete finite iterable binding '+node.id);return values
  if isinstance(node,ast.Call)and isinstance(node.func,ast.Name)and node.func.id=='range':
   arguments=[self.scalar(x,scope)for x in node.args];need(all(len(x)==1 for x in arguments),'literal range parameters')
   result=list(range(*(next(iter(x))for x in arguments)));need(len(result)<=64,'finite range source bound');return[ast.Constant(x)for x in result]
  raise ValueError('unresolved finite opcode iterable: '+ast.unparse(node))
 def scalar(self,node,scope):
  if isinstance(node,ast.Constant)and type(node.value)is int:return{node.value}
  if isinstance(node,ast.Name):
   key=('scalar',scope.lineno,node.id);need(key not in self.active,'cyclic opcode value');self.active.add(key)
   try:
    rows=self.bindings(node.id,scope);result=set()
    for expr,path,site in rows:result|=self.scalar(self.component(expr,path,scope),scope)
    if not rows and node.id=='opcode'and scope.name=='view':
     positional=scope.args.posonlyargs+scope.args.args;defaults=dict(zip([x.arg for x in positional[-len(scope.args.defaults):]],scope.args.defaults));need(node.id in defaults,'original default view opcode');result=self.scalar(defaults[node.id],scope)
    need(result,'all opcode bindings resolved '+node.id)
    self.evidence.append(dict(kind='scalar-binding',function=scope.name,name=node.id,values=sorted(result),sites=[dict(line=site.lineno,source=ast.unparse(site).split('\n')[0])for expr,path,site in rows]));return result
   finally:self.active.remove(key)
  raise ValueError('unresolved opcode expression: '+ast.unparse(node))
 def head(self,node,scope):
  if isinstance(node,(ast.Tuple,ast.List)):
   need(node.elts,'nonempty command tuple');first=node.elts[0];return self.head(first.value,scope)if isinstance(first,ast.Starred)else self.scalar(first,scope)
  if isinstance(node,ast.Call):
   name=ast.unparse(node.func)
   if name in('list','tuple'):need(len(node.args)==1 and not node.keywords,'complete sequence conversion');return self.head(node.args[0],scope)
   if name in('self.w.full','c.w.full'):return{38}
  if isinstance(node,ast.Name):
   key=('head',scope.lineno,node.id);need(key not in self.active,'cyclic sequence head');self.active.add(key)
   try:
    rows=self.bindings(node.id,scope,allow_append=True);need(rows,'complete command binding '+node.id);result=set()
    for expr,path,site in rows:result|=self.head(self.component(expr,path,scope),scope)
    for site in walk_scope(scope):
     if isinstance(site,ast.Attribute)and isinstance(site.value,ast.Name)and site.value.id==node.id:raise ValueError('unproved method on command sequence '+ast.unparse(site))
     if isinstance(site,ast.Delete):
      for target in site.targets:need(not any(isinstance(x,ast.Name)and x.id==node.id for x in ast.walk(target)),'command sequence deletion cannot preserve the first word')
     if isinstance(site,(ast.Assign,ast.AnnAssign)):
      targets=site.targets if isinstance(site,ast.Assign)else[site.target]
      for target in targets:
       if isinstance(target,ast.Subscript)and isinstance(target.value,ast.Name)and target.value.id==node.id:
        indices=self.scalar(target.slice,scope);need(all(i>=0 for i in indices),'negative dynamic index cannot establish head isolation')
        if 0 in indices:result|=self.scalar(site.value,scope)
      need(not isinstance(site.value,ast.Name)or site.value.id!=node.id,'mutable command sequence cannot be aliased')
    self.evidence.append(dict(kind='command-head-binding',function=scope.name,name=node.id,values=sorted(result)));return result
   finally:self.active.remove(key)
  if isinstance(node,ast.IfExp):return self.head(node.body,scope)|self.head(node.orelse,scope)
  raise ValueError('unresolved command head: '+ast.unparse(node))
 def commands(self,node,scope):
  if isinstance(node,(ast.List,ast.Tuple)):
   result=set()
   for command in node.elts:result|=self.head(command,scope)
   return result
  if isinstance(node,ast.IfExp):return self.commands(node.body,scope)|self.commands(node.orelse,scope)
  raise ValueError('unresolved complete command list: '+ast.unparse(node))
 def raw_packet(self,node,scope):
  if isinstance(node,ast.Call)and ast.unparse(node.func)=='create_packet':return{97,110}
  if isinstance(node,ast.Name):
   rows=self.bindings(node.id,scope);need(rows,'complete raw packet binding');result=set()
   for expr,path,site in rows:result|=self.raw_packet(self.component(expr,path,scope),scope)
   return result
  raise ValueError('unproved raw packet source: '+ast.unparse(node))

 def analyze(self):
  rows=[];forwarders=[]
  for node in ast.walk(self.tree):
   if isinstance(node,ast.Attribute)and node.attr in('one','refusal','batch','view')and ast.unparse(node.value)in('self','c'):
    parent=self.parents.get(node);need(isinstance(parent,ast.Call)and parent.func is node,'native command method cannot be aliased')
   if not isinstance(node,ast.Call):continue
   target=ast.unparse(node.func)
   if target.startswith(('self.s.','c.s.')):need(target.split('.')[-1]in('run','owner','exchange','finish'),'complete explicit native transport surface')
   if target not in('self.one','c.one','self.batch','c.batch','self.refusal','c.refusal','self.view','c.view','self.s.run','self.s.exchange','c.s.exchange','self.w.packet','c.w.packet'):continue
   scope=self.scope(node);ops=None;kind=None
   if target in('self.view','c.view'):
    need(len(node.args)<=4 and not any(isinstance(x,ast.Starred)for x in node.args)and not any(k.arg in(None,'opcode')for k in node.keywords),'every original view caller preserves default opcode111');continue
   if target in('self.one','c.one'):
    need(len(node.args)>=2 and not node.keywords,'complete labelled single command');ops=self.head(ast.Tuple(elts=node.args[1:],ctx=ast.Load()),scope);kind='complete-single-command-head'
   elif target in('self.batch','c.batch','self.refusal','c.refusal'):
    need(len(node.args)>=2 and not isinstance(node.args[1],ast.Starred),'complete command-list argument');ops=self.commands(node.args[1],scope);kind='complete-command-list-heads'
    for kw in node.keywords:
     need(kw.arg is not None,'no dynamic keyword dictionary at a native emitter')
     if kw.arg=='packet':ops|=self.raw_packet(kw.value,scope);kind+='-and-guarded-raw-packet'
   elif target=='self.s.run':
    need(self.name==BASE and scope.name=='one','only exact original one forwarder invokes Session.run');forwarders.append(dict(line=node.lineno,kind='exact-one-forwarder',call=ast.unparse(node)));continue
   elif target in('self.w.packet','c.w.packet'):
    if scope.name=='batch'and self.name in RECIPES[:2]:forwarders.append(dict(line=node.lineno,kind='exact-batch-forwarder',call=ast.unparse(node)));continue
    if scope.name=='refusal'and self.name==BASE:forwarders.append(dict(line=node.lineno,kind='exact-refusal-forwarder',call=ast.unparse(node)));continue
    need(len(node.args)==1 and not node.keywords,'complete direct packet list');ops=self.commands(node.args[0],scope);kind='direct-original-packet-command-heads'
   elif target in('self.s.exchange','c.s.exchange'):
    need(len(node.args)==1 and not node.keywords,'complete direct exchange argument');text=ast.unparse(node.args[0])
    if scope.name=='typed'and self.name==BASE:
     need(text=='create_packet(dtype, shape, raw, requires, opcode)','complete guarded typed constructor forwarding');ops={97,110};kind='guarded-original-typed-constructor'
    elif scope.name=='refusal'and self.name==BASE:
     need(text=='self.w.packet(commands) if packet is None else packet','complete original refusal selection');forwarders.append(dict(line=node.lineno,kind='exact-refusal-selection',call=ast.unparse(node)));continue
    elif scope.name=='batch'and self.name in RECIPES[:2]:
     need(text=='self.w.packet(commands)','complete original batch forwarding');forwarders.append(dict(line=node.lineno,kind='exact-batch-selection',call=ast.unparse(node)));continue
    else:
     need(isinstance(node.args[0],ast.Call)and ast.unparse(node.args[0].func)in('c.w.packet','self.w.packet'),'no other raw request emitter');continue
   need(ops is not None and all(0<=x<=114 and x!=3 for x in ops),'all source-derived command heads lie in the original legacy domain')
   rows.append(dict(line=node.lineno,function=scope.name,kind=kind,opcodes=sorted(ops),complete_call=ast.unparse(node)))
  return dict(file=self.name,bytes=len(self.raw),sha256=sha(self.raw),status='PASS_ALL_ORIGINAL_RESOURCE_EMISSION_SITES',opcodes=sorted({x for r in rows for x in r['opcodes']}),sites=rows,forwarding_sites=forwarders,binding_evidence=self.evidence,whole_ast_sha256=sha(ast.dump(self.tree,include_attributes=False).encode()))

def prove(files,manifest_raw,asstrided_module):
 need(sha(manifest_raw)==MANIFEST,'fixed original resource7 manifest');manifest=json.loads(manifest_raw);wanted=set(RECIPES+[BASE,SUPPORT,PROTOCOL,OWNER]);need(set(files)==wanted,'complete resource recipe and forwarding sources')
 for path,raw in files.items():
  pin=manifest['files'][path];need(len(raw)==pin['bytes']and sha(raw)==pin['sha256'],'whole original resource bytes '+path)
 # Three filesystem packages use byte-identical original transport/helper
 # definitions. Check all their manifest entries before sharing the theorem.
 shared=[]
 for directory in ['tests/wrapped_scalar_resource_review/original07b','tests/wrapped_scalar_resource_review/portable07b','tests/differentiable_view_preserve_resource_review']:
  for name,source in [('case_transport.py',BASE),('support.py',SUPPORT),('protocol.py',PROTOCOL),('owner_client.py',OWNER)]:
   path=directory+'/'+name;pin=manifest['files'][path];need(pin['sha256']==sha(files[source])and pin['bytes']==len(files[source]),'shared source is whole-byte identical '+path);shared.append(dict(path=path,identical_to=source,sha256=pin['sha256']))
 protocol=ast.parse(files[PROTOCOL]);owner=ast.parse(files[OWNER]);base=ast.parse(files[BASE]);support=ast.parse(files[SUPPORT]);exact=asstrided_module.exact_function;defn=asstrided_module.defn
 transport=[exact(defn(protocol,'packet'),asstrided_module.PACKET),exact(defn(protocol,'run','Session'),asstrided_module.RUN),exact(defn(owner,'exchange','OwnerSession'),asstrided_module.EXCHANGE),exact(defn(protocol,'full'),FULL),exact(defn(base,'one','Case'),ONE),exact(defn(support,'create_packet'),CREATE)]
 for path in RECIPES[:2]:transport.append(exact(defn(ast.parse(files[path]),'batch','Case'),BATCH))
 refusal=defn(base,'refusal','Case');parents={c:n for n in ast.walk(refusal)for c in ast.iter_child_nodes(n)}
 for node in ast.walk(refusal):
  if isinstance(node,ast.Name)and node.id in('commands','packet'):
   need(isinstance(node.ctx,ast.Load),'forwarded packet/commands never overwritten')
   parent=parents[node]
   if node.id=='commands':need(isinstance(parent,ast.Call)and ast.unparse(parent.func)=='self.w.packet','command list only passed to original encoder')
   else:need(isinstance(parent,(ast.Compare,ast.IfExp)),'raw packet only used in original conditional forwarding')
 transport.append(dict(name='Case.refusal',relation='commands and packet are never modified or aliased; one exact conditional encoder or raw-byte forwarding call',complete_ast=ast.dump(refusal,include_attributes=False)))
 rows=[Provenance(files[path],path).analyze()for path in[BASE]+RECIPES]
 return dict(status='PASS_ORIGINAL7_SOURCE_DERIVED_REQUEST_OPCODE_DOMAIN',cases=7,manifest_sha256=sha(manifest_raw),files=[dict(path=k,bytes=len(v),sha256=sha(v))for k,v in sorted(files.items())],shared_whole_source_bindings=shared,recipes=rows,transport_first_word_preservation=transport,opcodes=sorted({x for r in rows for x in r['opcodes']}),unary_opcode3_possible=False,new_command_opcodes_possible=False,original_portable_recipes=3,preserve_recipes=3,backward_recipe=1,original07b_class_and_helpers_also_analyzed=True,dtype_domain_proved=False,descriptor_memory_invariant_proved=False,native_executed=False,full_source33_admission='HOLD')
