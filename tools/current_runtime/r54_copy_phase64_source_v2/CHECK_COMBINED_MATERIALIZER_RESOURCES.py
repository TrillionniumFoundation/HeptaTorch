"""One full local derive under the original CPU/alarm/address-space limits.

Only the physical reader path is mapped to already verified local source bytes.
No materialization, H execution, compiler, or native child is started.
"""
import ast,hashlib,json,resource,signal,sys,time,types
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
M=Path('/tmp/heptatorch-copy-materialization-prepared-v2')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 begin=time.monotonic();cpu=time.process_time()
 raw=(M/'MATERIALIZE_SOURCE110.py').read_bytes();ns=dict(__name__='_local_bounded_derive',__file__=str(M/'MATERIALIZE_SOURCE110.py'));exec(compile(raw,ns['__file__'],'exec'),ns)
 packet_raw=(M/'PACKET.json').read_bytes();need(pin(packet_raw)==ns['PACKET_PIN'],'complete original packet bound')
 packet=json.loads(packet_raw);q=packet['request'];relation=json.loads((HERE/'COMPLETE110_RELATION.json').read_bytes())
 metadata={q[k]['path']:(HERE/n).read_bytes()for k,n in [('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json')]}
 steps={r['path']:r for r in relation['whole_file_edits']+relation['client_edits']}
 manifest=json.loads((HERE/'MANIFEST_WHOLE_INVERSE.json').read_bytes())
 base=Path('/tmp/heptatorch-numeric-copy-entry-v1/candidate');prefix=str(Path(q['source_index']['path']).parent)+'/candidate/'
 records=[]
 def read(row):
  if row['path']in metadata:b=metadata[row['path']]
  else:
   need(row['path'].startswith(prefix),'one exact local source-reader mapping');n=row['path'][len(prefix):];b=(base/n).read_bytes()
   if n in steps:
    e=steps[n];a,z=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(b)==e['whole_after']and b[at:at+len(z)]==z,'local exact source inverse');b=b[:at]+a+b[at+len(z):];need(pin(b)==e['whole_before'],'local old whole source')
   if n=='source82/tools/current_runtime/source/manifest.json':b=manifest['before_utf8'].encode()
  need(pin(b)=={k:row[k]for k in ('bytes','sha256')},'every complete mapped source identity');records.append(dict(input=row,result=pin(b)));return b
 files,proof=ns['derive'](read,packet)
 need({n:pin(b)for n,b in files.items()}==ns['EXPECTED_OUTPUTS'],'all120 complete prepared output bytes')
 for n in ('SOURCE_INDEX.json','ORIGIN_SOURCE_INDEX.json'):
  need(json.loads(files[n])['external_calls']==26477,'current complete external-call metadata '+n)
 need(len(records)==228 and len(proof['whole_input_rows'])==114,'complete114 first and final reads')
 report=dict(status='PASS_FULL_LOCAL_DERIVE_ORIGINAL_RESOURCES',controller=pin(raw),packet=pin(packet_raw),
  cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-begin,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  limits=dict(cpu_seconds=15,alarm_seconds=30,address_space_bytes=268435456),complete114_inputs=proof['whole_input_rows'],all228_read_records=records,
  all120_output_rows={n:pin(b)for n,b in files.items()},original64_gate=proof['original64_gate_executed'],all14_limits=proof['original_limits'],
  after_counts=proof['after_counts'],local_reader_mapping_only=True,H_execution=False,native_execution=False,native_qualification=None)
 signal.alarm(0);r=enc(report);(M/'LOCAL_BOUNDED_DERIVE_REPORT.json').write_bytes(r)
 print(json.dumps(dict(status=report['status'],cpu_seconds=report['cpu_seconds'],elapsed_seconds=report['elapsed_seconds'],max_rss_kib=report['max_rss_kib'],report=pin(r)),sort_keys=True))
if __name__=='__main__':main()
