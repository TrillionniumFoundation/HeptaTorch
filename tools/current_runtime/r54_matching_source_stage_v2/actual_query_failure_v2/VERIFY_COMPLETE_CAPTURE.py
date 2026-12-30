"""Whole original MCP receipts and exact integer verification; no H execution."""
import base64,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).parent
REMOTE='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source-proposal-v2/query-group-child'
EXPECTED={'ACTUAL.json':(5640,'ba61d67cbfe82ecc085b32f44459c9d4331122e4ab08741ead65778f6c2d9188'),'WAIT4.json':(2317,'4747f1c71123147147ee8fd15ee12bf1034b5e0ab9f1114cb0a9b00a9e017943'),'stdout.log':(325,'ae6ec7fa5dc0f4ae5b739583270aa776cb7750c00837ac55d4c7192e5efa5a0e'),'stderr.log':(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def row(p):
 b=p.read_bytes();return dict(name=p.relative_to(HERE).as_posix(),path=str(p),**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(name,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p=HERE/name
 if p.exists():need(p.read_bytes()==b,'create-only existing output')
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return row(p)
def main():
 originals={}
 for name,(size,digest)in EXPECTED.items():
  b=(HERE/name).read_bytes();a=(HERE/'raw'/(name+'.info.before.raw.json')).read_bytes();z=(HERE/'raw'/(name+'.info.after.raw.json')).read_bytes()
  x=json.loads(a);page=json.loads((HERE/'raw'/(name+'.page.0000.raw.json')).read_bytes())
  need(a==z and x['path']==REMOTE+'/'+name and x['size']==size and x['sha256']==digest,'whole exact unchanged before/after metadata')
  need(pin(b)==dict(bytes=size,sha256=digest),'whole body fixed identity')
  need(page['path']==x['path']and page['version']==x['version']and page['size']==size and page['offset']==0 and page['next_offset']==size and page['eof']is True,'whole version-pinned page')
  need(base64.b64decode(page['data_base64'],validate=True)==b and page['chunk_sha256']==digest,'complete original page decode')
  originals[name]=dict(path=x['path'],**pin(b),version=x['version'])
 a=json.loads((HERE/'ACTUAL.json').read_bytes());w=json.loads((HERE/'WAIT4.json').read_bytes());s=json.loads((HERE/'stdout.log').read_bytes())
 need(a['status']=='FAIL_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP'and a['exit_code']==w['exit_code']==1 and w['status']==256,'known actual child failure')
 need(w['both_streams_EOF']is True and w['terminated_by_parent']is False and w['cancelled_due_to_parent_failure']is False,'complete normal failed child capture')
 need(a['error']['type']=='AssertionError'and a['error']['message']=='unknown input path is not an owned output /home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1/candidate','exact adapter rejection')
 for item in(a['initial_memory'],w['memory_at_launch'],w['memory_at_collection']):need(item['events']['oom']==item['events']['oom_kill']==item['events']['oom_group_kill']==0,'zero recorded OOM counters')
 for n in('stdout','stderr'):need(w[n]=={k:originals[n+'.log'][k]for k in('path','bytes','sha256')},'whole wait4 stream link')
 need(s['actual']=={k:originals['ACTUAL.json'][k]for k in('path','bytes','sha256')}and s['status']==a['status'],'whole stdout actual link')
 need(a['outer_resource']==dict(memory_max_bytes=2147483648,timeout_seconds=180)and a['native_executed']is False and a['compiler_executed']is False,'original resource and scope')
 put('COMPLETE_CAPTURE_REVIEW.json',dict(schema='r54.matching-inspection.actual-query-path-failure-capture.v1',status='COMPLETE_ACTUAL_QUERY_CHILD_FAILURE_ONLY',original_files=originals,original_MCP_texts=12,all_whole_pages_redecoded=True,whole_before_after_metadata_equal=True,unsafe_ns_parsed_as_exact_Python_integers=True,error=a['error'],elapsed_ns=a['elapsed_ns'],cpu_ns=a['cpu_ns'],actual_exit_code=1,both_streams_EOF=True,recorded_oom_counters_all_zero=True,resource=a['outer_resource'],full_SOURCE_admission=None,cold_qualification=None,native_qualification=None,H_process_launched=False,Git_published=False))
 files=[row(p)for p in sorted(HERE.rglob('*'))if p.is_file()and p.name!='COMPLETE_LOCAL_LEDGER.json']
 print(json.dumps(put('COMPLETE_LOCAL_LEDGER.json',dict(schema='r54.complete-local-immutable-capture-ledger.v1',status='COMPLETE_LOCAL_VERIFIED_PENDING_GIT_PUBLICATION',files=files,count=len(files),total_bytes=sum(r['bytes']for r in files),all_local_files_completely_read=True,Git_published=False,root_outer_failure_ledger='/dev/shm/heptatorch-d5c0a953b5f8-work/root/source-v2-actual-failure/COMPLETE_LOCAL_LEDGER.json',full_SOURCE_admission=None)),sort_keys=True))
if __name__=='__main__':main()
