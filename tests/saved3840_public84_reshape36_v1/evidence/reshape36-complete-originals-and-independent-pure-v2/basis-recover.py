#!/usr/bin/env python3
"""Recover every immutable original public84/public36 byte before independent pure replay."""
from pathlib import Path
import argparse,base64,hashlib,json,stat,zlib,lzma
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.package.resolve(strict=True);out=a.output.absolute();need(not out.exists(),'fresh restoration')
 index=json.loads((root/'index.json').read_bytes());chunks=[];offset=0
 for row in index['parts']:
  b=(root/row['path']).read_bytes();need(pin(b)==row['file']and b.endswith(b'\n')and b.count(b'\n')==1,'whole exact base64 part')
  raw=base64.b64decode(b[:-1],validate=True);need(pin(raw)==row['decoded']and offset==row['offset'],'ordered whole binary chunk');offset+=len(raw);chunks.append(raw)
 compressed=b''.join(chunks);need(pin(compressed)==index['xz'],'whole lossless XZ transport')
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(compressed,max_length=index['uncompressed']['bytes']+1)
 need(d.eof and not d.unused_data and pin(raw)==index['uncompressed'],'XZ CRC EOF length and whole unchanged original raw SHA')
 original_raw=(root/'original-pack-report.json').read_bytes();need(pin(original_raw)==index['original_pack_report'],'entire original archive report')
 original=json.loads(original_raw);payload=json.loads(raw);need(payload['schema']=='heptatorch.saved3840.original84-and36.complete-public-records.v1','exact original population schema')
 need(original['status']=='PASS_COMPLETE_ORIGINAL_PUBLIC_RECORDS_ARCHIVED'and original['gzip']==index['gzip']and original['uncompressed']==index['uncompressed']and original['files']==len(payload['files']),'whole archive identity and count')
 files={};rows=[]
 for row in payload['files']:
  name=row['path'];r=Path(name);need(not r.is_absolute()and'..'not in r.parts and r.as_posix()==name and name not in files,'unique bounded member')
  b=base64.b64decode(row['base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'whole member '+name)
  physical=row['physical'];need(len(physical)==7 and all(type(v)is int for v in physical)and physical[2]==len(b)and stat.S_ISREG(physical[3])and stat.S_IMODE(physical[3])==row['mode']and physical[4]==1,'whole original regular identity and nanoseconds')
  files[name]=b;rows.append({k:v for k,v in row.items()if k!='base64'})
 need(rows==original['files_manifest'],'all full original physical records')
 expected=json.loads(files['expected-outers.json']);outcomes={};NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
 need(set(expected)==set(original['outcomes'])and set(expected)in({'ad84'},{'reshape36'},{'ad84','reshape36'}),'explicit complete supported matrix population')
 for label,cases in(('ad84',84),('reshape36',36)):
  if label not in expected:continue
  prefix=label+'/actual/';outer_raw=files[prefix+'report.json'];outer=json.loads(outer_raw);need(pin(outer_raw)==expected[label]['outer']==original['outcomes'][label]['outer'],'whole actual outer binding')
  need(outer['original_phase_seconds']==1200 and outer['original_outer_seconds']==3600 and outer['all_stage_inputs_rechecked'],'original guard budgets and final reread')
  stage=label+'/package/';lock=json.loads(files[stage+'stage-lock.json']);names={stage+'stage-lock.json'}
  for row in lock['files']:
   name=stage+row['path'];need(name not in names and row['mode']==0o644 and pin(files[name])=={k:row[k]for k in('bytes','sha256')},'every closed original stage member');names.add(name)
  need(names=={n for n in files if n.startswith(stage)},'whole closed consumer stage')
  for phase in outer['phases']:
   t=phase['process'];need(t['timeout_seconds']==1200,'original phase timeout')
   name=prefix+phase['name']+'-control/';need(json.loads(files[name+'terminal.json'])==t,'whole original phase terminal')
   for stream in('stdout','stderr'):
    b=files[name+'runner.'+stream];need(pin(b)==dict(bytes=t[stream+'_bytes'],sha256=t[stream+'_sha256']),'complete original phase stream')
  good=outer['status']==('PASS_RETAIN800_PUBLIC_AD84_STRICT14'if label=='ad84'else'PASS_RETAIN800_PUBLIC_RESHAPE36_STRICT14')
  outcome=dict(status=outer['status'],complete_original_records_recovered=True,numerical_PASS_recorded=good,outer=pin(outer_raw))
  if 'native_report'in outer and 'strict_report'in outer:
   nraw=files[prefix+'native/report.json'];sraw=files[prefix+'strict/report.json'];native=json.loads(nraw);strict=json.loads(sraw)
   need(pin(nraw)==outer['native_report']and pin(sraw)==outer['strict_report'],'both complete original numerical reports')
   need(native['cases']==len(native['rows'])==strict['cases']==cases and strict['image']==NATIVE,'complete actual matrix and image')
   need(strict['actual']==pin(nraw)and strict['native_executed']is False and strict['Torch_executed']is False and strict['forbidden_execution_events']==[],'pure original strict report source')
   for i,row in enumerate(native['rows']):
    case=prefix+'native/case-%03d/'%i;need(json.loads(files[case+'result.json'])==row,'entire actual case result')
    t=json.loads(files[case+'transport.json']);need(t==row['transport']and t['native']==NATIVE and t['only_public_protocol_used']and not t['process_memory_accessed'],'whole public image and transport')
    for name,field in(('requests.frames.bin','requests'),('responses.frames.bin','responses'),('stderr.bin','stderr'),('stdout-after-eof.bin','stdout_after_final_response')):
     need(pin(files[case+name])==t[field],'every full raw request/response and EOF stream')
    need(len(json.loads(files[case+'frames.json']))==t['frames']==row['frames'],'all frame record census')
   if good:
    need(strict['passed']==cases and strict['failed']==strict['difference_count']==0 and outer['native']==NATIVE and outer['differences']==0,'actual all-case strict PASS')
    need(all(t['process']['exit_code']==0 and t['process']['stdout_EOF']and t['process']['stderr_EOF']and t['process']['stderr_bytes']==0 and not t['process']['forced_cleanup']and not t['process']['cleanup_errors']for t in outer['phases'])and [t['name']for t in outer['phases']]==['source','native','strict'],'all complete original phases')
    if label=='ad84':
     need(strict['expected_snapshots']==strict['actual_recorded_snapshots']==504 and strict['fields']==7056 and strict['successful_backward']==72 and strict['Saved_errors']==12 and len(strict['negative_controls'])==18,'whole original84/504/7056/72/12 and18 controls')
    else:
     need(strict['expected_snapshots']==179 and strict['fixed_reference_snapshots']==160 and strict['fields']==2240 and strict['negative_atomic_fields']==126 and strict['exact_refusals']==12 and len(strict['negative_controls'])==21,'whole original36/160fixed14/179actual/12refusals and21controls')
   outcome.update(native_report=pin(nraw),strict_report=pin(sraw),frames=native['frames'],strict_passed=strict['passed'],strict_failed=strict['failed'],differences=strict['difference_count'])
  outcomes[label]=outcome
 out.mkdir(parents=True)
 for name,b in files.items():
  p=out/'originals'/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  mode=next(r['mode']for r in rows if r['path']==name);p.chmod(mode);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode and p.read_bytes()==b,'whole restored original byte/mode')
 report=dict(status='PASS_COMPLETE_ORIGINAL_PUBLIC_RECORDS_RECOVERED',files=len(files),transport_xz=index['xz'],original_gzip_record=index['gzip'],uncompressed=index['uncompressed'],outcomes=outcomes,all_complete_member_bytes_SHA_mode_and_ns_verified=True,original_private_Owner_tables_qualified=False,original35_qualified=False,native_executed=False,Torch_executed=False,numerical_results_recomputed=False,next_step='Run the unchanged original pure readers on the fully restored original files.')
 (out/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
