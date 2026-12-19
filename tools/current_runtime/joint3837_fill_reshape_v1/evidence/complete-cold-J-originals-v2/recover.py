#!/usr/bin/env python3
"""Verify selected immutable report bytes; no executable or numerical replay."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,stat,tarfile,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
GZIP=dict(bytes=892307,sha256='b47f69583a1a642fb53230f9dfdef8715235fb410751d67405027d654825792c')
TAR=dict(bytes=5949440,sha256='cbee53aeb6429a7141869edd111bb4579268c3c1b86b8afb3c727741bd063144')
MANIFEST=dict(bytes=21866,sha256='144e2ca50a424f4a2f6c5b63d75c461a18a77c7d8f2e6721da8e5ffa886a99c1')
J=dict(bytes=1970697,sha256='4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();packed=a.archive.read_bytes();need(pin(packed)==GZIP,'whole fixed gzip');d=zlib.decompressobj(31);raw=d.decompress(packed,TAR['bytes']+1)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==TAR,'whole gzip CRC EOF and tar SHA')
 t=tarfile.open(fileobj=io.BytesIO(raw),mode='r:');members=t.getmembers();need(len(members)==46 and len({m.name for m in members})==46,'all46 unique members');mr=t.extractfile('archive-manifest.json').read();need(pin(mr)==MANIFEST,'complete archive manifest');manifest=json.loads(mr);rows=manifest['files'];need(len(rows)==45 and len({r['path']for r in rows})==45,'all45 original records')
 wanted={r['path']:r for r in rows};need({m.name for m in members}==set(wanted)|{'archive-manifest.json'},'closed original archive');data={}
 for m in members:
  q=PurePosixPath(m.name);need(m.isfile()and not m.islnk()and not m.issym()and not q.is_absolute()and '..'not in q.parts and str(q)==m.name,'ordinary safe relative member');b=t.extractfile(m).read();need(len(b)==m.size,'whole member length')
  if m.name in wanted:
   r=wanted[m.name];need(pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']==0o644,'entire original member bytes and mode')
  data[m.name]=b
 need(data['admission-v1/admission.json']==data['admission-v2/admission.json']and pin(data['admission-v2/admission.json'])==J,'both complete actual J readbacks byte-identical')
 j=json.loads(data['admission-v2/admission.json']);pair=json.loads(data['cold/build/paired.json']);outer=json.loads(data['cold/outer-report.json']);source=json.loads(data['source/source-admission.json'])
 need(j['source']==pair['source']==outer['source']==source['source']and j['native']==pair['native']==outer['native'],'actual source and native join')
 need(j['units']==31 and j['products_per_side']==pair['products_count']==len(pair['products'])==66 and j['processes']==64,'all original units/products/processes');need(pair['all_products_whole_bytes_and_modes_identical']and j['full_original_linker_frames_reconstructed']and j['all_inputs_whole_bytes_and_identity_rechecked'],'original full pair and readback predicates')
 need(pin(data['cold/build/paired.json'])==outer['paired_report']and pin(data['cold/source-capacity-admission.json'])==outer['source_capacity_admission'],'complete outer linked reports')
 for side in('native-first','native-second'):
  build=json.loads(data['cold/build/'+side+'/build.json']);need(build['link_exit']==0 and len(build['units'])==31 and len(build['processes'])==32 and all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in build['units']),'all original compiler/link outcomes')
  need(build['native_bytes']==j['native']['bytes']and build['native_sha256']==j['native']['sha256'],'whole reported actual executable')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 for name,b in data.items():
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  p.chmod(0o644);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==0o644,'every restored original read back')
 report=dict(schema='heptatorch.joint3837.complete_originals.primary_readback.v1',status='PASS_ALL46_ARCHIVE_MEMBERS_AND_ORIGINAL_REPORT_JOINS',archive=GZIP,tar=TAR,archive_manifest=MANIFEST,original_files=45,members=46,source=j['source'],native=j['native'],paired_products=66,units=31,processes=64,complete_actual_admission=J,both_actual_admissions_whole_equal=True,gzip_CRC_EOF_and_all_member_pins_verified=True,no_duplicate_or_unsafe_paths=True,all_original_modes_preserved=True,raw_ELF_objects_and_aggregate_included=False,numerical_qualification_granted=False,old_unknown_history_reclassified=False)
 p=out.parent/'primary-readback-report.json'
 with p.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 p.chmod(0o644);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
