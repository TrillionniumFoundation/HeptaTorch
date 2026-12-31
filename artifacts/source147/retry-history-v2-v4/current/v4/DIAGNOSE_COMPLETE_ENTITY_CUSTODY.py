"""Diagnose every current destination using complete unchanged original byte pins.

No original file, entity declaration, verifier, or qualification is modified.
"""
import hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r56-current110-source147-controls-v4'
OUT=H+'/r56-current110-source147-entity-diagnosis-v1'
CONFIG=dict(path=STAGE+'/MODEL_ENTITY_BINDING.json',bytes=1605,sha256='bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1')
RELATION=dict(path=STAGE+'/MODEL_ENTITY_RELOCATION.py',bytes=21986,sha256='d258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));signal.alarm(90)
 started=time.monotonic_ns();cpu=time.process_time_ns()
 raw=Path(RELATION['path']).read_bytes();assert pin(raw)=={k:RELATION[k]for k in['bytes','sha256']}
 M=types.ModuleType('_entire_original300_entity_diagnosis');M.__file__=RELATION['path'];exec(compile(raw,M.__file__,'exec'),M.__dict__)
 relation=M.Relocation(CONFIG);configuration=relation.configuration
 aliasraw,aliasentity=M.stable_read(configuration['aliases']['path'],configuration['aliases']);aliases=M.parse(aliasraw)
 copyraw,copyentity=M.stable_read(configuration['copy_custody']['path'],configuration['copy_custody']);copydoc=M.parse(copyraw)
 assert len(aliases['aliases'])==1046 and len(relation.rows)==300
 first={};reads=[]
 for item in aliases['aliases']:
  actual,logical=item['actual'],item['logical'];body,entity=M.stable_read(actual['path'],actual)
  assert pin(body)==M.ident(logical)and logical['path']not in first
  record=dict(logical=logical,actual=actual,observed_actual_entity=entity,complete_bytes=pin(body),whole_original_stable_read=True)
  first[logical['path']]=record;reads.append(record)
 differences=[];relations=[];fields={}
 for logical,row in relation.rows.items():
  record=first[logical];assert record['actual']==row['actual']and record['logical']==row['logical']
  current=record['observed_actual_entity'];changed={k:dict(previous=row['actual_entity'][k],observed=current[k],difference=current[k]-row['actual_entity'][k])for k in M.ACTUAL_FIELDS if row['actual_entity'][k]!=current[k]}
  result=dict(logical=row['logical'],actual=row['actual'],old_destination_entity=row['actual_entity'],current_destination_entity=current,changed_fields=changed,complete_bytes_equal=True)
  relations.append(result)
  if changed:
   differences.append(result)
   for k in changed:fields[k]=fields.get(k,0)+1
 final=[]
 for item in aliases['aliases']:
  actual,logical=item['actual'],item['logical'];body,entity=M.stable_read(actual['path'],actual);r=first[logical['path']]
  assert pin(body)==r['complete_bytes']and entity==r['observed_actual_entity'];final.append(dict(logical=logical['path'],actual=actual['path'],entity=entity,complete_bytes=pin(body),whole_original_stable_read=True))
 relation.check_documents();assert M.stable_read(configuration['aliases']['path'],configuration['aliases'])==(aliasraw,aliasentity)and M.stable_read(configuration['copy_custody']['path'],configuration['copy_custody'])==(copyraw,copyentity)
 assert Path(RELATION['path']).read_bytes()==raw
 report=dict(schema='heptatorch.original300.complete-destination-entity-diagnosis.v1',status='COMPLETE_ALL1046_BYTES_AND_CURRENT_ENTITIES_DIAGNOSED_ONLY',configuration=CONFIG,original_relation=RELATION,original_configuration=configuration,old_copy_custody=dict(configuration['copy_custody'],whole_utf8=copyraw.decode()),configuration_document_reads=relation.document_reads,independent_original_binding_read=relation.binding_read,original300_rows=relations,all1046_initial_reads=reads,all1046_final_reads=final,alias_file_count=1046,original_file_count=300,original_bytes=97308752,complete_alias_bytes=sum(x['complete_bytes']['bytes']for x in reads),all1046_bytes_equal_original_pins=True,all1046_actual_entities_stable_across_two_complete_reads=True,old_destination_mismatch_count=len(differences),changed_entity_fields=fields,all_changed_destinations=differences,source_model_or_compiler_executed=False,old_files_modified=False,old_entity_authority_changed=False,full_SOURCE_admission=None,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-started)
 out=Path(OUT);assert not out.exists();out.mkdir();body=enc(report)
 for name,b in [('REPORT.json',body),('REPORT.json.zlib',zlib.compress(body,9))]:
  with(out/name).open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
  assert(out/name).read_bytes()==b
 signal.alarm(0)
 print(json.dumps(dict(status=report['status'],report=dict(path=str(out/'REPORT.json'),**pin(body)),compressed=dict(path=str(out/'REPORT.json.zlib'),**pin((out/'REPORT.json.zlib').read_bytes())),original300=300,complete1046=1046,complete_alias_bytes=report['complete_alias_bytes'],old_destination_mismatch_count=len(differences),changed_entity_fields=fields,first_three_differences=differences[:3],source_model_or_compiler_executed=False),sort_keys=True))
if __name__=='__main__':main()
