#!/usr/bin/env python3
"""Run unchanged original HIA VM against exact complete candidate source."""
from pathlib import Path
import base64,collections,gzip,hashlib,json,lzma,os,re,resource,signal,struct,time,traceback,zipfile,zlib
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'model-v1'
ORIGINAL_INPUTS=ROOT/'original_inputs'
MASK=(1<<64)-1
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole create-only model output')
def w(b,p,v):struct.pack_into('<Q',b,p,v&MASK)
def r(b,p):return struct.unpack_from('<Q',b,p)[0]
def physical(b,p):return(139408+552*r(b,139280)+(p&((1<<63)-1)))&MASK if p>=1<<63 else p
def dp(b,n):return(r(b,4096+8*(n>>8))+672*(n&255))&MASK
def projection(text):
 m=re.search(r'^block life_owner_scan\([^\n]*\)\n([\s\S]*?)^block life_owner_lease\(',text,re.M);need(m is not None,'whole actual changed block projection')
 body=m[1];body=body[:body.index('  query96_scan_next_index:u64')]
 return 'fn equality_projection(life_owner_scan_l_s:mutbuf,life_owner_scan_cursor:u64) -> (bool) effects(read,write,trap) entry(life_owner_scan)\nblock life_owner_scan(life_owner_scan_l_s:mutbuf,life_owner_scan_cursor:u64)\n'+body+'  ret(life_owner_scan_x57)\nend\n'
def alarm(a,b):raise TimeoutError('original90second complete model wall bound')
def main():
 need(not OUT.exists(),'fresh independent model destination');OUT.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19);signal.signal(signal.SIGALRM,alarm);signal.alarm(90);start=time.monotonic()
 report=dict(schema='heptatorch.external-owner-fused-mismatch-actual-complete-model.v1',status='RUNNING',native_executed=False,full_worker_rerun=False,CPU_seconds=60,wall_seconds=90,address_space_bytes=1<<30,original_VM_per_case_instruction_bound=12000000)
 try:
  vmraw=(ROOT/'ORIGINAL_VM_AND_MODEL.py').read_bytes();need(pin(vmraw)==dict(bytes=21927,sha256='4eb0d3d5787448a43e1c145d9db0453002819cff99c1bcd147a7e59d2b2d1031'),'whole unchanged original VM and parser')
  V={'__name__':'frozen_original_hia_VM','__file__':str(ROOT/'ORIGINAL_VM_AND_MODEL.py')};exec(compile(vmraw,V['__file__'],'exec'),V)
  oldraw=(ROOT/'PARENT_COMPLETE395_CLOSURE.hepta').read_bytes();newraw=(ROOT/'CANDIDATE_COMPLETE395_CLOSURE.hepta').read_bytes()
  need(pin(oldraw)==dict(bytes=1857865,sha256='494d2320850b36d2a4560174df6550638e1525274c6263b4a6f2b7aa43410750')and pin(newraw)==dict(bytes=1862095,sha256='942b14c44a1636f51f29bd8463d563a85908b657d14af9137388f671fc5323dd'),'both whole395 closure identities')
  f=V['parse'](oldraw.decode());g=V['parse'](newraw.decode());need(len(f)==len(g)==395 and sorted(n for n in f if f[n]!=g[n])==['native_f32_graph_external_owner_r46_v1'],'all395 functions and only one changed body')
  oldp=(ROOT/'PARENT_PROJECTION.hepta').read_bytes();newp=(ROOT/'CANDIDATE_PROJECTION.hepta').read_bytes()
  need(oldp.decode()==projection((ROOT/'BEFORE.hepta').read_text())and newp.decode()==projection((ROOT/'CANDIDATE.hepta').read_text()),'whole projections exactly retain complete two comparison instruction groups')
  f.update(V['parse'](oldp.decode()));g.update(V['parse'](newp.decode()))
  middle_raw=(ROOT/'INTERMEDIATE_COMPLETE395_CLOSURE.hepta').read_bytes();need(pin(middle_raw)==dict(bytes=1862449,sha256='9fd096fe238f28ae6b879678c24fd141b5fb54a4c7a61c6fe72c30e89816f7af'),'whole immediate byte-comparison predecessor')
  middle_functions=V['parse'](middle_raw.decode());need(len(middle_functions)==395 and sorted(n for n in middle_functions if middle_functions[n]!=g[n])==['native_f32_graph_external_owner_r46_v1'],'only fused target changes against immediate395 predecessor')
  middle_function=(ROOT/'INTERMEDIATE.hepta').read_text();need(pin(middle_function.encode())==dict(bytes=18334,sha256='6263999d0df973a273c397e07d836f139eb514b821144f76840915b74095b6cd'),'whole immediate predecessor function')
  middle_functions.update(V['parse'](projection(middle_function)))
  inputs={};statistics=collections.Counter();case_pins=[];highwater=[];kept={};cases_file=(OUT/'CASES.jsonl').open('xb')
  def container(raw):
   sha=hashlib.sha256(raw).hexdigest()
   if sha not in inputs:
    packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,'complete input/output payload inverse')
    row=dict(raw=pin(raw),zlib=pin(packed),data_base64=base64.b64encode(packed).decode());b=enc(row);put(OUT/'payloads'/(sha+'.json'),b);inputs[sha]=dict(raw=row['raw'],payload=pin(b),path='payloads/'+sha+'.json')
   return pin(raw)
  def execute(funcs,name,raw,arg):
   b=bytearray(raw);vm=V['VM'](funcs)
   try:outcome=dict(return_value=vm.run(name,[b,arg]),first_trap=None)
   except V['Trap']as e:outcome=dict(return_value=None,first_trap=e.data)
   return dict(outcome=outcome,events=vm.events,calls=dict(vm.calls),instructions=vm.steps),bytes(b)
  def compare(name,raw,arg,other=None):
   x,a=execute(f,name,raw,arg);y,b=execute(g if other is None else other,name,raw,arg)
   need(x['outcome']==y['outcome'],'complete outcome and first trap equal')
   need(a==b,'every complete output Owner byte equal')
   need(x['events']==y['events'],'every ordered load/store and trap prefix equal')
   xc={k:v for k,v in x['calls'].items()if k!='r43_local_getw_scan3920v1_27'};yc={k:v for k,v in y['calls'].items()if k!='r43_local_getw_scan3920v1_27'}
   need(xc==yc,'all other actual callees and multiplicities equal')
   need(x['calls'].get('r43_local_getw_scan3920v1_27',0)>=y['calls'].get('r43_local_getw_scan3920v1_27',0),'only replaced local getter invocations removed')
   z,c=execute(middle_functions,name,raw,arg)
   need(z['outcome']==y['outcome']and c==b and z['events']==y['events']and z['calls']==y['calls'],'complete immediate-predecessor outputs/events/traps/calls equal')
   need(y['instructions']<=z['instructions'],'fused pure operation count does not increase')
   return x,y,a,z
  def case(label,name,raw,arg,kind,extra=None):
   x,y,out,middle=compare(name,raw,arg);stores=sum(e[0]=='store'for e in x['events'])
   row=dict(label=label,entry=name,argument=arg,kind=kind,input=container(raw),output=container(out),old=dict(x,events=V['pack_events'](x['events'])),new=dict(y,events=V['pack_events'](y['events'])),immediate_predecessor=dict(middle,events=V['pack_events'](middle['events'])),original_source=extra)
   b=(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode();cases_file.write(b);case_pins.append(dict(label=label,record=pin(b)))
   statistics['cases']+=1;statistics[kind]+=1;statistics['first_traps']+=int(x['outcome']['first_trap']is not None);statistics['write_cases']+=int(stores>0);statistics['old_instructions']+=x['instructions'];statistics['new_instructions']+=y['instructions'];statistics['immediate_predecessor_instructions']+=middle['instructions']
   if kind=='full_original_owner':
    need(x['calls'].get('r43_local_getw_scan3920v1_27',0)>y['calls'].get('r43_local_getw_scan3920v1_27',0),'actual complete original Owner exercises the replaced scan')
    highwater.append(dict(label=label,next_node=r(raw,8),old_instructions=x['instructions'],new_instructions=y['instructions'],ordered_memory_events=len(x['events']),outcome=x['outcome'],removed_getter_calls=x['calls'].get('r43_local_getw_scan3920v1_27',0)-y['calls'].get('r43_local_getw_scan3920v1_27',0)));print(json.dumps(highwater[-1],sort_keys=True),flush=True)
   return x,y
  basic=bytearray(512);cursor=128;w(basic,cursor+304,1);w(basic,cursor+40,63325)
  for field,offset in [('active',304),('kind',40)]:
   for lane in range(8):
    for value in range(256):
     b=bytearray(basic);b[cursor+offset+lane]=value;case(f'all-byte-values-{field}-{lane}-{value}','equality_projection',bytes(b),cursor,'projection_exhaustive_byte')
  for cut in range(8):case(f'direct-active-first-trap-{cut}','equality_projection',bytes(basic[:cursor+304+cut]),cursor,'projection_boundary')
  tagged_cursor=(1<<63)+96;tagged=bytearray(140000);w(tagged,139280,0);w(tagged,physical(tagged,(tagged_cursor+304)&MASK),1);w(tagged,physical(tagged,(tagged_cursor+40)&MASK),63325)
  for cut in range(8):case(f'tagged-header-first-trap-{cut}','equality_projection',bytes(tagged[:139280+cut]),tagged_cursor,'projection_boundary')
  for cut in range(8):case(f'tagged-active-first-trap-{cut}','equality_projection',bytes(tagged[:139808+cut]),tagged_cursor,'projection_boundary')
  wrap_cursor=MASK-303;kind_physical=139504;kind_logical=(wrap_cursor+40)&MASK
  slots=(((kind_physical-139408-(kind_logical&((1<<63)-1)))//8)*pow(69,-1,1<<61))%(1<<61)
  wrap=bytearray(kind_physical+8);w(wrap,139280,slots);w(wrap,0,1);need(physical(wrap,kind_logical)==kind_physical,'exact wrapping tagged kind address');w(wrap,kind_physical,63325)
  for cut in range(8):case(f'wrapped-kind-first-trap-{cut}','equality_projection',bytes(wrap[:kind_physical+cut]),wrap_cursor,'projection_boundary')
  for label,b,c in [('tagged-complete',tagged,tagged_cursor),('wrapped-kind-complete',wrap,wrap_cursor),('direct-complete',basic,cursor),('high-to-low',tagged,MASK-39),('tag-transition-before',tagged,(1<<63)-305),('tag-transition-after',tagged,(1<<63)-304)]:
   case(label,'equality_projection',bytes(b),c,'projection_boundary')
  selection=json.loads((ROOT/'REAL_OWNER_CASE_SELECTION.json').read_text());need(len(selection)==5,'all fixed original Owner high-water selections')
  prefix='original3043-matching/result/actual/batches/0000/native/owners/';real=[]
  for i,item in enumerate(selection):
   record=item['row'];packed=(ORIGINAL_INPUTS/record['raw']).read_bytes();raw=lzma.decompress(packed);need(pin(raw)==dict(bytes=record['length'],sha256=record['sha256']),'whole original Owner compressed input')
   censusraw=(ORIGINAL_INPUTS/record['census']['path']).read_bytes();need(pin(censusraw)=={k:record['census'][k]for k in('bytes','sha256')},'whole paired original census');census=json.loads(censusraw)
   put(OUT/'original'/(record['raw']),packed);put(OUT/'original'/record['census']['path'],censusraw);real.append((raw,record,census,item))
   for n,h in item['holders'][:2]:case(f'original-owner-{i}-holder-{n}','native_f32_graph_external_owner_r46_v1',raw,h,'full_original_owner',dict(original_artifact=18357090323,member=prefix+record['raw'],observation=record))
  raw,record,census,item=real[0];holder=int(item['holders'][0][0]);handle=item['holders'][0][1];target=census['all_live_descriptors84'][str(holder)][6]
  for label,index,offset,value in [('bad-enabled',holder,72,2),('zero-target-refs',target,208,0),('invalid-holder-kind',holder,40,63324),('inactive-target',target,304,0),('target-rank-over64',target,0,65)]:
   b=bytearray(raw);w(b,physical(b,(dp(b,index)+offset)&MASK),value);case(label,'native_f32_graph_external_owner_r46_v1',bytes(b),handle,'full_mutated_owner',dict(base=pin(raw),descriptor=index,field_offset=offset,value=value))
  b=bytearray(raw);w(b,8,65537);case('over-original-node-limit','native_f32_graph_external_owner_r46_v1',bytes(b),handle,'full_mutated_owner')
  case('invalid-public-handle','native_f32_graph_external_owner_r46_v1',raw,0,'full_mutated_owner')
  for cut in [0,1,7,8,15,4095,4103,139280,139287]:case(f'complete-entry-first-trap-{cut}','native_f32_graph_external_owner_r46_v1',raw[:cut],handle,'full_mutated_owner')
  candidate=(ROOT/'CANDIDATE.hepta').read_text();active_high=bytearray(basic);active_high[cursor+304+7]=1;kind_high=bytearray(basic);kind_high[cursor+40+7]=1;inactive=bytearray(basic);w(inactive,cursor+304,0)
  kind_lines='\n'.join(l for l in candidate.splitlines()if l.startswith('  external_kind_'))+'\n'
  mutants=[
   ('wrong-active-value',candidate.replace('external_active_expected0:u8 = const() {"value":1}','external_active_expected0:u8 = const() {"value":0}'),bytes(basic),cursor),
   ('wrong-kind-value',candidate.replace('external_kind_expected0:u8 = const() {"value":93}','external_kind_expected0:u8 = const() {"value":94}'),bytes(basic),cursor),
   ('ignore-active-high-byte',candidate.replace('external_active_fold7:u8 = bit.or(external_active_fold6,external_active_byte7)','external_active_fold7:u8 = bit.or(external_active_fold6,external_active_fold6)'),bytes(active_high),cursor),
   ('ignore-kind-high-byte',candidate.replace('external_kind_fold7:u8 = bit.or(external_kind_fold6,external_kind_byte7)','external_kind_fold7:u8 = bit.or(external_kind_fold6,external_kind_fold6)'),bytes(kind_high),cursor),
   ('omit-final-active-load',candidate.replace('external_active_byte7:u8 = buffer.load(life_owner_scan_l_s,external_active_index7)','external_active_byte7:u8 = const() {"value":0}'),bytes(basic[:cursor+311]),cursor),
   ('swap-first-two-loads',candidate.replace('  external_active_byte0:u8 = buffer.load(life_owner_scan_l_s,external_active_index0)','  external_active_swap1:usize = int.add.wrap(external_active_index0,external_active_one)\n  external_active_byte0:u8 = buffer.load(life_owner_scan_l_s,external_active_swap1)').replace('external_active_byte1:u8 = buffer.load(life_owner_scan_l_s,external_active_index1)','external_active_byte1:u8 = buffer.load(life_owner_scan_l_s,external_active_index0)'),bytes(basic),cursor),
   ('omit-kind-on-dead-witness',candidate.replace(kind_lines,'  external_kind_fold7:u8 = const() {"value":0}\n  external_kind_zero:u8 = const() {"value":0}\n'),bytes(inactive),cursor),
   ('wrong-byte-address-stride',candidate.replace('external_kind_one:usize = const() {"value":1}','external_kind_one:usize = const() {"value":2}'),bytes(basic),cursor)]
  rejected=[]
  for label,text,raw,arg in mutants:
   need(text!=candidate,'actual complete HIA mutation '+label);mf=dict(g);mf.update(V['parse'](text));mf.update(V['parse'](projection(text)))
   x,a=execute(f,'equality_projection',raw,arg);y,b=execute(mf,'equality_projection',raw,arg)
   different=x['outcome']!=y['outcome']or a!=b or x['events']!=y['events'];need(different,'actual mutated HIA rejected by original semantic observation '+label)
   row=dict(name=label,whole_mutant_utf8=text,input=container(raw),argument=arg,original=dict(x,events=V['pack_events'](x['events'])),mutant=dict(y,events=V['pack_events'](y['events'])),original_output=container(a),mutant_output=container(b));put(OUT/'mutants'/(label+'.json'),enc(row));rejected.append(dict(name=label,report=pin(enc(row))))
  fusion_raw=(ROOT/'FUSION_PROOF.json').read_bytes();need(pin(fusion_raw)==dict(bytes=826045,sha256='40a962e0ff83f3ab3c553ac81af19baa25615f3019e6d43c189bcc4846517f58'),'complete pinned fused mutation sources');fusion=json.loads(fusion_raw);fusion_rejected=[]
  need(len(fusion['mutants'])==7,'all seven fused source controls')
  for item in fusion['mutants']:
   label=item['name'];text=item['source'];need(pin(text.encode())==item['source_pin'],'whole fused mutant source pin')
   values=bytes.fromhex(item['witness']['input_hex']);need(len(values)==16,'all sixteen witness bytes');buf=bytearray(basic);buf[cursor+304:cursor+312]=values[:8];buf[cursor+40:cursor+48]=values[8:]
   mf=dict(g);mf.update(V['parse'](text));mf.update(V['parse'](projection(text)))
   x,aa=execute(f,'equality_projection',bytes(buf),cursor);y,bb=execute(mf,'equality_projection',bytes(buf),cursor)
   need(x['outcome']!=y['outcome']or aa!=bb or x['events']!=y['events'],'actual fused source counterexample rejected')
   row=dict(name=label,whole_mutant_utf8=text,input=container(bytes(buf)),argument=cursor,original=dict(x,events=V['pack_events'](x['events'])),mutant=dict(y,events=V['pack_events'](y['events'])),original_output=container(aa),mutant_output=container(bb));put(OUT/'fusion-mutants'/(label+'.json'),enc(row));fusion_rejected.append(dict(name=label,report=pin(enc(row))))
  need(len(fusion_rejected)==7,'complete fused mutation population')
  cases_file.close();need(statistics['projection_exhaustive_byte']==4096 and statistics['full_original_owner']==10 and len(rejected)==8,'complete fixed model population')
  put(OUT/'INPUTS.json',enc(inputs));put(OUT/'CASE_INDEX.json',enc(case_pins))
  report.update(status='PASS_COMPLETE395_FULL_EVENTS_OUTPUTS_AND_ALL8_ACTUAL_MUTANTS',statistics=dict(statistics),mutants=rejected,fusion_mutants=fusion_rejected,original_closure_functions=395,complete_case_rows=pin((OUT/'CASES.jsonl').read_bytes()),complete_inputs=len(inputs),full_highwater=highwater,source=dict(parent=pin(oldraw),candidate=pin(newraw),immediate_predecessor=pin(middle_raw)),all_ordered_memory_events_exact=True,all_other_call_counts_exact=True,qualification_not_inherited=True,full_worker_speedup_claimed=False)
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;put(OUT/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return int(not report['status'].startswith('PASS_'))
if __name__=='__main__':raise SystemExit(main())
