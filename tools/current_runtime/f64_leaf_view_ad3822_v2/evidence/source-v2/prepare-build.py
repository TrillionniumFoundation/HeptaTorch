from pathlib import Path
import json,hashlib,ast
OLD=Path('/run/heptatorch-f64-leafview-ad3815-v1');R=Path('/run/heptatorch-f64-leafview-ad3822-v2');P=R/'native-package';P.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
source=pin((R/'source-v1/aggregate.hepta').read_bytes());proof=pin((R/'source-v1/source-admission.json').read_bytes())
old=(OLD/'native-package/build.py').read_text();new=old;edits=[]
def edit(a,b):
 global new
 assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b);edits.append(dict(before=a,after=b))
edit("SHA='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf'","SHA="+repr(source['sha256']))
edit('dict(bytes=12491391,sha256=SHA)','dict(bytes='+str(source['bytes'])+',sha256=SHA)')
edit("dict(bytes=81725,sha256='c320a07ad17a33d5f82ab789f1e6c0cb464c52b20cfdc4319dd2ee062db0d3d3')","dict(bytes="+str(proof['bytes'])+",sha256="+repr(proof['sha256'])+")")
edit("proof['functions']==3821 and proof['unchanged_parent_functions']==3811 and len(proof['negative_controls'])==6","proof['functions']==3822 and proof['unchanged_parent_functions']==3810 and proof['whole_previous_candidate_inverse']==dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf') and len(proof['negative_controls'])==8")
edit("'f64-leaf-view-ad3821-v1'","'f64-leaf-view-ad3822-v2'")
edit("'f64leafviewadv1'","'f64leafviewadv2'")
rev=new
for e in reversed(edits):assert rev.count(e['after'])==1;rev=rev.replace(e['after'],e['before'])
assert rev==old
for name in ['run','pin','basis_path']:
 a=[n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)and n.name==name][0]
 b=[n for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)and n.name==name][0]
 assert ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
for p in (OLD/'native-package').iterdir():(P/p.name).write_bytes(p.read_bytes())
(P/'basis-ad3821-build.py').write_text(old);(P/'build.py').write_text(new)
save(P/'audit-build-inverse.json',dict(schema='complete-audit3822-builder-inverse-v2',before=pin(old.encode()),after=pin(new.encode()),edits=edits))
for p in P.iterdir():p.chmod(0o644)
save(R/'builder-preparation.json',dict(source=source,source_proof=proof,builder=pin(new.encode()),edits=len(edits),complete_inverse=True,run_pin_basis_path_AST_unchanged=True,files=12,original_limits_unchanged=True))
print(json.dumps(dict(source=source,source_proof=proof,builder=pin(new.encode()),files=12),sort_keys=True))
