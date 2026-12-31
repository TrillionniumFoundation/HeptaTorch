#!/usr/bin/env python3
"""Six complete real-capsule tamper controls through the full live reader entry."""
import argparse,copy,gc,gzip,hashlib,io,json,os,struct,sys,time,traceback,zipfile
from pathlib import Path
CASES={
 'packed-default-self-consistent-wrong-prefix':'exact source result/error bound to actual same-frame transient Owner default',
 'extra-Owner-byte-outside-default':'success changes only the actual canonical default word',
 'record-count-outside-immutable-request':'entire malformed-frame refusal',
 'duplicate-missing-protocol-frame':'every one of20410 inserted raw frames exactly once without omissions',
 'failed-frame-Owner-pointer-changed':'all failed frames preserve actual entire original Owner mapping and bytes',
 'same-code-protocol-label-replacement':'independent complete population order/label'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def mutate(base,kind,R):
 changed={};removed=set();prefix='output/native/dtype5-rank5-family217/';trace_name=prefix+'capture/frames.json';insert_name=prefix+'SCALAR_INSERTIONS.json';trace=json.loads(base[trace_name]);insertion=json.loads(base[insert_name]);pop=insertion['original_complete_population'];notes=[]
 def stream(role):return R.module(R.read(R.HERE/'basis/ORIGINAL_INDEPENDENT_READER.py',R.PINS['ORIGINAL_INDEPENDENT_READER.py']),R.HERE/'basis/ORIGINAL_INDEPENDENT_READER.py','_fixed_stream_decoder').streams(base[prefix+'transport/'+role+'.frames.bin'],b'HTOWNR01'if role=='requests'else b'HTOWNS01')
 def changed_stream(role,rows):
  magic=b'HTOWNR01'if role=='requests'else b'HTOWNS01';changed[prefix+'transport/'+role+'.frames.bin']=b''.join(struct.pack('<8sQ',magic,len(row))+row for row in rows)
 if kind=='packed-default-self-consistent-wrong-prefix':
  row=pop['default_mutation_rollbacks'][0];frame=row['frame'];need(row['previous']==row['attempted']==0,'actual original first rollback default0');responses=stream('responses');raw=bytearray(responses[frame-1]);need(struct.unpack_from('<Q',raw,112)[0]==264,'actual full third terminal record');struct.pack_into('<Q',raw,112,(1<<16)|264);responses[frame-1]=bytes(raw);changed_stream('responses',responses);trace[frame-1]['response']=pin(raw);trace[frame-1]['records'][-1]['value']=(1<<16)|264;row['records'][-1]['value']=(1<<16)|264;notes.append({'frame':frame,'original_default':0,'forged_packed_default':1,'same_source_diagnostic_code':264})
 elif kind=='extra-Owner-byte-outside-default':
  frame=pop['settings'][0]['frame'];endpoint=trace[frame-1]['after'];old_name=endpoint['archive']['path'];old_raw=gzip.decompress(base[prefix+'capture/'+old_name]);raw=bytearray(old_raw);raw[1024]^=1;raw=bytes(raw);packed=gzip.compress(raw,compresslevel=1,mtime=0);new_name='owners/'+pin(raw)['sha256']+'.gz';changed[prefix+'capture/'+new_name]=packed;removed.add(prefix+'capture/'+old_name);count=0
  for t in trace:
   for role in('before','after'):
    e=t[role]
    if e['archive']['path']==old_name:e['raw']=pin(raw);e['archive']={'path':new_name,**pin(packed)};count+=1
  need(count>0,'whole repeated actual Owner identity replaced consistently');notes.append({'first_setting_frame':frame,'changed_byte_offset':1024,'old_raw':pin(old_raw),'new_raw':pin(raw),'all_matching_endpoints':count})
 elif kind=='record-count-outside-immutable-request':
  frame=pop['matrix'][0]['frame'];requests=stream('requests');raw=bytearray(requests[frame-1]);need(len(raw)==96 and struct.unpack_from('<Q',raw,8)[0]==1,'one actual complete64-byte Scalar record');struct.pack_into('<Q',raw,8,2);requests[frame-1]=bytes(raw);changed_stream('requests',requests);trace[frame-1]['request']=pin(raw);notes.append({'frame':frame,'declared_count':2,'actual_record_capacity':1})
 elif kind=='duplicate-missing-protocol-frame':
  old=copy.deepcopy(pop['protocol_refusals'][1]);pop['protocol_refusals'][1]=copy.deepcopy(pop['protocol_refusals'][0]);notes.append({'whole_original_removed_row':old,'whole_duplicate_row':pop['protocol_refusals'][1]})
 elif kind=='failed-frame-Owner-pointer-changed':
  frame=pop['default_mutation_rollbacks'][0]['frame'];row=trace[frame-1];need(row['status']==7 and row['before']['pointer']==row['after']['pointer'],'actual identical original rollback mapping');old=row['after']['pointer'];row['after']['pointer']=old^8;notes.append({'frame':frame,'original_pointer':old,'mutated_after_pointer':old^8})
 elif kind=='same-code-protocol-label-replacement':
  rows=pop['protocol_refusals'];need((rows[0]['records'][0]['value']&65535)==(rows[1]['records'][0]['value']&65535)==265,'same actual protocol source code');old=rows[0]['label'];rows[0]['label']=rows[1]['label'];notes.append({'frame':rows[0]['frame'],'old_label':old,'new_label':rows[0]['label'],'source_code':265})
 else:raise ValueError('one complete declared semantic mutation')
 changed[trace_name]=encode(trace);changed[insert_name]=encode(insertion);outer=json.loads(base['output/native/REPORT.json']);outer['families'][0]['Scalar_insertion']['pin']=pin(changed[insert_name]);changed['output/native/REPORT.json']=encode(outer)
 need(all(not name.startswith('inputs/')for name in changed)and all(not name.startswith('inputs/')for name in removed),'all exact actual producer/source/native/reference input bytes retained');return changed,removed,notes
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in('reader-package','reader-pins','capsule','positive-report','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh complete mutation output');a.output.mkdir(parents=True);started=time.monotonic();error=None;results=[];pins=json.loads(a.reader_pins.read_bytes())
 for name,want in pins['files'].items():need(pin((a.reader_package/name).read_bytes())==want,'whole fixed actual reader source '+name)
 sys.path.insert(0,str(a.reader_package));import review as R
 original_raw=R.read(a.capsule);original_pin=pin(original_raw);positive=json.loads(R.read(a.positive_report));need(positive['status']=='PASS_COMPLETE_BOTH_LIVE_FAMILY_SOURCE_OWNER_DEFAULT_FRAME_REPLAY'and positive['error']is None and positive['capsule']==original_pin and positive['result']['complete_live_family_gate']is True,'same complete original positive reader result before mutations')
 with zipfile.ZipFile(io.BytesIO(original_raw))as z:infos=z.infolist();base={i.filename:z.read(i)for i in infos}
 need(len(base)==len(infos),'whole original unique capsule bytes');R.save(a.output/'ORIGINAL_INPUTS.json',{'capsule':original_pin,'positive_report':pin(R.read(a.positive_report)),'reader_package':pins,'original_members':len(base),'all_mutations_preserve_all46_producer_inputs':True})
 try:
  for kind,expected in CASES.items():
   case=a.output/kind;case.mkdir();changed,removed,notes=mutate(base,kind,R);path=case/'COMPLETE_MUTATED_CAPSULE.zip';seen=set()
   with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    for info in infos:
     if info.filename in removed:continue
     z.writestr(copy.copy(info),changed.get(info.filename,base[info.filename]),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);seen.add(info.filename)
    for name in sorted(set(changed)-seen):
     i=zipfile.ZipInfo(name,infos[0].date_time);i.external_attr=0o100644<<16;z.writestr(i,changed[name],compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
   inverse={'mutation':kind,'expected_refusal':expected,'original_capsule':original_pin,'mutated_capsule':pin(R.read(path)),'notes':notes,'whole_changed_members':[{'path':name,'before':pin(base[name])if name in base else None,'after':pin(raw)}for name,raw in changed.items()],'whole_removed_members':[{'path':name,'before':pin(base[name])}for name in sorted(removed)],'all_original_request_response_and_Owner_bytes_preserved_except_declared_changes':True,'all_producer_input_bytes_unchanged':True};R.save(case/'MUTATION_RELATION.json',inverse)
   output=case/'reader-output';output.mkdir();proof=R.Proof(output/'COMPLETE_PROOF.jsonl.gz');exception=None;captured=None;case_started=time.monotonic()
   try:
    cap=R.Capsule(path);R.save(case/'COMPLETE_MUTANT_CENSUS.json',{'archive':cap.pin,'members':list(cap.census.values()),'decoded_bytes':cap.decoded_bytes});basis=R.setup(a.reader_package/'basis',proof);R.full_review(cap,output,proof,basis)
   except BaseException as e:exception=e;captured=traceback.format_exc()
   finally:proof_row=proof.finish()
   row={'mutation':kind,'status':'PASS_EXPECTED_FULL_READER_REFUSAL'if isinstance(exception,ValueError)and str(exception)==expected else'FAIL_UNEXPECTED_MUTATION_RESULT','expected_refusal':expected,'actual_error_type':type(exception).__name__ if exception else None,'actual_error':str(exception)if exception else None,'complete_actual_traceback':captured,'whole_mutated_input':inverse['mutated_capsule'],'proof':proof_row,'elapsed_seconds':time.monotonic()-case_started,'actual_full_review_entry_invoked':True,'producer_source_admission_not_bypassed':True,'native_executed':False,'Torch_executed':False,'runtime_qualified':False};R.save(case/'REPORT.json',row);results.append(row);need(row['status']=='PASS_EXPECTED_FULL_READER_REFUSAL','exact independently intended semantic refusal '+kind);del cap,basis,exception,changed;gc.collect()
  need(len(results)==6 and all(row['status']=='PASS_EXPECTED_FULL_READER_REFUSAL'for row in results),'all six distinct complete semantic negative controls')
  need(pin(R.read(a.capsule))==original_pin,'whole actual positive capsule unchanged after all controls')
  for name,want in pins['files'].items():need(pin((a.reader_package/name).read_bytes())==want,'all exact reader sources unchanged after complete negative controls')
 except BaseException:error=traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.full-reader-complete-semantic-mutation-controls.v1','status':'PASS_ALL6_FULL_READER_SEMANTIC_REFUSALS'if error is None else'FAIL_COMPLETE_READER_SEMANTIC_REFUSALS','error':error,'cases':results,'source_actual_capsule':original_pin,'elapsed_seconds':time.monotonic()-started,'native_executed':False,'Torch_executed':False,'all_original50_Owner_controls_retained':True,'original_R53_registry_changed':False,'runtime_qualified':False};R.save(a.output/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
