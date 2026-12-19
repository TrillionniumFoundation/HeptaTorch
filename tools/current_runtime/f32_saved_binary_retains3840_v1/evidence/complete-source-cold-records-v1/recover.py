#!/usr/bin/env python3
"""Recover every selected3840 original record from one fully pinned gzip version."""
from pathlib import Path
import argparse,base64,hashlib,json,stat,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.package.resolve(strict=True);out=a.output.absolute();need(not out.exists(),'fresh recovery output')
 index=json.loads((root/'index.json').read_bytes());parts=[];offset=0
 for row in index['parts']:
  raw=(root/row['path']).read_bytes();need(pin(raw)==row['file'],'whole immutable base64 part');need(raw.endswith(b'\n')and raw.count(b'\n')==1,'exact base64 text encoding')
  b=base64.b64decode(raw[:-1],validate=True);need(pin(b)==row['decoded']and row['offset']==offset,'every whole ordered gzip part');offset+=len(b);parts.append(b)
 z=b''.join(parts);need(pin(z)==index['gzip'],'entire original gzip bytes')
 d=zlib.decompressobj(31);raw=d.decompress(z,index['uncompressed']['bytes']+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['uncompressed'],'complete gzip CRC EOF and uncompressed SHA')
 original_raw=(root/'original-pack-report.json').read_bytes();need(pin(original_raw)==index['original_pack_report'],'complete original H record pack report');original=json.loads(original_raw);value=json.loads(raw)
 need(value['schema']=='heptatorch.saved3840.complete-source-cold-records.v1'and len(value['files'])==original['files']==179 and original['gzip']==index['gzip']and original['uncompressed']==index['uncompressed'],'entire original179 member population')
 names=set();rows=[];files={}
 for row in value['files']:
  name=row['path'];rel=Path(name);need(not rel.is_absolute()and '..'not in rel.parts and rel.as_posix()==name and name not in names,'unique bounded original member');names.add(name)
  need(row['mode']==0o644 and len(row['physical'])==7 and all(type(x)is int for x in row['physical']),'all original modes and complete integer physical identity')
  b=base64.b64decode(row['base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every full original member '+name)
  files[name]=b;rows.append({k:v for k,v in row.items()if k!='base64'})
 need(rows==original['files_manifest'],'all complete original physical member records, exact ns integers')
 source=json.loads(files['actual/source/report.json']);guard=json.loads(files['actual/report.json']);pair=json.loads(files['actual/native/build/paired.json'])
 need(pin(files['actual/source/report.json'])==original['source_report']==index['source_report']and source['status']=='PASS_COMPLETE_ORIGINAL_PARENT_AND_CURRENT_SOURCE_ONLY'and len(source['inputs'])==2029,'entire original4.3MB source report')
 need(encode(dict(source['parent_admission'],audit=dict(process_attempts=0,Torch_import_attempts=0)))==files['actual/source/parent-admission-original.json'],'entire original3838 API/CLI report join')
 need(encode(source['whole_focused_report'])==files['actual/source/focused-source.json']and encode(source['whole_projection_derivation'])==files['actual/source/projection-package-derivation.json'],'entire current focused and projection derivations')
 need(guard['status']=='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY'and guard['source']==pair['source']==source['source']and guard['native']==pair['native']and guard['paired']==pin(files['actual/native/build/paired.json']),'whole source/native/pair report identities')
 need(guard['units']==31 and guard['products_per_side']==pair['products_count']==len(pair['products'])==66 and guard['compiler_linker_processes']==64 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged'],'complete original paired count and outcome records')
 need([x['name']for x in guard['phases']]==['source','preflight','native']and all(x['terminal']['exit_code']==0 and x['terminal']['timeout_seconds']==1200 and x['terminal']['stdout_EOF']and x['terminal']['stderr_EOF']and x['terminal']['stderr_bytes']==0 for x in guard['phases']),'all three original1200 phase receipts')
 for side in('native-first','native-second'):
  r=json.loads(files['actual/native/build/'+side+'/build.json']);need(r['status']=='PASS_NATIVE_BUILD_ONLY'and r['units_planned']==len(r['units'])==31 and len(r['processes'])==32 and r['link_exit']==0 and dict(bytes=r['native_bytes'],sha256=r['native_sha256'])==pair['native']and r['all_inputs_unchanged'],'entire original side report '+side)
 out.mkdir(parents=True)
 for name,b in files.items():
  dest=out/'originals'/name;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open('xb')as f:f.write(b)
  dest.chmod(0o644);s=dest.lstat();need(stat.S_ISREG(s.st_mode)and not dest.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and dest.read_bytes()==b,'whole actual restored member')
 report=dict(status='PASS_ALL179_COMPLETE_ORIGINAL_RECORDS_RECOVERED',original_files=179,gzip=index['gzip'],uncompressed=index['uncompressed'],original_pack_report=index['original_pack_report'],source_report=index['source_report'],source=source['source'],native=pair['native'],units=31,products_per_side=66,compiler_linker_processes=64,original_three_phases=guard['phases'],all_original_member_SHA_bytes_modes_checked=True,all_original_physical_ns_preserved=True,raw_aggregate_units_objects_image_not_in_packet=True,new_native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
 (out/'report.json').write_bytes(encode(report));print(json.dumps({k:v for k,v in report.items()if k!='original_three_phases'},sort_keys=True))
if __name__=='__main__':main()
