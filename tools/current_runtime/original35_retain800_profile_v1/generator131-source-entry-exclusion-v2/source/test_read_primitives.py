"""Compare admitted summaries against the retained full SSA interpreter."""
import hashlib,importlib.util,json,sys
from pathlib import Path
import entry_exclusion as new
import model_derivation
from read_primitives import ReadPrimitives,EXPECTED
if not __debug__:raise RuntimeError('assertion-enabled primitive controls required')
def main():
 base=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
 old_path=base/'classification/entry_exclusion.py';old_raw=old_path.read_bytes()
 assert model_derivation.verify(old_raw,Path(new.__file__).read_bytes())
 spec=importlib.util.spec_from_file_location('generator131_retained_v1',old_path);old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
 c=new.Classifier(base/'classification/current-source',base/'transfer-parts-v1/preparation-manifest/complete-source.bin')
 rows=[];count=0;original_steps=0;new_steps=0
 def compare(identifier,data,offset,name):
  nonlocal count,original_steps,new_steps
  a=old.Explorer(c);b=new.Explorer(c)
  try:
   ar=a.walk(identifier,(old.Ref(0),old.UNKNOWN if offset is None else offset),{0:(data,None if data is None else len(data))},0,True)
   av=ar[0][1][0];ak='unknown' if av is old.UNKNOWN else 'known';assert len(ar)==1 and ar[0][0]=='return'
  except old.Uncertain:ak='unadmitted';av=None
  try:
   br=b.walk(identifier,(new.Ref(0),new.UNKNOWN if offset is None else offset),{0:(data,None if data is None else len(data))},0,True)
   bv=br[0][1][0];bk='unknown' if bv is new.UNKNOWN else 'known';assert len(br)==1 and br[0][0]=='return'
  except new.Uncertain:bk='unadmitted';bv=None
  assert ak==bk and (ak!='known' or av==bv),(identifier,name,ak,bk,av,bv)
  assert b.steps==1 and b.primitive_calls=={identifier:1};count+=1;original_steps+=a.steps;new_steps+=b.steps
  rows.append({'function':identifier,'name':name,'input_bytes':None if data is None else len(data),'input_sha256':None if data is None else hashlib.sha256(data).hexdigest(),'offset':offset,'classification':ak,'value':av if ak=='known' else None,'original_SSA_steps':a.steps,'new_summary_steps':b.steps})
 for identifier,(_,_,prefix,_) in EXPECTED.items():
  # Eight disjoint byte positions, all 256 values at each position. This checks
  # the finite byte/shift basis; the source-loop derivation establishes its scope.
  for position in range(8):
   for value in range(256):
    raw=bytearray(prefix+8);raw[prefix+position]=value
    compare(identifier,bytes(raw),0,'byte-'+str(position)+'-value-'+str(value))
  for offset in [0,1,7,8,9,31]:compare(identifier,bytes(range(32))*((prefix+63)//32+1),offset,'pattern-offset-'+str(offset))
  compare(identifier,None,0,'unknown-buffer');compare(identifier,b'12345678',None,'unknown-offset')
  compare(identifier,b'',0,'empty-read');compare(identifier,b'1234567',0,'short-read')
  compare(identifier,bytes(range(16)),(1<<64)-prefix if prefix else (1<<64)-1,'wrapping-address')
  compare(identifier,bytes(range(16)),(1<<64)-1,'largest-offset')
 controls=[]
 for identifier in EXPECTED:
  modified=dict(c.program);modified['definitions']=dict(c.program['definitions']);d=dict(modified['definitions'][identifier]);d['source']=d['source']+'\n';modified['definitions'][identifier]=d
  rejected=False
  try:ReadPrimitives(modified)
  except AssertionError:rejected=True
  assert rejected;controls.append({'function':identifier,'control':'one-extra-source-byte-rejected','rejected':True})
 assert not c.read_primitives.handles('tensor_rng_frozen03/getr')
 assert model_derivation.verify(old_raw,Path(new.__file__).read_bytes()) and not model_derivation.verify(old_raw,Path(new.__file__).read_bytes()+b'\n')
 report={'schema':'heptatorch.generator131.read-summary-controls.v2','status':'PASS_FULL_PINNED_SOURCE_READ_SUMMARIES_AGAINST_RETAINED_SSA_INTERPRETER','cases':count,'original_SSA_steps':original_steps,'new_summary_steps':new_steps,'source_admission':c.read_primitives.receipt,'records':rows,'negative_controls':controls,'private_RNG_getr_not_summarized':True,'whole_model_inverse_passed':True,'numeric_budget':4096,'numeric_depth_bound':128,'budget_unit_change_explicit':True,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('records','source_admission')},sort_keys=True))
if __name__=='__main__':main()
