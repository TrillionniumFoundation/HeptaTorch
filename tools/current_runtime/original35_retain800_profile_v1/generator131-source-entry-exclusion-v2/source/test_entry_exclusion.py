import hashlib,json,pathlib,shutil,struct,sys,tempfile
from analysis_derivation import derive,verify_derived_reader
from entry_exclusion import Classifier,Explorer,Hold,Uncertain
import source_graph

def main():
 b=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
 c=Classifier(b/'classification/current-source',b/'transfer-parts-v1/preparation-manifest/complete-source.bin')
 valid=struct.pack('<4Q',3978420459511174216,0,32,1)
 invalid=struct.pack('<4Q',3978420459511174216,0,0,1)
 cases=[]
 def case(name,body,owner,capacity,wanted):
  result=c.analyze(body,owner,capacity);assert result['status']==wanted,(name,result)
  cases.append({'name':name,'body_hex':body.hex(),'owner_hex':owner.hex(),'capacity':capacity,'result':result})
 for cap in [0,1,31]:case('valid-tensor-short-capacity-'+str(cap),valid,b'',cap,'PROVED_NO_CORE_ENTRY')
 for cap in [32,64,None]:case('valid-tensor-allocation-unresolved-'+str(cap),valid,b'',cap,'HOLD_ENTRY_OR_ALLOCATION_PATH')
 for cap in [32,64,None]:case('invalid-tensor-envelope-'+str(cap),invalid,b'',cap,'PROVED_NO_CORE_ENTRY')
 case('generator-request',b'HTCGEN01',b'',None,'PROVED_NO_CORE_ENTRY')
 case('generator-owner',valid,b'HTCGST01',None,'PROVED_NO_CORE_ENTRY')
 for size in [1,7,8,139271]:case('invalid-owner-size-'+str(size),valid,b'x'*size,None,'PROVED_NO_CORE_ENTRY')
 core_getr=c.program['exports']['getr'];rng_getr=c.program['modules']['tensor_rng_frozen03']['definitions']['getr']['id'];assert core_getr!=rng_getr
 assert c.resolve('tensor_generator_owners01/step','getr')==core_getr and c.resolve('tensor_rng_frozen03/rng_seed','getr')==rng_getr
 closed={}
 for name,count in [('generator_step',31),('mux_refuse_generator',12),('mux_refuse_tensor',20)]:
  members=source_graph.closure(c.program,'tensor_generator_owners01/'+name);assert len(members)==count and c.entry not in members;closed[name]=members
 strict_rejected=False
 try:c.classify(valid,b'',64)
 except Hold:strict_rejected=True
 assert strict_rejected
 limit=Explorer(c);limit.steps=4096;limit_rejected=False
 try:limit.tick()
 except Hold:limit_rejected=True
 assert limit_rejected
 unknown_rejected=False
 try:Explorer(c).operation({'op':'unknown.operation','meta':{},'outputs':[('v','u64')]},(0,1),{})
 except Uncertain:unknown_rejected=True
 assert unknown_rejected
 original=(b/'classification/process_population.py').read_bytes();new=derive(original);assert verify_derived_reader(original,new) and not verify_derived_reader(original,new+b'\n')
 (out/'new_analysis_reader.py').write_bytes(new)
 controls=[]
 with tempfile.TemporaryDirectory(prefix='g131-source-negative-',dir=str(b)) as temporary:
  root=pathlib.Path(temporary)/'sources';shutil.copytree(b/'classification/current-source',root)
  owners=root/'owners.hepta';raw=owners.read_bytes();changed=raw.replace(b'{"value":3544425623395193928}',b'{"value":3544425623395193929}',1);assert changed!=raw
  owners.chmod(0o600);owners.write_bytes(changed);(out/'negative-owner-pin.hepta').write_bytes(changed);rejected=False
  try:Classifier(root,b/'transfer-parts-v1/preparation-manifest/complete-source.bin')
  except AssertionError:rejected=True
  assert rejected;controls.append({'name':'complete-owner-source-mutation-rejected','sha256':hashlib.sha256(changed).hexdigest(),'rejected':True});owners.write_bytes(raw)
  rng=root/'rng03.hepta';raw=rng.read_bytes();changed=raw.replace(b'exports(rng_seed,',b'exports(getr,rng_seed,',1);assert changed!=raw
  rng.chmod(0o600);rng.write_bytes(changed);(out/'negative-duplicate-export.hepta').write_bytes(changed);rejected=False
  try:source_graph.derive(root)
  except AssertionError as exc:rejected='duplicate export' in str(exc)
  assert rejected;controls.append({'name':'private-getr-export-collision-rejected','sha256':hashlib.sha256(changed).hexdigest(),'rejected':True})
 report={'schema':'heptatorch.generator131.source-entry-exclusion.controls.v1','status':'PASS_ACTUAL_SOURCE_EXCLUSION_WITNESSES_AND_FAIL_CLOSED_CONTROLS','source':c.source_summary,'cases':cases,'closed_no_entry_subgraphs':closed,'negative_controls':controls,'strict_classifier_rejects_unresolved_allocation':strict_rejected,'unchanged_step_limit_rejects_exhaustion':limit_rejected,'unknown_operation_rejected':unknown_rejected,'new_reader_whole_inverse_passed':True,'original_reader_unchanged':True,'original_reader_sha256':hashlib.sha256(original).hexdigest(),'new_analysis_reader_sha256':hashlib.sha256(new).hexdigest(),'general_classifier_complete':False,'classification_pending':True,'native_or_Torch_executed':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':report['status'],'cases':len(cases),'negative_controls':len(controls),'new_reader_bytes':len(new),'new_reader_sha256':report['new_analysis_reader_sha256'],'general_classifier_complete':False},sort_keys=True))
if __name__=='__main__':main()
