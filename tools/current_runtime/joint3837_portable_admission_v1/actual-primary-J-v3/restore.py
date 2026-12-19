"""Restore and verify every original complete read-only J record; no native execution."""
from pathlib import Path
import argparse,base64,hashlib,json,stat,zlib
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 index=json.loads((a.package/'archive-index.json').read_bytes());encoded=(a.package/'complete-originals.json.gz.b64').read_bytes();need(pin(encoded)==index['encoded'],'whole encoded archive');packed=base64.b64decode(encoded,validate=True);need(pin(packed)==index['gzip'],'whole compressed archive')
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['raw'],'complete gzip CRC and single EOF');records=json.loads(raw);need(set(records)=={'schema','files'}and records['schema']=='heptatorch.complete-original-file-records.v1','closed archive format')
 need(len(records['files'])==len(index['files']) and len({r['path']for r in records['files']})==len(records['files']),'complete original population');a.output.mkdir(parents=True,exist_ok=False)
 decoded={}
 for row,want in zip(records['files'],index['files'],strict=True):
  need({k:row[k]for k in ('path','bytes','sha256','mode')}==want,'whole original identity');rel=Path(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and row['mode']==420,'bounded original file and mode')
  body=base64.b64decode(row['base64'],validate=True);need(pin(body)=={k:row[k]for k in ('bytes','sha256')},'whole original bytes');dest=a.output/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open('xb')as f:f.write(body)
  dest.chmod(row['mode']);need(dest.read_bytes()==body and stat.S_IMODE(dest.lstat().st_mode)==row['mode'],'complete restored byte/mode equality');decoded[row['path']]=body
 report=json.loads(decoded['admission.json']);terminal=json.loads(decoded['control/terminal.json']);runner=json.loads(decoded['control/runner.json']);need(terminal==runner,'entire original terminal records')
 need(terminal['exit_code']==0 and terminal['timeout_seconds']==1200 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'entire actual terminal')
 for k in ('stdout','stderr'):need(pin(decoded['control/runner.'+k])==dict(bytes=terminal[k+'_bytes'],sha256=terminal[k+'_sha256']),'entire actual streams')
 need(report['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and report['units']==31 and report['products_per_side']==66 and report['processes']==64 and report['external_call_sites']==31560 and report['original_global_patch_capacity']==32768 and report['audit']==dict(process_attempts=0,Torch_import_attempts=0),'actual admitted finite scope')
 for flag in ('new_native_executed','Torch_executed','new_numeric_qualification_granted','original14_qualified','original35_qualified','full_PyTorch_rewrite_complete'):need(report[flag]is False,'no qualification widening')
 need(len(report['inputs'])==1317 and report['complete_byte_cache_statistics']==dict(paths=1317,unique_contents=600,path_bytes=551279112,unique_bytes=251648042,all_sharing_required_whole_byte_equality=True),'actual complete ledger and exact byte sharing')
 summary=dict(status='PASS_COMPLETE_ORIGINAL_RECORDS_RESTORED_ONLY',originals=len(records['files']),original_bytes=sum(r['bytes']for r in index['files']),report=pin(decoded['admission.json']),exit_code=terminal['exit_code'],elapsed_seconds=terminal['elapsed_seconds'],original_timeout_seconds=1200,inputs=len(report['inputs']),audit=report['audit'],native=report['native'],source=report['source'],resource=json.loads(decoded['control/resource-after.json']),new_admission_executed=False,new_native_executed=False,Torch_executed=False)
 print(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
