#!/usr/bin/env python3
"""Independent frozen RReLU source and saved-record audit; no Torch, native, or HIA-model rerun."""
import argparse, ast, base64, hashlib, json, re, stat, struct, sys, traceback
from collections import Counter
from pathlib import Path
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
D=BASE/'rrelu-native-draft-v1'
M=D/'math-model-v1'
REF=D/'reference-execution-v1'
PARENT=BASE/'integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta'
INTERPRETER=BASE/'nan-to-num-source-model-recovered-v2/phase_model.py'
TERMINAL=BASE/'publication-github/ssa103-actual-github-receipts-and-rrelu-model-terminal.json'
PRIMITIVES={'getw','get4','putw','put4'}
ROOTS=('native_rrelu_parameters','native_rrelu_forward_pair','native_rrelu_backward_word','native_parameterized_leaky_phase')
SEEN={}
PINS={
 PARENT:'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
 INTERPRETER:'6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9',
 D/'check_math_rng.py':'321e90f06211b9fe2a2bf9c49ffb961bc9f6732415752a41bc2c693fce1c69ef',
 D/'derive_math_rng.py':'6813bacdacaa7348bb74fdb29e8ec5b9a154dde21cea142ee43ce2aae84f2451',
 D/'math-source-v1/element.hepta':'7b3a67c23b98ce1a493001135f9240e0368945bf5dc3fcd6b3241d414a9b0209',
 D/'math-source-v1/rng.hepta':'c49f9432bf44fbeb501c284364f48a992080cbdae7c5e7b22062c2c68206b75b',
 D/'math-source-v1/derivation.json':'39f43be8d9a3a3f90de5a397b48d58f28f10751b2516b231e733ecd3b539b986',
 D/'rng03.hepta':'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865',
 D/'reference_cases.py':'60d025e7083f884c6253525dad471f1d1aad82ef53c78fab0b3271c9a74bfc0a',
 D/'observe_reference.py':'a7719150acec257492ee98e3adeab3129161abd6e418783ca23ce0e40ffd8bd6',
 D/'reference-input-contract.json':'4a3d8e294d1cb73f3fa6f877fe9c443a7feb0180f43753cb9b8ec1b137e79a8a',
 REF/'cases.json':'0951cc242faf390423f3f8d00e98b3dcb8774d27b088fd2191017cff990a52aa',
 REF/'observations.json':'a36e47ff711a7c0d0cef860279cdb8b2dcb3575736e0aa1272593e8e090cd1f4',
 REF/'report.json':'add967018a16f2cfba990ee21c7264bab4a1c60c0aae9f193654aef890d9ba79',
 M/'report.json':'d0d51cafeb05bb81b625665ba7a424c1bf45fa8140f4669a43750b103180d93b',
 TERMINAL:'775ac4e0e2cd6f2d080d2ec190fb264cc9f4706f662e569a9812c024bffc1281',
}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ident(s):return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)
def read(path,digest=None,external=False):
 p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p,p
 raw=p.read_bytes();assert ident(s)==ident(p.lstat()),p
 digest=digest or PINS.get(p);assert digest is None or sha(raw)==digest,(str(p),sha(raw),digest)
 item=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode),external_binary_not_archived=external)
 assert str(p)not in SEEN or SEEN[str(p)]==item,p
 SEEN[str(p)]=item;return raw
def dump(path,item):
 with Path(path).open('x',encoding='utf-8')as f:f.write(json.dumps(item,sort_keys=True,indent=2)+'\n')
def bodies(raw):
 rows=list(re.finditer(rb'^fn (\w+)\(.*?^end\n',raw,re.M|re.S));out={m[1].decode():m[0]for m in rows}
 assert len(rows)==len(out);return out
def inverse_rng(body,name):
 text=body.decode()
 if name=='rng_twist':
  assert text.count('native_rrelu_rng_twist')==1
  return text.replace('fn native_rrelu_rng_twist(','fn rng_twist(',1).encode()
 targets=set(re.findall(r'^block (\w+)\(',text,re.M));current=None;out=[]
 def remove(args,base):
  a=args.split(',');assert len(a)>=2 and a[1]==base,(name,a,base);return ','.join(a[:1]+a[2:])
 for line in text.splitlines():
  if line.startswith('fn '):
   m=re.fullmatch(r'fn native_rrelu_(\w+)\(([^)]*)\)(.*)',line);assert m and m[1]==name
   line='fn '+name+'('+remove(m[2],'rrelu_base_b0:u64')+')'+m[3]
  elif line.startswith('block '):
   m=re.fullmatch(r'block (\w+)\(([^)]*)\)',line);current=m[1]
   line='block '+current+'('+remove(m[2],'rrelu_base_'+current+':u64')+')'
  else:
   base='rrelu_base_'+str(current)
   m=re.fullmatch(r'(  \w+:u64 = call)\(([^)]*)\) \{"function":"native_rrelu_(\w+)"\}',line)
   if m:
    if m[3]=='rng_twist':line=m[1]+'('+m[2]+') {"function":"rng_twist"}'
    else:
     assert m[3]in PRIMITIVES|{'rng_refresh','rng_next','rng_next64'}
     line=m[1]+'('+remove(m[2],base)+') {"function":"'+m[3]+'"}'
   elif line.startswith('  jump '):
    m=re.fullmatch(r'  jump (\w+)\(([^)]*)\)',line);assert m and m[1]in targets
    line='  jump '+m[1]+'('+remove(m[2],base)+')'
   elif line.startswith('  branch '):
    m=re.fullmatch(r'  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line);assert m and m[2]in targets and m[4]in targets
    line='  branch '+m[1]+' '+m[2]+'('+remove(m[3],base)+') '+m[4]+'('+remove(m[5],base)+')'
   assert 'rrelu_base_'not in line,(name,line)
  out.append(line)
 return ('\n'.join(out)+'\n').encode()
def check_abi(new,universe):
 sig={}
 for n,b in universe.items():
  m=re.match(rb'fn \w+\(([^)]*)\) -> \(([^)]*)\)',b);assert m
  sig[n]=([v.split(b':')[1].decode()for v in m[1].split(b',')]if m[1]else[],m[2].decode().split(',')if m[2]else[])
 counts=Counter()
 for name,raw in new.items():
  text=raw.decode();blocks=list(re.finditer(r'^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)',text,re.M|re.S))
  expected={m[1]:[v.split(':')[1]for v in m[2].split(',')]if m[2]else[]for m in blocks}
  entry=re.search(r'entry\((\w+)\)',text)[1]
  assert next(m[2]for m in blocks if m[1]==entry)==re.match(r'fn \w+\(([^)]*)\)',text)[1]
  seen=set()
  for block in blocks:
   counts['blocks']+=1;local={}
   for arg in block[2].split(',')if block[2]else[]:
    n,t=arg.split(':');assert n not in seen,(name,n);seen.add(n);local[n]=t;counts['bound_values']+=1
   def types(value):
    args=value.split(',')if value else[];assert all(v in local for v in args),(name,block[1],value);return[local[v]for v in args]
   for line in block[3].splitlines():
    line=line.strip()
    if not line:continue
    if line.startswith('ret('):assert types(line[4:-1])==sig[name][1];continue
    if line.startswith('jump '):
     m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line);assert m and types(m[2])==expected[m[1]];continue
    if line.startswith('branch '):
     m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
     assert m and local[m[1]]=='bool'and types(m[3])==expected[m[2]]and types(m[5])==expected[m[4]];continue
    m=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',line);assert m,(name,line)
    assert m[1]not in seen,(name,m[1]);actual=types(m[4])
    if m[3]=='call':
     target=json.loads(m[5])['function'];assert target in sig and actual==sig[target][0]and[m[2]]==sig[target][1],(name,target,actual)
     counts['complete_call_interfaces']+=1
    seen.add(m[1]);local[m[1]]=m[2];counts['bound_values']+=1
 return dict(functions=len(new),**dict(counts),duplicate_global_ssa_values=0,free_block_uses=0,unknown_or_ill_typed_calls=0)

def check_source(out):
 parent=read(PARENT);old=bodies(parent);rng=read(D/'math-source-v1/rng.hepta');element=read(D/'math-source-v1/element.hepta')
 aggregate=read(M/'model-aggregate.hepta','08171761f3281cb3027c222adc539430e624116c337d4832639bcdd4678937a8')
 assert aggregate==parent+rng+element
 new=bodies(rng+element);combined=bodies(aggregate);original_rng=bodies(read(D/'rng03.hepta'))
 assert len(old)==1083 and len(new)==14 and not set(old)&set(new)and len(combined)==1097
 assert all(combined[n]==b for n,b in old.items())
 derivation=json.loads(read(D/'math-source-v1/derivation.json'));proof={}
 assert derivation['functions']==14 and not derivation['uses_host_float_or_libm']and not derivation['native_execution_performed']
 for name in ('rng_twist','rng_refresh','rng_next','rng_next64'):
  transformed=new['native_rrelu_'+name];restored=inverse_rng(transformed,name);assert restored==original_rng[name]
  record=derivation['rng_address_derivation'][name]
  assert record['original_body'].encode()==restored and record['new_body'].encode()==transformed
  assert record['original_sha256']==sha(restored)and record['new_sha256']==sha(transformed)
  proof[name]=dict(original_sha256=sha(restored),new_sha256=sha(transformed),all_original_bytes_restored=True)
 source=read(D/'derive_math_rng.py');tree=ast.parse(source)
 assert not any(isinstance(n,ast.Constant)and isinstance(n.value,float)for n in ast.walk(tree))
 ns=dict(__name__='read_only_rrelu_emitter',__file__=str(D/'derive_math_rng.py'))
 exec(compile(source,str(D/'derive_math_rng.py'),'exec',dont_inherit=True,optimize=0),ns)
 assert ''.join(ns[n]()for n in ('bounds_valid','parameters','draw_required','slope','forward_pair','backward_word')).encode()==element
 rebuilt=''.join(ns['memory_helper'](n)for n in ('getw','get4','putw','put4'))
 rebuilt+=''.join(ns['relative_rng'](original_rng[n].decode())for n in ('rng_twist','rng_refresh','rng_next','rng_next64'))
 assert rebuilt.encode()==rng
 upstream={}
 for name,digest in derivation['upstream_complete_sources'].items():
  raw=read(D/name,digest);upstream[name]=dict(bytes=len(raw),sha256=sha(raw))
 for a,b in [('pytorch-d0f2af8-Activation-dispatch.cpp','pytorch-31a77fc-Activation-dispatch.cpp'),
             ('DistributionsHelper.h','target-DistributionsHelper.h'),('TransformationHelper.h','target-TransformationHelper.h')]:
  assert read(D/a)==read(D/b)
 universe=dict(combined)
 assert 'rng_unit64'not in universe or universe['rng_unit64']==original_rng['rng_unit64']
 universe['rng_unit64']=original_rng['rng_unit64']
 result=dict(source_sha256=sha(aggregate),functions=1097,complete_parent_functions_unchanged=1083,
  added_functions=sorted(new),exact_generator_reproduction=True,four_complete_rng_inverse=proof,
  new_function_abi=check_abi(new,universe),upstream_full_sources=upstream,
  target_oracle_equality_scope='Only the six recorded complete RReLU/CPU distribution source files',
  global_target_oracle_numeric_equivalence_claimed=False)
 dump(out/'source-review.json',result);return universe,result
def check_interpreter(universe,out):
 admission=json.loads(read(M/'interpreter-admission.json'));raw=read(INTERPRETER)
 node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='run')
 source=ast.get_source_segment(raw.decode(),node).encode()
 assert sha(source)==admission['run_source_sha256']=='cb21ee776a80cf6d7958c821b70b545ea59c670d73beb7fd65768dd19fc5dbf2'
 assert admission['original_interpreter_sha256']==sha(raw)and admission['original_run_ast_unchanged']
 assert not any(isinstance(n,ast.Constant)and isinstance(n.value,float)for n in ast.walk(node))
 assert not any(isinstance(n,ast.Name)and n.id in {'torch','math','random','float','numpy'}for n in ast.walk(node))
 selected={}
 def visit(name):
  if name in PRIMITIVES or name in selected:return
  selected[name]=universe[name]
  for target in re.findall(rb'"function":"(\w+)"',universe[name]):visit(target.decode())
 for name in ROOTS:visit(name)
 assert set(selected)==set(admission['complete_bodies'])
 calls={n:set(t.decode()for t in re.findall(rb'"function":"(\w+)"',b))for n,b in selected.items()}
 pure=set(selected)
 while True:
  p={n for n in pure if calls[n]<=pure}
  if p==pure:break
  pure=p
 assert sorted(pure)==admission['pure_memoization_functions']and sorted(PRIMITIVES)==admission['memory_primitives']
 assert {n:sorted(v)for n,v in calls.items()}==admission['calls']
 for name,body in selected.items():
  item=admission['complete_bodies'][name];assert item['body'].encode()==body and item['sha256']==sha(body)
 checker=read(D/'check_math_rng.py');parsed=ast.parse(checker)
 imports=[n.name for t in ast.walk(parsed)if isinstance(t,(ast.Import,ast.ImportFrom))for n in t.names]
 assert not set(imports)&{'math','random','torch','numpy'}
 assert not any(isinstance(n,ast.Name)and n.id in {'float','libm','ctypes','torch'}for n in ast.walk(parsed))
 for exact in ("node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='run')",
  "exec(compile(ast.Module(body=[node],type_ignores=[]),'frozen-phase-model.py:run','exec'),namespace)",
  "original=namespace['run']","namespace['run']=run","if name in pure and key in cache:",
  "value=original(name,values,memory)","raw=bytearray(131072);raw[65536:70592]=state",
  "if bytes(mem[65536:70592])!=initial:diff.append('rng_changed_on_refusal')"):
  assert exact in checker.decode(),exact
 execution=json.loads(read(M/'interpreter-execution.json'))
 assert set(execution['memory_primitive_calls'])==PRIMITIVES and set(execution['memoization_hits'])<=pure
 ex=execution['executed'];hits=execution['memoization_hits']
 assert ex['native_rrelu_parameters']==1826 and ex['native_rrelu_forward_pair']==107766
 assert ex['native_rrelu_backward_word']+hits['native_rrelu_backward_word']==107766 and ex['native_parameterized_leaky_phase']==215532
 dump(out/'interpreter-review.json',dict(original_run_ast_sha256=sha(ast.dump(node,include_attributes=False).encode()),
  original_run_source_sha256=sha(source),complete_reachable_functions=len(selected),pure_functions=len(pure),
  every_selected_body_complete_and_exact=True,memory_primitives_only=sorted(PRIMITIVES),
  cached_functions_have_complete_closed_memory_free_call_graph=True,no_host_float_rng_or_libm_replacement=True,
  model_not_reexecuted=True,execution_counters=execution))
 return execution
def rng_state(item):
 raw=base64.b64decode(item['base64'],validate=True)
 assert len(raw)==item['bytes']==5056 and sha(raw)==item['sha256'];return raw
def cstrides(shape):
 result=[0]*len(shape);step=1
 for axis in reversed(range(len(shape))):result[axis]=step;step*=max(1,shape[axis])
 return result

def check_records(execution,out):
 source_manifest=json.loads(read(REF/'source-input-manifest.json'))
 for path,row in source_manifest.items():
  raw=read(path,row['sha256']);assert len(raw)==row['bytes']and SEEN[path]['mode']==row['mode']
  assert read(REF/row['snapshot'],row['sha256'])==raw
 for path,row in json.loads(read(M/'complete-input-manifest.json')).items():
  raw=read(path,row['sha256']);assert len(raw)==row['bytes']and SEEN[path]['mode']==row['mode']
 contract=json.loads(read(D/'reference-input-contract.json'))
 for name,digest in contract['source_files'].items():read(D/name,digest)
 cases_raw=read(REF/'cases.json');expected_raw=read(REF/'observations.json')
 cases=json.loads(cases_raw);expected=json.loads(expected_raw);lines=read(M/'complete-model-comparisons.jsonl').splitlines()
 assert len(lines)==len(cases)==len(expected)==1826
 ns=dict(__name__='read_only_input_enumerator')
 exec(compile(read(D/'reference_cases.py'),str(D/'reference_cases.py'),'exec',dont_inherit=True,optimize=0),ns)
 assert ns['specifications']()==cases
 rr=json.loads(read(REF/'report.json'));mr=json.loads(read(M/'report.json'));provenance=json.loads(read(REF/'oracle-provenance.json'))
 custody=rr['oracle_custody']
 assert len(provenance['checks'])==11 and all(provenance['checks'].values())
 assert custody['original_eleven_checks']==provenance['checks']
 assert custody['installed_before_members']==custody['installed_after_members']==12567
 assert rr['mkldnn_enabled']is False and contract['torch_backend_mkldnn']is False
 assert rr['native_executed']is False and mr['native_executed']is False and mr['Torch_executed']is False
 counts=Counter();coverage=Counter();classes=Counter();mode=Counter();draws=0;checks=[]
 for index,(spec,reference,line)in enumerate(zip(cases,expected,lines)):
  actual=json.loads(line)
  assert actual['case']==index and reference['specification']==spec and actual['differences']==[]
  assert 0<=spec['lower_word']<1<<64 and 0<=spec['upper_word']<1<<64
  shape=spec['shape'];number=1
  for dim in shape:number*=dim
  assert len(reference['input']['words'])==len(reference['seed']['words'])==number
  for tensor in ('input','seed'):
   assert reference[tensor]['metadata']['shape']==shape
   assert all(type(w)is int and 0<=w<1<<32 for w in reference[tensor]['words'])
  before=rng_state(reference['rng_before'])
  assert int.from_bytes(before[:8],'little')==spec['generator_seed']
  for key,value in [('training',spec['training']),('kind',spec['kind']),('rank',len(shape)),
                    ('warmup',spec['generator_warmup']),('seed',spec['generator_seed']),('normal_cache',spec['generator_normal_cache'])]:
   coverage[key+'='+str(value)]+=1
  if number==0:coverage['empty']+=1
  for word in reference['input']['words']:
   mag=word&0x7fffffff;sign='negative_'if word>>31 else'positive_'
   if mag==0:classes[sign+'zero']+=1
   elif mag>0x7f800000:classes[sign+('quiet_nan'if word&0x400000 else'signaling_nan')]+=1
   elif mag==0x7f800000:classes[sign+'infinity']+=1
   elif mag<0x800000:classes[sign+'subnormal']+=1
  check=dict(case=index,reference_status=reference['status'],original_model_row_sha256=sha(line),
             original_reference_row_sha256=sha(json.dumps(reference,sort_keys=True,separators=(',',':')).encode()))
  if reference['status']=='OBSERVED_REFERENCE_REFUSAL':
   counts['reference_refusals']+=1
   assert reference['error']['phase']=='forward'and actual['error']==1 and set(actual)=={'case','differences','error'}
   assert rng_state(reference['rng_after_refusal'])==before
   check.update(model_parameter_error=1,complete_reference_rng_unchanged=True,model_refusal_rng_readback_present=False,
                model_refusal_rng_unchanged_assertion_verified_in_frozen_checker=True)
   checks.append(check);continue
  assert reference['status']=='OBSERVED_SUCCESS'and actual['error']==0
  counts['successful_cases']+=1
  for key,tensor in [('forward','output'),('backward','direct_gradient')]:
   assert len(actual[key])==number and actual[key]==reference[tensor]['words'],(index,key)
   assert all(type(w)is int and 0<=w<1<<32 for w in actual[key])
   counts[key+'_words']+=number;counts[key+'_mismatches']+=0
  assert len(actual['noise'])==number
  assert reference['explicit_forward_and_rng_identical']and reference['explicit_backward_words_and_layout_identical']
  assert 'leaf_first'in reference and 'leaf_second'in reference
  assert reference['output']['metadata']['shape']==shape and reference['output']['metadata']['strides']==cstrides(shape)
  counts['forward_layouts']+=1
  if spec['training']:
   assert actual['noise']==reference['saved_noise']['words']==reference['explicit_noise']['words']
   counts['noise_words']+=number;counts['noise_mismatches']+=0
   draws+=sum((w&0x7fffffff)==0 or bool(w&0x80000000)and(w&0x7fffffff)<=0x7f800000 for w in reference['input']['words'])
  else:assert actual['noise']==[0x3f800000]*number
  after=rng_state(reference['rng_after_forward']);backwards=rng_state(reference['rng_after_all_backwards'])
  actual_state=base64.b64decode(actual['rng_state_base64'],validate=True)
  assert len(actual_state)==5056 and actual_state==after==backwards and before[5016:]==after[5016:]
  if not spec['training']:assert before==after
  if spec['generator_normal_cache']!='none':assert any(before[5016:])
  counts['complete_rng_states']+=1;counts['rng_state_bytes']+=5056;mode['training'if spec['training']else'evaluation']+=1
  check.update(forward_words=number,backward_words=number,saved_noise_words=number if spec['training']else 0,
    all_raw_f32_words_exact=True,all_5056_rng_bytes_exact=True,full_normal_cache_tail_unchanged=True,
    actual_rng_sha256=sha(actual_state));checks.append(check)
 assert dict(counts)==mr['counts'],(dict(counts),mr['counts'])
 assert draws==execution['executed']['native_rrelu_draw_slope']==execution['executed']['native_rrelu_rng_next64']==27300
 assert execution['executed']['native_rrelu_rng_next']==draws*2
 assert counts['forward_words']==counts['backward_words']==107766 and counts['noise_words']==54693
 assert counts['reference_refusals']==72 and counts['successful_cases']==1754
 assert mr['failures']==[]and mr['status']=='PASS_COMPLETE_RRELU_INTEGER_HIA_MODEL_ONLY'
 assert rr['observations_sha256']==sha(expected_raw)and rr['cases_sha256']==sha(cases_raw)
 assert rr['counts']=={'OBSERVED_REFERENCE_REFUSAL:forward':72,'OBSERVED_SUCCESS:complete':1754}
 with(out/'all-1826-independent-record-checks.jsonl').open('x')as f:
  for row in checks:f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
 scope=dict(source_model_only=True,model_not_reexecuted=True,Torch_not_executed=True,native_not_executed=True,
  actual_tensor_forward_layout_function_executed=False,actual_hia_iteration_phase_function_executed_in_original_model=True,
  output_layout_scope='1754 reference C-stride checks and actual HIA phase functions for every nonempty arithmetic word. No tensor allocation/descriptor implementation is qualified.',
  backward_layout_scope='All direct-gradient words compared. Direct-gradient metadata/layout and leaf/repeat accumulation are recorded reference fields but are not executed by this word model.',
  refusal_rng_scope='The original frozen checker compares all5056 model RNG bytes to initial state before accepting each refusal. The72 saved model rows contain only error/differences; this readback cannot reconstruct omitted model refusal-state bytes.',
  full_owner_or_saved_lifetime_qualification=False,allocator_or_native_oom_qualification=False,
  target_oracle_global_numeric_equivalence_claimed=False)
 result=dict(cases=1826,counts=dict(counts),independent_total_forward_plus_backward_words=215532,
  recorded_saved_noise_words=54693,generator_random64_draws=draws,complete_normal_cache_tail_bytes=40,
  corpus_coverage=dict(coverage),raw_input_word_classes=dict(classes),success_by_mode=dict(mode),
  all_reference_and_model_rows_consumed_exactly_once=True,oracle_eleven_checks=provenance['checks'],
  before_after_installed_members=[12567,12567],scope=scope)
 dump(out/'complete-record-readback.json',result);return result

def check_disassembly(out):
 folder=D/'rrelu-disassembly-v2'
 report=json.loads(read(folder/'report.json','33936ecaa9e82128ea31be5bda4a09b2b7e728294bdf9e2340a6d455c13bf0ce'))
 assembly=read(folder/'complete-rrelu-with-noise-out-cpu.asm',report['assembly_sha256'])
 symbols=read(folder/'full-symbol-table.txt');symbol=report['symbol'];assert symbol.encode()in symbols.splitlines()
 start,size,kind,_=symbol.split(' ',3);start=int(start,16);size=int(size,16)
 assert size==report['function_bytes']==3733 and kind=='T'
 binary=read(report['library_path'],report['library_sha256'],external=True)
 header=struct.unpack_from('<16sHHIQQQIHHHHHH',binary,0)
 assert header[0][:6]==b'\x7fELF\x02\x01'and header[2]==62
 phoff,phentsize,phnum=header[5],header[9],header[10]
 segments=[struct.unpack_from('<IIQQQQQQ',binary,phoff+i*phentsize)for i in range(phnum)]
 def at(address,count):
  selected=[r for r in segments if r[0]==1 and r[3]<=address and address+count<=r[3]+r[5]];assert len(selected)==1
  r=selected[0];offset=r[2]+address-r[3];return binary[offset:offset+count]
 raw=at(start,size);recorded={};mnemonics=Counter()
 for line in assembly.decode().splitlines():
  m=re.match(r'^\s*([0-9a-f]+):\s*((?:[0-9a-f]{2}(?:[ \t]+|$))+)(.*)$',line)
  if not m:continue
  address=int(m[1],16);code=bytes.fromhex(m[2])
  if not start<=address<start+size:continue
  for i,value in enumerate(code):
   assert address+i not in recorded and address+i<start+size;recorded[address+i]=value
  instruction=m[3].strip()
  if instruction:mnemonics[instruction.split()[0]]+=1
 assert set(recorded)==set(range(start,start+size)),(len(recorded),size)
 assert bytes(recorded[start+i]for i in range(size))==raw
 assert not any('fmadd'in n or 'fmsub'in n or 'fnm'in n for n in mnemonics)
 assert all(mnemonics[n]>0 for n in ('subsd','mulsd','addsd','cvtsd2ss','mulss'))
 assert at(0x123018f0,8)==struct.pack('<Q',(1023-53)<<52)
 instructions=[]
 for line in assembly.decode().splitlines():
  m=re.match(r'^\s*([0-9a-f]+):',line)
  if m and 0x1ce577e<=int(m[1],16)<=0x1ce57bb:instructions.append(line)
 assert any('mulsd'in line for line in instructions)and any('addsd'in line for line in instructions)
 dump(out/'complete-disassembly-review.json',dict(library_sha256=sha(binary),complete_symbol_machine_bytes=size,
  all_disassembled_machine_bytes_equal_pinned_library=True,machine_code_sha256=sha(raw),
  assembly_sha256=sha(assembly),full_symbol_table_sha256=sha(symbols),symbol=symbol,
  separate_binary64_subtract_multiply_add_in_f32_training_path=True,no_fma_in_complete_symbol=True,
  exact_uniform_unit_double_2_to_minus53_constant_verified_in_elf=True,
  all_mnemonic_counts=dict(mnemonics),f32_training_instructions=instructions,
  library_binary_not_in_source_archive=True,no_binary_execution_or_disassembly_rerun=True))

def check_terminal(out):
 wrapper=json.loads(read(TERMINAL));record=wrapper['rrelu_model_terminal']
 parse=lambda r:json.loads(next(x['text']for x in r['content']if x['type']=='text'))
 terminal=parse(record['authoritative_status']);logs=parse(record['complete_logs'])
 assert terminal['job_id']==logs['job_id']=='1a261a276fe-10ced-572f'
 assert terminal['state']=='succeeded'and terminal['exit_code']==0
 assert terminal['output_complete']and terminal['output_durable']and not terminal['timed_out']and not terminal['cancelled']
 for channel in ('stdout','stderr'):
  item=logs[channel];raw=bytes.fromhex(item['bytes_hex'])
  assert item['eof']and item['offset']==0 and item['next_offset']==item['size']==len(raw)
  assert raw==item['text'].encode()and terminal['log_bytes'][channel]['seen']==terminal['log_bytes'][channel]['stored']==len(raw)
  assert not terminal['log_truncated'][channel]
 assert logs['stderr']['size']==0 and logs['stdout']['size']==4897
 assert json.loads(logs['stdout']['text'].splitlines()[-1])==json.loads(read(M/'report.json'))
 dump(out/'authoritative-model-terminal-readback.json',dict(job_id=terminal['job_id'],state=terminal['state'],
  exit_code=terminal['exit_code'],stdout_bytes=4897,stderr_bytes=0,both_streams_complete=True,
  final_stdout_report_data_matches_saved_json=True,original_terminal_envelope_sha256=sha(read(TERMINAL))))
def main(args):
 assert sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not sys.flags.optimize and 'torch'not in sys.modules
 args.output.mkdir(parents=True,exist_ok=False)
 def deny(event,details):
  if event in {'subprocess.Popen','os.system','socket.__new__'}or event=='import'and str(details[0]).split('.')[0]in{'torch','numpy','ctypes','random'}:
   raise RuntimeError('Read-only RReLU audit refuses runtime execution: '+event)
 sys.addaudithook(deny)
 try:
  read(Path(__file__));universe,source=check_source(args.output);execution=check_interpreter(universe,args.output)
  records=check_records(execution,args.output);check_disassembly(args.output);check_terminal(args.output)
  before=dict(SEEN)
  for path,row in before.items():assert len(read(path,row['sha256'],external=row['external_binary_not_archived']))==row['bytes']
  assert SEEN==before
  dump(args.output/'complete-input-manifest.json',SEEN)
  transcript_sha=sha((args.output/'all-1826-independent-record-checks.jsonl').read_bytes())
  report=dict(status='PASS_INDEPENDENT_COMPLETE_FROZEN_RRELU_MODEL_EVIDENCE_READBACK_ONLY',
   source_sha256=source['source_sha256'],functions=1097,unchanged_parent_functions=1083,new_math_rng_functions=14,
   cases=1826,counts=records['counts'],full_record_transcript_sha256=transcript_sha,complete_inputs_unchanged=True,
   read_inputs=len(SEEN),complete_rng_inverse_functions=4,native_executed=False,Torch_executed=False,
   HIA_model_reexecuted=False,blockers_found=[],qualification_scope=records['scope'])
  dump(args.output/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(args.output/'failure.json',dict(status='FAIL_INDEPENDENT_RRELU_EVIDENCE_REVIEW',traceback=traceback.format_exc(),
   native_executed=False,Torch_executed=False,HIA_model_reexecuted=False));raise
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);main(p.parse_args())
