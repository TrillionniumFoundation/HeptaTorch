#!/usr/bin/env python3
"""Derive five unchanged public matrix consumers for the actual joint3837 image."""
import argparse,ast,hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
PROJECTED=dict(bytes=11431630,sha256='3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899')
PARENT_MANIFEST=dict(bytes=2594,sha256='4e1ec13d018f21b2fd7a7057f6edb57e804b32e48510b61378550406f6cd195a')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('basis','target','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(__debug__,'assertions enabled');basis=a.basis.resolve(strict=True)
 files={}
 for q in basis.iterdir():
  s=q.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not q.is_symlink()and stat.S_IMODE(s.st_mode)==0o644,'whole original ordinary source');files[q.name]=q.read_bytes()
 need(len(files)==10 and pin(files['publication-manifest.json'])==PARENT_MANIFEST,'complete published parent source')
 manifest=json.loads(files['publication-manifest.json']);need(len(manifest['files'])==9,'all nine original bodies')
 for r in manifest['files']:need(pin(files[Path(r['path']).name])=={k:r[k]for k in('bytes','sha256')},'whole parent '+r['path'])
 target_raw=a.target.read_bytes();target=json.loads(target_raw)
 need(target['source']==SOURCE and target['projected']==PROJECTED and target['functions']==3837 and target['retained_functions']==3633,'actual whole3837 and retained800 projection')
 need(target['aggregate_relative']=='grafted/aggregate.hepta','exact complete3837 aggregate position')
 need(target['execution_ready']is True and target['standalone_admission']['exit_code']==0 and target['standalone_admission']['stderr_bytes']==0,'actual clean complete standalone admission')
 need(target['paired_build_complete']is True and target['units']==31 and target['external_calls']==31560 and target['products_per_side']==66 and target['processes']==64,'actual full paired build record')
 for k in('native','admission'):
  need(set(target[k])=={'bytes','sha256'}and type(target[k]['bytes'])is int and target[k]['bytes']>0 and len(target[k]['sha256'])==64,'complete fixed '+k)
 config=json.loads(files['candidate.json']);out=a.output;out.mkdir(parents=True,exist_ok=False)
 for name,b in files.items():write(out/'basis'/name,b)
 inverse=[]
 def derive(name,changes):
  old=files[name].decode();new=old;edits=[]
  for before,after,count in changes:
   need(new.count(before)==count,'complete counted forward edit '+name);new=new.replace(before,after);edits.append(dict(before=before,after=after,count=count))
  back=new
  for e in reversed(edits):
   need(back.count(e['after'])==e['count'],'complete counted inverse '+name);back=back.replace(e['after'],e['before'])
  need(back==old,'entire original controller restored '+name);ast.parse(new);write(out/name,new.encode())
  inverse.append(dict(path=name,before=pin(old.encode()),after=pin(new.encode()),edits=edits));return new
 old_source='SOURCE = dict(bytes=12564779, sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")'
 new_source='SOURCE = dict(bytes=12572609, sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")'
 marker='    for path, expected in list(inputs.items()):\n'
 after='''    accepted_after = J.admit(args.source_root.resolve(strict=True), args.build_root.resolve(strict=True),
                             args.basis.resolve(strict=True), read, source_package=args.source_package.resolve(strict=True))
    need(accepted_after == accepted, "complete physical source/image admission unchanged after observations")
    for path, expected in list(inputs.items()):
'''
 native=derive('run_native.py',[(old_source,new_source,1),('joint3836','joint3837',files['run_native.py'].decode().count('joint3836')),('read(args.source_root.resolve(strict=True) / "aggregate.hepta", SOURCE)','read(args.source_root.resolve(strict=True) / config["aggregate_relative"], SOURCE)',1),(marker,after,1),('complete_image_admission=accepted,','complete_image_admission=accepted, complete_image_admission_after=accepted_after,',1)])
 derive('run_all.py',[('joint3836','joint3837',files['run_all.py'].decode().count('joint3836')),('complete_3836_source_and_existing_cold_image_admitted','complete_3837_source_and_existing_cold_image_admitted',1)])
 for name in('boundary_pure.py','basis-boundary-pure.py','boundary-reader-inverse.json','basis-run-all.py','run-all-inverse.json'):write(out/name,files[name])
 config.update(schema='heptatorch.joint3837.frozen-public-matrices.v1',source=SOURCE,projected=PROJECTED,native=target['native'],admission=target['admission'],profile='joint3837-retain800',aggregate_relative=target['aggregate_relative'],native_controller=pin(native.encode()),native_binding_pending=False,target_binding=pin(target_raw))
 write(out/'candidate.json',dump(config));write(out/'target-binding.json',target_raw)
 inverse.append(dict(path='candidate.json',before=pin(files['candidate.json']),after=pin(dump(config)),json_replacement=True))
 write(out/'migration-inverse.json',dump(dict(schema='heptatorch.joint3837.five-matrix-whole-source-inverse.v1',parent_manifest=PARENT_MANIFEST,files=inverse,complete_original_comparison_and_boundary_bodies_retained=True,complete_parent_files={n:pin(b)for n,b in files.items()},references_resampled=False,numerical_qualification_granted=False)))
 write(out/'README.md',b'# Joint3837 five frozen public matrices\n\nThe full original 180 consumer sources, four fixed references, all numeric policies and all 88 boundary assertions remain unchanged. The native wrapper binds the actual complete3837 source, retained3633 projection and new paired image. The full admission result must remain byte-for-byte equivalent as parsed data before and after each live public observation. The previous complete source package is preserved under basis and counted whole-file inverse edits reconstruct every changed controller. The original source gate still runs in its own process. Original 1200-second child limits remain unchanged. No earlier native result qualifies this image.\n')
 lock=dict(schema='heptatorch.closed-public-consumer-source.v1',files=[])
 for q in sorted(out.rglob('*')):
  if q.is_file():lock['files'].append(dict(path=q.relative_to(out).as_posix(),**pin(q.read_bytes()),mode=stat.S_IMODE(q.stat().st_mode)))
 write(out/'source-lock.json',dump(lock))
 print(json.dumps(dict(status='PREPARED_COMPLETE_FIVE_MATRIX_SOURCE',source=SOURCE,projected=PROJECTED,native=target['native'],source_lock=pin((out/'source-lock.json').read_bytes()),files=len(lock['files'])+1,original_numeric_cases=88,original_boundary_cases=88,numerical_qualification_granted=False),sort_keys=True))
if __name__=='__main__':main()
