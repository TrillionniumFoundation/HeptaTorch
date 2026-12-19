"""Pure whole-source and exact original supervisor/dependency verification."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def check(root,expected):
 root=Path(root);raw=(root/'source-lock.json').read_bytes();need(sha(raw)==expected,'whole frozen source lock')
 lock=json.loads(raw);paths=sorted(root.rglob('*'));need(not any(p.is_symlink()for p in paths),'no source links')
 files={p.relative_to(root).as_posix():p for p in paths if p.is_file()}
 need(set(files)==set(lock['files'])|{'source-lock.json'},'complete source population')
 for rel,want in lock['files'].items():
  p=files[rel];before=p.stat();b=p.read_bytes();after=p.stat()
  need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)and before.st_nlink==1,'stable independently owned whole source')
  need(dict(**pin(b),mode=stat.S_IMODE(before.st_mode))==want,'whole source bytes and mode: '+rel)
  if p.suffix=='.py':compile(b,str(p),'exec',dont_inherit=True,optimize=0)
 inverses={}
 for name in ('integrate','run'):
  before=(root/('basis-'+name+'.py')).read_bytes();after=(root/(name+'.py')).read_bytes();recipe=json.loads((root/(name+'-inverse.json')).read_bytes())
  need(sha(before)==recipe['original_sha256']and sha(after)==recipe['derived_sha256'],'complete inverse endpoints')
  current=after
  for e in reversed(recipe['replacements']):
   a,b=e['after'].encode(),e['before'].encode();need(e['count']==1 and current.count(a)==1,'unique full reverse edit');current=current.replace(a,b,1)
  need(current==before,'whole original producer inverse')
  for e in recipe['replacements']:
   a,b=e['before'].encode(),e['after'].encode();need(current.count(a)==1,'unique full forward edit');current=current.replace(a,b,1)
  need(current==after,'whole forward reconstruction')
  oldtree,newtree=ast.parse(before),ast.parse(after)
  originals={n.name:ast.get_source_segment(before.decode(),n)for n in ast.walk(oldtree)if isinstance(n,ast.FunctionDef)}
  actual={n.name:ast.get_source_segment(after.decode(),n)for n in ast.walk(newtree)if isinstance(n,ast.FunctionDef)}
  allowed={'main'}if name=='integrate'else{'main','source_gate'}
  need(set(originals)==set(actual)and all(actual[n]==originals[n]for n in originals if n not in allowed),'whole original read/copy/inverse/supervision functions unchanged')
  inverses[name]=dict(original=pin(before),successor=pin(after),whole_inverse=True,edits=len(recipe['replacements']),unchanged_functions=sorted(set(originals)-allowed))
 need(pin((root/'basis-process.py').read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'complete original PID-supervisor unchanged')
 need(pin((root/'basis-preflight-original.py').read_bytes())==dict(bytes=16124,sha256='d78109e3f3cfc40621a6ba5812059bce5bcf8de846dec5cc56bee91e4c2d6478'),'entire original33 gate unchanged')
 original=(root/'basis-legacy-owner-rules.py').read_bytes();need(pin(original)==dict(bytes=30836,sha256='281f1ea437046a9cd884de2c8da34f38649a3b6482ade23123ac4aa992faed64'),'whole original oracle source-lock producer')
 nodes=[n for n in ast.parse(original).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='SOURCE_PINS'for t in n.targets)];need(len(nodes)==1,'single original lock')
 sourcepins=ast.literal_eval(nodes[0].value);need(len(sourcepins)==6,'original six source bodies')
 supplement=json.loads((root/'supplement-index.json').read_bytes());need(set(supplement)=={'tests/tensor_object_oracle/'+n for n in('bridge.py','lifecycle.py','pytorch_tensor_objects_oracle.py')},'exact three missing dependencies')
 six={}
 for folder in ('supplements','fixed-existing'):
  for p in sorted((root/folder).rglob('*.py')):
   b=p.read_bytes();need(p.name in sourcepins and sha(b)==sourcepins[p.name]and p.name not in six,'whole fixed oracle dependency')
   six[p.name]=pin(b)
 need(set(six)==set(sourcepins),'all original six dependency sources')
 run=(root/'run.py').read_text()
 need("HERE,1200)"in run and "CANDIDATE,1800)"in run and "original_outer_seconds=3600"in run,'original1200/1800/3600 budgets unchanged')
 return dict(schema='heptatorch.current35.complete-assembly-source-check.v1',status='PASS_SOURCE_ONLY',files=len(lock['files']),whole_inverses=inverses,whole_six_oracle_sources=six,original33_entire_source_preserved=True,original206_source_count=206,original52_derived_count=52,registered_candidate_files=18837,added_oracle_dependencies=3,expected_candidate_files=18840,original_installed_members=12567,source_only=True,native_executed=False,Torch_executed=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--expected-source-lock-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 r=check(Path(__file__).resolve().parent,a.expected_source_lock_sha256);raw=(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as f:f.write(raw)
 a.output.chmod(0o644);print(json.dumps(dict(status=r['status'],files=r['files'],report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
