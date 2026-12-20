"""Immutable input accounting shared by the new migration proofs."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'basis'));sys.path.insert(0,str(HERE))
from prove_callers import enc,pin,read,put,snap,parse,audit
import release_callers as C
PINS={'caller-source.json':(2223950,'4fdd12ed34438510fa125881d9be8068b847f8566aa079dfc90bc047136b8f9b'),'caller-composition.json':(238551,'37e298e7e18ec3567f70ef10fc8898f6a3b2b66189c5817ee286c0a17c732190'),'release-source.json':(240687,'fa80863a1dcd64bbfdf47b66814ad581ac301d6c6c9758c2d8d56e733bd6ae37'),'zero-contract.json':(584728,'6401ae6221bfeeeffc8bc000671bc30d2cd75f0770d2aae633d9b0367f6c1745')}
def begin():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);v=a.parse_args();root=v.inputs.resolve();out=v.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 paths=sorted([p for p in(root/'inputs').rglob('*')if p.is_file()]+[root/'input-capture.json']+list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')));before=snap(paths);put(out/'inputs-before.json',enc(before))
 for p in list(HERE.glob('*.py'))+list((HERE/'basis').glob('*.py')):put(out/'executed-source'/p.relative_to(HERE),read(p))
 capture=json.loads(read(root/'input-capture.json'))
 for r in capture['files']:
  old=r['destination']
  if '/migration-source-v1/'in old:p=HERE/old.split('/migration-source-v1/',1)[1]
  else:assert '/migration-zero-v1/inputs/'in old;p=root/'inputs'/old.split('/migration-zero-v1/inputs/',1)[1]
  assert pin(read(p))=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&0o777==r['mode']
 deps={}
 for name,(n,h)in PINS.items():
  raw=read(root/'inputs/dependencies'/name);assert pin(raw)==dict(bytes=n,sha256=h);deps[name]=json.loads(raw)
 b={p.stem:read(p)for p in(root/'inputs/current').glob('*.hepta')};old={p.stem:read(p)for p in(root/'inputs/previous').glob('*.hepta')};assert set(b)==set(old)==set(deps['caller-source.json']['source_inverse'])and len(b)==29
 for name,raw in b.items():assert raw==old[name]and pin(raw)=={k:deps['caller-source.json']['source_inverse'][name][k]for k in('bytes','sha256')}
 owners=read(root/'inputs/zero-basis/native/owners.hepta');assert pin(owners)==dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806');assert parse(owners)['make_trial']==b['make_trial']
 return root,out,paths,before,b,old,deps
def finish(out,paths,before,report):
 after=snap(paths);put(out/'inputs-after.json',enc(after));assert before==after;report['inputs_unchanged']=True;put(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
