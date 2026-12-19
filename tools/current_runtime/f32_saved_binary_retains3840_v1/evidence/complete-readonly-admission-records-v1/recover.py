#!/usr/bin/env python3
"""Restore and verify the complete immutable original3840 readonly-admission packet."""
from pathlib import Path
import argparse,base64,hashlib,json,stat,zlib
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 root=a.package.resolve(strict=True);out=a.output.absolute();need(not out.exists(),'fresh recovery output')
 index=json.loads((root/'index.json').read_bytes());parts=[];offset=0
 for row in index['parts']:
  raw=(root/row['path']).read_bytes();need(pin(raw)==row['file'],'complete base64 part')
  need(raw.endswith(b'\n')and raw.count(b'\n')==1,'exact one-line base64 encoding')
  b=base64.b64decode(raw[:-1],validate=True);need(pin(b)==row['decoded']and row['offset']==offset,'ordered complete decoded part');offset+=len(b);parts.append(b)
 z=b''.join(parts);need(pin(z)==index['gzip'],'entire original gzip SHA')
 d=zlib.decompressobj(31);raw=d.decompress(z,index['uncompressed']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['uncompressed'],'whole gzip CRC EOF and uncompressed SHA')
 pack_raw=(root/'original-pack-report.json').read_bytes();need(pin(pack_raw)==index['original_pack_report'],'complete original archive report')
 original=json.loads(pack_raw);payload=json.loads(raw)
 need(payload['schema']=='heptatorch.saved3840.complete-readonly-J-records.v1'and len(payload['files'])==original['files']==87,'complete original87 population')
 need(original['status']=='PASS_COMPLETE_ORIGINAL_READONLY_J_RECORDS_ARCHIVED'and original['gzip']==index['gzip']and original['uncompressed']==index['uncompressed'],'whole original archive identity')
 files={};rows=[]
 for row in payload['files']:
  name=row['path'];rel=Path(name);need(not rel.is_absolute()and '..'not in rel.parts and rel.as_posix()==name and name not in files,'unique relative bounded member path')
  need(row['mode']==0o644 and len(row['physical'])==7 and all(type(x)is int for x in row['physical']),'exact original physical identity and mode')
  need(row['physical'][2]==row['bytes']and stat.S_ISREG(row['physical'][3])and stat.S_IMODE(row['physical'][3])==row['mode']and row['physical'][4]==1,'original regular one-link identity')
  b=base64.b64decode(row['base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every original member '+name)
  files[name]=b;rows.append({k:v for k,v in row.items()if k!='base64'})
 need(rows==original['files_manifest'],'all complete member identities including exact nanoseconds')
 lock=json.loads(files['package/source-lock.json']);expected={'package/source-lock.json'}
 for row in lock['files']:
  name='package/'+row['path'];need(name not in expected and row['mode']==0o644 and pin(files[name])=={k:row[k]for k in('bytes','sha256')},'whole closed source member '+name);expected.add(name)
 need(expected=={n for n in files if n.startswith('package/')}and len(expected)==78,'entire closed78 source set')
 j=json.loads(files['actual/admission.json']);outer=json.loads(files['actual/report.json']);e=j['complete3840_source_capacity_evidence']
 need(pin(files['actual/admission.json'])==original['original_admission']==outer['admission']==dict(bytes=6499520,sha256='33fa1abf371a5583679f64c43bbaf481875b976c0a7fdfdb0d32f7112c7ed422'),'entire original6.5MB current admission')
 need(pin(files['actual/report.json'])==original['original_outer']and outer['status']=='PASS_COMPLETE_ACTUAL_READONLY_ADMISSION','entire original actual outer')
 need(j['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and j['source']==e['source']==original['source']and j['native']==original['native'],'actual source/native binding')
 need(j['units']==e['units']==original['units']==31 and j['products_per_side']==original['products_per_side']==66 and j['processes']==original['compiler_linker_processes']==64 and len(j['sides'])==2,'complete paired counts')
 need(j['external_call_sites']==e['external_call_sites']==original['external_call_sites']==31609 and e['global_call_capacity']==32768 and e['functions']==3840 and e['projected_functions']==3636,'original source/capacity census')
 need(len(j['inputs'])==original['original_physical_input_count']==2876,'all original current physical inputs')
 for path,identity in j['inputs'].items():
  need(Path(path).is_absolute()and set(identity)=={'bytes','mode','physical','sha256'}and len(identity['physical'])==7 and all(type(x)is int for x in identity['physical'])and identity['bytes']==identity['physical'][2]and identity['mode']==stat.S_IMODE(identity['physical'][3]),'every physical input preserves complete pinned integer identity')
 need(j['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not j['new_native_executed']and not j['Torch_executed'],'standalone complete no-process/Torch audit')
 need(not j['original14_qualified']and not j['original35_qualified']and not j['new_numeric_qualification_granted']and not outer['numeric_qualification_granted'],'explicit qualification boundary')
 need(j['original_phase_timeout_seconds']==1200 and j['original_outer_timeout_seconds']==3600 and j['actual_outer_timeout_seconds']==1200 and len(j['original_limits'])==14,'all original time/resource limits recorded')
 need(encode(j['complete_portable_source_package'])==files['source-check.json']and pin(files['source-check.json'])==outer['source_gate'],'whole actual source-gate report')
 need(pin(encode(e))==j['complete_source_capacity_evidence_pin'],'whole source/capacity evidence identity')
 need(pin(encode(dict(j['original_parent_admission'],audit=dict(process_attempts=0,Torch_import_attempts=0))))==j['original_parent_admission_raw']==outer['source_reports']['previous_admission'],'complete parent API/CLI report join')
 need(pin(files['bound-inputs.json'])==outer['physical_binding']==j['portable_input_binding']and json.loads(files['bound-inputs.json'])==e['portable_binding'],'whole physical binding')
 projection=j['retained_original800_projection'];need(projection['original800_functions']==800 and projection['original800_missing']==[]and projection['full_parent_functions']==3840 and projection['candidate_functions']==3636 and projection['every_added_body_byte_identical']and projection['complete_static_call_closure'],'original complete800 and projection contract')
 terminal=json.loads(files['actual/control/terminal.json']);need(terminal==outer['terminal']and terminal['exit_code']==0 and terminal['timeout_seconds']==1200 and terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['forced_cleanup']and terminal['cleanup_errors']==[],'original complete1200 terminal')
 for stream in('stdout','stderr'):
  b=files['actual/control/runner.'+stream];need(pin(b)==dict(bytes=terminal[stream+'_bytes'],sha256=terminal[stream+'_sha256']),'complete actual '+stream)
 need(files['actual/control/runner.json']==files['actual/control/terminal.json'],'both full terminal records')
 out.mkdir(parents=True)
 for name,b in files.items():
  dest=out/'originals'/name;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open('xb')as f:f.write(b)
  dest.chmod(0o644);s=dest.lstat();need(stat.S_ISREG(s.st_mode)and not dest.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and dest.read_bytes()==b,'actual restored whole file')
 report=dict(status='PASS_ALL87_COMPLETE_ORIGINAL_READONLY_ADMISSION_RECORDS_RECOVERED',original_files=87,source_files=78,original_admission=original['original_admission'],original_outer=original['original_outer'],gzip=index['gzip'],uncompressed=index['uncompressed'],original_pack_report=index['original_pack_report'],source=j['source'],native=j['native'],physical_inputs=2876,units=31,products_per_side=66,compiler_linker_processes=64,external_call_sites=31609,original_global_capacity=32768,all_original_member_bytes_SHA_modes_checked=True,all_physical_ns_preserved=True,complete_parent_report_and_evidence_rejoined=True,original_terminal=terminal,raw_image_objects_and_aggregate_not_in_packet=True,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
 (out/'report.json').write_bytes(encode(report));print(json.dumps({k:v for k,v in report.items()if k!='original_terminal'},sort_keys=True))
if __name__=='__main__':main()
