"""Complete source package and complete retained admission inverse; no production run."""
from pathlib import Path
import ast,hashlib,json,stat
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,d):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole inverse identities')
 value=before
 for e in d['changes']:
  a=e['before'].encode();b=e['after'].encode();need(value.count(a)==e['count'],'whole forward count');value=value.replace(a,b)
 need(value==after,'whole forward equality')
 for e in reversed(d['changes']):
  a=e['before'].encode();b=e['after'].encode();need(value.count(b)==e['count'],'whole reverse count');value=value.replace(b,a)
 need(value==before,'whole reverse equality')
def validate(root=HERE):
 root=Path(root);lock=json.loads((root/'source-lock.json').read_bytes());rows=lock['files']
 need(len(rows)==15 and len({r['path']for r in rows})==15,'all fifteen declared source files')
 need(not any(p.is_symlink()for p in root.rglob('*')),'no source symlinks')
 need({p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}=={r['path']for r in rows}|{'source-lock.json'},'closed sixteen-source package')
 source={}
 for row in rows:
  path=root/row['path'];s=path.lstat();raw=path.read_bytes()
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete exact-mode source '+row['path'])
  if path.suffix=='.py':ast.parse(raw)
  source[row['path']]=raw
 before=source['basis-admission-v4/admission.py'];after=source['admission.py'];d=json.loads(source['admission-inverse.json']);inverse(before,after,d)
 need(pin(before)==dict(bytes=38153,sha256='19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c'),'complete original v4 admission')
 old=ast.parse(before);new=ast.parse(after)
 unchanged=['need','pin','ident','load','explicit_functions','original_adapter_controls']
 for name in unchanged:
  a=next(n for n in old.body if isinstance(n,ast.FunctionDef)and n.name==name);b=next(n for n in new.body if isinstance(n,ast.FunctionDef)and n.name==name)
  need(ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False),'whole unchanged helper '+name)
 constants={}
 for tree in(old,new):
  values={}
  for n in tree.body:
   if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ('LIMITS','BAD','LINKER_DERIVATION'):
    values[n.targets[0].id]=ast.literal_eval(n.value)
  constants[id(tree)]=values
 need(constants[id(old)]==constants[id(new)]and len(constants[id(new)]['LIMITS'])==14,'all original native limits and cleanup predicates unchanged')
 need(pin(source['source_evidence.py'])==dict(bytes=17931,sha256='c9ef8fcec0e9d7a5b5847cad20619a2bea792b3d6ec21733a16f2c9709b45bc4'),'complete actually executed source capacity reader')
 for suffix in ('v2-to-retain800','v3-to-v4'):
  if suffix=='v2-to-retain800':a=source['basis-admission-v4/basis-admission-v2.py'];record=source['basis-admission-v4/admission-v2-to-retain800-inverse.json']
  else:a=source['basis-admission-v4/previous-admission-v3.py'];record=source['basis-admission-v4/admission-v3-to-v4-inverse.json']
  inverse(a,before,json.loads(record))
 controls=[]
 mutations=[('derived byte',before,after+b'\n',d),('basis byte',before+b'\n',after,d)]
 bad=json.loads(json.dumps(d));bad['changes'][0]['count']+=1;mutations.append(('forward count',before,after,bad))
 bad=json.loads(json.dumps(d));bad['changes'][0]['after']+=' ';mutations.append(('edit body',before,after,bad))
 for name,a,b,record in mutations:
  try:inverse(a,b,record)
  except (ValueError,KeyError):controls.append(dict(name=name,rejected=True))
  else:raise ValueError('negative inverse accepted '+name)
 return dict(status='PASS_COMPLETE_SOURCE_PACKAGE_AND_WHOLE_INVERSES_ONLY',files=16,admission=pin(after),source_capacity_reader=pin(source['source_evidence.py']),whole_admission_edits=len(d['changes']),whole_original_helpers_unchanged=unchanged,original_limits_and_bad_predicates_unchanged=True,negative_controls=controls,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
def main():
 print(json.dumps(validate(),sort_keys=True))
if __name__=='__main__':main()
