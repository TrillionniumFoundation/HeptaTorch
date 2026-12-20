import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'prior/basis'));sys.path.insert(0,str(HERE/'prior'));sys.path.insert(0,str(HERE))
from prove_callers import read,put,pin,enc,snap,audit,parse
def begin():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a=argparse.ArgumentParser();a.add_argument('--inputs',type=Path,required=True);a.add_argument('--output',type=Path,required=True);v=a.parse_args();root=v.inputs.resolve();out=v.output.resolve();out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 paths=sorted([p for p in(root/'inputs').rglob('*')if p.is_file()]+[root/'input-capture.json']+list(HERE.rglob('*.py')));before=snap(paths);put(out/'inputs-before.json',enc(before))
 for p in HERE.rglob('*.py'):put(out/'executed-source'/p.relative_to(HERE),read(p))
 capture=json.loads(read(root/'input-capture.json'))
 for row in capture['files']:
  name=row['destination']
  if '/trial-callers-source-v1/'in name:p=HERE/name.split('/trial-callers-source-v1/',1)[1]
  else:assert '/trial-callers-v1/inputs/'in name;p=root/'inputs'/name.split('/trial-callers-v1/inputs/',1)[1]
  assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and p.stat().st_mode&0o777==row['mode']
 return root,out,paths,before
def finish(out,paths,before,report):
 after=snap(paths);put(out/'inputs-after.json',enc(after));assert before==after;report['inputs_unchanged']=True;put(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
