"""Restore every recorded evidence byte into a fresh content-addressed directory."""
import argparse,base64,gzip,hashlib,io,json,stat,tarfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,why):
 if not v:raise ValueError(why)
def read(p,pin):
 b=p.read_bytes();need((len(b),sha(b))==(pin['bytes'],pin['sha256']),'entire pinned file '+str(p));return b
def main():
 p=argparse.ArgumentParser();p.add_argument('--package',required=True);p.add_argument('--index-sha256',required=True);p.add_argument('--output',required=True);p.add_argument('--materialize',action='store_true');a=p.parse_args()
 root=Path(a.package).resolve(strict=True);out=Path(a.output).absolute();need(not out.exists(),'fresh output required')
 raw=(root/'INDEX.json').read_bytes();need(sha(raw)==a.index_sha256,'whole evidence index');ix=json.loads(raw)
 need(ix['schema']=='heptatorch.generator131.recorded-evidence-index.r42.v1','index schema')
 archive=bytearray();parts=set()
 for pin in ix['part_indexes']:
  name=pin['path'];need(name.startswith('parts/')and '..'not in Path(name).parts,'safe part index')
  rows=json.loads(read(root/name,pin))
  for row in rows['parts']:
   rel=row['path'];need(rel.startswith('parts/')and '..'not in Path(rel).parts and rel not in parts,'unique safe archive part');parts.add(rel)
   b=base64.b64decode(read(root/rel,row).strip(),validate=True)
   need((len(b),sha(b))==(row['decoded_bytes'],row['decoded_sha256']),'entire decoded part');archive.extend(b)
 need(len(parts)==ix['part_count']and(len(archive),sha(archive))==(ix['archive']['bytes'],ix['archive']['sha256']),'complete archive')
 out.mkdir(parents=True);target=out/'objects';target.mkdir();seen={};manifest=None
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz')as tf:
  for member in tf:
   need(member.isfile()and member.uid==member.gid==member.mtime==0 and member.mode==0o644,'ordinary immutable evidence member')
   b=tf.extractfile(member).read();need(len(b)==member.size,'whole member')
   if member.name=='MEMBERS.json':
    need(manifest is None and(len(b),sha(b))==(ix['members']['bytes'],ix['members']['sha256']),'whole recorded manifest')
    manifest=json.loads(b);(out/'MEMBERS.json').write_bytes(b);continue
   need(member.name.startswith('objects/')and member.name.count('/')==1,'object member name');h=member.name.split('/')[1]
   need(len(h)==64 and h not in seen and sha(b)==h,'unique complete evidence object');seen[h]={'bytes':len(b),'sha256':h};(target/h).write_bytes(b)
 need(manifest is not None and seen==manifest['objects']and len(seen)==ix['members']['unique_objects'],'all declared objects exactly')
 need(len(manifest['members'])==ix['members']['files'],'complete original membership')
 for name,row in manifest['members'].items():
  need(name.startswith('/')and '..'not in Path(name).parts and seen[row['sha256']]['bytes']==row['bytes'],'exact recorded file mapping')
  if a.materialize:
   dest=out/'recorded-paths'/name.lstrip('/');dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb')as stream:stream.write((target/row['sha256']).read_bytes())
   need(row['mode']&~0o777==0,'ordinary recorded permissions');dest.chmod(row['mode'])
 report=dict(status='PASS_ALL_RECORDED_EVIDENCE_BYTES_RESTORED',recorded_files=len(manifest['members']),unique_objects=len(seen),complete_bound_inputs=ix['complete_bound_input_count'],materialized_original_names_in_new_root=a.materialize,native_executed=False,new_qualification_credit=False,index_sha256=a.index_sha256,archive_sha256=ix['archive']['sha256'])
 (out/'REPORT.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
