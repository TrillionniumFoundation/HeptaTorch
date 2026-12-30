from pathlib import Path
import copy,hashlib,json,os,resource,signal,tempfile,time,zlib
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
ROOT=Path('/workspace/scratch/d5c0a953b5f8/type54-contract-compression-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
start=time.monotonic();code=(ROOT/'COMPRESS_COMPLETE_CONTRACT.py').read_bytes();qraw=(ROOT/'REQUEST.json').read_bytes();q=json.loads(qraw);launch=json.loads((ROOT/'LAUNCH.json').read_bytes());proof=json.loads((ROOT/'SOURCE_WHOLE_INVERSE.json').read_bytes())
assert pin(code)==q['controller'] and launch['args']==['-I','-S','-B','-c',code.decode()] and launch['stdin'].encode()==qraw and qraw==enc(q)
assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19 and not any('quota'in k.lower()for k in launch)
forward=proof['before']['whole_utf8'].encode()
for e in proof['edits']:
 a=e['before'].encode();b=e['after'].encode();at=e['offset'];assert pin(forward)==e['whole_before'] and forward[at:at+len(a)]==a
 forward=forward[:at]+b+forward[at+len(a):];assert pin(forward)==e['whole_after']
assert forward==code
for e in reversed(proof['edits']):
 a=e['before'].encode();b=e['after'].encode();at=e['offset'];assert forward[at:at+len(b)]==b
 forward=forward[:at]+a+forward[at+len(b):];assert pin(forward)==e['whole_before']
assert forward==proof['before']['whole_utf8'].encode()
N={'__name__':'trusted_control_codec_test'};exec(compile(code,'COMPRESS_COMPLETE_CONTRACT.py','exec'),N)
report_raw=(ROOT/'ORIGINAL_CONTRACT_REPORT.json').read_bytes();assert pin(report_raw)=={'bytes':4644,'sha256':'8bbdc05768554b475c31588394a6150abf639f9278f1019527e9d198d3d6665f'}
assert N['validate_actual_report'](report_raw,N['FIXED']['inputs'][0])=='PASS_TWO_COMPLETE_NATIVE_CONTRACTS_ON_EXACT_CURRENT_R54_C8FD'
native=Path('/workspace/scratch/d5c0a953b5f8/type54-phase-review-v1/native-actual-report/REPORT.json').read_bytes()
assert pin(native)=={'bytes':3001806,'sha256':'febcd326fd57313275ff0c49fa332691bc49ba7322e7b16e9c6a98181f0efa1a'}
size_fixture=(native*6)[:17236288]
positives=[]
for name,raw,actual in [('complete_real_contract_report',report_raw,True),('complete_real_native_report',native,True),('strict_unicode_and_max_u64_bytes','{"x":"\u0001λ🙂","n":18446744073709551615}\n'.encode(),False),('exact_predicates_size_codec_fixture',size_fixture,False)]:
 z=N['compress_checked'](raw);assert N['complete_decode'](z,raw)==pin(raw)
 positives.append(dict(name=name,input=pin(raw),compressed=pin(z),complete_bytes_equal=True,actual_input_bytes=actual))
negative=[]
def reject(name,fn):
 try:fn()
 except (AssertionError,ValueError,UnicodeError,zlib.error,OSError)as e:negative.append(dict(name=name,error_type=type(e).__name__,error=str(e)))
 else:raise AssertionError('negative accepted: '+name)
good=N['compress_checked'](native)
reject('truncated_zlib',lambda:N['complete_decode'](good[:-1],native))
reject('trailing_byte',lambda:N['complete_decode'](good+b'x',native))
reject('concatenated_stream',lambda:N['complete_decode'](good+good,native))
reject('wrong_Adler32',lambda:N['complete_decode'](good[:-1]+bytes([good[-1]^1]),native))
reject('wrong_complete_expected_bytes',lambda:N['complete_decode'](good,native+b'x'))
reject('bounded_output_overrun',lambda:N['complete_decode'](good,native[:-1]))
reject('invalid_UTF8',lambda:N['compress_checked'](b'\xff'))
reject('duplicate_JSON_key',lambda:N['parse'](b'{"x":1,"x":2}'))
with tempfile.TemporaryDirectory(prefix='type54-compress-local-')as d:
 p=Path(d)/'input.bin';data=native[:65536];p.write_bytes(data)
 row=dict(path=str(p),**pin(data));row['version']=N['version'](N['snapshot'](p))
 got,state=N['read_fixed'](row);assert got==data and state==N['snapshot'](p)
 reject('wrong_version',lambda:N['read_fixed']({**row,'version':row['version']+'x'}))
 reject('wrong_complete_SHA',lambda:N['read_fixed']({**row,'sha256':'0'*64}))
 reject('wrong_entire_size',lambda:N['read_fixed']({**row,'bytes':len(data)-1}))
 symlink=Path(d)/'symbolic';symlink.symlink_to(p)
 reject('symbolic_input',lambda:N['read_fixed']({**row,'path':str(symlink)}))
 hard=Path(d)/'hard';os.link(p,hard)
 reject('hardlinked_input',lambda:N['snapshot'](p));hard.unlink()
 row['version']=N['version'](N['snapshot'](p));original_read=N['read'];oldmode=p.stat().st_mode&0o777
 def changing(r):
  raw=original_read(r);p.chmod(oldmode^0o100);return raw
 N['read']=changing
 reject('metadata_changed_after_original_full_read',lambda:N['read_fixed'](row))
 N['read']=original_read;p.chmod(oldmode)
 made=N['put'](Path(d)/'new-output.bin',data);assert N['read'](made)==data
 reject('create_only_output_collision',lambda:N['put'](Path(d)/'new-output.bin',data))
 reject('relative_input_path',lambda:N['ordinary']('relative/file'))
 reject('parent_traversal',lambda:N['ordinary'](str(Path(d)/'..'/'escape')))
assert len(positives)==4 and len(negative)==17
result=dict(schema='r54.c8fd.puretype-contract-compressor-local-checks.v1',status='PASS_LOCAL_COMPLETE_CODEC_BOUNDARY_IO_AND_INVERSE_CHECKS_ONLY',controller=pin(code),positive=positives,negative=negative,whole_source_inverse_steps=2,original_function_count=9,real_small_contract_report_checked=True,full_native_report_codec_checked=True,actual_17MB_predicates_read=False,fixture_size_does_not_grant_actual_qualification=True,H_process_started=False,model_executed=False,native_executed=False,Torch_executed=False,compressed_actual_output=None,resource=dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=268435456),observed=dict(elapsed_seconds=time.monotonic()-start,cpu_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
with (ROOT/'LOCAL_CHECK_REPORT.json').open('xb')as f:f.write(enc(result))
assert (ROOT/'LOCAL_CHECK_REPORT.json').read_bytes()==enc(result)
print(json.dumps(dict(status=result['status'],positive=len(positives),negative=len(negative),report=pin(enc(result)),observed=result['observed']),sort_keys=True))
