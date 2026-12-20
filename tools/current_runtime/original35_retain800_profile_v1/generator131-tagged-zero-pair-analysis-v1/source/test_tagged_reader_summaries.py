"""Whole original SSA comparisons for pinned direct and tagged readers."""
import hashlib,importlib.util,json,struct,sys
from pathlib import Path
import entry_exclusion as new
from read_primitives import ReadPrimitives,EXPECTED
if not __debug__:raise RuntimeError('assertion-enabled tagged-reader controls required')
def main():
 base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=False,parents=True)
 original=base/'classification/entry_exclusion.py';assert hashlib.sha256(original.read_bytes()).hexdigest()=='a95b9d6577f8244704d6da43337aba19b3b54f81d88cb1da2cb66527ae43cdd1'
 spec=importlib.util.spec_from_file_location('generator131_original_ssa_reader',original);old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
 c=new.Classifier(base/'classification/current-source',base/'transfer-parts-v1/preparation-manifest/complete-source.bin');rows=[]
 def case(name,identifier,data,offset):
  results=[];steps=[]
  for module in [old,new]:
   vm=module.Explorer(c)
   try:
    r=vm.walk(identifier,(module.Ref(0),module.UNKNOWN if offset is None else offset),{0:(data,None if data is None else len(data))},0,True)
    assert len(r)==1 and r[0][0]=='return';value=r[0][1][0];result=('unknown',None) if value is module.UNKNOWN else ('known',value)
   except module.Uncertain:result=('unadmitted',None)
   results.append(result);steps.append(vm.steps)
  assert results[0]==results[1],(name,identifier,results)
  assert steps[1]==1
  rows.append({'case':name,'function':identifier,'input_bytes':None if data is None else len(data),'input_sha256':None if data is None else hashlib.sha256(data).hexdigest(),'offset':offset,'old_result':results[0],'new_result':results[1],'old_SSA_nodes':steps[0],'new_summary_nodes':steps[1]})
 for name,prefix in [('getr',0),('so_uget',139264),('getw',0)]:
  identifier='retain800v1_00/'+name
  for index in range(8):
   for value in range(256):
    data=bytearray(prefix+8);data[prefix+index]=value;case('byte-'+str(index)+'-'+str(value),identifier,bytes(data),0)
  for offset in [0,1,7,8,9,31]:case('pattern-offset-'+str(offset),identifier,bytes(range(32))*((prefix+63)//32+1),offset)
  for data,offset,label in [(None,0,'unknown-buffer'),(b'12345678',None,'unknown-offset'),(b'',0,'empty'),(b'1234567',0,'short'),(bytes(range(16)),(1<<64)-1,'largest-offset')]:case(label,identifier,data,offset)
  if prefix:case('wrapped-prefix',identifier,bytes(range(16)),(1<<64)-prefix)
 for index in range(8):
  for value in range(256):
   data=bytearray(139416);data[139408+index]=value;case('tagged-byte-'+str(index)+'-'+str(value),'retain800v1_00/getw',bytes(data),1<<63)
 for slots in [0,1,64,(1<<32)-1,(1<<64)-1]:
  for offset in [0,1,7,31,(1<<63)-1]:
   data=bytearray(180000);struct.pack_into('<Q',data,139280,slots)
   address=(139264+((slots*552+144)&((1<<64)-1))+offset)&((1<<64)-1)
   if address+8<=len(data):data[address:address+8]=b'8BYTEVAL'
   # A target overlapping the header changes the source slot-count input too;
   # both complete programs consume the identical resulting bytes.
   case('tagged-slots-'+str(slots)+'-offset-'+str(offset),'retain800v1_00/getw',bytes(data),(1<<63)|offset)
 for data,offset,label in [(None,1<<63,'tagged-unknown-buffer'),(None,None,'unknown-both'),(b'',1<<63,'tagged-empty'),(b'x'*139287,1<<63,'short-slots-field')]:case(label,'retain800v1_00/getw',data,offset)
 controls=[]
 for name in EXPECTED:
  identifier='retain800v1_00/'+name;program=dict(c.program);program['definitions']=dict(c.program['definitions']);d=dict(program['definitions'][identifier]);d['source']+='\n';program['definitions'][identifier]=d;rejected=False
  try:ReadPrimitives(program)
  except AssertionError:rejected=True
  assert rejected;controls.append({'function':identifier,'one_extra_source_byte_rejected':True})
 assert not c.read_primitives.handles('tensor_rng_frozen03/getr')
 report={'schema':'heptatorch.generator131.tagged-reader-source-controls.v3','status':'PASS_ALL_FULL_ORIGINAL_SSA_AND_TAGGED_READER_COMPARISONS','cases':len(rows),'old_SSA_nodes':sum(r['old_SSA_nodes'] for r in rows),'new_summary_nodes':sum(r['new_summary_nodes'] for r in rows),'source_admission':c.read_primitives.receipt,'records':rows,'negative_controls':controls,'private_RNG_getr_not_summarized':True,'allocation_success_assumed':False,'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('records','source_admission')},sort_keys=True))
if __name__=='__main__':main()
