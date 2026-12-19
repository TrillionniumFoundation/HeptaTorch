from pathlib import Path
import json,hashlib,ast
OLD=Path('/run/heptatorch-f64-leafview-ad3815-v1');R=Path('/run/heptatorch-f64-leafview-ad3822-v2');P=R/'admission-package';P.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
pair=json.loads((R/'build-v1/paired.json').read_bytes());source=pair['source'];native=pair['native'];proof=pin((R/'source-v1/source-admission.json').read_bytes())
old=(OLD/'admission-package/image_admission.py').read_text();new=old;edits=[]
def edit(a,b):
 global new
 assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b);edits.append(dict(before=a,after=b))
edit("SOURCE=dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf')","SOURCE=dict(bytes="+str(source['bytes'])+",sha256="+repr(source['sha256'])+")")
edit("NATIVE=dict(bytes=13230080,sha256='0ad9d62833aeaafcd8100698b9323aa071290f97888a0cd6cf6416748684dd9e')","NATIVE=dict(bytes="+str(native['bytes'])+",sha256="+repr(native['sha256'])+")")
edit(" inverse(read(here/'basis-image_admission.py'),read(here/'image_admission.py'),json.loads(read(here/'admission-inverse.json')))"," inverse(read(here/'basis-image_admission.py'),read(here/'basis-ad3821-image_admission.py'),json.loads(read(here/'admission-inverse.json')))\n inverse(read(here/'basis-ad3821-image_admission.py'),read(here/'image_admission.py'),json.loads(read(here/'audit-admission-inverse.json')))")
edit("assert closed(package,read)==8","assert closed(package,read)==12")
edit(" M=load(package/'compose.py','actual_leaf_view_AD_composer')"," M=load(package/'compose.py','actual_leaf_view_AD_composer');M.closed()")
edit("dict(bytes=81725,sha256='c320a07ad17a33d5f82ab789f1e6c0cb464c52b20cfdc4319dd2ee062db0d3d3')","dict(bytes="+str(proof['bytes'])+",sha256="+repr(proof['sha256'])+")")
edit("len(current)==3821 and source_proof['functions']==3821 and source_proof['unchanged_parent_functions']==3811","len(current)==3822 and source_proof['functions']==3822 and source_proof['unchanged_parent_functions']==3810 and source_proof['whole_previous_candidate_inverse']==dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf')")
edit("len(source_proof['negative_controls'])==6","len(source_proof['negative_controls'])==8")
edit("'basis-joint3815-build.py','leafview-ad-build-inverse.json'}","'basis-joint3815-build.py','leafview-ad-build-inverse.json','basis-ad3821-build.py','audit-build-inverse.json'}")
edit(" d=json.loads(read(build_package/'leafview-ad-build-inverse.json'));inverse(read(build_package/'basis-joint3815-build.py'),read(build_package/'build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))"," d=json.loads(read(build_package/'leafview-ad-build-inverse.json'));inverse(read(build_package/'basis-joint3815-build.py'),read(build_package/'basis-ad3821-build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))\n d=json.loads(read(build_package/'audit-build-inverse.json'));inverse(read(build_package/'basis-ad3821-build.py'),read(build_package/'build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))")
rev=new
for e in reversed(edits):assert rev.count(e['after'])==1;rev=rev.replace(e['after'],e['before'])
assert rev==old;ast.parse(new)
for name in ['pin','load','inverse','closed']:
 a=[n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)and n.name==name][0];b=[n for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)and n.name==name][0];assert ast.dump(a,include_attributes=False)==ast.dump(b,include_attributes=False)
for name in ['basis-image_admission.py','admission-inverse.json']:(P/name).write_bytes((OLD/'admission-package'/name).read_bytes())
(P/'basis-ad3821-image_admission.py').write_text(old);(P/'image_admission.py').write_text(new)
save(P/'audit-admission-inverse.json',dict(schema='complete-audit3822-admission-inverse-v2',basis=pin(old.encode()),derived=pin(new.encode()),edits=edits))
rows=[]
for p in sorted(P.iterdir()):p.chmod(0o644);rows.append(dict(path=p.name,**pin(p.read_bytes())))
save(P/'source-lock.json',dict(schema='closed-audit3822-admission-v2',files=rows))
save(R/'admission-preparation.json',dict(source=source,native=native,source_proof=proof,admission=pin(new.encode()),whole_edits=len(edits),whole_reverse=True,original4_helpers_AST_unchanged=True,files=len(rows)+1))
print(json.dumps(dict(admission=pin(new.encode()),whole_edits=len(edits),files=len(rows)+1,native=native),sort_keys=True))
