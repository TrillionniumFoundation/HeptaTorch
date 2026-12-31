#!/usr/bin/env python3
"""Independently decode all actual frames, all Owner bytes, and the real oracle.

No observer parser or native result-type implementation is imported. Success
values are compared directly to actual fixed ATen output. Error strings are
checked in full against their source-defined diagnostic and operand names.
"""
import argparse,collections,gzip,hashlib,json,re,stat,struct,types
from pathlib import Path,PurePosixPath
CASE_PIN={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
REF_PIN={'bytes':2163109,'sha256':'3716a101299f752ebe07323f0f60f0873143acc51e87a3443d360b5c88c250bb'}
CPP_PIN={'bytes':10416,'sha256':'1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d'}
ENUM_PIN={'bytes':17843,'sha256':'0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2'}
NATIVE={'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}
PROTOCOL_PIN={'bytes':6851,'sha256':'1a7f80c50f813994fc2527ac8183ca5818651ead16dd3a3a94a6b4f4d9a631b9'}
MODEL_PIN={'bytes':27185,'sha256':'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'}
CLOSURE_PIN={'bytes':19512,'sha256':'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'}
def need(c,m):
 if not c:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p,w=None):
 before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary whole member');raw=p.read_bytes();after=p.lstat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'complete stable read')
 if w is not None:need(pin(raw)==w,'whole fixed content '+str(p))
 return raw
def streams(raw,magic):
 rows=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),'complete Owner envelope');m,n=struct.unpack_from('<8sQ',raw,at);at+=16;need(m==magic and 32<=n<=1048576 and at+n<=len(raw),'whole Owner envelope bounds');rows.append(raw[at:at+n]);at+=n
 need(at==len(raw),'complete stream EOF');return rows
def request(raw):
 magic,count,size,padding=struct.unpack_from('<8s3Q',raw);need(magic==b'HTORCH03' and size==len(raw) and padding==0 and len(raw)==32+count*64,'entire scalar-only request extent');return [list(struct.unpack_from('<8Q',raw,32+i*64)) for i in range(count)]
def response(raw,commands):
 magic,version,count,status=struct.unpack_from('<8s3Q',raw);need(magic==b'HTORSP03' and version==3 and status in (0,7),'whole response header');total=count+(1 if status else 0);need(total<=len(commands) and (status!=0 or total==len(commands)),'all successful commands or exact aborted prefix');rows=[];at=32
 for i in range(total):
  need(at+32<=len(raw),'entire record');op,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32;need(op==commands[i][0] and error==(7 if status and i==count else 0) and size==0,'whole paired Scalar/default record');rows.append({'opcode':op,'error':error,'value':value,'payload':''})
 need(at==len(raw),'entire response EOF');return status,count,rows
def default_word(d):return 0 if d==6 else 4 if d==7 else 1397882880+d
def actual_scalar_type(q):
 k=q['tag']
 if k in (0,5):return 7
 if k in (1,6):return 4
 if k==2:return 4 if q['low']<1<<63 else 29
 if k==3:return 10
 if k in (4,7):return 11
 raise ValueError('valid fixed Scalar constructor class')
def effective_scalar_type(actual,default):
 if actual==7:return default
 if actual==10:return 8 if default==5 else 10 if default==7 else 9
 return actual
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('native-root','reference-root','upstream-root','protocol-admission','protocol-model','protocol-closure','output'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh independent replay output');a.output.mkdir(parents=True);out=a.output
 protocol_raw=read(a.protocol_admission,PROTOCOL_PIN);model_raw=read(a.protocol_model,MODEL_PIN);closure_raw=read(a.protocol_closure,CLOSURE_PIN);P=types.ModuleType('_independent_complete_scalar_protocol_admission');P.__file__=str(a.protocol_admission);exec(compile(protocol_raw,str(a.protocol_admission),'exec'),P.__dict__)
 n=json.loads(read(a.native_root/'REPORT.json'));need(n['status']=='PASS_COMPLETE_NATIVE_SCALAR_OWNER_OBSERVATION_ONLY' and n['native']==NATIVE and n['cases']==CASE_PIN and n['native_exit_code']==0 and n['frames']==20411 and n['complete_Owner_endpoints']==40822,'whole completed actual native observation')
 need(len(n['matrix'])==7398 and len(n['default_transitions'])==len(n['default_mutation_rollbacks'])==2304 and len(n['protocol_refusals'])==3696,'all original actual populations')
 cases=json.loads(read(a.reference_root/'EXPLICIT_CPP_CASES.json',CASE_PIN));oracle=json.loads(read(a.reference_root/'CPP_OBSERVATIONS.json',REF_PIN));need(len(cases['rows'])==len(oracle['rows'])==7398 and oracle['complete_EOF'] is True and oracle['symbolic_value_evaluations']==0,'whole actual fixed oracle and request EOF')
 cpp=read(a.upstream_root/'c10/core/ScalarType.cpp',CPP_PIN).decode();enum=read(a.upstream_root/'torch/headeronly/core/ScalarType.h',ENUM_PIN).decode();block=enum.split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')[1].split('\n\n')[0];names={int(i):name for name,i in re.findall(r', ([A-Za-z0-9_]+)\) /\* ([0-9]+) \*/',block)};need(set(names)==set(range(47)),'whole source-owned enum declaration');names[47]='Undefined'
 assert_lines={axis:next(i for i,line in enumerate(cpp.splitlines(),1) if 'TORCH_INTERNAL_ASSERT(ix_'+axis+' != -1)' in line) for axis in ('a','b')}
 trace=json.loads(read(a.native_root/'capture/frames.json'));requests=streams(read(a.native_root/'raw/requests.frames.bin'),b'HTOWNR01');responses=streams(read(a.native_root/'raw/responses.frames.bin'),b'HTOWNS01');transport=json.loads(read(a.native_root/'raw/transport.json'))
 need(len(trace)==len(requests)==len(responses)==transport['frames']==20411 and transport['pid']==n['actual_native_pid'] and transport['exit_code']==0 and transport['executable_sha256']==NATIVE['sha256'] and transport['responses_before_stdin_eof'] is True,'all actual streams and complete exit binding')
 owners={};used=set();replayed={};previous=None
 def endpoint(e):
  need(e['live']==1 and e['length']==e['raw']['bytes'] and (e['pointer']==0)==(e['length']==0),'whole live Owner extent');relative=PurePosixPath(e['archive']['path']);need(not relative.is_absolute() and '..' not in relative.parts and len(relative.parts)==2 and relative.parts[0]=='owners','whole contained Owner archive')
  key=str(relative);used.add(key)
  if key not in owners:
   compressed=read(a.native_root/'capture'/key,{k:e['archive'][k] for k in ('bytes','sha256')});raw=gzip.decompress(compressed);need(pin(raw)==e['raw'],'entire raw Owner gzip inverse');owners[key]=raw
  raw=owners[key];need(pin(raw)==e['raw'],'whole repeated Owner bytes');family=None if not raw else struct.unpack_from('<Q',raw,4088)[0];need(family==e['family'] and family in (None,0),'actual complete neutral family word')
  return (e['pointer'],e['length'],e['live'],raw)
 groups={}
 for key in ('matrix','settings','default_mutation_rollbacks','protocol_refusals'):
  for row in n[key]:need(row['frame'] not in groups,'one observation for each actual frame');groups[row['frame']]=(key,row)
 need(set(groups)==set(range(2,20412)),'every non-initial frame linked exactly once')
 for i,(t,r,s) in enumerate(zip(trace,requests,responses),1):
  need(t['frame']==i and t['request']==pin(r) and t['response']==pin(s) and 'observation_error' not in t,'entire original trace coupling');commands=request(r);status,count,rows=response(s,commands)
  trace_rows=[{'opcode':x['opcode'],'error':x['error'],'value':x['value'],'payload':x['payload_hex']} for x in t['records']];need(status==t['status'] and count==t['header_record_count'] and rows==trace_rows,'independent entire response decoder agrees with original capture')
  before=endpoint(t['before']);after=endpoint(t['after'])
  if previous is not None:need(before==previous,'every adjacent Owner mapping, extent, live flag and byte linked')
  previous=after
  if status:need(before==after,'every whole refusal exact original Owner rollback')
  if i==1:need(not commands and not status and not rows and before==(0,0,1,b'') and after[1]==305808 and pin(after[3])=={'bytes':305808,'sha256':'483fc63081d9a1249d6f484d766246d85a406e4b301899ffd62b249994cde2d8'},'whole original neutral Owner initialization');continue
  group,record=groups[i];need(record['commands']==commands and record['status']==status and record['header_record_count']==count and record['records']==rows,'every reported observation paired to actual complete raw bytes')
  old=record['before_default'];new=record['after_default'];need(0<=old<48 and 0<=new<48 and struct.unpack_from('<Q',before[3],4072)[0]==default_word(old) and struct.unpack_from('<Q',after[3],4072)[0]==default_word(new),'both actual complete default-state words')
  if group=='settings':
   need(commands==[[61103,1,new,0,0,0,0,0],[61104,1,0,0,0,0,0,0]] and status==0 and [x['value'] for x in rows]==[new,new],'all actual setter/getter frames');expected=bytearray(before[3]);struct.pack_into('<Q',expected,4072,default_word(new));need(before[1:3]==after[1:3] and bytes(expected)==after[3],'entire success Owner changes exactly one default word')
  else:need(before[1:]==after[1:],'every query/refusal/rollback retains all original Owner bytes and extent')
  replayed[i]={'commands':commands,'records':rows,'status':status,'before_default':old,'after_default':new}
 need({str(PurePosixPath('owners')/x.name) for x in (a.native_root/'capture/owners').iterdir()}==used,'all and only full original Owner archives')
 transition_pairs=set();rollback_pairs=set()
 for row in n['default_transitions']:
  actual=replayed[row['frame']];need(actual['before_default']==row['previous'] and actual['after_default']==row['target'] and actual['status']==0,'actual ordered default transition');transition_pairs.add((row['previous'],row['target']))
 for row in n['default_mutation_rollbacks']:
  actual=replayed[row['frame']];target=row['attempted'];need(actual['before_default']==actual['after_default']==row['previous'] and actual['status']==7 and [x['value'] for x in actual['records']]==[target,11,(target<<16)|264],'actual transient default error context with complete rollback');rollback_pairs.add((row['previous'],target))
 need(transition_pairs==rollback_pairs=={(x,y) for x in range(48) for y in range(48)},'all48x48 ordered transitions and rollback pairs')
 protocol=P.check(n,replayed,closure_raw,model_raw,str(a.protocol_model));dump(out/'COMPLETE_PROTOCOL_ADMISSION.json',protocol)
 join=[];counts=collections.Counter()
 for i,(case,ref,actual) in enumerate(zip(cases['rows'],oracle['rows'],n['matrix'])):
  need(case['id']==ref['id']==actual['id']==i and actual['before_default']==actual['after_default']==ref['default']==case['default'],'whole case identity and actual default state')
  x,y=case['a'],case['b'];need(actual['commands']==[[61102,1,x['tag'],x['low'],x['high'],y['tag'],y['low'],y['high']]],'exact frozen eight-word actual Scalar request');need(ref['actual_a_type']==actual_scalar_type(x) and ref['actual_b_type']==actual_scalar_type(y),'actual C10 constructor branches and all symbolic type tags')
  got=actual['records'][0];expected_error='';code=None
  if ref['result']>=0:need(actual['status']==0 and got['error']==0 and got['value']==ref['result'] and not ref['error'] and not ref['error_type'],'entire actual native result equals actual ATen result');counts['success']+=1
  else:
   need(actual['status']==got['error']==7 and ref['error_type']=='c10::Error' and got['value']>>16==case['default'],'actual native/C10 error class and exact default context');code=got['value']&65535;a_type=effective_scalar_type(ref['actual_a_type'],case['default']);b_type=effective_scalar_type(ref['actual_b_type'],case['default']);a_name,b_name=names[a_type],names[b_type]
   if code==258:expected_error='promoteTypes with quantized numbers is not handled yet; figure out what the correct rules should be, offending types: '+a_name+' '+b_name
   elif code==259:expected_error='Promotion for Float8 Types is not supported, attempted to promote '+a_name+' and '+b_name
   elif code==260:expected_error='Promotion for uint16, uint32, uint64 types is not supported, attempted to promote '+a_name+' and '+b_name
   elif code in (261,262):
    axis='a' if code==261 else 'b';expected_error='ix_'+axis+' != -1 INTERNAL ASSERT FAILED at "/__w/pytorch/pytorch/c10/core/ScalarType.cpp":'+str(assert_lines[axis])+', please report a bug to PyTorch. '
   else:raise ValueError('unexpected complete actual Scalar diagnostic')
   need(ref['error']==expected_error,'whole exact source-defined C10 exception including operand order, source line and suffix');counts[str(code)]+=1
  need(ref['default_after']==case['default'] and ref['complex_default_after']==(8 if case['default']==5 else 10 if case['default']==7 else 9) and ref['symbolic_value_evaluations']==0,'actual whole C10 state and zero symbolic value evaluation')
  join.append({'id':i,'family':case['family'],'native_frame':actual['frame'],'actual_ATen_result':ref['result'],'native_record':got,'actual_C10_error_type':ref['error_type'],'actual_C10_error_full_text':ref['error'],'source_defined_diagnostic_code':code,'whole_equal':True})
 need(dict(counts)=={'success':5628,'260':1298,'258':140,'259':140,'261':96,'262':96},'complete success and full exception population')
 dump(out/'COMPLETE_JOIN.json',join)
 report={'schema':'heptatorch.scalar-result.independent-full-reference-Owner-and-protocol-replay.v1','status':'PASS_COMPLETE_ACTUAL_SCALAR_REFERENCE_OWNER_PROTOCOL_REPLAY_ONLY','actual_native_report':pin(read(a.native_root/'REPORT.json')),'actual_reference':REF_PIN,'cases':CASE_PIN,'original_upstream_enum':ENUM_PIN,'original_upstream_promote':CPP_PIN,'matrix_rows':7398,'type_class_rows':3888,'payload_boundary_rows':3510,'return_and_full_exception_counts':dict(counts),'complete_frames':20411,'complete_Owner_endpoints':40822,'complete_Owner_archives':len(owners),'complete_raw_Owner_bytes':sum(len(x) for x in owners.values()),'default_transitions':len(transition_pairs),'default_mutation_rollbacks':len(rollback_pairs),'protocol_refusals':3696,'all_response_records_independently_reparsed':True,'all_adjacent_Owner_chains_checked':True,'every_full_exception_text_checked':True,'complete_join':pin(read(out/'COMPLETE_JOIN.json')),'formal_aggregate4GiB_gate_observed':n['aggregate4GiB_required'],'machine64_gate_observed':False,'source_contract_qualification_granted':False,'runtime_qualified':False,'production_registry_changed':False}
 report.update(protocol_admission=pin(read(out/'COMPLETE_PROTOCOL_ADMISSION.json')),source_owned_protocol_closure=CLOSURE_PIN,original_HIA_model=MODEL_PIN,all77_by48_protocol_labels_commands_defaults_codes_independently_checked=True,source_owned_protocol_codes=protocol['codes'],source_owned_protocol_instructions=protocol['total_source_instructions'],source_owned_original_byte_reads=protocol['total_original_byte_reads'])
 dump(out/'REPORT.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
