"""Recreate exactly the previously qualified source bytes after volume loss.
This is a separate source-only recheck. Historical and current reports are kept
separately; no native process is started and no historical physical version is inferred.
"""
from pathlib import Path
import hashlib,json,os,time
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/source')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();old_report=(WORK/'SOURCE_PREPARATION_REPORT.json').read_bytes()
 assert pin(old_report)==dict(bytes=48967,sha256='d1c7313618bbac50a82b8af6fad00ab23ba6f1c339f5a5c03eeb40a05aa317d2')
 original=json.loads(old_report)
 for name,expected in [('CANDIDATE.hepta',dict(bytes=6916,sha256='e4e0539acec1b33c31ff96e0d546ebfe093745a4ba6d7020d972aef3dcb448a8')),('COMPLETE_CANDIDATE_RELATION.json',dict(bytes=30439,sha256='5f3d1a2b971df67c59e348d461d8c7bfdf2a5e35beb2553e31f686b87e1fb2df'))]:
  b=(WORK/name).read_bytes();assert pin(b)==expected
  with(ROOT/name).open('xb')as f:f.write(b)
 script=(WORK/'PREPARE_SOURCE.py').read_bytes()
 assert pin(script)=={"bytes":11173,"sha256":"46eaa2497b3b5ce7d3ad9af0b8fb22e54674d47d012f59c4c3f8dbcfe2eb710b"}
 ns=dict(__name__='independent_exact_source_byte_recovery',__file__=str(WORK/'PREPARE_SOURCE.py'))
 exec(compile(script,str(WORK/'PREPARE_SOURCE.py'),'exec'),ns);ns['ROOT']=ROOT
 assert ns['main']()==0
 current=(OUT/'REPORT.json').read_bytes();now=json.loads(current)
 assert now['status']==original['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY'
 assert now['all113_prepared_files']==original['all113_prepared_files']
 assert now['source_summary']==original['source_summary']and now['profile']==original['profile']
 assert now['whole_source_inverse']==original['whole_source_inverse']and now['whole_source_inverse_gzip']==original['whole_source_inverse_gzip']
 comparisons=[]
 for name,p in original['all113_prepared_files'].items():
  b=(OUT/'package'/name).read_bytes();assert pin(b)==p;comparisons.append(dict(name=name,**p,entire_original_bytes_equal=True))
 with(OUT/'RECOVERY_SOURCE_RECHECK_REPORT.json').open('xb')as f:f.write(current)
 with(OUT/'REPORT.json').open('wb')as f:f.write(old_report)
 assert(OUT/'REPORT.json').read_bytes()==old_report
 result=dict(schema='heptatorch.physical-cursor.u8-increments.complete-original-source-byte-recovery.v2',status='PASS_ALL_ORIGINAL113_SOURCE_BYTES_EXACT',original_source_report=pin(old_report),current_source_only_recheck_report=pin(current),all113_complete_files=sorted(comparisons,key=lambda x:x['name']),original_profile=original['profile'],original_whole_source_inverse=original['whole_source_inverse'],original_whole_source_inverse_gzip=original['whole_source_inverse_gzip'],original_source_summary_equal=True,source_only_check_executed=True,native_executed=False,historical_output_versions_not_claimed=True,original_report_restored_from_persistent_actual_observation=True,current_recheck_report_separately_retained=True,elapsed_seconds=time.monotonic()-start)
 (ROOT/'ACTUAL_SOURCE_BYTE_RECOVERY_REPORT.json').write_bytes(enc(result));print(json.dumps(dict(status=result['status'],files=len(comparisons),elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
