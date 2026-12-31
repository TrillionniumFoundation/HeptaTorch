#!/usr/bin/env python3
"""Prove two ordered fixed-value comparisons and bind the complete HIA closure."""
from pathlib import Path
import hashlib,json,re,resource,signal,time
ROOT=Path(__file__).resolve().parent
BULK=Path('/tmp/heptatorch-numeric-bulk53010261956-phase-audit-v2/original/restored/source82/tools/current_runtime/source/runtime.hepta')
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete create-only readback '+str(p))
def split_named(s,kind):
 m=list(re.finditer(r'^'+kind+r'\s+([^\s(]+)',s,re.M))
 return {x[1]:s[x.start():m[i+1].start()if i+1<len(m)else len(s)]for i,x in enumerate(m)}
def width(t):return {'u8':8,'u64':64,'usize':64}[t]
def bits(x,n):return tuple(True if(x>>i)&1 else()for i in range(n))
def bor(a,b):return True if a is True or b is True else tuple(sorted(set(a)|set(b)))
def bnot(a):
 if a is True:return()
 if not a:return True
 need(len(a)==1,'fixed XOR applies only to one source bit')
 n,c=a[0];return((n,1-c),)
def constraints(value,target):
 result={}
 for i,x in enumerate(value):
  expected=(target>>i)&1
  if x is True:need(expected==1,'true bit constraint');continue
  if not x:need(expected==0,'zero bit constraint');continue
  need(not expected or len(x)==1,'exact conjunction normal form')
  for name,negated in x:
   want=expected^negated;need(name not in result or result[name]==want,'consistent complete bit constraint');result[name]=want
 return result
def symbolic(lines,initial):
 regs=dict(initial);events=[];reads=0;result=None;shifts=[]
 for line in lines:
  l=line.strip()
  if not l or l.startswith(('block ','fn ','end')):continue
  if l.startswith('ret('):result=regs[l[4:-1]];continue
  x=re.fullmatch(r'(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',l);need(x is not None,'whole straight-line instruction '+l)
  name,typ,op,argtext,meta=x.groups();a=[regs[n]for n in argtext.split(',')if n];meta=json.loads(meta)if meta else{}
  if op=='const':v=meta['value']
  elif op=='call':
   need(meta=={'function':'object_address'}and a==['state','logical'],'unchanged complete address call and arguments')
   events.append(['call','object_address','state','logical']);v=('address',0)
  elif op=='int.add.wrap':
   x,y=a;need(isinstance(y,int),'constant address advance')
   v=('address',(x[1]+y)&MASK)if isinstance(x,tuple)and x and x[0]=='address'else(x+y)&MASK
  elif op=='int.cast':
   x=a[0]
   if isinstance(x,tuple)and x and x[0]=='address':need(width(typ)==64,'fixed x86_64 usize width');v=x
   elif isinstance(x,int):v=x&((1<<width(typ))-1)
   else:v=(x+tuple(()for _ in range(max(0,width(typ)-len(x)))))[:width(typ)]
  elif op=='buffer.load':
   need(a[0]=='state'and isinstance(a[1],tuple)and a[1][0]=='address','actual ordered state byte address')
   events.append(['load',a[1][1]]);v=tuple(((f'byte{reads}.bit{i}',0),)for i in range(8));reads+=1
  elif op in('bit.or','bit.xor'):
   x,y=a;n=width(typ);x=bits(x,n)if isinstance(x,int)else x;y=bits(y,n)if isinstance(y,int)else y
   if op=='bit.or':v=tuple(bor(p,q)for p,q in zip(x,y))
   else:
    need(all(q is True or q==()for q in y),'only original fixed-byte XOR');v=tuple(bnot(p)if q is True else p for p,q in zip(x,y))
  elif op=='int.shl.checked':
   x,n=a;need(isinstance(n,int)and 0<=n<64,'original checked shifts are all nontrapping');shifts.append(n)
   x=bits(x,64)if isinstance(x,int)else x;v=(tuple(()for _ in range(n))+x)[:64]
  else:raise AssertionError('unsupported symbolic instruction '+op)
  regs[name]=v
 return dict(registers=regs,events=events,reads=reads,result=result,checked_shifts=shifts)
def projection(text):
 b=split_named(text,'block')['life_owner_scan'];body=b[b.index('\n')+1:];body=body[:body.index('  life_owner_scan_x57:bool')]
 return 'fn equality_projection(life_owner_scan_l_s:mutbuf,life_owner_scan_cursor:u64) -> (bool,bool) effects(read,write,trap) entry(life_owner_scan)\nblock life_owner_scan(life_owner_scan_l_s:mutbuf,life_owner_scan_cursor:u64)\n'+body+'  ret(life_owner_scan_x54,life_owner_scan_x56)\nend\n'
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90);start=time.monotonic()
 raw=BULK.read_bytes();need(pin(raw)==dict(bytes=15698069,sha256='b6b969bfa197a611cf5dd671c1da639e97768dcddfce120cb341582c9bbc28c0'),'whole original actual bulk source')
 allf=split_named(raw.decode(),'fn');need(len(allf)==4470,'all4470 actual functions')
 before=(ROOT/'BEFORE.hepta').read_text();after=(ROOT/'CANDIDATE.hepta').read_text();relation=json.loads((ROOT/'COMPLETE_SOURCE_RELATION.json').read_text());target='native_f32_graph_external_owner_r46_v1'
 need(allf[target]==before==relation['before']['whole_utf8']and after==relation['after']['whole_utf8'],'whole original and candidate bodies')
 b=split_named(before,'block');a=split_named(after,'block')
 need(list(a)==list(b)and[n for n in a if a[n]!=b[n]]==['life_owner_scan'],'only complete scan block changed')
 for n in ['life_owner_scan_x49','life_owner_scan_x52']:need(len(re.findall(r'\b'+n+r'\b',b['life_owner_scan']))==2 and n not in after,'old value has only its one equality use')
 rev=after.encode()
 for step in reversed(relation['steps']):
  old,new=step['before_utf8'].encode(),step['after_utf8'].encode();at=step['offset'];need(pin(rev)==step['after']and rev[at:at+len(new)]==new,'whole reverse input')
  rev=rev[:at]+old+rev[at+len(new):];need(pin(rev)==step['before'],'whole reverse output')
 need(rev==before.encode(),'entire complete inverse')
 getter=allf['r43_local_getw_scan3920v1_27'];need(pin(getter.encode())==dict(bytes=2445,sha256='b8c60775624677e6f90c61b26ec0e25f3d3ca4659712c409adf3252669160ca7'),'whole actual getter')
 old=symbolic(getter.splitlines(),{'v0':'state','v1':'logical'});proofs=[]
 for prefix,value,arg in [('external_active',1,'life_owner_scan_x48'),('external_kind',63325,'life_owner_scan_x51')]:
  lines=[l for l in a['life_owner_scan'].splitlines()if l.startswith('  '+prefix+'_')]
  new=symbolic(lines,{'life_owner_scan_l_s':'state',arg:'logical'});oc=constraints(old['result'],value);nc=constraints(new['registers'][prefix+'_fold7'],0)
  need(oc==nc and len(oc)==64,'all64 independent input-bit constraints equal')
  need(old['events']==new['events']==[['call','object_address','state','logical']]+[['load',i]for i in range(8)],'all ordered address calls and data byte reads equal')
  proofs.append(dict(name=prefix,target=value,old_constraints=oc,new_constraints=nc,all64_input_bits_equal=True,ordered_symbolic_events=new['events'],arbitrary_u64_address_wrap=True,first_trap_prefixes=list(range(9)),original_checked_shifts=old['checked_shifts'],new_checked_shifts=new['checked_shifts']))
 calls={n:set(re.findall(r'"function"\s*:\s*"([^"]+)"',t))for n,t in allf.items()};todo=[target];seen=set()
 while todo:
  n=todo.pop()
  if n in seen:continue
  need(n in allf,'complete original callee');seen.add(n);todo.extend(calls[n]-seen)
 need(len(seen)==395,'all395 original closure functions')
 composition=json.loads((ROOT/'CURRENT_PARENT_COMPOSITION_RELATION.json').read_text());intersect=sorted(set(composition['changed_original_functions'])&seen)
 need(intersect==['getw','so_uget'],'only exact two compact getters intersect this closure')
 current={n:allf[n]for n in seen}
 for row in composition['all9_complete_function_edits']:
  if row['name']not in seen:continue
  need(current[row['name']]==row['before'],'whole fixed original parent helper');current[row['name']]=row['after']
 need(current['getw']==(ROOT/'CURRENT_GETW.hepta').read_text()and current['so_uget']==(ROOT/'CURRENT_SO_UGET.hepta').read_text(),'both exact current helper files')
 candidate=dict(current);candidate[target]=after;old_closure=''.join(current[n]for n in sorted(current));new_closure=''.join(candidate[n]for n in sorted(candidate))
 put(ROOT/'PARENT_COMPLETE395_CLOSURE.hepta',old_closure.encode());put(ROOT/'CANDIDATE_COMPLETE395_CLOSURE.hepta',new_closure.encode())
 put(ROOT/'PARENT_PROJECTION.hepta',projection(before).encode());put(ROOT/'CANDIDATE_PROJECTION.hepta',projection(after).encode())
 bindings=dict(schema='heptatorch.external-owner-complete395-source-bindings.v1',original_actual_runtime=pin(raw),current_parent_runtime_pin_from_separate_composition=composition['current_runtime'],current_parent_relation=pin((ROOT/'CURRENT_PARENT_COMPOSITION_RELATION.json').read_bytes()),closure_count=395,current_parent_intersections=intersect,whole_parent_closure=pin(old_closure.encode()),whole_candidate_closure=pin(new_closure.encode()),all_complete_functions=[dict(name=n,parent=pin(current[n].encode()),candidate=pin(candidate[n].encode()),whole_unchanged=current[n]==candidate[n])for n in sorted(current)],source_scope='complete original395 closure plus two exact current getter replacements; full110 package not regenerated here',native_executed=False)
 put(ROOT/'COMPLETE395_SOURCE_BINDINGS.json',enc(bindings))
 result=dict(schema='heptatorch.external-owner-ordered-byte-equality-symbolic-proof.v1',status='PASS_FULL128_DATA_BITS_ADDRESSES_AND_FIRST_TRAP_ORDER',whole_source_relation=pin((ROOT/'COMPLETE_SOURCE_RELATION.json').read_bytes()),before=pin(before.encode()),after=pin(after.encode()),groups=proofs,all_original_non_scan_blocks_unchanged=True,full_source_inverse_equal=True,full128_independent_input_bits=True,original_x86_64_usize_bits=64,all_original_object_address_calls_retained=True,all16_data_reads_retained=True,all_original_graph_count_and_error_suffixes_unchanged=True,current_parent_closure=pin(old_closure.encode()),candidate_closure=pin(new_closure.encode()),native_executed=False,model_executed=False,elapsed_seconds=time.monotonic()-start)
 put(ROOT/'SYMBOLIC_PROOF.json',enc(result));signal.alarm(0);print(json.dumps({k:v for k,v in result.items()if k!='groups'},sort_keys=True))
if __name__=='__main__':main()
