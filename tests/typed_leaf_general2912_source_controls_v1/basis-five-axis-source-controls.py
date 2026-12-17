#!/usr/bin/env python3
"""Interpret only bounded integer HIA paths against explicit synthetic getter/allocator contracts.

This does not execute ELF, native HIA, Torch, or a real Owner. Full parent source and
all original numerical/Owner observers remain separate, mandatory native gates.
"""
import argparse,hashlib,importlib.util,itertools,json,math,re,sys
from pathlib import Path

MASK=(1<<64)-1
PREFIX='pentaleaf2904_'
FN=re.compile(r'^fn (\w+)\(([^)]*)\)[^\n]*\n([\s\S]*?)^end\n',re.M)
BLOCK=re.compile(r'^block (\w+)\(([^)]*)\)$')
OP=re.compile(r'^  (\w+):(u64|bool|mutbuf) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$')
BRANCH=re.compile(r'^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$')
JUMP=re.compile(r'^  jump (\w+)\(([^)]*)\)$')
RET=re.compile(r'^  ret\((\w+)\)$')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def args(text):return text.split(',')if text else[]
def names(text):return [x.split(':')[0]for x in args(text)]
def parse(source):
 functions={}
 for hit in FN.finditer(source):
  name,params,body=hit.groups();need(name not in functions,'unique function')
  blocks={};current=None
  for line in body.splitlines():
   match=BLOCK.fullmatch(line)
   if match:
    label,signature=match.groups();need(label not in blocks,'unique block')
    current=dict(parameters=names(signature),instructions=[]);need(len(current['parameters'])<=16,'native block parameter cap')
    blocks[label]=current;continue
   need(current is not None,'instruction belongs to a block')
   if line:current['instructions'].append(line)
  functions[name]=dict(parameters=names(params),blocks=blocks)
 return functions
class VM:
 def __init__(self,source,shape,strides,output_strides=None,dtype=5,allocation_failure=False):
  self.functions=parse(source);self.steps=0;self.allocations=[];self.writes=[]
  self.shape=list(shape);self.strides=list(strides);self.count=math.prod(shape);self.dtype=dtype
  out=[];stride=1
  for size in reversed(shape):out.insert(0,stride);stride*=max(size,1)
  self.output_strides=out if output_strides is None else list(output_strides)
  self.available=1+sum((n-1)*s for n,s in zip(shape,strides)) +4
  self.memory={0:0,80:0};self.allocation_failure=allocation_failure
  self.descriptors={1:0x1000,2:0x1400};self.shapes={1:0x2000,2:0x2800};self.stride_bases={1:0x2400,2:0x2c00}
  self.plan=0x3000
  for node in [1,2]:
   base=self.descriptors[node];self.memory[base]=len(shape);self.memory[base+8]=self.count
   for i,size in enumerate(shape):
    self.memory[self.shapes[node]+8*i]=size&MASK
    self.memory[self.stride_bases[node]+8*i]=(strides if node==1 else self.output_strides)[i]&MASK
 def external(self,name,arguments):
  s=arguments[0];need(s==1,'one explicit synthetic state')
  if name=='getw':
   need(len(arguments)==2 and arguments[1]in self.memory,'complete synthetic word exists')
   return self.memory[arguments[1]]
  if name=='putw':
   need(len(arguments)==3 and self.plan<=arguments[1]<self.plan+160 and arguments[1]%8==0,
        'all plan writes inside exact160-byte allocation')
   need(self.allocations==[160],'one successful allocation before any plan write')
   self.memory[arguments[1]]=arguments[2];self.writes.append((arguments[1],arguments[2]));return 1
  if name=='alloc':
   need(arguments==[1,160]and not self.allocations,'exact sole160-byte private plan allocation')
   self.allocations.append(160)
   if self.allocation_failure:self.memory[0]=3;return 0
   self.memory[80]=42
   for offset in range(0,160,8):self.memory[self.plan+offset]=0
   return self.plan
  need(len(arguments)==2 and arguments[1]in (1,2),'complete synthetic descriptor identity')
  node=arguments[1]
  if name=='dptr':return self.descriptors[node]
  if name=='rankn_shape_base':return self.shapes[node]
  if name=='rankn_stride_base':return self.stride_bases[node]
  if name=='tensor_dtype':return self.dtype
  if name=='leaflayout2849_available':return self.available
  raise AssertionError('unknown external helper: '+name)
 def call(self,name,arguments):
  helpers={'getw','putw','alloc','dptr','rankn_shape_base','rankn_stride_base','tensor_dtype','leaflayout2849_available'}
  if name in helpers:return self.external(name,arguments)
  allowed={PREFIX+x for x in ['geometry','unique','axis','plan','decode']}|{
      'interleaf2876_gcd','interleaf2876_inverse','quadleaf2895_pair_collision','trileaf2885_pair_decode'}
  need(name in allowed and name in self.functions,'exact permitted full HIA call closure: '+name)
  f=self.functions[name];need(len(arguments)==len(f['parameters']),'whole actual HIA call arity')
  label='start';incoming=list(arguments)
  while True:
   block=f['blocks'][label];need(len(incoming)==len(block['parameters']),'whole block arity')
   env=dict(zip(block['parameters'],incoming));transfer=None
   for line in block['instructions']:
    self.steps+=1;need(self.steps<=12000000,'explicit bounded source interpretation')
    hit=OP.fullmatch(line)
    if hit:
     variable,kind,operation,operands,attr=hit.groups()
     need(variable not in env,'single actual SSA assignment')
     vals=[env[x]for x in args(operands)];attributes={}if attr is None else json.loads(attr)
     if operation=='const':value=attributes['value']
     elif operation=='call':value=self.call(attributes['function'],vals)
     elif operation=='int.add.wrap':value=(vals[0]+vals[1])&MASK
     elif operation=='int.sub.wrap':value=(vals[0]-vals[1])&MASK
     elif operation=='int.mul.wrap':value=(vals[0]*vals[1])&MASK
     elif operation=='int.div.checked':need(vals[1]>0,'positive divisor');value=vals[0]//vals[1]
     elif operation=='int.rem.checked':need(vals[1]>0,'positive modulus');value=vals[0]%vals[1]
     elif operation=='select':need(vals[0]in(0,1),'bool select');value=vals[1]if vals[0]else vals[2]
     elif operation=='bool.and':need(all(x in(0,1)for x in vals),'bool and');value=int(vals[0]and vals[1])
     elif operation=='bool.or':need(all(x in(0,1)for x in vals),'bool or');value=int(vals[0]or vals[1])
     elif operation.startswith('compare.'):
      a,b=vals;cmp=operation.removeprefix('compare.')
      need(cmp in ['eq','ne','lt','le','gt','ge'],'known unsigned compare')
      value=int({'eq':a==b,'ne':a!=b,'lt':a<b,'le':a<=b,'gt':a>b,'ge':a>=b}[cmp])
     else:raise AssertionError('unknown HIA operation: '+operation)
     need(type(value)in(int,bool)and 0<=value<=MASK,'exact uint64 result')
     if kind=='bool':need(value in(0,1),'actual bool result')
     env[variable]=int(value);continue
    hit=BRANCH.fullmatch(line)
    if hit:
     cond,yes,yesargs,no,noargs=hit.groups();need(env[cond]in(0,1),'bool branch')
     transfer=(yes,[env[x]for x in args(yesargs)])if env[cond]else(no,[env[x]for x in args(noargs)]);break
    hit=JUMP.fullmatch(line)
    if hit:transfer=(hit[1],[env[x]for x in args(hit[2])]);break
    hit=RET.fullmatch(line)
    if hit:return env[hit[1]]
    raise AssertionError('unparsed actual HIA instruction: '+line)
   need(transfer is not None,'whole block has a terminator')
   label,incoming=transfer
def values_for(shape,strides,weights):
 addresses={};collision=False
 for coord in itertools.product(*(range(x)for x in shape)):
  address=sum(x*s for x,s in zip(coord,strides));logical=sum(x*s for x,s in zip(coord,weights))
  if address in addresses:collision=True
  else:addresses[address]=logical
 return addresses,not collision
def replace_body(source,name,body):
 hits=[m for m in FN.finditer(source)if m[1]==name];need(len(hits)==1,'one full function')
 old=hits[0][0];need(source.count(old)==1,'whole source substitution')
 return source.replace(old,body,1),old
def bad_middle(source):
 name=PREFIX+'unique';body=next(m[0]for m in FN.finditer(source)if m[1]==name)
 block=body.split('block middle_begin(',1)[1].split('\nblock ',1)[0]
 selected=[line for line in block.splitlines()if' = select('in line];need(len(selected)==1,'one middle lower selector')
 old=selected[0];match=OP.fullmatch(old);parts=args(match[4]);need(len(parts)==3,'select triple')
 new=old.replace('('+match[4]+')','('+','.join([parts[0],parts[1],parts[1]])+')',1)
 return replace_body(source,name,body.replace(old,new,1))[0]
def bad_zero(source):
 name=PREFIX+'unique';body=next(m[0]for m in FN.finditer(source)if m[1]==name)
 for label in ['positive','negative']:
  block='block '+label+'(';start=body.index(block);end=body.find('\nblock ',start+len(block))
  if end<0:end=body.index('\nend',start)
  text=body[start:end];lines=text.splitlines();definitions={}
  for i,line in enumerate(lines):
   match=OP.fullmatch(line)
   if not match:continue
   variable,kind,operation,operands,attribute=match.groups();definitions[variable]=(operation,args(operands))
   if operation=='call'and json.loads(attribute or'{}').get('function')=='quadleaf2895_pair_collision':
    T=args(operands)[0];need(definitions[T][0]=='int.add.wrap','actual shifted T add')
    R=definitions[T][1][-1];hit=variable
    zero='mut_'+label+'_zero';test='mut_'+label+'_test';result='mut_'+label+'_hit'
    insert=[f'  {zero}:u64 = const() {{"value":0}}',
            f'  {test}:bool = compare.eq({R},{zero})',
            f'  {result}:u64 = select({test},{zero},{hit})']
    tail=lines[i+1:];need(sum(x.count('('+hit+',')for x in tail)==1,'one actual hit comparison')
    tail=[x.replace('('+hit+',','('+result+',')for x in tail]
    lines=lines[:i+1]+insert+tail;break
  else:raise AssertionError('missing full pair call')
  body=body[:start]+'\n'.join(lines)+body[end:]
 return replace_body(source,name,body)[0]
def bad_packing(source):
 for name in [PREFIX+'plan',PREFIX+'decode']:
  body=next(m[0]for m in FN.finditer(source)if m[1]==name)
  lines=body.splitlines();constants={};denominators=set()
  for i,line in enumerate(lines):
   match=OP.fullmatch(line)
   if not match:continue
   var,kind,op,operands,attribute=match.groups()
   if op=='const':constants[var]=(i,json.loads(attribute)['value'])
   if op in ['int.div.checked','int.rem.checked']:denominators.add(args(operands)[1])
  count=0
  for variable,(i,value)in constants.items():
   if value not in(262144,68719476736):continue
   if name.endswith('decode')and variable not in denominators:continue
   replacement=131072 if value==262144 else 17179869184
   lines[i]=lines[i].replace('{"value":'+str(value)+'}','{"value":'+str(replacement)+'}',1);count+=1
  need(count>0,'actual packing constants changed')
  source=replace_body(source,name,'\n'.join(lines)+'\n')[0]
 return source
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
 raw=a.source.read_bytes();source=raw.decode('ascii');a.output.mkdir(parents=True,exist_ok=False)
 cases=[
  dict(name='minimal',shape=[2]*5,strides=[2,3,4,8,16]),
  dict(name='reversed-axes',shape=[2]*5,strides=[16,8,4,3,2]),
  dict(name='noncoprime',shape=[2]*5,strides=[4,6,8,16,32]),
  dict(name='unequal',shape=[2,3,2,2,2],strides=[2,3,10,20,40]),
  dict(name='zero-plane-collision',shape=[2]*5,strides=[2,3,5,16,32]),
  dict(name='negative-middle-collision',shape=[2]*5,strides=[2,5,6,101,102]),
  dict(name='rank64',shape=[1]*59+[2]*5,strides=[0]*59+[2,3,4,8,16]),
  dict(name='countcap-packed-weight',shape=[2,2,2,2,16384],strides=[2,3,4,8,16],
       output_strides=[16384,32768,65536,131072,1],sample=True),
  dict(name='max-small-planes',shape=[12]*5,strides=[20736,1728,144,12,1],sample=True)]
 rows=[]
 for case in cases:
  vm=VM(source,case['shape'],case['strides'],case.get('output_strides'))
  addresses,expected=values_for(vm.shape,vm.strides,vm.output_strides);before=dict(vm.memory)
  actual=vm.call(PREFIX+'geometry',[1,1]);need(actual==int(expected),(case['name'],'full emitted geometry'))
  need(vm.memory==before and not vm.allocations and not vm.writes,'pure geometry performs no synthetic writes')
  plan=vm.call(PREFIX+'plan',[1,1,2]);need(bool(plan)==expected,(case['name'],'actual emitted plan'))
  probes=[]
  if expected:
   need(vm.allocations==[160]and len(vm.writes)==20 and
        {x for x,_ in vm.writes}==set(range(vm.plan,vm.plan+160,8)),'complete20-word160-byte actual source writes')
   offsets=range(vm.available+1)if not case.get('sample')else sorted(set([0,1,2,3,4,17,31,33,vm.available//2,vm.available-5,vm.available-1,vm.available]))
   for offset in offsets:
    old=dict(vm.memory);vm.steps=0;got=vm.call(PREFIX+'decode',[1,plan,offset,vm.count])
    want=addresses[offset]+1 if offset in addresses else 0
    need(got==want,(case['name'],offset,got,want));need(vm.memory==old,'decoder is read-only')
    probes.append(dict(offset=offset,actual=got))
  else:need(vm.memory==before and not vm.allocations and not vm.writes,'rejected geometry does not allocate')
  rows.append(dict(case=case,injective=expected,logical_addresses_enumerated=vm.count,
                   physical_probes=probes,full_physical_domain=not case.get('sample',False),
                   allocation_bytes=vm.allocations,plan_writes=len(vm.writes)))
  print(json.dumps(dict(stage='source-case',name=case['name'],injective=expected,physical_probes=len(probes))),flush=True)
 controls=[]
 for label,mutate,shape,strides in [
    ('R-zero',bad_zero,[2]*5,[2,3,5,16,32]),
    ('negative-middle',bad_middle,[2]*5,[2,5,6,101,102])]:
  bad=mutate(source);vm=VM(bad,shape,strides)
  got=vm.call(PREFIX+'geometry',[1,1]);need(got==1,'semantic mutant exposes rejected collision: '+label)
  (a.output/(label+'-mutant.hepta')).write_text(bad)
  controls.append(dict(name=label,mutant_source=pin(bad.encode()),baseline_expected=0,mutant_actual=got,rejected=True))
 bad=bad_packing(source);case=cases[-2];vm=VM(bad,case['shape'],case['strides'],case['output_strides'])
 plan=vm.call(PREFIX+'plan',[1,1,2]);need(plan==vm.plan,'packing mutant reaches actual allocation')
 got=vm.call(PREFIX+'decode',[1,plan,0,vm.count]);need(got!=1,'17-bit packing loses a valid131072 output weight')
 (a.output/'packing17-mutant.hepta').write_text(bad)
 controls.append(dict(name='17bit-packing',mutant_source=pin(bad.encode()),baseline_expected=1,mutant_actual=got,rejected=True))
 vm=VM(source,[2]*5,[2,3,4,8,16],allocation_failure=True)
 need(vm.call(PREFIX+'plan',[1,1,2])==0 and vm.allocations==[160]and not vm.writes,'allocation failure returns0 without a plan write')
 domain=[]
 for name,shape,strides in [('zero-size',[0,2,2,2,2],[2,3,4,8,16]),('zero-active-stride',[2]*5,[0,3,4,8,16]),
                            ('negative-active-stride',[2]*5,[-1,3,4,8,16]),('six-active',[2]*6,[2,3,4,8,16,32]),
                            ('count-over-cap',[2,2,2,2,16385],[2,3,4,8,16])]:
  vm=VM(source,shape,strides);before=dict(vm.memory)
  need(vm.call(PREFIX+'geometry',[1,1])==0 and vm.memory==before and not vm.allocations,name)
  domain.append(name)
 need(a.source.read_bytes()==raw,'complete original source unchanged')
 report=dict(status='PASS_EMITTED_FIVE_AXIS_INTEGER_SOURCE_PATHS_AND_EXPLICIT_SYNTHETIC_PLAN_CONTRACTS',
  source=pin(raw),cases=rows,semantic_negative_controls=controls,domain_refusals=domain,
  exact_emitted_integer_HIA_bodies_interpreted=True,actual_native_HIA_executed=False,Torch_executed=False,
  explicit_synthetic_helpers=['getw','putw','alloc','dptr','rankn_shape_base','rankn_stride_base','tensor_dtype','leaflayout2849_available'],
  real_Owner_or_host_transaction_verified=False,arbitrary_private_plan_corruption_verified=False,
  original816_or876_qualified=False,prior_numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps(dict(status=report['status'],cases=len(rows),semantic_negative_controls=len(controls),domain_refusals=len(domain))),flush=True)
if __name__=='__main__':main()
