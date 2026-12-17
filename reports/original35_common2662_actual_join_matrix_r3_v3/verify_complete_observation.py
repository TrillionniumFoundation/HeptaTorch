"""Verify the full lossless observation and all matrix source bytes after Git restore."""
import copy, hashlib, json, lzma
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def verify(directory):
 directory=Path(directory);matrix=json.loads((directory/'matrix.json').read_bytes())
 assert matrix['groups_total']==35 and matrix['cases_total']==16365 and matrix['standalone_actual_completed_groups']==21 and matrix['standalone_actual_completed_cases']==12420
 assert not matrix['all35_qualified'] and not matrix['all35_actual_coordinator_executed'] and matrix['full_project_status']=='HOLD'
 for name,identity in matrix['source_observations'].items():assert pin((directory/name).read_bytes())==identity,name
 identity=json.loads((directory/'lossless-observation-identities.json').read_bytes())
 compressed=(directory/'complete-observer-result.json.xz').read_bytes();assert pin(compressed)==identity['packed']
 decoder=lzma.LZMADecompressor();full=decoder.decompress(compressed);assert decoder.eof and not decoder.unused_data and pin(full)==identity['full']
 original=json.loads(full);assert original['complete_report_files']==27 and original['complete_original_report_bytes']==208916206
 projected=copy.deepcopy(original)
 for row in projected['reports'].values():
  for shape in row['large_objects'].values():
   for field in ('scalars','nested_counts'):
    if field in shape and len(shape[field])>100:
     value=shape.pop(field);shape[field+'_canonical_json_sha256']=pin(enc(value))['sha256'];shape[field+'_complete_count']=len(value)
 projected['full_lossless_observation']=dict(**identity['full'],path=identity['complete_observation_path'],compressed_path=identity['compressed_observation_path'],compressed=identity['packed'])
 projection=(directory/'actual-complete-reports-observation.json').read_bytes();assert pin(projection)==identity['projection'] and enc(projected)==projection
 addenda=[json.loads((directory/name).read_bytes()) for name in ['actual-cat4-complete-reports.json','actual-hist51-sum17-complete-reports.json']]
 assert original['complete_report_files']+sum(x['complete_report_files'] for x in addenda)==40
 assert original['complete_original_report_bytes']+sum(x['complete_original_report_bytes'] for x in addenda)==265482909
 return dict(status='PASS_COMPLETE40_REPORT_OBSERVATIONS_AND_ALL_FROZEN_MATRIX_SOURCE_BYTES',full_observation=pin(full),compressed=pin(compressed),
  complete_original_report_files=40,complete_original_report_bytes=265482909,projection_recomputed_from_complete_lossless_observation=True,
  fixed_groups=35,fixed_cases=16365,completed_distinct_scopes=21,completed_cases=12420,all35_qualified=False,full_project_status='HOLD')
if __name__=='__main__':print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True))
