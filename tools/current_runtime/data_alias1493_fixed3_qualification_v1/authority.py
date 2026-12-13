"""Complete pure readback of original recorded H requests and both raw streams."""
from common import require, parse, sha, canonical

def original_sdk_text(sdk):
 require(type(sdk)is dict and sdk.get('isError')is not True,'successful original SDK envelope')
 blocks=sdk.get('content')
 require(type(blocks)is list and len(blocks)==1 and blocks[0].get('type')=='text'
         and type(blocks[0].get('text'))is str,'one original complete JSON SDK text')
 return blocks[0]['text']

def project_reference(record):
 require(len(record['terminal_records'])==len(record['output_records'])==1,'one recorded complete reference terminal and page')
 return dict(request=record['request'],job_id=record['job_id'],
  launch_raw=original_sdk_text(record['launch_SDK']),
  terminal_raw=original_sdk_text(record['terminal_records'][0]['SDK']),
  output_pages_raw=[original_sdk_text(record['output_records'][0]['SDK'])])

def complete(authority,request,job_id,digest,stdout_bytes,stderr_bytes=0):
 require(set(authority)=={'request','job_id','launch_raw','terminal_raw','output_pages_raw'}
         and authority['request']==request and authority['job_id']==job_id,'whole original authority and exact request')
 launch=parse(authority['launch_raw']);terminal=parse(authority['terminal_raw']);job=launch['job']
 require(launch['audit_recorded']is True and launch['local_record_pending']is False
         and launch['reused']is False and launch['launch']['ok']is True
         and job['launch_state']=='launched'and job['launch_error']is None,'actual first launch, no inferred execution')
 require(job['id']==job_id and job['request_digest']==digest
         and all(job[k]==request[k]for k in ('host','executable','args','cwd','idempotency_key'))
         and job['env_keys']==sorted(request['env']),'exact original job, digest and request identity')
 require(terminal['job_id']==job_id and terminal['state']=='succeeded'and terminal['exit_code']==0
         and terminal['audit_recorded']is True and terminal['automatic_retry']is False
         and terminal['timed_out']is False and terminal['cancelled']is False
         and terminal['output_complete']is True and terminal['output_durable']is True
         and terminal['terminal_publication_confirmed']is True,'original complete successful terminal')
 totals={'stdout':stdout_bytes,'stderr':stderr_bytes};offsets={k:0 for k in totals};streams={k:bytearray()for k in totals}
 pages=authority['output_pages_raw']
 require(type(pages)is list and pages and all(type(p)is str for p in pages),'complete original page strings')
 for index,encoded in enumerate(pages):
  page=parse(encoded);require(page['job_id']==job_id,'every original output page belongs to the fixed job')
  for kind,total in totals.items():
   row=page[kind];part=bytes.fromhex(row['bytes_hex'])
   require(type(row['offset'])is int and type(row['next_offset'])is int and type(row['size'])is int
           and row['offset']==offsets[kind] and row['next_offset']==row['offset']+len(part)
           and row['size']==total and row['next_offset']<=total
           and part==row['text'].encode()and type(row['eof'])is bool
           and row['eof']==(row['next_offset']==total),'whole exact contiguous raw output page '+kind)
   require(index==len(pages)-1 or len(part)>0 or total==0,'no duplicate empty nonfinal page')
   streams[kind].extend(part);offsets[kind]=row['next_offset']
 for kind,total in totals.items():
  require(len(streams[kind])==offsets[kind]==total
          and terminal['log_bytes'][kind]=={'seen':total,'stored':total}
          and terminal['log_truncated'][kind]is False and terminal['log_synced'][kind]is True
          and terminal['log_errors'][kind]is None,'durable complete terminal byte counts '+kind)
 require(not streams['stderr'],'exact clean actual stderr')
 proof=dict(job_id=job_id,request_digest=digest,request_canonical_sha256=sha(canonical(request)),
  actual_success=True,stdout_bytes=stdout_bytes,stdout_sha256=sha(streams['stdout']),
  stderr_bytes=stderr_bytes,stderr_sha256=sha(streams['stderr']),original_pages=len(pages),
  whole_original_raw_SDK_strings_preserved=True,reader_executed_product=False)
 return bytes(streams['stdout']),bytes(streams['stderr']),proof
