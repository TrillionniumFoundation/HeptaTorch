import hashlib,json,runpy,time
from pathlib import Path
R=Path(__file__).resolve().parent;start=time.monotonic();MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
vm=(R/'source/ORIGINAL_VM_AND_MODEL.py').read_bytes();need(pin(vm)==dict(bytes=21927,sha256='4eb0d3d5787448a43e1c145d9db0453002819cff99c1bcd147a7e59d2b2d1031'),'whole fixed parser/VM')
M=runpy.run_path(str(R/'source/ORIGINAL_VM_AND_MODEL.py'),run_name='_original_symbolic_parse');parse=M['parse']
before=(R/'source/BEFORE_CLOSURE.hepta').read_text();after=(R/'source/AFTER_CLOSURE.hepta').read_text();f=parse(before);g=parse(after)
need(len(f)==len(g)==205 and sorted(n for n in f if f[n]['text']!=g[n]['text'])==['getw'],'one whole function changes')
reachable=set();pending=['object_address']
while pending:
 n=pending.pop()
 if n in reachable:continue
 need(n in f and f[n]['text']==g[n]['text'],'opaque call complete dependency unchanged');reachable.add(n);pending+=f[n]['calls']
need('getw'not in reachable and not f['so_uget']['calls']and f['so_uget']['text']==g['so_uget']['text'],'unchanged opaque callee is independent of new wrapper')
def A(x=0,p=0,c=0):return('A',x&MASK,p&MASK,c&MASK)
def W(bits):return('W',tuple(tuple(sorted(set(b)))for b in bits))
def constant(v):need(v[0]=='A'and v[1]==v[2]==0,'compile-time scalar required');return v[3]
def bits(v,width=64):
 if v[0]=='W':return tuple(v[1][i]if i<len(v[1])else()for i in range(width))
 n=constant(v);return tuple(('1',)if(n>>i)&1 else()for i in range(width))
class Symbolic:
 def __init__(self,functions):self.functions=functions;self.opaque=[];self.loads=[];self.trace=[];self.steps=0;self.shifts=[]
 def run(self,name,args):
  fn=self.functions[name];regs=[None]*fn['registers'];block=fn['start'];values=args
  while True:
   pp,code=fn['blocks'][block];need(len(pp)==len(values),'complete symbolic block arity')
   for k,v in zip(pp,values):regs[k]=v
   for ins in code:
    self.steps+=1;need(self.steps<=1000,'whole finite8 symbolic execution bound');kind=ins[0]
    if kind=='ret':
     need(len(ins[1])==1,'one exact source result');v=regs[ins[1][0]];self.trace.append(dict(function=name,block=block,kind='ret',value=v));return v
    if kind=='jump':
     self.trace.append(dict(function=name,block=block,kind='jump',target=ins[1]));block=ins[1];values=[regs[k]for k in ins[2]];break
    if kind=='branch':
     need(type(regs[ins[1]])is bool,'all original loop branches statically resolved');yes=regs[ins[1]];target=ins[2]if yes else ins[4];values=[regs[k]for k in(ins[3]if yes else ins[5])];self.trace.append(dict(function=name,block=block,kind='branch',decision=yes,target=target));block=target;break
    _,dest,typ,op,aa,meta=ins;a=[regs[k]for k in aa]
    if op=='const':v=A(c=meta['value'])
    elif op=='call':
     target=meta['function']
     if target=='object_address':
      need(a[0]==('OWNER',)and a[1]==A(x=1),'identical initial original opaque call and arguments');self.opaque.append(dict(name=target,args=a,may_mutate_owner=True,may_trap=True));v=A(p=1)
     else:
      need(target=='so_uget'and name=='getw','only complete known read helper is expanded');v=self.run(target,a)
    elif op=='int.cast':
     if a[0][0]=='W':v=W(bits(a[0],8 if typ=='u8'else 64))
     else:need(typ in('u64','usize'),'64bit address cast');v=a[0]
    elif op in('int.add.wrap','int.sub.wrap'):
     need(a[0][0]==a[1][0]=='A','affine pure address arithmetic');sign=1 if op=='int.add.wrap'else-1;v=A(*(a[0][i]+sign*a[1][i]for i in(1,2,3)))
    elif op=='int.mul.wrap':v=A(c=constant(a[0])*constant(a[1]))
    elif op=='compare.lt':v=constant(a[0])<constant(a[1])
    elif op=='buffer.load':
     need(a[0]==('OWNER',)and a[1][0]=='A','same arbitrary post-call owner');index=len(self.loads);self.loads.append(dict(owner='arbitrary_owner_after_common_object_address',address=a[1]));v=W([(str(index)+'.'+str(i),)for i in range(8)])
    elif op=='int.shl.checked':
     shift=constant(a[1]);need(0<=shift<64,'all checked shifts cannot trap');self.shifts.append(shift);b=bits(a[0]);v=W([b[i-shift]if i>=shift else()for i in range(64)])
    elif op=='bit.or':
     left,right=bits(a[0]),bits(a[1]);v=W([('1',)if'1'in left[i]+right[i]else left[i]+right[i]for i in range(64)])
    else:raise AssertionError('unhandled actual source opcode '+op)
    regs[dest]=v;self.trace.append(dict(function=name,block=block,opcode=op,args=a,result=v))
 def check(self):
  result=self.run('getw',[('OWNER',),A(x=1)]);need(len(self.opaque)==1 and len(self.loads)==8,'entire common opaque call and eight ordered loads');return dict(opaque_calls=self.opaque,ordered_loads=self.loads,return_bits=bits(result),checked_shifts=self.shifts,source_steps=self.steps,full_instruction_trace=self.trace)
def observable(v):return(v['opaque_calls'],v['ordered_loads'],v['return_bits'])
x=Symbolic(f).check();y=Symbolic(g).check();need(observable(x)==observable(y),'all-input exact effect and bit dependency equality')
source=g['getw']['text'];mutants=[]
for name,text in[
 ('add-instead-of-subtract',source.replace('relative:u64 = int.sub.wrap(physical,storage_base)','relative:u64 = int.add.wrap(physical,storage_base)')),
 ('wrong-base',source.replace('storage_base:u64 = const() {"value":139264}','storage_base:u64 = const() {"value":139263}')),
 ('wrong-common-call-offset-zero',source.replace('  physical:u64 = call(v0,v1) {"function":"object_address"}','  wrong_offset:u64 = const() {"value":0}\n  physical:u64 = call(v0,wrong_offset) {"function":"object_address"}'))]:
 need(text!=source,'actual mutated full source');h=dict(g);h.update(parse(text));observed=None
 try:
  observed=Symbolic(h).check();need(observable(observed)==observable(x),'full symbolic observables changed')
 except AssertionError as e:mutants.append(dict(name=name,source=text,rejected=True,reason=str(e),complete_observed_symbolic_execution=observed))
 else:raise AssertionError('actual mutated HIA accepted '+name)
report=dict(schema='heptatorch.shared-word-getter.complete-symbolic-source-proof.v1',status='PASS',elapsed_seconds=time.monotonic()-start,source_before=pin(f['getw']['text'].encode()),source_after=pin(g['getw']['text'].encode()),all_u64_input_offsets=True,arbitrary_original_opaque_call_return_and_post_call_owner=True,opaque_call_trap_prefix_unchanged=True,all_eight_ordered_addresses_and_first_bounds_trap_equal=True,all64_return_bit_dependencies_equal=True,all_checked_shifts_in_range=True,pointer_bits=64,opaque_dependency_functions=sorted(reachable),all_opaque_dependencies_unchanged=True,before=x,after=y,mutants=mutants,native_executed=False,finite289_model_executed=False,runtime_qualified=False,complete_sources={n:f[n]['text']for n in sorted(reachable|{'getw','so_uget'})},new_getw_source=source)
out=R/'SYMBOLIC_PROOF.json';need(not out.exists(),'fresh complete symbolic output');out.write_bytes(enc(report));print(json.dumps({k:v for k,v in report.items()if k not in('before','after','mutants','complete_sources','new_getw_source')},sort_keys=True))
