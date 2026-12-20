"""Semantic negative controls for the independent, conditional source proofs."""
import ast
from _heptatorch_original_command_v1_common import need,sha

def bounded(limit,offset=0,forced=None):
 value='kind'if forced is None else'special'
 return('fn control(s:mutbuf,k:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,k:u64)\n  limit:u64 = const() {"value":'+str(limit)+'}\n  accepted:bool = compare.le(k,limit)\n  branch accepted callblock(s,k) done()\nblock callblock(cs:mutbuf,ck:u64)\n  offset:u64 = const() {"value":'+str(offset)+'}\n  kind:u64 = int.add.wrap(ck,offset)\n  special:u64 = const() {"value":'+str(forced or 0)+'}\n  result:u64 = call(cs,'+value+') {"function":"sink"}\n  ret(result)\nblock done()\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n').encode()
FLOATING=b'''fn floating(s:mutbuf,k:u64,f:f64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,k:u64,f:f64)
  reflexive:bool = compare.eq(f,f)
  branch reflexive done() bad(s)
block bad(bs:mutbuf)
  scan:u64 = const() {"value":63320}
  result:u64 = call(bs,scan) {"function":"sink"}
  ret(result)
block done()
  zero:u64 = const() {"value":0}
  ret(zero)
end
'''
NARROW=b'''fn narrow(s:mutbuf,k:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,k:u64)
  x:u16 = const() {"value":65535}
  one:u16 = const() {"value":1}
  wrapped:u16 = int.add.wrap(x,one)
  wide:u64 = int.cast(wrapped)
  offset:u64 = const() {"value":63320}
  result_kind:u64 = int.add.wrap(wide,offset)
  old_wrong_intermediate:u64 = const() {"value":65536}
  old_wrong_result:u64 = const() {"value":128856}
  result:u64 = call(s,result_kind) {"function":"sink"}
  ret(result)
end
'''

def prove(a,G,projection,error_module,asstrided,resource,population):
 rows=[]
 samples=[('bounded_good',bounded(63200),'control',True),('bounded_scan_mutation',bounded(63320),'control',False),('affine_good',bounded(2,63280),'control',True),('affine_scan_mutation',bounded(41,63280),'control',False),('literal_scan',bounded(2,forced=63321),'control',False),('floating_NaN_reflexivity',FLOATING,'floating',False),('narrow_unsigned_wrap_is_not_u64_wrap',NARROW,'narrow',False)]
 for name,raw,root,expected in samples:
  r=projection.prove_calls({root:raw},G,root,1,{'sink':1});accepted=r['status'].startswith('PASS');need(accepted==expected,'semantic control '+name)
  rows.append(dict(name=name,source=raw.decode(),source_sha256=sha(raw),expected_safe=expected,actual_safe=accepted,proof=r))
 integer=error_module.prove(a,G)
 altered=dict(a);old=b'  v61:u64 = const() {"value":0}\n';new=b'  v61:u64 = const() {"value":8}\n';need(a['integer_binary'].count(old)==1,'exact integer error-field control')
 altered['integer_binary']=a['integer_binary'].replace(old,new)
 r=projection.prove_calls(altered,G,'integer_binary',1,{'record':2},integer_error=integer)
 need(not r['status'].startswith('PASS'),'wrong header word must not imply operation domain')
 rows.append(dict(name='integer_error_read_offset8_cannot_narrow_operation',original_sha256=sha(a['integer_binary']),mutated_source=altered['integer_binary'].decode(),mutation_before_hex=old.hex(),mutation_after_hex=new.hex(),expected_safe=False,actual_safe=False,proof=r))
 altered=dict(a);old=b'  v30:u64 = const() {"value":7}\n';new=b'  v30:u64 = const() {"value":63321}\n';need(a['integer_result_dtype'].count(old)==1,'exact operation upper-bound control');altered['integer_result_dtype']=a['integer_result_dtype'].replace(old,new)
 try:error_module.prove(altered,G)
 except Exception as e:message=repr(e)
 else:raise ValueError('widened integer operation gate was falsely admitted')
 rows.append(dict(name='integer_error_gate_widening_rejected',mutated_source=altered['integer_result_dtype'].decode(),mutation_before_hex=old.hex(),mutation_after_hex=new.hex(),expected_rejection=True,rejection=message))
 altered=dict(a);old=b'  zero_r:u64 = const() {"value":0}\n';new=b'  zero_r:u64 = const() {"value":63253}\n';root='native_parameterized_threshold_unary';need(a[root].count(old)==1,'exact shrink caller control');altered[root]=a[root].replace(old,new)
 r=projection.prove_calls(altered,G,root,-1,{'native_f32_shrink':{'argument':2,'allowed':[[0,1]]}})
 need(not r['status'].startswith('PASS'),'shrink caller producing kind63320 must be rejected')
 rows.append(dict(name='shrink_kind63253_plus67_is_scan',mutated_source=altered[root].decode(),mutation_before_hex=old.hex(),mutation_after_hex=new.hex(),expected_safe=False,actual_safe=False,proof=r))
 def reject_python(name,raw,old,new,run):
  need(raw.count(old)==1,'one exact Python control edit '+name);changed=raw.replace(old,new)
  try:run(changed)
  except Exception as e:message=repr(e)
  else:raise ValueError('unsafe Python emission control admitted: '+name)
  rows.append(dict(name=name,original_sha256=sha(raw),mutated_sha256=sha(changed),mutated_source=changed.decode(),mutation_before_hex=old.hex(),mutation_after_hex=new.hex(),expected_rejection=True,rejection=message))
 path=asstrided.RECIPES[0];raw=population[path]
 reject_python('original16_one_opcode3',raw,b'one(60,1729)',b'one(3,1729)',lambda z:asstrided.recipe(z,path))
 reject_python('original16_raw_constructor_opcode63320',raw,b"struct.pack('<8Q',110,0,96,0,0,0,0,0)",b"struct.pack('<8Q',63320,0,96,0,0,0,0,0)",lambda z:asstrided.recipe(z,path))
 path=resource.RECIPES[0];raw=population[path]
 reject_python('original7_mutated_first_command_word',raw,b'bad[7]=1',b'bad[0]=63320',lambda z:resource.Provenance(z,path).analyze())
 reject_python('original7_unproved_sequence_insertion',raw,b'bad[7]=1',b'bad[7]=1;bad.insert(0,63320)',lambda z:resource.Provenance(z,path).analyze())
 return dict(status='PASS_ALL_CONSTRUCTOR_AND_REQUEST_DOMAIN_CONTROLS',cases=len(rows),rows=rows,native_executed=False,descriptor_memory_claimed=False,full_source33_admission='HOLD')
