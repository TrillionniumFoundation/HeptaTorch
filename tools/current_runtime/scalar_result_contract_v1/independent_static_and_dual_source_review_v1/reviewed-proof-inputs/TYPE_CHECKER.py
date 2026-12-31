#!/usr/bin/env python3
"""Prove the entire encoded Scalar type domain using sound closed intervals."""
import argparse,collections,gzip,hashlib,io,itertools,json,os,re,resource,sys,time,traceback,types,zipfile
from pathlib import Path
MASK=(1<<64)-1
REFERENCE_ARCHIVE={'bytes':298778,'sha256':'e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182'}
CLOSURE={'bytes':19512,'sha256':'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'}
MODEL={'bytes':27185,'sha256':'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'}
CASES={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
REFERENCE={'bytes':2163109,'sha256':'3716a101299f752ebe07323f0f60f0873143acc51e87a3443d360b5c88c250bb'}
UPSTREAM={
 'c10/core/Scalar.h':{'bytes':14631,'sha256':'1ab16ed2a30b88bd14f6338349b15b99927d78fc2e7b40f447984fdd83e57f81'},
 'c10/core/DefaultDtype.cpp':{'bytes':1026,'sha256':'97a78d18e5bba4e19cf73dbc8aab006d7aaed4174c74f759ff221205836232cb'},
 'aten/src/ATen/native/TypeProperties.cpp':{'bytes':5893,'sha256':'5b37d01b4c8658e18cbcdc122db504564373ee856ca6a9b67e076cd70695ac0e'},
 'aten/src/ATen/native/TypeProperties.h':{'bytes':658,'sha256':'dfb3f7847231d92a41c9041f3ac7b9453c89947df5b89366cb3feb40705778d0'},
 'c10/core/ScalarType.cpp':{'bytes':10416,'sha256':'1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d'},
 'torch/headeronly/core/ScalarType.h':{'bytes':17843,'sha256':'0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2'},
}
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w):
 b=p.read_bytes();need(pin(b)==w,'whole pinned source or actual observation '+str(p));return b
def save(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole written proof inverse')
class U:
 __slots__=('lo','hi')
 def __init__(self,lo,hi=None):
  self.lo=lo;self.hi=lo if hi is None else hi
  need(type(self.lo)is int and type(self.hi)is int and 0<=self.lo<=self.hi<=MASK,'closed u64 interval')
 def one(self):
  need(self.lo==self.hi,'unproved non-singleton result');return self.lo
 def document(self):return{'closed_u64_interval':[str(self.lo),str(self.hi)]}
def document(x):
 if isinstance(x,U):return x.document()
 need(isinstance(x,frozenset)and x<=frozenset((False,True))and x,'sound boolean possibility set');return{'possible_booleans':sorted(x)}
def compare(op,a,b):
 need(isinstance(a,U)and isinstance(b,U),'interval comparison operands')
 if op=='eq':
  if a.hi<b.lo or b.hi<a.lo:return frozenset((False,))
  if a.lo==a.hi==b.lo==b.hi:return frozenset((True,))
 elif op=='lt':
  if a.hi<b.lo:return frozenset((True,))
  if a.lo>=b.hi:return frozenset((False,))
 elif op=='ge':
  if a.lo>=b.hi:return frozenset((True,))
  if a.hi<b.lo:return frozenset((False,))
 else:raise ValueError('unsupported abstract comparison')
 return frozenset((False,True))
class Abstract:
 def __init__(self,functions):
  self.functions=functions;self.trace=[];self.blocks=set();self.calls=collections.Counter();self.steps=0
 def run(self,name,args,depth=0):
  need(name in('purescalar_type_v1','purescalar_complex_default_v1')and depth<3,'whole acyclic type closure only')
  self.calls[name]+=1;f=self.functions[name];registers=[None]*f['registers'];block=f['start'];values=args
  while True:
   params,code=f['blocks'][block];need(len(params)==len(values),'whole abstract block arity')
   for k,v in zip(params,values):registers[k]=v
   self.blocks.add((name,block));self.trace.append({'function':name,'block':block,'arguments':[document(v)for v in values]})
   for instruction in code:
    self.steps+=1;need(self.steps<=1000,'finite whole classification path bound');kind=instruction[0]
    if kind=='ret':
     need(len(instruction[1])==1,'whole singleton-return ABI');result=registers[instruction[1][0]];self.trace.append({'return':document(result)});return result
    if kind=='jump':block=instruction[1];values=[registers[k]for k in instruction[2]];break
    if kind=='branch':
     _,condition,yes,ya,no,na=instruction;possibilities=registers[condition]
     need(isinstance(possibilities,frozenset)and len(possibilities)==1,'unproved ambiguous branch')
     choice=next(iter(possibilities));block=yes if choice else no;values=[registers[k]for k in(ya if choice else na)];self.trace.append({'branch_condition':choice});break
    _,dest,typ,op,indices,meta=instruction;operands=[registers[k]for k in indices]
    if op=='const':need(typ=='u64','whole unsigned constant');result=U(meta['value'])
    elif op.startswith('compare.'):result=compare(op[8:],*operands)
    elif op in('bool.and','bool.or'):
     need(all(isinstance(x,frozenset)for x in operands),'whole abstract boolean inputs')
     result=frozenset((x and y)if op=='bool.and'else(x or y)for x,y in itertools.product(*operands))
    elif op=='select':
     condition,left,right=operands;need(isinstance(condition,frozenset)and isinstance(left,U)and isinstance(right,U),'sound select domain')
     choices=[left if v else right for v in condition];result=U(min(v.lo for v in choices),max(v.hi for v in choices))
    elif op=='call':result=self.run(meta['function'],operands,depth+1)
    else:raise ValueError('unproved abstract source instruction '+op)
    need(isinstance(dest,int),'whole single-result abstract destination');registers[dest]=result
    self.trace.append({'operation':op,'operands':[document(v)for v in operands],'result':document(result)})
   else:raise ValueError('block lacks a whole terminal')
def regions():
 r=[]
 def add(name,kind,low,high,raw):
  r.append({'name':name,'bounds':(kind,low,high),'raw_C10_type':raw,'valid':raw is not None})
 for name,k,raw in(('Double',0,7),('Int64',1,4),('SymFloat',5,7),('SymInt',6,4),('SymBool',7,11)):
  add(name,(k,k),(0,MASK),(0,0),raw)
 add('UInt64_normalized_Long',(2,2),(0,(1<<63)-1),(0,0),4)
 add('UInt64_high',(2,2),(1<<63,MASK),(0,0),29)
 add('ComplexDouble',(3,3),(0,MASK),(0,MASK),10)
 add('Bool',(4,4),(0,1),(0,0),11)
 for kind in(0,1,2,4,5,6,7):add('invalid_high_'+str(kind),(kind,kind),(0,MASK),(1,MASK),None)
 add('invalid_bool',(4,4),(2,MASK),(0,0),None)
 add('unknown_kind',(8,MASK),(0,MASK),(0,MASK),None)
 return r
def partition(rows):
 need(len(rows)==18,'entire18 disjoint semantic regions')
 for r in rows:
  need(len(r['bounds'])==3 and all(type(a)is int and type(b)is int and 0<=a<=b<=MASK for a,b in r['bounds']),'every region lies in complete192-bit input domain')
 for a,b in itertools.combinations(rows,2):
  need(any(x[1]<y[0]or y[1]<x[0]for x,y in zip(a['bounds'],b['bounds'])),'pairwise disjoint complete regions')
 volumes=[]
 for r in rows:
  n=1
  for lo,hi in r['bounds']:n*=hi-lo+1
  volumes.append(n)
 need(sum(volumes)==1<<192,'disjoint subset volume covers every192-bit input')
 return volumes
def expected(r,default):
 raw=r['raw_C10_type']
 if raw is None:return 264
 if raw==7:return default
 if raw==10:return 8 if default==5 else 10 if default==7 else 9
 return raw
def cpp_function(source,signature):
 need(source.count(signature)==1,'one whole upstream function signature '+signature)
 at=source.index(signature);begin=source.index('{',at);depth=0
 for end in range(begin,len(source)):
  if source[end]=='{':depth+=1
  elif source[end]=='}':
   depth-=1
   if depth==0:return source[at:end+1]
 raise ValueError('complete upstream function extent')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in('closure','model','reference-archive','upstream','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled source proof')
 need(not a.output.exists(),'fresh full-domain output');a.output.mkdir(parents=True)
 start=time.monotonic();report={'schema':'heptatorch.scalar-result.full-u64-type-domain-source-proof.v1','status':'FAIL','runtime_qualified':False,'production_registry_changed':False,'native_executed':False,'Torch_executed':False,'whole_upstream_declaration_qualification_granted':False}
 save(a.output/'CONTROLLER.py',Path(__file__).read_bytes())
 try:
  closure=read(a.closure,CLOSURE);model=read(a.model,MODEL);reference_archive=read(a.reference_archive,REFERENCE_ARCHIVE)
  with zipfile.ZipFile(io.BytesIO(reference_archive))as z:
   need(len(z.infolist())==97 and len({x.filename for x in z.infolist()})==97,'whole97 original reference members')
   for entry in z.infolist():need(len(z.read(entry))==entry.file_size,'whole original reference member CRC and EOF')
   case_raw=z.read('attempt-v3/EXPLICIT_CPP_CASES.json');ref_raw=z.read('attempt-v3/CPP_OBSERVATIONS.json')
  need(pin(case_raw)==CASES and pin(ref_raw)==REFERENCE,'entire original explicit cases and observations')
  upstream={n:read(a.upstream/n,w).decode()for n,w in UPSTREAM.items()}
  before={k:resource.getrlimit(k)for k in(resource.RLIMIT_AS,resource.RLIMIT_CPU)};M=types.ModuleType('_unchanged_original_hia_parser_and_VM');M.__file__=str(a.model);exec(compile(model,str(a.model),'exec'),M.__dict__)
  need({k:resource.getrlimit(k)for k in before}==before,'original unrelated model main and resource limits not run')
  functions=M.parse(closure.decode());need(len(functions)==16 and b''.join(functions[n]['text'].encode()for n in sorted(functions))==closure.split(b'\n',1)[1],'all16 whole source functions parsed without omission')
  need(functions['purescalar_type_v1']['calls']==['purescalar_complex_default_v1']and functions['purescalar_complex_default_v1']['calls']==[],'exact full acyclic two-function type closure')
  rows=regions();volumes=partition(rows);proof=[];blocks=set();type_map={};instruction_count=0
  for default,r in itertools.product(range(48),rows):
   vm=Abstract(functions);value=vm.run('purescalar_type_v1',[*(U(lo,hi)for lo,hi in r['bounds']),U(default)]).one();need(value==expected(r,default),'entire closed input region has exact source-defined type or error')
   blocks.update(vm.blocks);instruction_count+=vm.steps;type_map[default,r['name']]=value
   proof.append({'default':default,'region':r['name'],'complete_input_bounds':[{'lo':str(lo),'hi':str(hi)}for lo,hi in r['bounds']],'result':value,'complete_abstract_source_trace':vm.trace,'source_steps':vm.steps})
  need(blocks=={(name,block)for name in('purescalar_type_v1','purescalar_complex_default_v1')for block in functions[name]['blocks']},'every block of both entire source functions covered')
  negative=[]
  tests=[('missing_region',lambda:partition(rows[:-1])),('overlapping_region',lambda:partition(rows[:-1]+[rows[0]]))]
  widened=next(r for r in rows if r['name']=='UInt64_high')
  tests.append(('merged_UInt64_constructor_branches',lambda:Abstract(functions).run('purescalar_type_v1',[U(2),U(0,MASK),U(0),U(6)]).one()))
  for name,fn in tests:
   try:fn()
   except ValueError as exc:negative.append({'name':name,'error':str(exc),'rejected':True})
   else:raise ValueError('abstract proof accepted an unproved wider or incomplete domain')
  need(len(negative)==3,'all abstract soundness/completeness negative controls')
  case=json.loads(case_raw);ref=json.loads(ref_raw);need(len(case['rows'])==len(ref['rows'])==7398 and ref['complete_EOF']is True and ref['symbolic_value_evaluations']==0,'all actual fixed reference rows')
  enum=upstream['torch/headeronly/core/ScalarType.h'];section=enum.split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')[1].split('\n\n')[0];names={int(i):n for n,i in re.findall(r', ([A-Za-z0-9_]+)\) /\* ([0-9]+) \*/',section)};need(set(names)==set(range(47)),'whole fixed native enum');names[47]='Undefined'
  cpp=upstream['c10/core/ScalarType.cpp'];assert_lines={axis:next(i for i,line in enumerate(cpp.splitlines(),1)if'TORCH_INTERNAL_ASSERT(ix_'+axis+' != -1)'in line)for axis in('a','b')}
  valid=[r for r in rows if r['valid']];need(len(valid)==9,'all9 constructor-normalized classes')
  def region(value):
   matches=[r for r in valid if all(lo<=v<=hi for v,(lo,hi)in zip((value['tag'],value['low'],value['high']),r['bounds']))];need(len(matches)==1,'every real scalar request in exactly one proved region');return matches[0]
  join=[];counts=collections.Counter();matrix=set();source_calls=collections.Counter();source_steps=0
  for index,(c,o)in enumerate(zip(case['rows'],ref['rows'])):
   d=c['default'];need(c['id']==o['id']==index and o['default']==o['default_after']==d and 0<=d<48,'whole actual reference identity and preserved default')
   x,y=region(c['a']),region(c['b']);need(o['actual_a_type']==x['raw_C10_type']and o['actual_b_type']==y['raw_C10_type'],'real C10 constructor types match proved regions')
   left,right=type_map[d,x['name']],type_map[d,y['name']];vm=M.VM(functions);value=vm.run('purescalar_promote_skip_undefined_v1',[left,right]);need(vm.events==[],'whole promotion closure has no memory events');source_steps+=vm.steps;source_calls.update(vm.calls)
   error=''
   if value<48:need(o['result']==value and o['error']==o['error_type']=='','whole actual C10 success equals complete HIA promotion');counts['success']+=1
   else:
    a_name,b_name=names[left],names[right]
    if value==258:error='promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: '+a_name+' '+b_name
    elif value==259:error='Promotion for Float8 Types is not supported, attempted to promote '+a_name+' and '+b_name
    elif value==260:error='Promotion for uint16, uint32, uint64 types is not supported, attempted to promote '+a_name+' and '+b_name
    elif value in(261,262):
     axis='a'if value==261 else'b';error='ix_'+axis+' != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType.cpp":'+str(assert_lines[axis])+', please report a bug to PyTorch. '
    else:raise ValueError('unrecognized actual Scalar result diagnostic')
    need(o['result']==-1 and o['error_type']=='c10::Error'and o['error']==error,'whole exact actual C10 diagnostic including operands and source line');counts[str(value)]+=1
   need(o['complex_default_after']==(8 if d==5 else 10 if d==7 else 9)and o['symbolic_value_evaluations']==0,'all actual complex defaults and zero symbolic value evaluation')
   if c['family']=='complete_type_class_matrix':matrix.add((d,x['name'],y['name']))
   join.append({'id':index,'family':c['family'],'default':d,'a_region':x['name'],'b_region':y['name'],'a_normalized_type':left,'b_normalized_type':right,'HIA_source_result_or_code':value,'actual_C10_result':o['result'],'actual_C10_error_type':o['error_type'],'actual_C10_error':o['error'],'source_steps':vm.steps,'whole_equal':True})
  need(matrix==set(itertools.product(range(48),(r['name']for r in valid),(r['name']for r in valid)))and len(matrix)==3888,'all48 by9 by9 complete normalized class pairs')
  need(dict(counts)=={'success':5628,'260':1298,'258':140,'259':140,'261':96,'262':96},'all7398 original success and diagnostic counts')
  signatures={
   'c10/core/Scalar.h':['Scalar(uint64_t vv)','bool isFloatingPoint() const','bool isIntegral(bool includeBool) const','bool isComplex() const','bool isBoolean() const','ScalarType type() const'],
   'c10/core/DefaultDtype.cpp':['void set_default_dtype(caffe2::TypeMeta dtype)','const caffe2::TypeMeta get_default_dtype()','ScalarType get_default_dtype_as_scalartype()','const caffe2::TypeMeta get_default_complex_dtype()'],
   'aten/src/ATen/native/TypeProperties.cpp':['static inline ScalarType promote_skip_undefined(ScalarType a, ScalarType b)','static inline ScalarType combine_categories(ScalarType higher, ScalarType lower)','ResultTypeState update_result_type_state(const Scalar& scalar, const ResultTypeState& in_state)','ScalarType result_type(const ResultTypeState& in_state)','ScalarType result_type(const Scalar& scalar1, const Scalar& scalar2)']}
  captured=[{'path':path,'signature':signature,'whole_body_utf8':cpp_function(upstream[path],signature)}for path,ss in signatures.items()for signature in ss]
  need('enum class Tag { HAS_d, HAS_i, HAS_u, HAS_z, HAS_b, HAS_sd, HAS_si, HAS_sb };'in upstream['c10/core/Scalar.h'],'all8 exact upstream tags')
  need(all('c10::ScalarType '+field+' = ScalarType::Undefined;'in upstream['aten/src/ATen/native/TypeProperties.h']for field in('dimResult','wrappedResult','zeroResult')),'all3 original category states start Undefined')
  complete={'schema':'heptatorch.scalar-result.complete-HIA-type-domain-and-original-oracle-join.v1','input_domain':'u64 kind x u64 low x u64 high, for every one of48 native default states','input_count_per_default':str(1<<192),'complete_disjoint_region_count':18,'regions':[{'name':r['name'],'bounds':[[str(x),str(y)]for x,y in r['bounds']],'valid':r['valid'],'raw_C10_type':r['raw_C10_type'],'volume':str(n)}for r,n in zip(rows,volumes)],'entire_type_closure':{n:functions[n]['text']for n in('purescalar_type_v1','purescalar_complex_default_v1')},'complete_abstract_region_proofs':proof,'abstract_soundness_controls':negative,'all7398_complete_actual_C10_join':join,'complete_upstream_function_evidence':captured,'upstream_full_files':UPSTREAM,'target_upstream_commit':'31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457','oracle_wheel_git':'d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','those_two_commits_are_distinct':True,'HIA_classification_full_domain_proved':True,'whole_CXX_semantic_frontend_or_wire_proof_claimed':False,'runtime_qualified':False}
  raw=encoded(complete);packed=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(packed)==raw,'entire proof lossless gzip inverse');save(a.output/'COMPLETE_PROOF.json.gz',packed)
  for path,w in UPSTREAM.items():read(a.upstream/path,w)
  read(a.closure,CLOSURE);read(a.model,MODEL);need(read(a.reference_archive,REFERENCE_ARCHIVE)==reference_archive,'whole original reference archive unchanged')
  report.update(status='PASS_COMPLETE_U64_HIA_CLASSIFICATION_AND_ALL7398_SOURCE_ORACLE_JOIN',classification_input_bits=192,classification_domain_size_per_default=str(1<<192),native_default_states=48,disjoint_regions=18,valid_type_classes=9,abstract_proof_regions=864,abstract_source_instructions=instruction_count,all_type_closure_blocks_covered=sorted([list(x)for x in blocks]),abstract_negative_controls=negative,actual_reference_rows=7398,complete_normalized_type_matrix=3888,additional_payload_witness_rows=3510,actual_return_and_error_counts=dict(counts),promotion_source_steps=source_steps,promotion_source_calls=dict(source_calls),complete_proof={'compressed':pin(packed),'decoded':pin(raw)},HIA_classification_full_domain_proved=True,whole_CXX_semantic_frontend_or_wire_proof_claimed=False,original_parser_and_concrete_VM_unchanged=True,original_model_main_executed=False,inputs_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 report['elapsed_seconds']=time.monotonic()-start;save(a.output/'REPORT.json',encoded(report));print(json.dumps(report,sort_keys=True),flush=True);return int(not report['status'].startswith('PASS_'))
if __name__=='__main__':raise SystemExit(main())

