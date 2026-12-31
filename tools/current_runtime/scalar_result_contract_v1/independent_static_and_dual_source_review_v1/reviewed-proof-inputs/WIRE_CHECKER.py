#!/usr/bin/env python3
"""Prove complete Scalar wire-value domains over the unchanged full HIA closure.

Every record has eight u64 words. For each fixed dispatch opcode and each of 48
native default states, disjoint interval boxes cover all remaining 448 bits.
The original getr loop is first proved bit-for-bit on eight independent bytes.
This is a source proof, not a claim about unexecuted outer framing or Owner state.
"""
import argparse,collections,copy,gzip,hashlib,io,itertools,json,os,resource,sys,time,traceback,types,zipfile
from pathlib import Path
MASK=(1<<64)-1
BASIS={'bytes':19113,'sha256':'b347ddd4fea0fbd65f012d9acd1c9bd88ba62c73573aef21d3f220ae7942d823'}
EXPECTED_FUNCTIONS={'getr','purescalar_argument_v1','purescalar_complex_default_v1','purescalar_default_command_value_v1','purescalar_pair_v1','purescalar_promote_skip_undefined_v1','purescalar_type_v1','purescalar_value_v1','scalartype3294_dense_index','scalartype3294_is_bare_unsigned','scalartype3294_is_bits','scalartype3294_is_float8','scalartype3294_is_floating','scalartype3294_is_quantized','scalartype3294_promote_table','scalartype3294_promote_types'}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def read(p,w):
 b=p.read_bytes();need(pin(b)==w,'whole fixed input '+str(p));return b
def save(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete written-file inverse')
def loadmodule(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
class Address:
 __slots__=('base','delta','last')
 def __init__(self,base,delta,last):
  need(type(delta)is int and type(last)is int and 0<=delta<=last<=MASK,'nonwrapping symbolic address')
  self.base,self.delta,self.last=base,delta,last
 def add(self,n):return Address(self.base,self.delta+n,self.last)
 def document(self):return ['address',self.base,self.delta,0,str(MASK-self.last)]
class Bits:
 __slots__=('bits',)
 def __init__(self,bits):self.bits=tuple(bits)
 def document(self):return ['bits',[[str(v)for v in sorted(b)]for b in self.bits]]
 @staticmethod
 def constant(value,width=64):return Bits(frozenset(('ONE',))if(value>>i)&1 else frozenset()for i in range(width))
 def resized(self,width):return Bits((self.bits+(frozenset(),)*width)[:width])
 def shifted(self,amount):
  need(0<=amount<64,'actual checked symbolic shift');return Bits((frozenset(),)*amount+self.bits[:64-amount]).resized(64)
 def joined(self,other):
  need(len(self.bits)==len(other.bits)==64,'full u64 bit join')
  return Bits(frozenset(('ONE',))if'ONE'in(a|b)else a|b for a,b in zip(self.bits,other.bits))
class SymbolicBytes:
 def document(self):return ['buffer','eight arbitrary independent bytes at word_base']
class Packet:
 __slots__=('words','identity')
 def __init__(self,words,identity):need(len(words)==8,'all eight record words');self.words,self.identity=words,identity
 def document(self):return ['packet',self.identity]
def doc(value):
 if hasattr(value,'document'):return value.document()
 if type(value)is bool or type(value)is int:return value
 if isinstance(value,frozenset):return ['boolean possibilities',sorted(value)]
 raise ValueError('unproved abstract value representation')
class BitProof:
 def __init__(self,functions):self.functions=functions;self.trace=[];self.loads=[];self.blocks=set();self.steps=0
 def run(self,name,args):
  need(name=='getr','entire exact byte-decoding function only');f=self.functions[name];r=[None]*f['registers'];block=f['start'];values=args
  while True:
   self.blocks.add((name,block));params,code=f['blocks'][block];need(len(params)==len(values),'symbolic byte block arity')
   for k,v in zip(params,values):r[k]=v
   self.trace.append(['block',block,[doc(v)for v in values]])
   for index,instruction in enumerate(code):
    self.steps+=1;need(self.steps<=256,'finite complete eight-byte source loop');kind=instruction[0]
    if kind=='ret':
     need(len(instruction[1])==1,'one whole decoder result');result=r[instruction[1][0]];self.trace.append(['return',doc(result)]);return result
    if kind=='jump':block=instruction[1];values=[r[k]for k in instruction[2]];break
    if kind=='branch':
     _,condition,yes,ya,no,na=instruction;condition=r[condition];need(type(condition)is bool,'decoder branch proved for all bytes')
     self.trace.append(['branch',condition]);block=yes if condition else no;values=[r[k]for k in(ya if condition else na)];break
    _,destination,typ,op,indices,meta=instruction;a=[r[k]for k in indices]
    if op=='const':value=meta['value'];need(type(value)is int and 0<=value<=MASK,'whole decoder constant')
    elif op=='compare.lt':need(all(type(x)is int for x in a),'byte-independent loop comparison');value=a[0]<a[1]
    elif op=='int.add.wrap':
     if isinstance(a[0],Address):need(type(a[1])is int,'constant relative byte offset');value=a[0].add(a[1])
     else:need(all(type(x)is int for x in a),'constant decoder arithmetic');value=(a[0]+a[1])&MASK
    elif op=='int.mul.wrap':need(all(type(x)is int for x in a),'byte-independent shift amount');value=(a[0]*a[1])&MASK
    elif op=='int.cast':
     need(meta=={'mode':'wrap'},'exact original wrapping cast')
     if isinstance(a[0],Address):need(typ=='usize','64-bit target pointer-width cast');value=a[0]
     elif isinstance(a[0],Bits):need(typ in('u8','u64'),'explicit source byte width');value=a[0].resized(8 if typ=='u8'else 64)
     else:need(type(a[0])is int and typ in('u8','u64','usize'),'whole concrete cast');value=a[0]&(255 if typ=='u8'else MASK)
    elif op=='buffer.load':
     buffer,at=a;need(isinstance(buffer,SymbolicBytes)and isinstance(at,Address)and at.base=='word_base'and at.last==7 and typ=='u8','proved in-range arbitrary byte read')
     self.loads.append(at.delta);value=Bits(frozenset(('byte%d.bit%d'%(at.delta,i),))for i in range(8))
    elif op=='int.shl.checked':need(isinstance(a[0],Bits)and type(a[1])is int,'symbolic byte and concrete shift');value=a[0].resized(64).shifted(a[1])
    elif op=='bit.or':
     left=a[0]if isinstance(a[0],Bits)else Bits.constant(a[0]);right=a[1]if isinstance(a[1],Bits)else Bits.constant(a[1]);value=left.joined(right)
    else:raise ValueError('unproved decoder operation '+op)
    need(isinstance(destination,int),'whole decoder single destination');r[destination]=value;self.trace.append([index,op,doc(value)])
   else:raise ValueError('decoder block has no terminal')
def prove_decoder(functions):
 vm=BitProof(functions);value=vm.run('getr',[SymbolicBytes(),Address('word_base',0,7)])
 expected=Bits(frozenset(('byte%d.bit%d'%(i//8,i%8),))for i in range(64))
 need(isinstance(value,Bits)and value.bits==expected.bits,'all64 result bits equal exact little-endian input bit permutation')
 need(vm.loads==list(range(8))and vm.blocks=={('getr',b)for b in functions['getr']['blocks']},'all and only eight complete original byte loads and decoder blocks')
 return {'theorem':'GETR_ARBITRARY_EIGHT_BYTES_V1','source_utf8':functions['getr']['text'],'valid_address_base_closed_interval':['0',str(MASK-7)],'buffer_precondition':'all byte offsets word_base through word_base+7 are within the same immutable readbuf','target_usize_bits':64,'independent_input_bits':64,'all_assignments':str(1<<64),'complete_source_trace':vm.trace,'complete_load_offsets':vm.loads,'output_bits':value.document(),'source_steps':vm.steps,'blocks':sorted([list(x)for x in vm.blocks])}
class Whole:
 def __init__(self,functions,basis):
  self.functions=functions;self.B=basis;self.trace=[];self.blocks=set();self.calls=collections.Counter();self.reads=[];self.steps=0
 def compare(self,op,a,b):
  if op in('eq','lt','ge'):return self.B.compare(op,a,b)
  if op=='ne':return frozenset(not v for v in self.B.compare('eq',a,b))
  if op=='le':return self.B.compare('ge',b,a)
  if op=='gt':return self.B.compare('lt',b,a)
  raise ValueError('unproved comparison')
 def run(self,name,args,depth=0):
  U=self.B.U;need(name in EXPECTED_FUNCTIONS and depth<20,'complete finite original source closure');self.calls[name]+=1
  if name=='getr':
   packet,at=args;need(isinstance(packet,Packet)and isinstance(at,Address)and at.base=='record_base'and at.last==63 and at.delta%8==0 and 0<=at.delta<=56,'exact proved decoder application to one complete record word')
   word=at.delta//8;result=packet.words[word];self.reads.append(word);self.trace.append(['GETR_ARBITRARY_EIGHT_BYTES_V1',packet.identity,at.delta,doc(result)]);return result
  f=self.functions[name];registers=[None]*f['registers'];block=f['start'];values=args
  while True:
   params,code=f['blocks'][block];need(len(params)==len(values),'complete source block arity')
   for k,v in zip(params,values):registers[k]=v
   self.blocks.add((name,block));self.trace.append(['block',name,block,[doc(v)for v in values]])
   for index,instruction in enumerate(code):
    self.steps+=1;need(self.steps<=4096,'complete per-region source instruction ceiling');kind=instruction[0]
    if kind=='ret':
     need(len(instruction[1])==1,'complete single result ABI');result=registers[instruction[1][0]];self.trace.append(['return',doc(result)]);return result
    if kind=='jump':block=instruction[1];values=[registers[k]for k in instruction[2]];break
    if kind=='branch':
     _,condition,yes,ya,no,na=instruction;possibilities=registers[condition];need(isinstance(possibilities,frozenset)and len(possibilities)==1,'unproved ambiguous branch across full input region')
     choice=next(iter(possibilities));block=yes if choice else no;values=[registers[k]for k in(ya if choice else na)];self.trace.append(['branch',choice]);break
    _,dest,typ,op,indices,meta=instruction;a=[registers[k]for k in indices]
    if op=='const':need(typ=='u64','whole source u64 constant');result=U(meta['value'])
    elif op.startswith('compare.'):result=self.compare(op[8:],*a)
    elif op in('bool.and','bool.or'):
     need(all(isinstance(x,frozenset)for x in a),'complete abstract boolean operands');result=frozenset((x and y)if op=='bool.and'else(x or y)for x,y in itertools.product(*a))
    elif op=='bool.not':need(isinstance(a[0],frozenset),'whole abstract boolean negation');result=frozenset(not v for v in a[0])
    elif op=='select':
     condition,left,right=a;need(isinstance(condition,frozenset)and isinstance(left,U)and isinstance(right,U),'whole conservative interval select')
     choices=[left if v else right for v in condition];result=U(min(v.lo for v in choices),max(v.hi for v in choices))
    elif op=='call':result=self.run(meta['function'],a,depth+1)
    elif op=='int.add.wrap'and isinstance(a[0],Address):result=a[0].add(a[1].one())
    elif op in('int.add.wrap','int.sub.wrap','int.mul.wrap'):
     x,y=(v.one()for v in a);result=U((x+y if op=='int.add.wrap'else x-y if op=='int.sub.wrap'else x*y)&MASK)
    elif op in('int.shl.checked','int.shr.checked'):
     x,y=(v.one()for v in a);need(0<=y<64,'whole checked constant shift');result=U((x<<y)&MASK if op=='int.shl.checked'else x>>y)
    elif op in('bit.and','bit.xor'):
     x,y=(v.one()for v in a);result=U(x&y if op=='bit.and'else x^y)
    elif op=='bit.or':
     x,y=a;need(isinstance(x,U)and isinstance(y,U),'whole u64 OR intervals')
     if x.lo==x.hi and y.lo==y.hi:result=U(x.lo|y.lo)
     elif x.lo==x.hi==0:result=y
     elif y.lo==y.hi==0:result=x
     else:result=U(max(x.lo,y.lo),MASK)
    else:raise ValueError('unproved whole source instruction '+op)
    need(isinstance(dest,int),'complete source single destination');registers[dest]=result;self.trace.append([index,op,doc(result)])
   else:raise ValueError('whole source block lacks terminal')
def check_partition(rows,count):
 need(len(rows)==count,'exact complete record partition count')
 for r in rows:
  need(len(r['bounds'])==7 and all(type(lo)is int and type(hi)is int and 0<=lo<=hi<=MASK for lo,hi in r['bounds']),'all seven free record words contained in u64 domain')
 for a,b in itertools.combinations(rows,2):need(any(x[1]<y[0]or y[1]<x[0]for x,y in zip(a['bounds'],b['bounds'])),'pairwise disjoint complete record boxes')
 volumes=[]
 for r in rows:
  volume=1
  for lo,hi in r['bounds']:volume*=hi-lo+1
  volumes.append(volume)
 need(sum(volumes)==1<<448,'disjoint subset volume covers every448-bit free-record input')
 return volumes
def record_regions(type_rows):
 allword=(0,MASK);zero=(0,0);one=(1,1);result={}
 pairs=[]
 for a,b in itertools.product(type_rows,repeat=2):pairs.append({'name':a['name']+'__'+b['name'],'bounds':(one,*a['bounds'],*b['bounds']),'a':a['name'],'b':b['name'],'valid':a['valid']and b['valid'],'expected':None if a['valid']and b['valid']else 264})
 for name,version in(('zero_version',(0,0)),('high_version',(2,MASK))):pairs.append({'name':name,'bounds':(version,)+(allword,)*6,'expected':265})
 result[61102]=pairs
 for opcode in(61103,61104):
  rows=[]
  if opcode==61103:
   for value in range(48):rows.append({'name':'valid_dtype_'+str(value),'bounds':(one,(value,value))+(zero,)*5,'expected':value})
   rows.append({'name':'invalid_dtype','bounds':(one,(48,MASK))+(zero,)*5,'expected':263})
  else:
   rows.append({'name':'valid_get','bounds':(one,zero)+(zero,)*5,'expected':'default'})
   rows.append({'name':'invalid_get_argument','bounds':(one,(1,MASK))+(zero,)*5,'expected':265})
  for index in range(5):
   bounds=(one,allword)+(zero,)*index+((1,MASK),)+(allword,)*(4-index);rows.append({'name':'first_nonzero_padding_'+str(index+3),'bounds':bounds,'expected':265})
  for name,version in(('zero_version',(0,0)),('high_version',(2,MASK))):rows.append({'name':name,'bounds':(version,)+(allword,)*6,'expected':265})
  result[opcode]=rows
 for opcode,count in((61102,326),(61103,56),(61104,9)):check_partition(result[opcode],count)
 return result
def oracle_matrix(B,archive,upstream,types_):
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  need(len(z.infolist())==97 and len({x.filename for x in z.infolist()})==97,'whole97 original reference archive members')
  for info in z.infolist():need(len(z.read(info))==info.file_size,'whole member CRC and EOF')
  cases=z.read('attempt-v3/EXPLICIT_CPP_CASES.json');observations=z.read('attempt-v3/CPP_OBSERVATIONS.json')
 need(pin(cases)==B.CASES and pin(observations)==B.REFERENCE,'all original actual reference input and output')
 cases=json.loads(cases);observations=json.loads(observations);need(len(cases['rows'])==len(observations['rows'])==7398 and observations['complete_EOF']is True and observations['symbolic_value_evaluations']==0,'all7398 original reference records')
 names_section=upstream['torch/headeronly/core/ScalarType.h'].split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')[1].split('\n\n')[0]
 import re
 names={int(i):n for n,i in re.findall(r', ([A-Za-z0-9_]+)\) /\* ([0-9]+) \*/',names_section)};need(set(names)==set(range(47)),'complete original enum');names[47]='Undefined'
 lines={axis:next(i for i,line in enumerate(upstream['c10/core/ScalarType.cpp'].splitlines(),1)if'TORCH_INTERNAL_ASSERT(ix_'+axis+' != -1)'in line)for axis in('a','b')}
 def region(value):
  matches=[r for r in types_ if r['valid']and all(lo<=v<=hi for v,(lo,hi)in zip((value['tag'],value['low'],value['high']),r['bounds']))];need(len(matches)==1,'one exact constructor region for each actual case');return matches[0]
 matrix={};joins=[];counts=collections.Counter()
 for i,(c,o)in enumerate(zip(cases['rows'],observations['rows'])):
  d=c['default'];a,b=region(c['a']),region(c['b']);left,right=B.expected(a,d),B.expected(b,d)
  need(c['id']==o['id']==i and o['default']==o['default_after']==d and 0<=d<48,'whole fixed reference identity and default state')
  need(o['actual_a_type']==a['raw_C10_type']and o['actual_b_type']==b['raw_C10_type']and o['complex_default_after']==(8 if d==5 else 10 if d==7 else 9)and o['symbolic_value_evaluations']==0,'exact original constructor, complex default, and symbolic side effects')
  if o['result']>=0:need(0<=o['result']<48 and o['error']==o['error_type']=='','entire original success');value=o['result'];counts['success']+=1
  else:
   need(o['result']==-1 and o['error_type']=='c10::Error','entire original error result and type')
   errors={258:'promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: '+names[left]+' '+names[right],259:'Promotion for Float8 Types is not supported, attempted to promote '+names[left]+' and '+names[right],260:'Promotion for uint16, uint32, uint64 types is not supported, attempted to promote '+names[left]+' and '+names[right]}
   for axis,code in(('a',261),('b',262)):errors[code]='ix_'+axis+' != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType.cpp":'+str(lines[axis])+', please report a bug to PyTorch. '
   matches=[code for code,message in errors.items()if o['error']==message];need(len(matches)==1,'exact entire actual exception including operands, line, and suffix');value=matches[0];counts[str(value)]+=1
  key=(d,a['name'],b['name'])
  if c['family']=='complete_type_class_matrix':need(key not in matrix,'one full matrix class pair');matrix[key]=value
  joins.append({'original_case':c,'original_observation':o,'proved_region_key':list(key),'expected_value_or_code':value})
 valid=[r['name']for r in types_ if r['valid']]
 need(set(matrix)==set(itertools.product(range(48),valid,valid))and len(matrix)==3888,'complete original48x9x9 matrix')
 need(dict(counts)=={'success':5628,'260':1298,'258':140,'259':140,'261':96,'262':96},'all original7398 success/error observations')
 need(all(matrix[tuple(j['proved_region_key'])]==j['expected_value_or_code']for j in joins),'all3510 extra payload witnesses agree with complete class matrix')
 return matrix,joins,dict(counts)
class ProofStream:
 def __init__(self,path):
  self.path=path;self.raw_hash=hashlib.sha256();self.raw_bytes=0;self.rows=0;self.f=path.open('xb');self.gz=gzip.GzipFile(filename='',mode='wb',fileobj=self.f,compresslevel=9,mtime=0)
 def row(self,value):
  raw=enc(value);self.gz.write(raw);self.raw_hash.update(raw);self.raw_bytes+=len(raw);self.rows+=1
 def finish(self):
  self.gz.close();self.f.flush();os.fsync(self.f.fileno());self.f.close();hash_=hashlib.sha256();length=0;rows=0
  with gzip.open(self.path,'rb')as f:
   for line in f:
    json.loads(line);hash_.update(line);length+=len(line);rows+=1
  need(length==self.raw_bytes and hash_.hexdigest()==self.raw_hash.hexdigest()and rows==self.rows,'whole streamed proof gzip/JSON/EOF inverse')
  return {'compressed':pin(self.path.read_bytes()),'decoded':{'bytes':length,'sha256':hash_.hexdigest()},'JSONL_records':rows}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in('basis','closure','model','reference-archive','upstream','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled whole source proof')
 need(not a.output.exists(),'fresh complete wire proof output');a.output.mkdir(parents=True);save(a.output/'CONTROLLER.py',Path(__file__).read_bytes());start=time.monotonic()
 report={'schema':'heptatorch.scalar-result.complete448bit-record-value-source-proof.v1','status':'FAIL','native_executed':False,'Torch_executed':False,'outer_frame_or_Owner_qualified':False,'runtime_qualified':False,'production_registry_changed':False,'whole_upstream_declaration_qualification_granted':False}
 try:
  before={r:resource.getrlimit(r)for r in(resource.RLIMIT_AS,resource.RLIMIT_CPU)};basis=read(a.basis,BASIS);B=loadmodule(basis,a.basis,'_fixed_entire_type_proof_basis')
  closure=read(a.closure,B.CLOSURE);model=read(a.model,B.MODEL);archive=read(a.reference_archive,B.REFERENCE_ARCHIVE);upstream={n:read(a.upstream/n,w).decode()for n,w in B.UPSTREAM.items()}
  M=loadmodule(model,a.model,'_unchanged_original_full_HIA_model');need({r:resource.getrlimit(r)for r in before}==before,'no original unrelated main resource mutation')
  functions=M.parse(closure.decode());need(set(functions)==EXPECTED_FUNCTIONS and b''.join(functions[n]['text'].encode()for n in sorted(functions))==closure.split(b'\n',1)[1],'entire exact16 function source closure')
  types_=B.regions();B.partition(types_);decoder=prove_decoder(functions);regions=record_regions(types_);matrix,joins,oracle_counts=oracle_matrix(B,archive,upstream,types_)
  proof=ProofStream(a.output/'COMPLETE_PROOF.jsonl.gz')
  proof.row({'schema':'heptatorch.complete-source-proof-header.v1','complete_function_sources':{n:functions[n]['text']for n in sorted(functions)},'basis':BASIS,'original_model':B.MODEL,'whole_closure':B.CLOSURE,'reference_archive':B.REFERENCE_ARCHIVE,'all_upstream_inputs':B.UPSTREAM,'decoder_theorem':decoder,'record_base_closed_interval':['0',str(MASK-63)],'record_precondition':'64 accessible immutable bytes beginning at record_base; opcode word equals the fixed dispatch argument','target_usize_bits':64,'all448bit_inputs_per_fixed_opcode_and_default':str(1<<448),'native_defaults':list(range(48)),'partitions':{str(k):v for k,v in regions.items()},'scope_excludes':['outer packet header/length validation','Owner/frame transaction state','C++ frontend implementation','runtime qualification']})
  for join in joins:proof.row({'kind':'original_oracle_join','data':join})
  counts=collections.Counter();calls=collections.Counter();blocks=set(decoder['blocks']and(tuple(x)for x in decoder['blocks']));steps=0;readwords=0
  for opcode,rows in regions.items():
   for default,r in itertools.product(range(48),rows):
    words=[B.U(opcode)]+[B.U(lo,hi)for lo,hi in r['bounds']];identity='%d/%d/%s'%(opcode,default,r['name']);vm=Whole(functions,B);value=vm.run('purescalar_value_v1',[Packet(words,identity),Address('record_base',0,63),B.U(opcode),B.U(default)]).one()
    expected=r['expected']
    if expected is None:expected=matrix[default,r['a'],r['b']]
    elif expected=='default':expected=default
    need(value==expected,'entire448-bit partition result equals complete source/original oracle contract: '+identity)
    calls.update(vm.calls);blocks.update(vm.blocks);steps+=vm.steps;readwords+=len(vm.reads);counts[str(opcode)]+=1;counts['return_'+str(value)]+=1
    proof.row({'kind':'complete_abstract_record_region','identity':identity,'fixed_opcode':opcode,'default':default,'all_word_intervals':[[str(v.lo),str(v.hi)]for v in words],'expected':expected,'actual_singleton':value,'source_steps':vm.steps,'full_source_calls':dict(vm.calls),'complete_decoder_word_reads':vm.reads,'complete_source_trace':vm.trace})
   print(json.dumps({'opcode':opcode,'complete_regions':len(rows)*48,'accumulated_source_instructions':steps}),flush=True)
  need([counts[str(op)]for op in(61102,61103,61104)]==[15648,2688,432],'all18768 complete record region proofs')
  reachable={'purescalar_value_v1'}
  while True:
   expanded=reachable|{n for f in reachable for n in functions[f]['calls']}
   if expanded==reachable:break
   reachable=expanded
  need(reachable==EXPECTED_FUNCTIONS,'entire16-function value transitive closure')
  negatives=[]
  missing=copy.deepcopy(regions[61102]);missing[0]['bounds']=list(missing[0]['bounds']);lo,hi=missing[0]['bounds'][2];need(hi>lo,'nontrivial same-count gap');missing[0]['bounds'][2]=(lo,hi-1)
  tests=[('same_count_one_word_gap',lambda:check_partition(missing,326)),('overlap',lambda:check_partition(regions[61102][:-1]+[regions[61102][0]],326)),('ambiguous_UInt64_region',lambda:Whole(functions,B).run('purescalar_type_v1',[B.U(2),B.U(0,MASK),B.U(0),B.U(6)]).one())]
  bad_decoder=functions['getr']['text'].replace('v21:u64 = const() {"value":8}','v21:u64 = const() {"value":7}');need(bad_decoder!=functions['getr']['text'],'one whole decoder shift mutant')
  changed=dict(functions);changed.update(M.parse(bad_decoder));tests.append(('wrong_byte_shift',lambda:prove_decoder(changed)))
  for label,action in tests:
   try:action()
   except ValueError as exc:negatives.append({'name':label,'rejected':True,'error':str(exc)})
   else:raise ValueError('unproved mutated domain/decoder accepted: '+label)
  need(len(negatives)==4,'all proof soundness/coverage controls');proof.row({'kind':'negative_controls','complete_results':negatives,'whole_mutated_decoder_utf8':bad_decoder})
  all_blocks={(n,b)for n in functions for b in functions[n]['blocks']};unreachable_blocks=sorted(all_blocks-blocks)
  proof.row({'kind':'complete_scope_footer','executed_or_proved_blocks':sorted([list(x)for x in blocks]),'source_blocks_not_taken_by_this_valid_dispatch_contract':[list(x)for x in unreachable_blocks],'full_source_calls':dict(calls),'source_steps':steps,'decoder_word_applications':readwords,'actual_oracle_rows':7398,'complete_original_error_counts':oracle_counts,'complete_regions':18768,'runtime_qualified':False})
  proof_pin=proof.finish()
  read(a.basis,BASIS);read(a.closure,B.CLOSURE);read(a.model,B.MODEL);read(a.reference_archive,B.REFERENCE_ARCHIVE)
  for n,w in B.UPSTREAM.items():read(a.upstream/n,w)
  report.update(status='PASS_COMPLETE448BIT_RECORD_VALUE_DOMAINS_AND_EXACT_BYTE_DECODING',free_record_bits=448,all_inputs_per_opcode_and_default=str(1<<448),fixed_opcodes=[61102,61103,61104],defaults=48,partition_counts={str(k):len(v)for k,v in regions.items()},complete_abstract_regions=18768,complete_pair_payload_bits=384,full_source_functions=16,all_source_blocks=len(all_blocks),executed_or_proved_blocks=len(blocks),source_blocks_not_taken=[list(x)for x in unreachable_blocks],source_instructions=steps,decoder_symbolic_instructions=decoder['source_steps'],decoder_word_applications=readwords,whole_original_oracle_rows=7398,complete_class_matrix=3888,complete_original_error_counts=oracle_counts,proof=proof_pin,negative_controls=negatives,input_bytes_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 report['elapsed_seconds']=time.monotonic()-start;save(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);return int(not report['status'].startswith('PASS_'))
if __name__=='__main__':raise SystemExit(main())
