from pathlib import Path
import json,hashlib,ast
R=Path('/run/heptatorch-f64-leafview-joint3815-v1');P=R/'public14-package';P.mkdir(exist_ok=False)
B=Path('/run/heptatorch-f64-leafview-requires-v1/public14-package-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
records=[]
def derive(name,edits):
 old=(B/name).read_text();new=old
 for a,b in edits:
  assert new.count(a)==1,(name,a,new.count(a));new=new.replace(a,b,1)
 back=new
 for a,b in reversed(edits):
  assert back.count(b)==1;back=back.replace(b,a,1)
 assert back==old;ast.parse(new);(P/name).write_text(new)
 (P/('basis-'+name)).write_text(old)
 records.append(dict(path=name,basis='basis-'+name,before=pin(old.encode()),after=pin(new.encode()),edits=[dict(before=a,after=b) for a,b in edits]))
derive('image_admission.py',[
("SOURCE=dict(bytes=12264510,sha256='2381859dc80af8a9d55313898d83558af91f07098de2c985c8b8bbc2cf062daf')","SOURCE=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1')"),
("NATIVE=dict(bytes=13017088,sha256='acf05423ae007a0985c554ff014aa40c052aabf8e9176ccffb18715601ca765f')","NATIVE=dict(bytes=13225984,sha256='837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f')"),
("def admit(root,basis_root,basis,read):","def admit(root,basis_root,basis,read,parent_input):"),
("source_dir=root/'source-checked-v2/source';package=root/'package-v2';assert closed(package,read)==9","source_dir=root/'source-v1';package=root/'source-package';assert closed(package,read)==8"),
("M=load(package/'compose.py','actual_leaf_view_composer');G=load(package/'check_source.py','actual_leaf_view_source_reader')","M=load(package/'compose.py','actual_leaf_view_composer')"),
("parent=read(basis_root/'source3786/aggregate.hepta',M.PARENT)","parent=read(parent_input,M.PARENT)"),
("dict(bytes=11636,sha256='5bd902782c15b1f936a421bd5a1140b204b2101c76483ff840f3f720e85e688e')","dict(bytes=11817,sha256='11b075194f6e1de2015af357496983f220cd6fb3cc6ee95c5209c024656457fd')"),
("G.check_candidate(M,B,parent,source,source_proof)","old=B.parse_source(parent)['definitions'];added,changed,ignored=M.derive(old)\n assert len(old)==3811 and len(B.parse_source(source)['definitions'])==3815\n assert source==parent[:parent.index(b'fn ')]+b''.join(changed.get(n,b) for n,b in old.items())+b''.join(added.values())\n assert source_proof['source']==SOURCE and source_proof['parent']==M.PARENT and source_proof['whole_parent_inverse'] and source_proof['whole_inputs_rechecked'] and source_proof['whole_function_delta_matches_actual3790']\n assert {n:pin(old[n]) for n in changed}==M.DELTA_BEFORE and {n:pin(b) for n,b in dict(changed,**added).items()}==M.DELTA_AFTER"),
("build_package=root/'native-package-v1';assert {p.name for p in build_package.iterdir()}=={'build.py','basis-build.py','builder-inverse.json','build-inputs-lock.json'}","build_package=root/'native-package';assert {p.name for p in build_package.iterdir()}=={'build.py','basis-build.py','basis-leafview-build.py','builder-inverse.json','joint-build-inverse.json','build-inputs-lock.json'}"),
("inverse(read(build_package/'basis-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'builder-inverse.json')))","inverse(read(build_package/'basis-build.py'),read(build_package/'basis-leafview-build.py'),json.loads(read(build_package/'builder-inverse.json')))\n inverse(read(build_package/'basis-leafview-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'joint-build-inverse.json')))")])
derive('run_native.py',[
("('root','output','basis','build-basis')","('root','output','basis','build-basis','parent')"),
("accepted=A.admit(root,a.build_basis.resolve(),basis,admit)","accepted=A.admit(root,a.build_basis.resolve(),basis,admit,a.parent.resolve())")])
derive('check_source.py',[
("('root','build-basis','basis','output')","('root','build-basis','basis','output','parent')"),
("accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis.resolve(),read)","accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis.resolve(),read,a.parent.resolve())"),
("old=read(HERE/'basis-run_native.py');new=read(HERE/'run_native.py');doc=json.loads(read(HERE/'controller-inverse.json'));A.inverse(old,new,doc)\n assert old==read(a.basis/'run_native.py')",
"old=read(HERE/'original-run_native.py');previous=read(HERE/'basis-run_native.py');old_doc=json.loads(read(HERE/'controller-inverse.json'));A.inverse(old,previous,old_doc)\n assert old==read(a.basis/'run_native.py')\n docs=json.loads(read(HERE/'joint-consumer-inverse.json'))['files']\n for item in docs:\n  A.inverse(read(HERE/item['basis']),read(HERE/item['path']),dict(basis=item['before'],derived=item['after'],edits=item['edits']))\n new=read(HERE/'run_native.py');doc=next(x for x in docs if x['path']=='run_native.py');doc=dict(basis=doc['before'],derived=doc['after'],edits=doc['edits']);old=previous")])
(P/'controller-inverse.json').write_bytes((B/'controller-inverse.json').read_bytes())
(P/'original-run_native.py').write_bytes((B/'basis-run_native.py').read_bytes())
(P/'joint-consumer-inverse.json').write_text(json.dumps(dict(files=records),sort_keys=True,indent=2)+'\n')
(P/'README.md').write_text('Complete original eight-case public14 numerical observer, plan, reference and reader remain untouched. This successor admits the exact3815 source, all three-plus-four whole-function donor projections, all3811 parent bytes, original build controller chain, both66 products and all64 compiler/linker records before executing the observer. All original31-unit,16MiB,32768-call and1200-second limits remain. No qualification from the earlier3790 image is inherited.\\n')
for p in P.iterdir():p.chmod(0o644)
(P/'source-lock.json').write_text(json.dumps(dict(files=[dict(path=p.name,**pin(p.read_bytes())) for p in sorted(P.iterdir())]),sort_keys=True,indent=2)+'\n');(P/'source-lock.json').chmod(0o644)
print(json.dumps(dict(files=len(list(P.iterdir())),package=str(P))))
