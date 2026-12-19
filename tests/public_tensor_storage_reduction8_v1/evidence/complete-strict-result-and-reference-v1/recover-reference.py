#!/usr/bin/env python3
"""Recover every byte of the completed fixed Storage8 reference; execute neither backend."""
import argparse,hashlib,io,json,pathlib,stat,tarfile,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 a=argparse.ArgumentParser();a.add_argument('--archive',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);x=a.parse_args()
 compressed=x.archive.read_bytes();zp={'bytes':3855760,'sha256':'3d5a157d40be7ff254deb25357ec32739befc9a37d719c6333dd7abc7231e6ad'};tp={'bytes':26634240,'sha256':'5f85d98d6038ac362bde061f83af1154a811f03571df3a2b7427da76d468a023'}
 need(pin(compressed)==zp,'complete transported compressed SHA')
 dec=zlib.decompressobj(31);raw=dec.decompress(compressed)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==tp,'single gzip CRC EOF and full tar SHA')
 data={};modes={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
  for m in t.getmembers():
   p=pathlib.PurePosixPath(m.name);need(m.isfile() and not m.issym() and not m.islnk() and not p.is_absolute() and '..' not in p.parts and str(p)==m.name and m.name not in data,'unique ordinary safe member')
   b=t.extractfile(m).read();need(len(b)==m.size,'complete member extent');data[m.name]=b;modes[m.name]=m.mode
 mb=data.pop('archive-manifest.json');need(pin(mb)=={'bytes':8203,'sha256':'07d7486caf06a416c68d650780dbc8b75b4b660fef4df4e2dc4dd94b1f528c0b'},'complete producer manifest')
 manifest=json.loads(mb);need(len(data)==46 and set(data)==set(manifest['files']),'all46 complete originals')
 for name,w in manifest['files'].items():need(pin(data[name])=={k:w[k]for k in ('bytes','sha256')} and modes[name]==w['mode'],'all bytes and mode '+name)
 outer=json.loads(data['reference/report.json']);observed=json.loads(data['reference/actual-provenance/mse-storage-report.json'])
 need(pin(data['reference/report.json'])==manifest['outer'] and pin(data['reference/actual-provenance/mse-storage-report.json'])==manifest['data'],'two whole original reports')
 need(outer['status']=='PASS_FIXED_TORCH_MSE_STORAGE_AND_FULL_CUSTODY' and outer['cases']==8 and outer['snapshots']==24,'original capture terminal')
 need(len(observed['rows'])==8 and all(r['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION' and r['snapshot_count']==3 for r in observed['rows']),'all8 cases and24 snapshots')
 before=data['reference/complete-private-before.json'];after=data['reference/complete-private-after.json'];cp={'bytes':13179663,'sha256':'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'}
 need(before==after and pin(before)==cp,'two complete original custody reports equal')
 source=json.loads(data['package/source-index.json']);need(set(n[8:] for n in data if n.startswith('package/'))==set(source['files'])|{'source-index.json'},'closed30 reference source')
 for name,w in source['files'].items():need(pin(data['package/'+name])==w,'entire original frozen reference source '+name)
 x.output.mkdir(parents=True,exist_ok=False);root=x.output/'files';root.mkdir()
 for name,b in data.items():
  p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(modes[name]);need(pin(p.read_bytes())==pin(b) and stat.S_IMODE(p.stat().st_mode)==modes[name],'independent restored whole member '+name)
 need(pin(x.archive.read_bytes())==zp,'transport archive unchanged')
 result={'schema':'heptatorch.storage8.complete-reference-independent-readback.v1','status':'PASS_COMPLETE_REFERENCE_SOURCE_AND_CUSTODY_RESTORATION','archive':zp,'tar':tp,'members':47,'files':46,'cases':8,'snapshots':24,'whole_reference_source_files':30,'custody_before':cp,'custody_after':cp,'all_members_SHA_and_mode_verified':True,'complete_before_after_bytes_equal':True,'original_reference_data':manifest['data'],'original_reference_outer':manifest['outer'],'deterministic_fill_flags_captured':False,'native_executed':False,'Torch_executed':False,'Owner_capture_executed':False}
 (x.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()

