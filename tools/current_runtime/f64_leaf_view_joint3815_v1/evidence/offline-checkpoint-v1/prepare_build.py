from pathlib import Path
import json,hashlib,ast
R=Path('/run/heptatorch-f64-leafview-joint3815-v1');P=R/'native-package';P.mkdir(exist_ok=False)
basis=Path('/run/heptatorch-f64-leafview-requires-v1/native-package-v1')
old=(basis/'build.py').read_text()
edits=[
("parser.add_argument('--source-proof',type=Path,required=True);","parser.add_argument('--source-proof',type=Path,required=True);parser.add_argument('--parent',type=Path,required=True);"),
("SHA='2381859dc80af8a9d55313898d83558af91f07098de2c985c8b8bbc2cf062daf'","SHA='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1'"),
("dict(bytes=12264510,sha256=SHA)","dict(bytes=12485885,sha256=SHA)"),
("dict(bytes=11636,sha256='5bd902782c15b1f936a421bd5a1140b204b2101c76483ff840f3f720e85e688e')","dict(bytes=11817,sha256='11b075194f6e1de2015af357496983f220cd6fb3cc6ee95c5209c024656457fd')"),
("source_raw=S.read_bytes();before[S]","assert proof['whole_function_delta_matches_actual3790'] and proof['functions']==3815\nparent_raw=A.parent.read_bytes();assert pin(parent_raw)==proof['parent']==dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859');assert not A.parent.is_symlink() and (A.parent.stat().st_mode&511)==420;before[A.parent]=(parent_raw,420)\nsource_raw=S.read_bytes();before[S]"),
("'--name','f64-leaf-view-requires-v1','--prefix','f64leafviewv1'","'--name','f64-leaf-view-joint3815-v1','--prefix','f64leafviewjointv1'"),
("for name in ('native-first','native-second'):run(","assert len(json.loads((O/'partition/manifest.json').read_bytes())['units'])==31\nfor name in ('native-first','native-second'):run("),
("3<=unit_count<=64","unit_count==31")]
s=old
for a,b in edits:
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
reverse=s
for a,b in reversed(edits):
 assert reverse.count(b)==1;reverse=reverse.replace(b,a,1)
assert reverse==old;ast.parse(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
(P/'build.py').write_text(s);(P/'basis-leafview-build.py').write_text(old)
for name in ('basis-build.py','builder-inverse.json','build-inputs-lock.json'):(P/name).write_bytes((basis/name).read_bytes())
(P/'joint-build-inverse.json').write_text(json.dumps(dict(basis=pin(old.encode()),derived=pin(s.encode()),edits=[dict(before=a,after=b) for a,b in edits],original_phase_timeout_seconds=1200,original_unit_count=31,original_image_bytes=16777216),sort_keys=True,indent=2)+'\n')
for p in P.iterdir():p.chmod(0o644)
print(json.dumps(dict(package=str(P),build=pin(s.encode()),files=len(list(P.iterdir())))))
