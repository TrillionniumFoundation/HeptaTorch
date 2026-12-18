"""Independently join the complete saved A6075 gzip and stream all original bytes."""
from pathlib import Path
import codecs,hashlib,json,os,stat,time,zlib
ROOT=Path('/dev/shm/heptatorch-noalias-A6075-final-readback-c10d-v3')
BASE=ROOT/'reports/portable_f64_factory3485_noalias_cold_v1/desktop-cold-A-v1/independent-bind-v2/complete-original-v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
GZIP=(11967718,'694ac6e7478e648f4c4ccf037c17edbb6f17fb7980928c93321adb5f173db284')
RAW=(288169229,'f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda')
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p,'ordinary restored file')
 return {k:getattr(s,k)for k in FIELDS}
def read(p):
 before=ident(p);b=p.read_bytes();need(ident(p)==before and len(b)==before['st_size'],'complete stable read')
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(before['st_mode']),physical_identity=before)
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:need(k not in d,'duplicate JSON key');d[k]=v
  return d
 def bad(v):raise ValueError('non-finite '+v)
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def run():
 start=time.monotonic();inputs={}
 def bound(rel):
  p=BASE/rel;b,row=read(p);inputs[str(p)]=row;return b
 m=parse(bound('original-gzip/parts.json'))
 need((m['bytes'],m['sha256'])==GZIP and len(m['parts'])==23,'fixed complete part census')
 archive=parse(bound('original-archive/report.json'));transfer=parse(bound('transport-v2/actual/report.json'))
 need(archive['status']=='PASS_COMPLETE_ORIGINAL_COLD_A_BINDING_ARCHIVE_ONLY'and transfer['status']=='PASS_COMPLETE_EXISTING_GZIP_PARTS_AND_METADATA_PRESERVED','original unchanged success')
 need(archive['archive']['physical_identity']==transfer['source_physical'],'exact full integer original physical fields')
 need(archive['archive']['version']==m['source_version']=='2050:44207350:11967718:1797617010516355818:1797617010516355818','original immutable source version')
 need((archive['complete_decoded_bytes'],archive['complete_decoded_sha256'])==RAW and archive['every_decompressed_byte_compared_with_original']is True,'original full comparison')
 need(archive['binding_reader_reexecuted']is False and transfer['binding_reader_executed']is False and transfer['original_job_restarted']is False,'custody scope')
 need(len(transfer['processes'])==49 and all(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 and not p['timed_out']for p in transfer['processes']),'all 49 original complete transport processes')
 need(parse(bound('transport-v2/actual/stdout'))==transfer and bound('transport-v2/actual/stderr')==b'','complete raw process output')
 out=ROOT/'independent-readback-v1';out.mkdir(exist_ok=False)
 joined=out/'complete-original-binding.json.gz';joined_hash=hashlib.sha256();offset=0;part_rows=[]
 need(set(p.name for p in (ROOT/'parts').iterdir())=={r['path']for r in m['parts']},'complete independent part directory')
 with joined.open('xb')as dst:
  for n,row in enumerate(m['parts']):
   need(row['path']=='gzip-part-%03d.bin'%n and row['offset']==offset and 0<row['bytes']<=524288,'ordered bounded part')
   p=ROOT/'parts'/row['path'];b,r=read(p);inputs[str(p)]=r
   need((len(b),sha(b))==(row['bytes'],row['sha256'])and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha1'],'whole part byte and Git identity')
   dst.write(b);joined_hash.update(b);offset+=len(b);part_rows.append(dict(path=row['path'],**r))
 joined.chmod(0o644);need((offset,joined_hash.hexdigest())==GZIP,'entire independent joined gzip')
 before=ident(joined);d=zlib.decompressobj(31);state=hashlib.sha256();packed=hashlib.sha256();raw_count=packed_count=0
 utf8=codecs.getincrementaldecoder('utf-8')('strict')
 with joined.open('rb')as stream:
  while block:=stream.read(65536):
   packed.update(block);packed_count+=len(block);pending=block
   while pending:
    raw=d.decompress(pending,1<<20);state.update(raw);raw_count+=len(raw);utf8.decode(raw,final=False)
    need(raw_count<=RAW[0]and not d.unused_data,'no trailing or concatenated gzip data')
    pending=d.unconsumed_tail
  tail=d.flush();need(len(tail)<=1<<20,'bounded final decoded tail');state.update(tail);raw_count+=len(tail);utf8.decode(tail,final=True)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete gzip CRC and unique EOF')
 need((packed_count,packed.hexdigest())==GZIP and(raw_count,state.hexdigest())==RAW,'all original compressed and decoded bytes')
 need(ident(joined)==before,'joined gzip unchanged')
 for path,row in inputs.items():need(read(Path(path))[1]==row,'every complete restored input unchanged')
 report=dict(schema='heptatorch.noalias3485.original-cold-A-independent-gzip-readback.v1',status='PASS_COMPLETE_ORIGINAL_GZIP_AND_ALL288169229_DECODED_BYTES',
  source_git_ref='b39f5f17e04b7344bdb20ad5d1e2118d4d72c783',source_version=m['source_version'],
  original_archive_job='1a28a529ab9-774e-6075',file_transport_job='1a28aa8b384-774e-6368',
  part_count=len(part_rows),parts=part_rows,joined_gzip=read(joined)[1],joined_path=str(joined),
  decoded_bytes=raw_count,decoded_sha256=state.hexdigest(),complete_CRC_single_EOF=True,complete_UTF8=True,
  original_integer_physical_records_equal=True,all_restored_inputs_before_after_equal=True,restored_inputs=inputs,
  local_physical_records_are_new_copies=True,original_binding_reexecuted=False,original_archive_reexecuted=False,
  compiler_executed=False,Torch_executed=False,HIA_executed=False,plain_288MB_copy_written=False,
  independent_binding_report_semantics_reexecuted=False,numerical_qualification_transferred=False,
  elapsed_seconds=time.monotonic()-start)
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with (out/'report.json').open('xb')as f:f.write(raw)
 need(read(out/'report.json')[0]==raw,'complete verification report readback')
 print(json.dumps(dict(status=report['status'],gzip_bytes=offset,gzip_sha256=joined_hash.hexdigest(),decoded_bytes=raw_count,decoded_sha256=state.hexdigest(),report_bytes=len(raw),report_sha256=sha(raw),elapsed_seconds=report['elapsed_seconds'])))
if __name__=='__main__':run()
