from pathlib import Path
import json,hashlib,ast
R=Path('/run/heptatorch-f64-leafview-joint3815-v1');P=R/'source-package';P.mkdir(parents=True,exist_ok=False)
basis=Path('/run/heptatorch-f64-leafview-requires-v1/package-v2');old=(basis/'compose.py').read_text();proof=json.loads(Path('/run/heptatorch-f64-leafview-requires-v1/source-checked-v2/source/source-admission.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before={r['name']:r['before'] for r in proof['changed_functions']}
after={r['name']:r['after'] for r in proof['changed_functions']};after.update(proof['new_functions'])
parent=Path('/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta').read_bytes();assert pin(parent)==dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859')
edits=[
("PARENT=dict(bytes=12243123,sha256='6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887')","PARENT=dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859')\nDELTA_BEFORE="+repr(before)+"\nDELTA_AFTER="+repr(after)),
("need(len(old)==3786,'complete parent census')","need(len(old)==3811,'complete parent census')"),
("added,changed,view_edits=derive(old);need(not(set(added)&set(old)),'new names unoccupied')","added,changed,view_edits=derive(old);need(not(set(added)&set(old)),'new names unoccupied')\n need({n:pin(old[n]) for n in changed}==DELTA_BEFORE,'all three prior whole bodies equal actual3790 donor')\n need({n:pin(b) for n,b in dict(changed,**added).items()}==DELTA_AFTER,'all seven whole bodies equal actual3790 donor')"),
("need(len(parsed)==3790 and set(parsed)==set(old)|set(added)","need(len(parsed)==3815 and set(parsed)==set(old)|set(added)"),
("'heptatorch.f64-leaf-view-requires.source.v1'","'heptatorch.f64-leaf-view-joint3815.source.v1'"),
("report['checker_inputs']=CHECKERS;report['whole_inputs_rechecked']=True","report['checker_inputs']=CHECKERS;report['whole_inputs_rechecked']=True;report['whole_function_delta_matches_actual3790']=True;report['donor_source']=dict(bytes=12264510,sha256='2381859dc80af8a9d55313898d83558af91f07098de2c985c8b8bbc2cf062daf')")]
new=old
for a,b in edits:
 assert new.count(a)==1,(a,new.count(a));new=new.replace(a,b,1)
reverse=new
for a,b in reversed(edits):
 assert reverse.count(b)==1;reverse=reverse.replace(b,a,1)
assert reverse==old;ast.parse(new)
(P/'basis-compose.py').write_text(old);(P/'compose.py').write_text(new);(P/'composer-inverse.json').write_text(json.dumps(dict(basis=pin(old.encode()),derived=pin(new.encode()),edits=[dict(before=a,after=b) for a,b in edits]),sort_keys=True,indent=2)+'\n')
(P/'checkers').mkdir()
for p in (basis/'checkers').iterdir():(P/'checkers'/p.name).write_bytes(p.read_bytes())
(P/'README.md').write_text('The unchanged seven-function leaf-view delta from actual3790 is applied to exact3811. Every three old whole body and seven resulting whole bodies must match the independently tested donor. All other 3808 parent bodies remain byte-identical; the entire3811 source is recovered exactly. No numerical qualification is inherited.\\n')
for p in P.rglob('*'):
 if p.is_file():p.chmod(0o644)
locked={p.relative_to(P).as_posix():pin(p.read_bytes()) for p in sorted(P.rglob('*')) if p.is_file()}
(P/'source-lock.json').write_text(json.dumps(dict(files=locked),indent=2,sort_keys=True)+'\n');(P/'source-lock.json').chmod(0o644)
print(json.dumps(dict(package=str(P),compose=pin(new.encode()),files=len(locked)+1)))
