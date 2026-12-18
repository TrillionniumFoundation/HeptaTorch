"""Independent literal/CFG review of the fixed 60029 inline source relation.

This reads HIA text. It neither interprets HIA nor invokes a compiler/native tool.
The five folded choices are justified under the explicit immutable opcode=60029
contract. All other branch edges and every reachable original instruction remain.
"""
import hashlib,json,re,sys
from pathlib import Path

UNIT=Path('/tmp/heptatorch-root-unit22-budget-review-v1/hiafactory3485entry_22.hepta')
CANDIDATE=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/preparation-v1/command.hepta')
PRODUCER=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/repository/tools/current_runtime/f64_factory3485_noalias_v1/specialize.py')
OUT=Path(__file__).resolve().parent/'noalias-review-v1'
PINS={UNIT:'84a0c9209f424e0900008059e7c5a88a4bc1dedbc4ca4d35498d07333996baa9',CANDIDATE:'a48e9a53fdab92aaf6bc82fcb957cc3907b156e67e416cb5606a44cff0153d4e',PRODUCER:'e7c156d9bc3ae81af1d12782e5723173e4b488c5921f28aae4bcfb630d2f27cc'}
N=r'[A-Za-z_][A-Za-z_0-9]*'
HEAD=re.compile(r'^fn ('+N+r')\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(('+N+r')\)\n')
BLOCK=re.compile(r'^block ('+N+r')\(([^\n]*)\)\n',re.M)
EDGE=re.compile(r'('+N+r')\(([^)]*)\)')
HELPERS=[('f64factory60029_typed_command','ff_typed_',{'b0':1}),('f64factory60029_scalar_typed_command','ff_scalar_',{'b0':1}),('f64factory60029_command','ff_body_',{'b0':1,'b13':1,'b20':0})]
def need(value,message):
 if not value:raise ValueError(message)
def identity(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def function(text,name):
 start=re.search(r'^fn '+re.escape(name)+r'\(',text,re.M)
 need(start is not None,'original function exists')
 end=text.index('\nend\n',start.start())+len('\nend\n')
 return text[start.start():end]
def parse(text):
 h=HEAD.match(text);need(h is not None and text.endswith('end\n'),'whole function syntax')
 bs=list(BLOCK.finditer(text));need(bs and bs[0].start()==h.end(),'whole block start')
 result={}
 for i,b in enumerate(bs):
  end=bs[i+1].start() if i+1<len(bs) else len(text)-len('end\n')
  need(b[1] not in result,'unique blocks')
  result[b[1]]={'params':b[2].split(',') if b[2] else [],'lines':text[b.end():end].splitlines(keepends=True),'text':text[b.start():end]}
 need(result[h[5]]['params']==(h[2].split(',') if h[2] else []),'entry header names and types')
 return h,result
def edges(line):return [(m[1],m[2].split(',') if m[2] else []) for m in EDGE.finditer(line)]
def reachable(blocks,entry,folds):
 seen=set();todo=[entry]
 while todo:
  name=todo.pop()
  if name in seen:continue
  need(name in blocks,'whole reachable source block');seen.add(name)
  line=blocks[name]['lines'][-1]
  if line.startswith('  ret('):continue
  es=edges(line)
  if line.startswith('  branch '):
   need(len(es)==2,'full original branch')
   if name in folds:es=[es[folds[name]]]
  else:need(line.startswith('  jump ') and len(es)==1,'full original jump')
  todo.extend(x[0] for x in es)
 return seen
def verify(unit,candidate):
 original=function(unit,'command');oh,ob=parse(original);nh,nb=parse(candidate)
 need(original[:oh.end()]==candidate[:nh.end()],'whole public signature')
 need(nb['start']['text']==ob['start']['text'] and nb['previous']['text']==ob['previous']['text'],'whole original selector and ordinary dispatcher')
 need(nb['factory']['text']=='block factory(fr:readbuf,fo:mutbuf,fs:mutbuf,frec:u64,fat:u64,ffloor:u64)\n  jump ff_typed_b0(fr,fo,fs,frec,fat,ffloor)\n','exact alias-free first jump')
 expected_order=['start','factory'];results=[];calls=[]
 for index,(name,prefix,folds) in enumerate(HELPERS):
  source=function(unit,name);head,blocks=parse(source);live=reachable(blocks,head[5],folds)
  need(set(folds)<=live,'all five fixed decisions actually occur')
  original_names=set(blocks)
  for b in blocks.values():
   original_names.update(p.split(':')[0] for p in b['params'])
   original_names.update(re.findall(r'^  ('+N+r'):',b['text'],re.M))
  def unprefix(text):
   def one(m):
    token=m[0]
    if token.startswith(prefix):
     old=token[len(prefix):];need(old in original_names,'declared renamed token');return old
    return token
   return re.sub(N,one,text)
  count=0;tail_count=0;fold_records=[]
  for bname,b in blocks.items():
   if bname not in live:continue
   current=prefix+bname;expected_order.append(current);need(current in nb,'every original reachable block retained')
   original_params=b['params'];need(len(original_params)>3 and original_params[3].endswith(':mutbuf'),'scratch declaration')
   scratch=original_params[3].split(':')[0]
   expected_params=original_params[:3]+original_params[4:]
   got=unprefix(nb[current]['text']);_,one=parse('fn dummy('+','.join(expected_params)+') -> (u64) effects(read,write,trap) entry('+bname+')\n'+got+'end\n')
   need(one[bname]['params']==expected_params,'only fourth scratch parameter removed')
   oi=b['lines'][:-1];ot=b['lines'][-1];gi=one[bname]['lines'][:-1];gt=one[bname]['lines'][-1]
   is_tail=index<2 and oi and ('{"function":"'+HELPERS[index+1][0]+'"}') in oi[-1]
   if is_tail:
    m=re.fullmatch(r'  ('+N+r'):u64 = call\(([^)]*)\) \{"function":"'+HELPERS[index+1][0]+r'"\}\n',oi[-1]);need(m is not None,'whole original cross-helper call')
    args=m[2].split(',');need(len(args)==7 and args[3]==scratch and ot=='  ret('+m[1]+')\n','whole original tail return')
    expected='  jump '+HELPERS[index+1][1]+'b0('+','.join(args[:3]+args[4:])+')\n'
    need(gt==expected,'tail call erased only into same ordered six arguments');oi=oi[:-1];tail_count+=1
   elif ot.startswith('  ret('):need(gt==ot,'original final return')
   else:
    es=edges(ot);new=[]
    for target,args in es:
     need(len(args)==len(blocks[target]['params']) and args[3]==scratch,'every scratch edge exact forwarding')
     new.append(target+'('+','.join(args[:3]+args[4:])+')')
    if bname in folds:
     need(ot.startswith('  branch '),'fold is an actual original branch')
     wanted='  jump '+new[folds[bname]]+'\n';fold_records.append({'block':bname,'chosen_edge':folds[bname],'original':ot,'derived':wanted})
    elif ot.startswith('  branch '):wanted='  branch '+ot.split()[1]+' '+' '.join(new)+'\n'
    else:wanted='  jump '+new[0]+'\n'
    need(gt==wanted,'all original dynamic branch and edge arguments retained')
   need(gi==oi,'every original reachable instruction retained byte-for-byte after inverse rename')
   for line in oi:
    m=re.search(r' = '+N+r'(?:\.'+N+r')*\(([^)]*)\)',line)
    need(m is not None and scratch not in (m[1].split(',') if m[1] else []),'no retained instruction consumes scratch')
    if ' = call(' in line:calls.append({'helper':name,'block':bname,'instruction':line})
   count+=len(oi)
  need(tail_count==(1 if index<2 else 0),'all two original tail calls')
  results.append({'helper':name,'original':identity(source.encode()),'all_source_blocks':len(blocks),'reachable_blocks':len(live),'retained_instructions':count,'folds':fold_records,'tail_calls_replaced':tail_count})
 expected_order.append('previous');need(list(nb)==expected_order,'complete derived block order; no dropped or extra block')
 return {'helpers':results,'retained_calls':calls,'new_command':identity(candidate.encode()),'original_command':identity(original.encode()),'derived_blocks':len(nb)}
def main():
 before={str(p):p.read_bytes() for p in PINS}
 for p,want in PINS.items():need(identity(before[str(p)])['sha256']==want,'fixed complete input '+str(p))
 unit=before[str(UNIT)].decode();candidate=before[str(CANDIDATE)].decode();result=verify(unit,candidate)
 mutants={
  'remove_repeated_opcode_read':candidate.replace('  ff_typed_v7:u64 = call(ff_typed_v0,ff_typed_v4) {"function":"getr"}\n','',1),
  'change_from_wire_field_order':candidate.replace('call(ff_body_v399,ff_body_v401,ff_body_v407,ff_body_v408,ff_body_v405)','call(ff_body_v399,ff_body_v401,ff_body_v408,ff_body_v407,ff_body_v405)',1),
  'change_response_address':candidate.replace('call(ff_body_v1649,ff_body_v1653,ff_body_v1655)','call(ff_body_v1649,ff_body_v1655,ff_body_v1653)',1),
  'reverse_fixed_factory_selector':candidate.replace('  jump ff_body_b22(ff_body_v367,ff_body_v368,ff_body_v369,ff_body_v372,ff_body_v373,ff_body_v374,ff_body_v375,ff_body_v376,ff_body_v380,ff_body_v381)\n','  jump ff_body_b23(ff_body_v367,ff_body_v368,ff_body_v369,ff_body_v372,ff_body_v373,ff_body_v374,ff_body_v375,ff_body_v376,ff_body_v380,ff_body_v381)\n',1),
 }
 rejected=[]
 for name,text in mutants.items():
  need(text!=candidate,'semantic mutation changes bytes')
  try:verify(unit,text)
  except ValueError as e:rejected.append({'name':name,'error':str(e),'candidate':identity(text.encode())})
  else:raise ValueError('semantic mutant accepted '+name)
 for p in PINS:need(p.read_bytes()==before[str(p)],'whole actual source input unchanged')
 result.update(schema='heptatorch.independent60029.inline-source-review.v1',status='PASS_FIXED_SOURCE_LITERAL_AND_CFG_RELATION',fixed_inputs=[{'path':str(p),**identity(before[str(p)])} for p in PINS],five_fold_assumption='immutable input_read and record carry opcode60029 under legal distinct borrowed input/output/state roots',fixed_choices={'typed_b0':'60029 not in [99,102]','scalar_b0':'60029 != 96','body_b0':'60029 in [60029,60029]','body_b13':'60029 != 101 and !=102','body_b20':'60029 ==60029'},semantic_mutants=rejected,source_inputs_unchanged=True,source_only=True,HIA_interpreted=False,compiler_executed=False,native_executed=False,Torch_executed=False,native_equivalence_of_rejected_parent_claimed=False,original35_qualified=False)
 OUT.mkdir();(OUT/'report.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');(OUT/'executed.py').write_bytes(Path(__file__).read_bytes())
 print(json.dumps({'status':result['status'],'derived_blocks':result['derived_blocks'],'semantic_refusals':len(rejected),'retained_instructions':sum(x['retained_instructions'] for x in result['helpers']),'retained_calls':len(result['retained_calls'])},sort_keys=True))
if __name__=='__main__':main()
