#!/usr/bin/env python3
"""Independent full77 x48 protocol admission using unchanged original HIA VM."""
import collections,itertools,struct,types
MODEL_PIN={'bytes':27185,'sha256':'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'}
CLOSURE_PIN={'bytes':19512,'sha256':'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'}
MASK=(1<<64)-1
def need(c,m):
 if not c:raise ValueError(m)
def witnesses():
 result=[];ordinary=[61102,1,4,1,0,4,0,0]
 def add(label,command,code,family):result.append({'label':label,'command':command,'code':code,'family':family})
 for op,version in itertools.product((61102,61103,61104),(0,2,MASK)):
  command=ordinary.copy()if op==61102 else[op,1,0,0,0,0,0,0];command[1]=version;add('version-%d-%d'%(op,version),command,265,'version')
 for invalid in(48,49,255,256,4294967295,9223372036854775808,MASK):add('invalid-default-%d'%invalid,[61103,1,invalid,0,0,0,0,0],263,'default-domain')
 for op,slot,value in itertools.product((61103,61104),(3,4,5,6,7),(1,MASK)):
  command=[op,1,0,0,0,0,0,0];command[slot]=value;add('padding-%d-%d-%d'%(op,slot,value),command,265,'default-padding')
 for value in(1,47,MASK):add('getter-argument-%d'%value,[61104,1,value,0,0,0,0,0],265,'getter-argument')
 for side in(0,1):
  kind_slot,low_slot,high_slot=((2,3,4),(5,6,7))[side]
  for invalid in(8,48,MASK):
   command=ordinary.copy();command[kind_slot]=invalid;add('invalid-kind-%d-%d'%(side,invalid),command,264,'scalar-kind')
  for kind,high in itertools.product((0,1,2,4,5,6,7),(1,MASK)):
   command=ordinary.copy();command[kind_slot],command[high_slot]=kind,high;add('scalar-padding-%d-%d-%d'%(side,kind,high),command,264,'scalar-padding')
  for invalid in(2,MASK):
   command=ordinary.copy();command[low_slot]=invalid;add('bool-domain-%d-%d'%(side,invalid),command,264,'bool-domain')
 need(len(result)==len({x['label']for x in result})==len({tuple(x['command'])for x in result})==77,'independent complete distinct77 witness definitions')
 need(dict(collections.Counter(x['code']for x in result))=={263:7,264:38,265:32},'independent complete witness-code census')
 return result
def check(native_report,complete_replayed,closure_raw,model_raw,model_path):
 import hashlib,resource
 def identity(b):return{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 need(identity(closure_raw)==CLOSURE_PIN and identity(model_raw)==MODEL_PIN,'whole fixed complete closure and original model')
 M=types.ModuleType('_scalar_protocol_original_complete_hia_model');M.__file__=model_path
 limits_before={k:resource.getrlimit(k)for k in(resource.RLIMIT_AS,resource.RLIMIT_CPU)}
 exec(compile(model_raw,model_path,'exec'),M.__dict__)
 need(M.__name__!='__main__'and {k:resource.getrlimit(k)for k in limits_before}==limits_before,'original unrelated model main and its limits not executed')
 functions=M.parse(closure_raw.decode())
 need(len(functions)==16 and b''.join(functions[n]['text'].encode()for n in sorted(functions))==closure_raw.split(b'\n',1)[1],'entire fixed16 bodies parsed without omissions')
 need(all(set(f['calls'])<=set(functions)for f in functions.values()),'entire transitive closure including original getr')
 definitions=witnesses();rows=native_report['protocol_refusals'];need(len(rows)==3696 and len(complete_replayed)==20410,'complete independently reparsed population')
 settings={row['frame']:row for row in native_report['settings']};first_setting=native_report['frames']-48*78
 expected=[];counts=collections.Counter();instructions=0;loads=0;executed=collections.Counter()
 for index,row in enumerate(rows):
  default,witness=divmod(index,77);spec=definitions[witness];frame=first_setting+default*78+1+witness;label=spec['label']+'-default'+str(default)
  need(row['frame']==frame and row['label']==label,'complete ordered protocol labels, frames and defaults')
  need(row['commands']==[spec['command']],'independent exact complete77 command set')
  need(row['before_default']==row['after_default']==default,'each complete protocol default context')
  if witness==0:
   setting=settings.get(frame-1);commands=[[61103,1,default,0,0,0,0,0],[61104,1,0,0,0,0,0,0]]
   need(setting is not None and setting['label']=='protocol-default-'+str(default)and setting['commands']==commands,'independent whole preceding default-setting frame')
   need(complete_replayed[frame-1]['commands']==commands and complete_replayed[frame-1]['after_default']==default and complete_replayed[frame-1]['status']==0,'actual independently decoded setting')
  packet=struct.pack('<8s3Q8Q',b'HTORCH03',1,96,0,*spec['command']);vm=M.VM(functions);code=vm.run('purescalar_value_v1',[packet,32,spec['command'][0],default])
  need(code==spec['code'],'whole HIA rejection branch equals independent error family')
  need(all(event[0]=='load'for event in vm.events),'all complete original getr events are reads')
  need('scalartype3294_promote_types'not in vm.calls,'malformed witnesses reject before promotion')
  record={'opcode':spec['command'][0],'error':7,'value':(default<<16)|code,'payload':''}
  need(row['status']==7 and row['header_record_count']==0 and row['records']==[record],'source-owned exact full protocol diagnostic')
  need(complete_replayed[frame]=={'commands':[spec['command']],'records':[record],'status':7,'before_default':default,'after_default':default},'complete independently decoded protocol response and default identity')
  counts[code]+=1;instructions+=vm.steps;loads+=len(vm.events);executed.update(vm.calls)
  expected.append({'frame':frame,'label':label,'default':default,'family':spec['family'],'command':spec['command'],'source_computed_code':code,'complete_actual_record':record,'source_instructions':vm.steps,'source_calls':dict(vm.calls),'complete_original_memory_events':vm.events,'whole_equal':True})
 need(dict(counts)=={263:336,264:1824,265:1536},'whole48x77 independently checked error population')
 return{'schema':'heptatorch.scalar-result.complete-source-owned-protocol-set-admission.v1','status':'PASS_COMPLETE_77_BY_48_PROTOCOL_SOURCE_AND_RAW_REPLAY','complete_value_closure':CLOSURE_PIN,'original_whole_model':MODEL_PIN,'original_model_parse_and_VM_unchanged':True,'original_model_main_executed':False,'original_model_resource_limits_imposed':False,'complete_source_function_names':sorted(functions),'independent_witness_definitions':definitions,'complete_protocol_rows':expected,'rows':3696,'defaults':48,'witnesses':77,'codes':dict(counts),'total_source_instructions':instructions,'total_original_byte_reads':loads,'total_source_calls':dict(executed),'observer_imported':False,'native_executed':False,'all_raw_frames_previously_independently_decoded':True,'all_protocol_labels_commands_codes_defaults_checked':True,'stateful_external_or_promotion_calls_executed':False,'finite_witnesses_are_not_universal_proof':True,'runtime_qualified':False,'production_registry_changed':False}
