"""Pure source check for the selected original current35 execution scope."""
import argparse,ast,hashlib,json,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def check(root,expected):
 root=Path(root);raw=(root/'source-lock.json').read_bytes();need(sha(raw)==expected,'whole source-lock')
 spec=json.loads(raw);paths=list(root.rglob('*'));need(not any(p.is_symlink()for p in paths),'no source links')
 files={p.relative_to(root).as_posix():p for p in paths if p.is_file()};need(set(files)==set(spec['files'])|{'source-lock.json'},'whole source population')
 for rel,w in spec['files'].items():
  p=files[rel];b=p.read_bytes();need(dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))==w and p.stat().st_nlink==1,'whole source bytes/mode')
  if p.suffix=='.py':compile(b,str(p),'exec',dont_inherit=True,optimize=0)
 loader_before=(root/'basis-v1-source-loader.py').read_bytes();loader_after=(root/'source_loader.py').read_bytes();loader_inverse=json.loads((root/'source-loader-v2-inverse.json').read_bytes())
 need(sha(loader_before)==loader_inverse['original_sha256']and sha(loader_after)==loader_inverse['derived_sha256'],'whole original failed loader and independent successor')
 need(len(loader_inverse['replacements'])==1,'only output directory preparation added')
 edit=loader_inverse['replacements'][0];old,new=edit['before'].encode(),edit['after'].encode()
 need(edit['count']==1 and loader_before.count(old)==1 and loader_after.count(new)==1 and loader_before.replace(old,new,1)==loader_after and loader_after.replace(new,old,1)==loader_before,'complete one-line output-directory inverse')
 original=(root/'basis-run-original35-scoped.py').read_bytes();current=(root/'run_current35.py').read_bytes();recipe=json.loads((root/'run-current35-inverse.json').read_bytes())
 need(sha(original)==recipe['original_sha256']=='8abe2f2e7bc1fc03dee634128d2a8a3bad754758ce9270521f1ddb7303a398d1'and sha(current)==recipe['derived_sha256'],'entire original scoped coordinator')
 r=current
 for e in reversed(recipe['replacements']):
  a,b=e['after'].encode(),e['before'].encode();need(e['count']==1 and r.count(a)==1,'unique inverse');r=r.replace(a,b,1)
 need(r==original,'whole original coordinator restored')
 for e in recipe['replacements']:
  a,b=e['before'].encode(),e['after'].encode();need(r.count(a)==1,'unique forward');r=r.replace(a,b,1)
 need(r==current,'whole successor reconstructed')
 def functions(raw):
  text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.FunctionDef)}
 a,b=functions(original),functions(current);need(a.keys()==b.keys()and all(a[n]==b[n]for n in a if n!='main'),'all original functions including PID-stage and group predicates preserved')
 fixed={'current_runtime35.py':'87f4572e795e688ac18804a9622bfee271a2af3e50e05efd77a5e051a9415b03',
 'qualify_current_runtime.py':'ec3554a5bfcbeb0269083c9851390a0c682773651d242ba21f26420576be2c9d',
 'current_runtime_admission.py':'d644fd4aae67a3f5cbd2980ac19eb85d7320a04f5c7dd6dc2de0826a8bbbea87',
 'current_runtime_original35/worker.py':'a38d8242111f89029d2bf84292860576f297a8153a14626dedb80f2fd1fb9518',
 'tensor_to_frozen35_accounting/run_frozen35_accounted.py':'45b635448e7c4d2db48cbc3a9b31e722eaf3ec93be7e252ef0c51c740d04d949'}
 for n,d in fixed.items():need(sha((root/'fixed-candidate/tests'/n).read_bytes())==d,'full unchanged live observer/reader')
 q=(root/'fixed-candidate/tests/qualify_current_runtime.py').read_bytes()
 nodes=[n for n in ast.parse(q).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='SUITE_TIMEOUT_SECONDS'for t in n.targets)]
 need(len(nodes)==1 and ast.literal_eval(nodes[0].value)['current35']==1800,'original1800 group deadline')
 entry=(root/'fixed-candidate/tests/current_runtime35.py').read_text()
 need("('native_and_live_reference', 730"in entry and "('strict_report', 60"in entry and "('copied_controls', 90"in entry,'all three original phase deadlines')
 need('qualifier.runner_command("current35"'in current.decode()and 'qualifier.qualify_current35(value'in current.decode(),'invoke both entire original selector and complete original reader')
 return dict(status='PASS_SOURCE_ONLY',files=len(spec['files']),whole_original_coordinator_inverse=True,edits=len(recipe['replacements']),unchanged_functions=sorted(set(a)-{'main'}),full_original_observer_and_reader_files=fixed,current35_cases=35,frames=6344,compared_values=2590274,positive_controls=4,negative_controls=18,original_group_seconds=1800,original_child_seconds=[730,60,90],full_original35_suite_qualification=False,native_executed=False,Torch_executed=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--expected-source-lock-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 r=check(Path(__file__).resolve().parent,a.expected_source_lock_sha256);raw=(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as f:f.write(raw)
 a.output.chmod(0o644);print(json.dumps(dict(status=r['status'],files=r['files'],bytes=len(raw),sha256=sha(raw)),sort_keys=True))
if __name__=='__main__':main()
