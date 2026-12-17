"""Restore the complete prepared package while forbidding every original input tree."""
import argparse,hashlib,json,os,sys,types
from pathlib import Path
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
package=a.package.resolve(strict=True);manifest=json.loads((package/'manifest.json').read_bytes())
forbidden=[str(Path(x).absolute()) for x in manifest['original_roots'].values()]
assert all(Path(x).is_absolute() and '..' not in Path(x).parts for x in manifest['original_roots'].values())
attempts=[]
def audit(event,args):
 if event=='open' and args and isinstance(args[0],(str,bytes,os.PathLike)):
  path=str(Path(os.fsdecode(args[0])).absolute())
  if any(path==root or path.startswith(root+'/') for root in forbidden):
   attempts.append(dict(event=event,path=path));raise RuntimeError('original tree forbidden during independent physical restore')
sys.addaudithook(audit)
module=types.ModuleType('complete_portable_restore');module.__file__=str(package/'restore.py')
raw=(package/'restore.py').read_bytes();exec(compile(raw,module.__file__,'exec',dont_inherit=True,optimize=0),module.__dict__)
result=module.restore(package,a.output);assert not attempts
verified=dict(**result,original_roots_read_attempts=attempts,all_original_roots_forbidden=True)
(a.output/'restore-no-original-observed.json').write_text(json.dumps(verified,sort_keys=True,indent=2)+'\n')
print(json.dumps(verified,sort_keys=True))
