#!/usr/bin/env python3
"""Check the isolated TypeMeta-state Scalar pair projection with frozen source tools.
No C++, Torch, HIA native, production Owner, or qualification gate is executed.
"""
import argparse,collections,gzip,hashlib,importlib.util,itertools,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
PINS={
  "TYPEMETA_SCALAR_PAIR_PROJECTION.hepta": {
    "bytes": 30825,
    "sha256": "2c713efbc74edc7d747233eb891a98ae482c254c650496ec3f14172f4665d14c",
    "sha1": "adf74848d15bc2522c04534180ea33de91ecf1bf",
    "git_blob_sha": "ba4dfe79e2a6224a6e34656db11382226429ddea"
  },
  "COMPLETE_SOURCE_COMPOSITION.json": {
    "bytes": 65913,
    "sha256": "e3939f71e6cb6db8570d361e4d8e3f95b79c51f5834da414e1548372d49558d4",
    "sha1": "1b045576a75d5084b038376048343e6824dd3497",
    "git_blob_sha": "aa0529d8fb96caa0bc640cb199e4864be5d94f47"
  },
  "ORIGINAL_VALUE_CLOSURE.hepta": {
    "bytes": 19512,
    "sha256": "5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99",
    "sha1": "b7c41fe70cfbf4d4b5d321822320fb5dfd355551",
    "git_blob_sha": "ef9d80723532c47ac209acbb6d5596a0cbcf42cf"
  },
  "ORIGINAL_TYPEMETA_PROJECTION_V2.hepta": {
    "bytes": 6280,
    "sha256": "501147d1b9815de7b4e7e3ae26938c4716506fa7b1eaa8b4eca67bf2f0d67292",
    "sha1": "16ebd7c196e98a8ae0783d07b02a6ec5f8916fdf",
    "git_blob_sha": "e1184a7376b0103c7b3f95cea066cd08c09e16a4"
  },
  "SOURCE_INPUTS.json": {
    "bytes": 123491,
    "sha256": "82ed3db264be1fee5d6323321b485fcf6e66bc03e0fdb26d2e30aa86bb927519",
    "sha1": "5d647f087f70f8ecd42cebb697057357b2baa96a",
    "git_blob_sha": "90b3238cb131f51eb4bd12d5aa23956fc24f3e6f"
  },
  "SOURCE_BINDINGS.json": {
    "bytes": 4887,
    "sha256": "7bd5e0ce8b3be8e9458d6f293bff68345f567eda09eb0b35653be2f48bdca962",
    "sha1": "8d18690a7216fd7da68284a0acf77341a0a43aba",
    "git_blob_sha": "3d084998e5318fa3ea838dd7e381221555869237"
  },
  "ORIGINAL_VM.py": {
    "bytes": 27185,
    "sha256": "7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045",
    "sha1": "c6134e33dce007debc9ae52c511bc6aff2920d6a",
    "git_blob_sha": "3f8925cde57c5c236cfe4401269bc2e3b47f8529"
  },
  "ORIGINAL_ABSTRACT_CONTROLLER.py": {
    "bytes": 19112,
    "sha256": "fd5fe581e610935634b244059d67ead6d350588db3709ec7d7a761b392a66e8d",
    "sha1": "0cdc9b35ddc1611744456201a1d0f05e079bc21f",
    "git_blob_sha": "404ef8975311d6c828907098a753714926bd66ff"
  },
  "ORIGINAL_BUILDER.py": {
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "sha1": "6c9bd209d7b6ce8ae30dc0185591f4d9b8100040",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  },
  "ORIGINAL_DECLARATIONS.py": {
    "bytes": 6089,
    "sha256": "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3",
    "sha1": "db6edd281996f7bf4a3e02c722925b90221954aa",
    "git_blob_sha": "8d4089e6c2ff3300a217c3f05368781e454b7d10"
  },
  "ORIGINAL_CFG.py": {
    "bytes": 7827,
    "sha256": "ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd",
    "sha1": "f846be3f345bdc7e95c30223dc92f87b8c03fafd",
    "git_blob_sha": "6ba5d36b3aa366c1807739e05bed38e513ae25e9"
  },
  "ORIGINAL_SSA.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7",
    "sha1": "136239c71e9f2f3b96b2d7f900610408b95e96a8",
    "git_blob_sha": "fdd8acf28fee1fcdbda103a949219073e50695b4"
  }
}
MASK=(1<<64)-1
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
NEW_NAMES=("typemeta_scalar_project_type_v1","typemeta_scalar_project_pair_v1","typemeta_scalar_project_pair_state_v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def pretty(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def emit(path,value):
 raw=pretty(value)
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,'complete result readback');return pin(raw)
def load_module(raw,path,name):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),'exec'),mod.__dict__);return mod
def full_inputs(root):
 result={}
 for name,want in PINS.items():
  path=root/name;raw=path.read_bytes();need(pin(raw)=={k:want[k]for k in ('bytes','sha256')},'whole frozen input '+name)
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==want['git_blob_sha'],'whole Git input '+name)
  result[name]=raw
 return result
class Proof:
 def __init__(self,path):
  self.path=path;self.fd=path.open('xb');self.z=gzip.GzipFile(filename='',mode='wb',fileobj=self.fd,compresslevel=6,mtime=0)
  self.h=hashlib.sha256();self.bytes=0;self.lines=0
 def write(self,value):
  raw=encoded(value);self.bytes+=len(raw);self.lines+=1
  need(self.bytes<=268435456,'complete source certificate decoded256MiB bound')
  self.h.update(raw);self.z.write(raw)
  need(self.fd.tell()<=33554432,'complete source certificate compressed32MiB bound')
 def finish(self):
  self.z.close();self.fd.flush();os.fsync(self.fd.fileno());self.fd.close()
  h=hashlib.sha256();n=0;lines=0
  with gzip.open(self.path,'rb')as f:
   for raw in f:
    need(raw.endswith(b'\n') and len(raw)<=1048576,'complete bounded proof row')
    json.loads(raw);h.update(raw);n+=len(raw);lines+=1
  need(n==self.bytes and h.hexdigest()==self.h.hexdigest() and lines==self.lines,'entire gzip CRC EOF row/hash inverse')
  raw=self.path.read_bytes();need(len(raw)<=33554432,'final compressed proof cap')
  return dict(compressed=pin(raw),decoded=dict(bytes=n,sha256=h.hexdigest()),complete_rows=lines)
def original_admission(inputs,root,source):
 B=load_module(inputs['ORIGINAL_BUILDER.py'],root/'ORIGINAL_BUILDER.py','original_pair_builder')
 DU=load_module(inputs['ORIGINAL_DECLARATIONS.py'],root/'ORIGINAL_DECLARATIONS.py','original_pair_declarations')
 CFG=load_module(inputs['ORIGINAL_CFG.py'],root/'ORIGINAL_CFG.py','original_pair_CFG')
 SSA=load_module(inputs['ORIGINAL_SSA.py'],root/'ORIGINAL_SSA.py','original_pair_SSA')
 need(B.LIMITS==LIMITS,'all original fourteen limits')
 parsed=B.parse_source(source);names=list(parsed['definitions'])
 first,tail=source.split(b'\n',1);unit=first+b'\nexports('+','.join(names).encode()+b')\n'+tail
 up=B.parse_source(unit,unit=True)
 need(up['definitions']==parsed['definitions'] and set(up['exports'])==set(names),'whole isolated exported unit and aggregate identity')
 rows=[]
 for name,body in parsed['definitions'].items():
  d=DU.inspect_function(body);c=CFG.inspect(body);s=SSA.highest_slot(body)
  need(d['status']=='PASS_UNIQUE_DECLARATIONS' and not c['unreachable'] and s<=2047,'complete original SSA/declaration/CFG predicate '+name)
  rows.append(dict(name=name,source=pin(body),declarations=d,CFG=CFG.summary(c),highest_slot=s,signature=[[x.decode()for x in component]for component in parsed['signatures'][name]]))
 need(len(rows)==23 and all(n in parsed['definitions']for n in NEW_NAMES),'all twenty old and three new functions')
 return dict(status='PASS_ISOLATED_ORIGINAL_SOURCE_SSA_DECLARATIONS_CFG',limits=LIMITS,rows=rows,
  aggregate_counts={k:parsed[k]for k in ('functions','blocks','instructions')},unit=pin(unit),unit_whole_utf8=unit.decode(),
  HIA_native_compilation=False,production_units_modified=False)
def cpp_function(source,signature):
 need(source.count(signature)==1,'one entire direct-source function '+signature)
 start=source.index(signature);begin=source.index('{',start);depth=0
 for end in range(begin,len(source)):
  if source[end]=='{':depth+=1
  elif source[end]=='}':
   depth-=1
   if depth==0:return source[start:end+1]
 raise AssertionError('unterminated fixed C++ source function')
def source_semantics(inputs):
 binding=json.loads(inputs['SOURCE_BINDINGS.json']);sources=json.loads(inputs['SOURCE_INPUTS.json'])
 need(set(sources)==set(binding['definitions']) and len(sources)==13,'all thirteen direct C++ sources')
 for name,s in sources.items():need(pin(s.encode())=={k:binding['definitions'][name][k]for k in ('bytes','sha256')},'whole direct source '+name)
 enum=sources['ScalarTypeEnum.h'].split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')[1].split('\n\n',1)[0]
 names={int(i):n for n,i in re.findall(r', ([A-Za-z0-9_]+)\) /\* ([0-9]+) \*/',enum)}
 need(set(names)==set(range(47)),'all47 enum rows');names[47]='Undefined';codes={v:k for k,v in names.items()}
 helper_sources={};helper_sets={}
 def typeset(name):
  if name in helper_sets:return helper_sets[name]
  text=sources['ScalarTypeEnum.h']if name=='isQIntType'else sources['ScalarType.h']
  body=cpp_function(text,'bool '+name+'(ScalarType t)');helper_sources[name]=body
  expression=re.search(r'\breturn\s+([\s\S]*?);',body)[1];result=set()
  for term in expression.split('||'):
   term=term.strip();m=re.fullmatch(r't == ScalarType::(\w+)',term)
   if m:need(m[1]in codes,'complete named type');result.add(codes[m[1]]);continue
   m=re.fullmatch(r'(is\w+)\(t\)',term);need(m is not None,'complete supported disjunction grammar')
   need(m[1]!=name,'no recursive helper');result.update(typeset(m[1]))
  helper_sets[name]=result;return result
 for name in ('isQIntType','isBitsType','isFloat8Type','isBarebonesUnsignedType','isFloatingType'):typeset(name)
 cpp=sources['ScalarType.cpp'];aliases={a:codes[n]for a,n in re.findall(r'constexpr auto (\w+) = ScalarType::(\w+);',cpp)}
 index_block=cpp.split('constexpr auto index2dtype =',1)[1].split(';',1)[0]
 index_names=re.search(r'\{([^{}]+)\}',index_block)[1].replace(' ','').split(',')
 axis=[aliases[n]for n in index_names];need(len(axis)==14 and len(set(axis))==14,'whole14 unique promotion axes')
 table_block=cpp.split('_promoteTypesLookup = {{',1)[1].split('}};',1)[0]
 table_tokens=re.findall(r'/\*\s*\w+\s*\*/\s*\{([^{}]+)\}',table_block)
 table=[[aliases[x.strip()]for x in row.split(',')]for row in table_tokens]
 need(len(table)==14 and all(len(r)==14 for r in table),'complete fourteen by fourteen C++ promotion table')
 promote=cpp_function(cpp,'ScalarType promoteTypes(ScalarType a, ScalarType b)')
 ordered=['if (a == ud || b == ud)','if (a == b)','if (isQIntType(a) || isQIntType(b))','if (isBitsType(a) || isBitsType(b))','if (isFloat8Type(a) || isFloat8Type(b))','if (isBarebonesUnsignedType(a) || isBarebonesUnsignedType(b))','auto ix_a = dtype2index','auto ix_b = dtype2index','return _promoteTypesLookup']
 positions=[promote.index(x)for x in ordered];need(positions==sorted(positions),'full original promotion branch order')
 default=cpp_function(sources['DefaultDtype.cpp'],'void set_default_dtype(caffe2::TypeMeta dtype)')
 need(default.index('default_dtype = dtype;')<default.index('default_dtype_as_scalartype = default_dtype.toScalarType();')<default.index('switch (default_dtype_as_scalartype)'),'failed default preserves exact assignment order')
 pair=cpp_function(sources['TypeProperties.cpp'],'ScalarType result_type(const Scalar& scalar1, const Scalar& scalar2)')
 need(pair.index('update_result_type_state(scalar1, state)')<pair.index('update_result_type_state(scalar2, state)')<pair.index('return result_type(state);'),'left before right before combine')
 update=cpp_function(sources['TypeProperties.cpp'],'ResultTypeState update_result_type_state(const Scalar& scalar, const ResultTypeState& in_state)')
 need('current = typeMetaToScalarType(at::get_default_complex_dtype());'in update and 'current = typeMetaToScalarType(at::get_default_dtype());'in update,'separate TypeMeta globals read by exact C++ updater')
 scalar_conversion=cpp_function(sources['typeid.h'],'inline ScalarType toScalarType() const')
 need('if (C10_LIKELY(isScalarType()))'in scalar_conversion and 'return static_cast<ScalarType>(index_);'in scalar_conversion and 'error_unsupported_typemeta(*this);'in scalar_conversion,'whole TypeMeta conversion branch')
 def promotion(a,b):
  if a==47:return b
  if b==47:return a
  if a==b:return a
  if a in helper_sets['isQIntType']or b in helper_sets['isQIntType']:return 258
  if a in helper_sets['isBitsType']or b in helper_sets['isBitsType']:return 47
  if a in helper_sets['isFloat8Type']or b in helper_sets['isFloat8Type']:return 259
  if a in helper_sets['isBarebonesUnsignedType']or b in helper_sets['isBarebonesUnsignedType']:
   if a in helper_sets['isFloatingType']:return a
   if b in helper_sets['isFloatingType']:return b
   return 260
  if a not in axis:return 261
  if b not in axis:return 262
  return table[axis.index(a)][axis.index(b)]
 return promotion,dict(source_bindings=binding,enum_names=names,helper_whole_bodies=helper_sources,derived_type_sets={k:sorted(v)for k,v in helper_sets.items()},promotion_aliases=aliases,axis=axis,complete_table=table,whole_promote_function=promote,whole_default_setter=default,whole_scalar_pair=pair,whole_scalar_updater=update,whole_TypeMeta_conversion=scalar_conversion,actual_Cpp_executed=False,full_Cpp_frontend_qualification=False)
class CompleteAbstract:
 def __init__(self,M,T,functions,proof):
  self.M=M;self.T=T;self.F=functions;self.proof=proof;self.cache={};self.actual_steps=0;self.actual_calls=collections.Counter();self.requests=0;self.cache_hits=0
  self.blocks=set();self.node_count=0
  active=set();done=set()
  def visit(name):
   need(name not in active,'acyclic full pure-call graph')
   if name in done:return
   active.add(name)
   for _,code in functions[name]['blocks'].values():
    for ins in code:
     if ins[0]=='op':need(not ins[3].startswith(('buffer.','borrow.','owner.','loan.')),'all memoized source operations are pure')
   for callee in functions[name]['calls']:visit(callee)
   active.remove(name);done.add(name)
  visit('typemeta_scalar_project_pair_v1')
  self.pure_closure=sorted(done)
 def doc(self,v):
  if isinstance(v,tuple):return [self.doc(x)for x in v]
  return self.T.document(v)
 def run(self,name,args):
  self.requests+=1;key=(name,encoded([self.doc(x)for x in args]))
  if key in self.cache:self.cache_hits+=1;return self.cache[key]
  need(name in self.pure_closure,'only complete pure closure')
  self.actual_calls[name]+=1;body=self.F[name];trace=[]
  if name=='purescalar_type_v1':
   old=self.T.Abstract(self.F);value=old.run(name,args);trace=old.trace
   self.actual_steps+=old.steps;self.blocks.update(old.blocks)
   method='unchanged_original_interval_interpreter';details={'source_steps':old.steps,'source_calls':dict(old.calls)}
  elif name=='purescalar_promote_skip_undefined_v1':
   values=[x.one()for x in args];vm=self.M.VM(self.F);answer=vm.run(name,values)
   need(not vm.events and isinstance(answer,int),'complete pure original promotion execution')
   value=self.T.U(answer);self.actual_steps+=vm.steps
   method='unchanged_original_concrete_VM';details={'arguments':values,'return_value':answer,'events':vm.events,'source_steps':vm.steps,'source_calls':dict(vm.calls)}
  else:
   need(name in ('typemeta_scalar_project_pair_v1','typemeta_scalar_project_type_v1','typemeta_default_project_to_scalar_v1'),'only three new composed interval roots')
   registers=[None]*body['registers'];bn=body['start'];values=args;steps=0;finished=False
   while not finished:
    params,code=body['blocks'][bn];need(len(params)==len(values),'complete abstract block arity')
    for k,v in zip(params,values):registers[k]=v
    self.blocks.add((name,bn));trace.append(['block',bn,[self.doc(v)for v in values]])
    for index,ins in enumerate(code):
     steps+=1;need(steps<=1000,'bounded complete abstract root');kind=ins[0]
     if kind=='ret':
      items=tuple(registers[k]for k in ins[1]);value=items[0]if len(items)==1 else items
      trace.append(['ret',bn,index,self.doc(value)]);finished=True;break
     if kind=='jump':
      trace.append(['jump',bn,index]);bn=ins[1];values=[registers[k]for k in ins[2]];break
     if kind=='branch':
      _,condition,yes,ya,no,na=ins;possibilities=registers[condition]
      need(isinstance(possibilities,frozenset)and len(possibilities)==1,'no ambiguous abstract branch')
      choice=next(iter(possibilities));trace.append(['branch',bn,index,choice]);bn=yes if choice else no;values=[registers[k]for k in(ya if choice else na)];break
     _,dest,typ,op,aa,meta=ins;operands=[registers[k]for k in aa]
     child=None
     if op=='const':need(typ=='u64','whole unsigned projection constant');result=self.T.U(meta['value'])
     elif op.startswith('compare.'):result=self.T.compare(op[8:],*operands)
     elif op=='select':
      condition,left,right=operands;need(isinstance(condition,frozenset)and isinstance(left,self.T.U)and isinstance(right,self.T.U),'whole interval select')
      choices=[left if c else right for c in condition];result=self.T.U(min(x.lo for x in choices),max(x.hi for x in choices))
     elif op=='call':result,child=self.run(meta['function'],operands)
     else:raise AssertionError('unsupported complete extension instruction '+op)
     if isinstance(dest,tuple):
      need(isinstance(result,tuple)and len(result)==len(dest),'entire multiple-result call')
      for k,v in zip(dest,result):registers[k]=v
     else:registers[dest]=result
     trace.append(['op',bn,index,[self.doc(x)for x in operands],self.doc(result),child])
    else:raise AssertionError('complete block terminal required')
   self.actual_steps+=steps;method='source_owned_interval_composition';details={'source_steps':steps}
  node=dict(kind='complete_function_proof',function=name,source=pin(body['text'].encode()),arguments=[self.doc(x)for x in args],result=self.doc(value),method=method,details=details,complete_trace=trace)
  identifier=hashlib.sha256(encoded(node)).hexdigest();self.proof.write(dict(proof_id=identifier,**node));self.node_count+=1
  self.cache[key]=(value,identifier);return value,identifier
def complex_default(i):return 8 if i==5 else 10 if i==7 else 9
def expected_pair(T,promotion,default,complex_index,left,right):
 def one(region):
  raw=region['raw_C10_type']
  if raw is None:return 3,T.U(264)
  index=default if raw==7 else T.U(complex_index)if raw==10 else None
  if index is None:return 0,T.U(raw)
  if index.hi<48:return 0,index
  if 48<=index.lo and index.hi<65536:return 1,index
  if index.lo>=65536:return 2,index
  raise AssertionError('complete partition must decide TypeMeta conversion')
 a,av=one(left)
 if a:return(T.U(a),av,T.U(1))
 b,bv=one(right)
 if b:return(T.U(b),bv,T.U(2))
 result=promotion(av.one(),bv.one());return(T.U(0 if result<48 else 4),T.U(result),T.U(0))
def observe(M,F,name,args):
 vm=M.VM(F)
 try:return_value=vm.run(name,args);trap=None
 except M.Trap as e:return_value=None;trap=e.data
 return dict(return_value=return_value,first_trap=trap,events=vm.events,calls=dict(vm.calls),source_steps=vm.steps)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled source model')
 need(not a.output.exists(),'fresh complete source-model output')
 fs=os.statvfs(a.root);need(fs.f_bavail*fs.f_frsize>=67108864,'original diagnostic64MiB disk reserve')
 a.output.mkdir();started=time.monotonic();signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original120second model alarm')));signal.alarm(120)
 report=dict(schema='heptatorch.typemeta-scalar-pair.source-model.result.v1',status='FAIL',actual_Cpp_executed=False,Torch_executed=False,HIA_native_executed=False,production_registry_changed=False,production_Owner_layout_changed=False,whole_Cpp_frontend_qualified=False,runtime_qualified=False,aggregate_resource_admission=False)
 proof=None
 try:
  inputs=full_inputs(a.root);source=inputs['TYPEMETA_SCALAR_PAIR_PROJECTION.hepta']
  admission=original_admission(inputs,a.root,source);report['original_source_admission']=emit(a.output/'ORIGINAL_SOURCE_ADMISSION.json',admission)
  M=load_module(inputs['ORIGINAL_VM.py'],a.root/'ORIGINAL_VM.py','unchanged_original_pair_VM')
  T=load_module(inputs['ORIGINAL_ABSTRACT_CONTROLLER.py'],a.root/'ORIGINAL_ABSTRACT_CONTROLLER.py','unchanged_original_type_abstract')
  F=M.parse(source.decode());need(len(F)==23 and source.split(b'\n',1)[1]==b''.join(x['text'].encode()for x in F.values()),'whole23 functions parsed without omitted bytes')
  V=M.parse(inputs['ORIGINAL_VALUE_CLOSURE.hepta'].decode());P=M.parse(inputs['ORIGINAL_TYPEMETA_PROJECTION_V2.hepta'].decode())
  need(len(V)==16 and len(P)==4 and not(set(V)&set(P)) and all(F[n]['text']==f['text']for n,f in {**V,**P}.items()),'all twenty original complete function bodies unchanged')
  need(set(F)==set(V)|set(P)|set(NEW_NAMES),'exact three new functions and complete original populations')
  relation=json.loads(inputs['COMPLETE_SOURCE_COMPOSITION.json']);need(relation['full_whole_source_utf8'].encode()==source and relation['original_value_closure']['whole_utf8'].encode()==inputs['ORIGINAL_VALUE_CLOSURE.hepta']and relation['original_typemeta_projection']['whole_utf8'].encode()==inputs['ORIGINAL_TYPEMETA_PROJECTION_V2.hepta'],'complete source composition records')
  promotion,cpp=source_semantics(inputs);report['complete_direct_source_relations']=emit(a.output/'COMPLETE_DIRECT_SOURCE_RELATIONS.json',cpp)
  proof=Proof(a.output/'COMPLETE_PROOF.jsonl.gz');proof.write(dict(kind='complete_input_and_scope',all_inputs=PINS,source=pin(source),private_state_bytes=24,private_state_is_not_Cpp_ABI=True,all_twenty_original_bodies_unchanged=True,full_Cpp_qualification=False,registered_non_scalar_objects_not_all_uint16_indices=True))
  A=CompleteAbstract(M,T,F,proof)
  regions=T.regions();volumes=T.partition(regions)
  states=[dict(name='successful_default_'+str(i),default=(i,i),complex=complex_default(i))for i in range(48)]
  states += [dict(name='post_failure_complex_'+str(i),default=(48,65535),complex=i)for i in (8,9,10)]
  need(len(states)==51 and all(x['default'][1]<y['default'][0]or y['default'][1]<x['default'][0]or x['complex']!=y['complex']for x,y in itertools.combinations(states,2)),'entire disjoint source-reachable projected default states')
  state_volume=sum(s['default'][1]-s['default'][0]+1 for s in states)
  need(state_volume==48+3*(65536-48),'all projected scalar and post-failure TypeMeta states')
  proof.write(dict(kind='complete_disjoint_partition',regions=[dict(name=r['name'],bounds=[[str(a),str(b)]for a,b in r['bounds']],raw_C10_type=r['raw_C10_type'],volume=str(v))for r,v in zip(regions,volumes)],states=states,pair_payload_domain_bits=384,projection_domain_points=str(state_volume*(1<<384)),registered_object_validity_required_for_Cpp_interpretation=True))
  promotion_rows=0;promotion_steps=0
  for left,right in itertools.product(range(48),repeat=2):
   actual=observe(M,F,'purescalar_promote_skip_undefined_v1',[left,right]);want=promotion(left,right)
   need(actual['first_trap']is None and actual['events']==[] and actual['return_value']==want,'all2304 original HIA promotions match independently parsed C++ source rules')
   proof.write(dict(kind='complete48_promotion_source_join',left=left,right=right,expected=want,actual=actual));promotion_rows+=1;promotion_steps+=actual['source_steps']
  abstract_rows=0;abstract_counts=collections.Counter()
  for state,left,right in itertools.product(states,regions,regions):
   default=T.U(*state['default']);cx=state['complex']
   args=[default,T.U(cx),*(T.U(lo,hi)for lo,hi in left['bounds']),*(T.U(lo,hi)for lo,hi in right['bounds'])]
   result,node=A.run('typemeta_scalar_project_pair_v1',args)
   want=expected_pair(T,promotion,default,cx,left,right);need(A.doc(result)==A.doc(want),'complete pair region and ordered source outcome')
   abstract_counts[str(result[0].one())]+=1
   proof.write(dict(kind='whole_pair_region',state=state['name'],left=left['name'],right=right['name'],root_proof=node,expected=A.doc(want),actual=A.doc(result)));abstract_rows+=1
  need(abstract_rows==16524,'all51 by18 by18 complete pair regions')
  valid=[r for r in regions if r['valid']];need(len(valid)==9,'all nine normalized Scalar classes')
  state_rows=0;state_steps=0;state_counts=collections.Counter();getter_events=[]
  for old,left,right,incoming in itertools.product(range(48),valid,valid,(None,48,65535)):
   meta=old if incoming is None else incoming;cx=complex_default(old)
   raw=struct.pack('<3Q',meta,old,cx)+bytes(range(24,40));buffer=bytearray(raw)
   operands=[v[0]for v in left['bounds']+right['bounds']]
   actual=observe(M,F,'typemeta_scalar_project_pair_state_v1',[buffer,*operands])
   want=expected_pair(T,promotion,T.U(meta),cx,left,right)
   expected=tuple(v.one()for v in want)
   loads=[['load',i,raw[i]]for i in list(range(8))+list(range(16,24))]
   need(actual['first_trap']is None and actual['return_value']==expected and bytes(buffer)==raw,'complete state-backed pair return and every unchanged byte')
   need(actual['events']==loads,'all sixteen exact state loads, no scalar-cache read or write')
   proof.write(dict(kind='complete_state_backed_source_case',old_default=old,post_failure_index=incoming,left=left['name'],right=right['name'],before_hex=raw.hex(),after_hex=bytes(buffer).hex(),arguments=operands,expected=expected,actual=actual))
   state_rows+=1;state_steps+=actual['source_steps'];state_counts[str(expected[0])]+=1
  need(state_rows==11664,'all48 by9 by9 valid and two complete post-failure model matrices')
  boundary_rows=0
  for length in list(range(24))+[24,25,31,32,63,64,128]:
   raw=bytearray((i*43+7)&255 for i in range(length))
   if length>=24:struct.pack_into('<3Q',raw,0,48,MASK,10)
   before=bytes(raw);actual=observe(M,F,'typemeta_scalar_project_pair_state_v1',[raw,3,0,MASK,1,MASK,0])
   expected=(5,24,length)if length<24 else(0,10,0)
   loads=[]if length<24 else[['load',i,before[i]]for i in list(range(8))+list(range(16,24))]
   need(actual['first_trap']is None and actual['return_value']==expected and actual['events']==loads and bytes(raw)==before,'all buffer boundary outcomes and complete no-write bytes')
   proof.write(dict(kind='complete_buffer_boundary',length=length,before_hex=before.hex(),after_hex=bytes(raw).hex(),expected=expected,actual=actual));boundary_rows+=1;state_steps+=actual['source_steps']
  outside_rows=0
  for meta,cx in itertools.product((0,47,48,65535,65536,MASK),(0,8,9,10,47,48,65535,65536,MASK)):
   for left,right in itertools.product(valid,repeat=2):
    args=[meta,cx,*(v[0]for v in left['bounds']),*(v[0]for v in right['bounds'])]
    actual=observe(M,F,'typemeta_scalar_project_pair_v1',args);want=expected_pair(T,promotion,T.U(meta),cx,left,right)
    need(actual['first_trap']is None and actual['events']==[] and actual['return_value']==tuple(v.one()for v in want),'exact uint16 and outside-projection diagnostic boundary')
    proof.write(dict(kind='additional_projection_boundary_only',arguments=args,expected=[v.one()for v in want],actual=actual));outside_rows+=1;state_steps+=actual['source_steps']
  report.update(abstract_regions=abstract_rows,abstract_status_counts=dict(abstract_counts),memoized_pure_function_proofs=A.node_count,pure_proof_requests=A.requests,pure_proof_reuse=A.cache_hits,actual_new_abstract_source_steps=A.actual_steps,pure_source_closure=A.pure_closure,actual_new_abstract_source_calls=dict(A.actual_calls),original_promotion_rows=promotion_rows,original_promotion_VM_steps=promotion_steps,complete_state_backed_rows=state_rows,complete_state_backed_status_counts=dict(state_counts),buffer_boundary_rows=boundary_rows,additional_projection_boundary_rows=outside_rows,complete_state_and_boundary_VM_steps=state_steps,all_private_state_reads=[*range(8),*range(16,24)],scalar_cache_bytes_8_to15_not_read=True,all_state_and_suffix_bytes_unchanged=True)
  pure_args={
   'complex':[48,10,3,0,MASK,1,MASK,0],
   'floating':[48,9,0,0,0,1,1,0],
   'right_float':[48,9,1,1,0,0,0,0],
   'unsigned':[6,9,2,1<<63,0,4,1,0],
   'undefined':[47,9,0,0,0,4,1,0]}
  specs=[
   ('complex_uses_new_failed_default','  branch tm_type_complex convert(complex_index) ordinary(kind,lo,hi,default_index)','  branch tm_type_complex convert(default_index) ordinary(kind,lo,hi,default_index)','pure','complex'),
   ('floating_uses_stale_complex_cache','  branch tm_type_complex convert(complex_index) ordinary(kind,lo,hi,default_index)','  branch tm_type_complex convert(complex_index) ordinary(kind,lo,hi,complex_index)','pure','floating'),
   ('left_error_does_not_stop','  tm_pair_left_ok:bool = compare.eq(tm_pair_left_status,tm_pair_zero)','  tm_pair_left_ok:bool = compare.eq(tm_pair_zero,tm_pair_zero)','pure','floating'),
   ('wrong_left_error_position','  tm_left_position:u64 = const() {"value":1}','  tm_left_position:u64 = const() {"value":2}','pure','floating'),
   ('wrong_right_error_position','  tm_failure_position:u64 = const() {"value":2}','  tm_failure_position:u64 = const() {"value":1}','pure','right_float'),
   ('promotion_error_reported_as_success','  tm_promote_error:u64 = const() {"value":4}','  tm_promote_error:u64 = const() {"value":0}','pure','unsigned'),
   ('removed_original_skip_undefined','  tm_promote_value:u64 = call(tm_promote_a,tm_promote_b) {"function":"purescalar_promote_skip_undefined_v1"}','  tm_promote_value:u64 = call(tm_promote_a,tm_promote_b) {"function":"scalartype3294_promote_types"}','pure','undefined'),
   ('wrong_complex_cache_word','  tm_read_sixteen:u64 = const() {"value":16}','  tm_read_sixteen:u64 = const() {"value":8}','state','complex'),
   ('state_guard_ignores_complex_word','  tm_state_required:u64 = const() {"value":24}','  tm_state_required:u64 = const() {"value":16}','short','complex')]
  mutants=[]
  for label,before,after,mode,key in specs:
   text=source.decode();need(text.count(before)==1,'one exact real-source mutant')
   changed=text.replace(before,after);MF=M.parse(changed)
   need(set(MF)==set(F)and changed.split('\n',1)[1]==''.join(x['text']for x in MF.values()),'entire mutated source parses')
   changed_functions=[n for n in F if F[n]['text']!=MF[n]['text']];need(len(changed_functions)==1,'exact one complete mutated function')
   if mode=='pure':
    args=pure_args[key];baseline=observe(M,F,'typemeta_scalar_project_pair_v1',args);actual=observe(M,MF,'typemeta_scalar_project_pair_v1',args);before_bytes=after_bytes=None
   else:
    before_bytes=struct.pack('<3Q',48,7,10)if mode=='state'else bytes(16)
    base_buffer=bytearray(before_bytes);mut_buffer=bytearray(before_bytes)
    arguments=[3,0,MASK,1,1,0]
    baseline=observe(M,F,'typemeta_scalar_project_pair_state_v1',[base_buffer,*arguments]);actual=observe(M,MF,'typemeta_scalar_project_pair_state_v1',[mut_buffer,*arguments]);after_bytes=bytes(mut_buffer)
    need(bytes(base_buffer)==before_bytes,'baseline projection bytes unchanged')
   need(baseline['first_trap']is None,'positive baseline before actual mutation')
   different=actual['return_value']!=baseline['return_value']or actual['first_trap']!=baseline['first_trap']or actual['events']!=baseline['events']or(before_bytes is not None and after_bytes!=before_bytes)
   need(different,'actual source semantic mutant survived '+label)
   n=changed_functions[0];row=dict(label=label,function=n,before_function=F[n]['text'],after_function=MF[n]['text'],exact_edit=dict(before_utf8=before,after_utf8=after),whole_before_source=pin(source),whole_after_source=pin(changed.encode()),full_inverse_equal=changed.replace(after,before)==text,mode=mode,arguments=pure_args[key]if mode=='pure'else arguments,before_buffer=None if before_bytes is None else before_bytes.hex(),after_buffer=None if after_bytes is None else after_bytes.hex(),baseline=baseline,actual_mutant=actual,semantic_rejection=True)
   need(row['full_inverse_equal'],'full mutant inverse');proof.write(dict(kind='complete_actual_semantic_mutant',**row));mutants.append(row)
  need(len(mutants)==9,'all nine actual semantic mutants')
  report['actual_semantic_mutants_rejected']=len(mutants);report['complete_mutants']=emit(a.output/'COMPLETE_ACTUAL_MUTANTS.json',dict(rows=mutants))
  proof.write(dict(kind='complete_scope_and_counts',counts=report,actual_Cpp_execution=False,actual_Torch_execution=False,actual_HIA_native_execution=False,production_Owner_integration=False,pure_memoization_requires_exact_argument_intervals_and_acyclic_read_free_source=True))
  complete=proof.finish();proof=None
  need(full_inputs(a.root)==inputs,'all complete input bytes unchanged after actual source execution')
  report.update(status='PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY',complete_proof=complete,private_representation_bytes=24,
   private_status_values={'0':'successful ScalarType','1':'TypeMeta unsupported source branch; value is projected index','2':'outside uint16 projection; no valid C++ object claim','3':'invalid existing encoded Scalar representation; value264','4':'existing promotion error; value258..262','5':'private state shorter than24; value24/detailactual length'},
   pair_error_detail={'1':'left Scalar normalization','2':'right Scalar normalization','0':'success or promotion'},
   original48_success_projection_preserved=True,source_default_regions=51,both_payload_bits=384,
   model_scope='Entire HIA encoded payload pair domain for51 disjoint projected default/cache regions; valid registered C++ TypeMeta object precondition remains separate.',
   no_new_Cpp_observation_join_claimed=True,all_fourteen_original_limits_unchanged=True,
   interpreter_and_original_source_gate_bodies_unchanged=True,source_model_reuses_existing_fixed_definitions=True,
   CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=os.getpriority(os.PRIO_PROCESS,0))
 except BaseException as e:
  report['error']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if proof is not None:
   try:report['complete_partial_proof']=proof.finish()
   except BaseException as e2:report['partial_proof_finish_error']=repr(e2)
 report['elapsed_seconds']=time.monotonic()-started;report['actual_executed_controller']=pin(Path(__file__).read_bytes())
 emit(a.output/'REPORT.json',report);signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status']=='PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY'else 1
if __name__=='__main__':
 import sys
 raise SystemExit(main())
