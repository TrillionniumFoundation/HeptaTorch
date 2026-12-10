#!/usr/bin/env python3
"""Execute original integer HIA interpreter against every frozen RReLU observation."""
import argparse,ast,base64,hashlib,json,re,stat,struct,time,traceback
from collections import Counter
from pathlib import Path
BASE=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
DRAFT=BASE/'rrelu-native-draft-v1'
PARENT=BASE/'integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta'
PARENT_SHA='c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214'
INTERPRETER=BASE/'nan-to-num-source-model-recovered-v2/phase_model.py'
INTERPRETER_SHA='6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9'
PRIMITIVES={'getw','get4','putw','put4'}
ROOTS=['native_rrelu_parameters','native_rrelu_forward_pair','native_rrelu_backward_word','native_parameterized_leaky_phase']
SEEN={}


def sha(raw):return hashlib.sha256(raw).hexdigest()


def read(path,digest=None):
 p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p
 raw=p.read_bytes();t=p.lstat();identity=lambda v:(v.st_dev,v.st_ino,v.st_size,v.st_mtime_ns,v.st_ctime_ns)
 assert identity(s)==identity(t)and(digest is None or sha(raw)==digest),str(p)
 item=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
 assert str(p)not in SEEN or SEEN[str(p)]==item
 SEEN[str(p)]=item;return raw


def save(path,value):
 with path.open('x')as f:f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')


def bodies(raw):return {m[1]:m[0]for m in re.finditer(r'^fn (\w+)\(.*?^end\n',raw.decode(),re.M|re.S)}


def make_interpreter(all_bodies,out):
 selected={}
 def include(name):
  if name in PRIMITIVES or name in selected:return
  body=all_bodies[name];selected[name]=body
  for name in re.findall(r'"function":"(\w+)"',body):include(name)
 for name in ROOTS:include(name)
 calls={n:set(re.findall(r'"function":"(\w+)"',b))for n,b in selected.items()};pure=set(selected)
 while True:
  old=pure.copy();pure={n for n in pure if calls[n]<=pure}
  if old==pure:break
 functions={}
 for name,body in selected.items():
  blocks={}
  for m in re.finditer(r'^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)',body,re.M|re.S):
   blocks[m[1]]=([x.split(':')[0]for x in m[2].split(',')]if m[2]else[],[x.strip()for x in m[3].splitlines()if x.strip()])
  functions[name]=(re.search(r'entry\((\w+)\)',body)[1],blocks)
 raw=read(INTERPRETER,INTERPRETER_SHA);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='run')
 namespace=dict(re=re,json=json,MASK=(1<<64)-1,FUNCTIONS=functions)
 exec(compile(ast.Module(body=[node],type_ignores=[]),'frozen-phase-model.py:run','exec'),namespace)
 original=namespace['run'];cache={};executed=Counter();hits=Counter();primitive_calls=Counter()
 def run(name,values,memory):
  values=tuple(values)
  if name in PRIMITIVES:
   primitive_calls[name]+=1;width=4 if name.endswith('4')else 8;offset=values[1]
   assert values[0]==0 and 0<=offset<=len(memory)-width
   if name.startswith('get'):return int.from_bytes(memory[offset:offset+width],'little')
   value=values[2]&((1<<(width*8))-1);memory[offset:offset+width]=value.to_bytes(width,'little');return values[2]
  assert name in functions
  key=(name,values)
  if name in pure and key in cache:hits[name]+=1;return cache[key]
  executed[name]+=1;value=original(name,values,memory)
  if name in pure:
   if len(cache)>=100000:cache.clear()
   cache[key]=value
  return value
 namespace['run']=run
 save(out/'interpreter-admission.json',dict(original_run_ast_unchanged=True,original_interpreter_sha256=INTERPRETER_SHA,
  run_source_sha256=sha(ast.get_source_segment(raw.decode(),node).encode()),
  complete_bodies={n:dict(sha256=sha(b.encode()),body=b)for n,b in sorted(selected.items())},
  calls={n:sorted(v)for n,v in calls.items()},pure_memoization_functions=sorted(pure),
  memory_primitives=sorted(PRIMITIVES),no_host_float_or_rng_replacements=True))
 return run,executed,hits,primitive_calls


def strides(shape):
 answer=[0]*len(shape);n=1
 for axis in reversed(range(len(shape))):answer[axis]=n;n*=max(1,shape[axis])
 return answer


def memory(spec,state):
 raw=bytearray(131072);raw[65536:70592]=state
 def put(offset,value):struct.pack_into('<Q',raw,offset,value)
 shape=spec['shape'];put(4096,len(shape));count=1
 for n in shape:count*=n
 put(4104,count)
 for i in range(4):
  put(4192+i*8,shape[i]if i<len(shape)else 1)
  for address,items in [(8192,spec['strides']),(16384,strides(shape)),(24576,spec['seed_strides'])]:
   put(address+i*8,items[i]if i<len(items)else 1)
 return raw


def main(args):
 out=args.output;out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 try:
  parent=read(PARENT,PARENT_SHA);old=bodies(parent);assert len(old)==1083
  element=read(DRAFT/'math-source-v1/element.hepta','7b3a67c23b98ce1a493001135f9240e0368945bf5dc3fcd6b3241d414a9b0209')
  rng=read(DRAFT/'math-source-v1/rng.hepta','c49f9432bf44fbeb501c284364f48a992080cbdae7c5e7b22062c2c68206b75b')
  added=bodies(rng+element);assert len(added)==14 and not set(added)&set(old)
  complete=parent+rng+element;combined=bodies(complete)
  assert len(combined)==1097 and all(combined[n]==v for n,v in old.items())
  (out/'model-aggregate.hepta').write_bytes(complete)
  original_rng=read(DRAFT/'rng03.hepta','7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865')
  universe=dict(old,**added);universe['rng_unit64']=bodies(original_rng)['rng_unit64']
  run,executed,hits,primitives=make_interpreter(universe,out)
  reference=DRAFT/'reference-execution-v1'
  expected=json.loads(read(reference/'observations.json','a36e47ff711a7c0d0cef860279cdb8b2dcb3575736e0aa1272593e8e090cd1f4'))
  cases=json.loads(read(reference/'cases.json','0951cc242faf390423f3f8d00e98b3dcb8774d27b088fd2191017cff990a52aa'))
  assert len(expected)==len(cases)==1826
  read(reference/'report.json');read(DRAFT/'derive_math_rng.py');read(DRAFT/'math-source-v1/derivation.json');read(Path(__file__))
  for name in ['reference_cases.py','observe_reference.py','reference-input-contract.json']:read(DRAFT/name)
  counts=Counter();failures=[]
  with(out/'complete-model-comparisons.jsonl').open('x')as transcript:
   for index,(row,spec)in enumerate(zip(expected,cases)):
    assert row['specification']==spec
    initial=base64.b64decode(row['rng_before']['base64']);assert len(initial)==5056
    mem=memory(spec,initial);params=run('native_rrelu_parameters',(0,spec['lower_word'],spec['upper_word'],int(spec['training'])),mem)
    error=int.from_bytes(mem[:8],'little');actual=dict(case=index,error=error);diff=[]
    if row['status']=='OBSERVED_REFERENCE_REFUSAL':
     counts['reference_refusals']+=1
     if error!=1:diff.append('parameter_refusal')
     if bytes(mem[65536:70592])!=initial:diff.append('rng_changed_on_refusal')
    else:
     counts['successful_cases']+=1
     if error:diff.append('unexpected_parameter_refusal')
     forward=[];noise=[];backward=[]
     for i,(word,gradient)in enumerate(zip(row['input']['words'],row['seed']['words'])):
      phase=run('native_parameterized_leaky_phase',(0,4096,i,8192,16384),mem)
      pair=run('native_rrelu_forward_pair',(0,65536,word,params,int(spec['training']),phase),mem)
      forward.append(pair&0xffffffff);noise.append(pair>>32)
      bp=run('native_parameterized_leaky_phase',(0,4096,i,8192,24576),mem)
      backward.append(run('native_rrelu_backward_word',(word,noise[-1],gradient,params,int(spec['training']),bp),mem))
     actual.update(forward=forward,noise=noise,backward=backward)
     for key,observed in [('forward',row['output']['words']),('backward',row['direct_gradient']['words'])]:
      assert len(actual[key])==len(observed)
      counts[key+'_words']+=len(observed);bad=sum(x!=y for x,y in zip(actual[key],observed));counts[key+'_mismatches']+=bad
      if bad:diff.append(key)
     if spec['training']:
      observed=row['saved_noise']['words'];counts['noise_words']+=len(observed)
      bad=sum(x!=y for x,y in zip(noise,observed));counts['noise_mismatches']+=bad
      if bad:diff.append('saved_noise')
     if row['output']['metadata']['strides']!=strides(spec['shape']):diff.append('forward_layout')
     counts['forward_layouts']+=1
     after=base64.b64decode(row['rng_after_forward']['base64'])
     if bytes(mem[65536:70592])!=after:diff.append('complete_rng_state')
     counts['complete_rng_states']+=1;counts['rng_state_bytes']+=5056
     assert initial[5016:]==after[5016:] and row['rng_after_all_backwards']==row['rng_after_forward']
     actual['rng_state_base64']=base64.b64encode(mem[65536:70592]).decode()
    if diff:failures.append(dict(case=index,kinds=diff))
    actual['differences']=diff;transcript.write(json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n')
    if(index+1)%128==0:print(json.dumps(dict(completed=index+1,failures=len(failures),counts=dict(counts))),flush=True)
  for path,item in list(SEEN.items()):assert len(read(path,item['sha256']))==item['bytes']
  save(out/'complete-input-manifest.json',SEEN)
  save(out/'interpreter-execution.json',dict(executed=dict(executed),memoization_hits=dict(hits),memory_primitive_calls=dict(primitives)))
  report=dict(status='PASS_COMPLETE_RRELU_INTEGER_HIA_MODEL_ONLY'if not failures else'FAIL_COMPLETE_RRELU_INTEGER_HIA_MODEL',
   cases=1826,counts=dict(counts),failures=failures,functions=1097,new_functions=14,unchanged_parent_functions=1083,
   source_sha256=sha(complete),seconds=time.monotonic()-start,native_executed=False,Torch_executed=False,
   no_host_rng_float_or_libm_replacements=True,all_complete_inputs_unchanged=True,numeric_source_model_does_not_qualify_native_execution=True)
  save(out/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
  if failures:raise SystemExit(1)
 except BaseException:
  if not(out/'report.json').exists():save(out/'failure.json',dict(status='FAIL_RRELU_MODEL_EXECUTION',traceback=traceback.format_exc()))
  raise


if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);main(parser.parse_args())
