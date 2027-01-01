#!/usr/bin/env python3
"""Bind the unchanged VM to a new source and exact ordinary recorded requests."""
import ast,base64,hashlib,json,re,struct
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
S=H/'metadata-rebind-second-refusal-v1'
CASE=Path('/workspace/library-files/heptatorch-execution-cp175/root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1/result/case-00')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def frames(raw,magic):
 a=[];at=0
 while at<len(raw):
  assert len(raw)-at>=16 and raw[at:at+8]==magic;n=struct.unpack_from('<Q',raw,at+8)[0];at+=16;assert at+n<=len(raw);a.append(raw[at:at+n]);at+=n
 assert at==len(raw);return a
def main():
 qr=(CASE/'requests.frames.bin').read_bytes();rr=(CASE/'responses.frames.bin').read_bytes()
 assert pin(qr)==dict(bytes=29600,sha256='833954847911b26e2d13e3d5e908d30b14af193b5760693c473809d9684ada48')
 assert pin(rr)==dict(bytes=31600,sha256='2c2187427f3a3fc92367ec6ff7ba0f8f367026d450e10b40837c8d36783600db')
 qs,rs=frames(qr,b'HTOWNR01'),frames(rr,b'HTOWNS01');assert len(qs)==len(rs)==254
 rows=[]
 for role,i,expect in [('bind',250,None),('audit_after_bind',229,rs[228]),('close_optimizer',253,rs[252]),('audit_after_close',229,rs[228])]:
  q=qs[i-1];rows.append(dict(role=role,original_native_frame=i,request=pin(q),request_base64=base64.b64encode(q).decode(),expected_response=None if expect is None else dict(content=pin(expect),base64=base64.b64encode(expect).decode())))
 assert qs[249]==(S/'legal-prefix-native-v1/failed-step.request.body').read_bytes()
 seq=enc(dict(schema='heptatorch.lawful-recorded-rebind-and-close-sequence.v1',original_complete_requests=pin(qr),original_complete_responses=pin(rr),operations=rows,request_bodies_modified=False,all_requests_from_normal_client_API=True,new_numeric_reference=False))
 seqpath=S/'candidate-VM-controls-v1/EXACT_RECORDED_REQUESTS.json';write(seqpath,seq)
 oldpath=S/'VM-controls-v1/CHECK_METADATA_FIRST_REFUSAL.v1.py';old=oldpath.read_text();assert pin(old.encode())==dict(bytes=10653,sha256='0416b0cb5815f57d461be91c39786f47f81a28528c878498974d217bd60ca494')
 value=old;edits=[]
 def edit(a,b):
  nonlocal value
  n=value.count(a);assert n>0,(a,n);value=value.replace(a,b);edits.append(dict(before=a,after=b,occurrences=n))
 edit('import ast,gzip,hashlib,','import ast,base64,gzip,hashlib,')
 edit("'runtime':(H/'metadata-transpose-first-refusal-v1/actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta',16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'),","'runtime':(H/'metadata-rebind-second-refusal-v1/actual-source-v1/result/package/source82/tools/current_runtime/source/runtime.hepta',16107085,'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'),")
 edit("'rng03':(H/", "'sequence':(Path("+repr(str(seqpath))+"),"+str(len(seq))+","+repr(pin(seq)['sha256'])+"),\n'rng03':(H/")
 edit("out=H/'metadata-rebind-second-refusal-v1/original-VM-v1'","out=H/'metadata-rebind-second-refusal-v1/candidate-VM-v1'")
 edit("len(texts)==4633,'whole fixed4633 runtime'","len(texts)==4634,'whole fixed4634 runtime'")
 edit("selected=name.startswith(('adam_rankn_lowp_'","selected=name.startswith(('to_view_','rankn_adview_common_private_base','adam_rankn_lowp_'")
 begin=old.index('  owner=bytearray(original);response=bytearray(256);scratch=bytearray(5056);m=Observed')
 end=old.index('  # Read original complete descriptor rows',begin)
 replacement='''  sequence=json.loads(loaded['sequence']);need(len(sequence['operations'])==4 and sequence['request_bodies_modified']is False,'four exact existing legal requests')
  owner=bytearray(original);r['operations']=[];cache={};total_steps=0
  for index,op in enumerate(sequence['operations']):
   current=base64.b64decode(op['request_base64'],validate=True);need({k:pin(current)[k]for k in op['request']}==op['request'],'whole recorded request')
   if index==0:need(current==request,'same original legal mode5 request')
   before=bytes(owner);response=bytearray(256);scratch=bytearray(5056);m=Observed(texts,maximum_steps=20000000);m.parsed=cache;event_start=len(events)
   result=m.run('entry',[current,response,owner,scratch]);cache=m.parsed;total_steps+=m.steps
   state_status=struct.unpack_from('<Q',owner)[0];reply_status=struct.unpack_from('<Q',response,24)[0]
   row=dict(role=op['role'],original_native_frame=op['original_native_frame'],request=pin(current),entry_result=result,state_status=state_status,reply_status=reply_status,steps=m.steps,before=pin(before),after=pin(bytes(owner)))
   r['operations'].append(row)
   emit('operation-%02d.before.owner.gz'%index,before,True);emit('operation-%02d.after.owner.gz'%index,bytes(owner),True);emit('operation-%02d.response.bin'%index,bytes(response));emit('operation-%02d.scratch.gz'%index,bytes(scratch),True)
   emit('operation-%02d.COMPLETE_VM_TRACE.json.gz'%index,enc(dict(events=events[event_start:],calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,parsed_functions=sorted(m.parsed))),True)
   need(result==64 and state_status==reply_status==0 and 'first_terror'not in r,'complete legal operation succeeds '+op['role'])
   if op['expected_response']is not None:
    expected=base64.b64decode(op['expected_response']['base64'],validate=True);need({k:pin(expected)[k]for k in op['expected_response']['content']}==op['expected_response']['content'],'complete recorded normal response pin');need(bytes(response[:result])==expected,'exact existing normal response '+op['role'])
   else:need(struct.unpack_from('<Q',response,32)[0]==77 and struct.unpack_from('<Q',response,48)[0]==1,'mode5 original successful reply payload')
  r['entry_result']=result;r['state_status']=state_status;r['reply_status']=reply_status;r['steps']=total_steps;r['numerical_comparison_performed']=False;r['all_request_bodies_from_actual_normal_API']=True;r['original_refusal_preserved']=True;r['native_wrapper_journal_restores_original_Owner']=True;r['journal_wrapper_not_executed_by_source_VM']=True
'''
 edit(old[begin:end],replacement)
 edit("'PASS_ORIGINAL_VM_REPRODUCES_TRANSPOSED_MOMENT_REBIND_REFUSAL'","'PASS_CANDIDATE_ORIGINAL_VM_LEGAL_BIND_AUDIT_CLOSE_AUDIT'")
 inv=value
 for e in reversed(edits):assert inv.count(e['after'])==e['occurrences'];inv=inv.replace(e['after'],e['before'])
 assert inv==old;ast.parse(value);w=S/'candidate-VM-controls-v1/CHECK_CANDIDATE_REBIND.v1.py';write(w,value.encode())
 outerpath=S/'VM-controls-v1/RUN_METADATA_FIRST_REFUSAL_ONCE.v1.py';ob=outerpath.read_text();assert pin(ob.encode())==dict(bytes=2269,sha256='b8419fbecb811f5272b549c6971c3d65ae4740bdae090d0e6a3f56aafda7377e');ov=ob;oe=[]
 for a,b in [('CHECK_METADATA_FIRST_REFUSAL.v1.py','CHECK_CANDIDATE_REBIND.v1.py'),("(10653,'0416b0cb5815f57d461be91c39786f47f81a28528c878498974d217bd60ca494')",repr((len(value.encode()),pin(value.encode())['sha256']))),('metadata-rebind-second-refusal-v1/original-VM-process-v1','metadata-rebind-second-refusal-v1/candidate-VM-process-v1'),('metadata-rebind-second-refusal-v1/original-VM-v1/REPORT.json','metadata-rebind-second-refusal-v1/candidate-VM-v1/REPORT.json'),('PASS_ORIGINAL_VM_REPRODUCES_TRANSPOSED_MOMENT_REBIND_REFUSAL','PASS_CANDIDATE_ORIGINAL_VM_LEGAL_BIND_AUDIT_CLOSE_AUDIT'),('PASS_OBSERVED_LEGAL_REBIND_REFUSAL_AND_TERMINAL','PASS_LEGAL_CANDIDATE_REBIND_AND_TERMINAL')]:
  n=ov.count(a);assert n>0;ov=ov.replace(a,b);oe.append(dict(before=a,after=b,occurrences=n))
 inv=ov
 for e in reversed(oe):assert inv.count(e['after'])==e['occurrences'];inv=inv.replace(e['after'],e['before'])
 assert inv==ob;ast.parse(ov);write(S/'candidate-VM-controls-v1/RUN_CANDIDATE_REBIND_ONCE.v1.py',ov.encode())
 write(S/'candidate-VM-controls-v1/COMPLETE_CONTROL_INVERSES.json',enc(dict(worker=dict(before=old,after=value,edits=edits),outer=dict(before=ob,after=ov,edits=oe),full_inverse=True,original_VM_and_limits_unchanged=True,only_original_lawful_API_requests=True)))
 report=dict(status='PASS_PREPARED_LEGAL_CANDIDATE_REBIND_CYCLE',worker=pin(value.encode()),outer=pin(ov.encode()),sequence=pin(seq),native_VM_Torch_executed=False)
 write(S/'candidate-VM-controls-v1/REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
