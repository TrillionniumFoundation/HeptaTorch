"""Run complete original HIA header model and strict new-image boundaries locally."""
import copy,hashlib,json,runpy,struct,time
from pathlib import Path
W=Path(__file__).resolve().parent;P=W/'prepared';B=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();q=json.loads((P/'REQUEST.ready.json').read_bytes());T=runpy.run_path(str(P/'TOOL_AUTHORITY.py'));M=runpy.run_path(str(P/'CHECK_COMPLETE_ORIGINAL_HEADER.py'));S=runpy.run_path(str(B/'PAGE_STACK_LINKER_SOURCE.py'))
 original=(B/'stack-original/image16_linker.original.hepta').read_bytes();current,relation=S['derive'](original)
 raw={q['header_model']['path']:(P/'CHECK_COMPLETE_ORIGINAL_HEADER.py').read_bytes(),q['header_source_derivation']['path']:(B/'PAGE_STACK_LINKER_SOURCE.py').read_bytes(),q['header_parent_source']['path']:original,q['header_candidate_source']['path']:current};reads=[]
 def read(e):
  b=raw[e['path']];assert pin(b)=={k:e[k]for k in('bytes','sha256')};reads.append(e);return b
 fs={n:M['parse'](body)for n,body in S['functions'](current).items()};old={n:M['parse'](body)for n,body in S['functions'](original).items()}
 actual=(B/'failure-resource-v2/native.page0.bin').read_bytes();assert pin(actual)==M['ACTUAL_PREFIX']
 actual_size=struct.unpack_from('<Q',actual,96)[0];actual_path=struct.unpack_from('<Q',actual,372)[0]-4096;step=879+struct.unpack_from('<i',actual,875)[0];close=1361+struct.unpack_from('<i',actual,1357)[0]
 status,old_prefix,old_trace=M['header'](old,actual_path,actual_size,step,close);assert status==0 and old_prefix==actual[:4096]
 status,new_prefix,new_trace=M['header'](fs,actual_path,actual_size,step,close);assert status==0
 allowed={i for at,width,_,_ in S['PATCH_FIELDS']for i in range(at,at+width)}
 assert all(a==b for i,(a,b)in enumerate(zip(old_prefix,new_prefix))if i not in allowed)
 assert old_trace['complete_loads']==new_trace['complete_loads']and new_trace['complete_stores'][:len(old_trace['complete_stores'])]==old_trace['complete_stores']
 def image(path,size=32768):
  status,prefix,trace=M['header'](fs,path,size,4096,8192);assert status==0
  data=bytearray(size);data[:4096]=prefix;data[4096:4100]=data[8192:8196]=bytes.fromhex('554889e5');return bytes(data)
 positive=[]
 for path in(0,1,4095,4096,4097,464224,8384511,8384512):
  b=image(path);result=T['fresh_image_stack'](read,q,b,path,path+4096)
  assert result['current_native']==pin(b)and result['old_object_equality_required']is False and result['old_image_equality_required']is False and result['complete64_machine_replay_required']is True
  positive.append(dict(path=path,input_image=pin(b),result=result))
 failures=[]
 def reject(name,call):
  try:call()
  except(AssertionError,KeyError,ValueError,TypeError,struct.error)as e:failures.append(dict(name=name,error=type(e).__name__,message=str(e)));return
  raise AssertionError('accepted '+name)
 good=image(464224)
 for path in(-1,True,8384513,8388608,(1<<64)-1):reject('original path bound '+str(path),lambda path=path:T['fresh_image_stack'](read,q,good,path,path+4096))
 for required in(468319,468321,True):reject('exact unrounded required '+str(required),lambda required=required:T['fresh_image_stack'](read,q,good,464224,required))
 for at in(96,104,220,248,305,317,353,372,875-1,1357-1,1408,3000):
  b=bytearray(good);b[at]^=1;reject('entire header byte '+str(at),lambda b=bytes(b):T['fresh_image_stack'](read,q,b,464224,468320))
 for role,off in(('step',875),('close',1357)):
  b=bytearray(good);struct.pack_into('<i',b,off,176-(off+4));reject('reject '+role+' target in startup',lambda b=bytes(b):T['fresh_image_stack'](read,q,b,464224,468320))
  b=bytearray(good);target=4096 if role=='step'else 8192;b[target]^=1;reject('compiled '+role+' target prologue',lambda b=bytes(b):T['fresh_image_stack'](read,q,b,464224,468320))
 b=bytearray(good);old_status,old_small,_=M['header'](old,464224,len(b),4096,8192);assert old_status==0;b[:4096]=old_small
 reject('old fixed8MiB reservation cannot qualify current small proved stack',lambda:T['fresh_image_stack'](read,q,bytes(b),464224,468320))
 for k in T['FRESH_STARTUP_FROZEN']:
  bad=copy.deepcopy(q);bad[k]['sha256']='0'*64;reject('fixed complete source identity '+k,lambda bad=bad:T['fresh_image_stack'](read,bad,good,464224,468320))
 for b in(b'',bytes(4095),bytes((16<<20)+1)):reject('original whole image size '+str(len(b)),lambda b=b:T['fresh_image_stack'](read,q,b,464224,468320))
 report=dict(schema='r54.logical-not.current-header-local-controls.v1',status='PASS_COMPLETE_CURRENT_HIA_HEADER_MODEL_AND_BOUNDARIES_ONLY',checker=pin(Path(__file__).read_bytes()),production_tool_authority=pin((P/'TOOL_AUTHORITY.py').read_bytes()),source_relation=pin(enc(relation)),actual_old_first64KiB=pin(actual),actual_old_header_equals_original_full_HIA_emitter=True,actual_old_image_bytes=actual_size,actual_old_path=actual_path,actual_old_step=step,actual_old_close=close,actual_old_header=pin(old_prefix),derived_header_from_same_actual_parameters=pin(new_prefix),all_other_actual_header_bytes_equal=True,actual_old_complete_trace=old_trace,current_complete_trace_same_parameters=new_trace,all44_typed_before=M['validate'](old),all44_typed_after=M['validate'](fs),positive_count=len(positive),complete_positive_results=positive,negative_count=len(failures),complete_negative_results=failures,full_source_reads=reads,elapsed_seconds=time.monotonic()-start,positive_images_are_local_fixtures=True,actual_new_native=None,actual_new_native_execution=False,qualification=None)
 (P/'LOCAL_FRESH_IMAGE_STACK_CHECK.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],positive=len(positive),negative=len(failures),report=pin(enc(report))),sort_keys=True))
if __name__=='__main__':main()
