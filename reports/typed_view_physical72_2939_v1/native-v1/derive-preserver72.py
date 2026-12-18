import ast,hashlib,json
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-root-v26/f16-physical36')
basis=Path('/dev/shm/heptatorch-root-v26/f16-empty348/preserve-native.py').read_text()
text=basis;edits=[]
def change(old,new,count=1):
 global text
 assert text.count(old)==count,(old,text.count(old),count)
 text=text.replace(old,new);edits.append(dict(old=old,new=new,count=count))
change('completed Half reference/deployment/debug/full originals','completed Half reference and two-dtype nonempty native originals')
change('/tmp/heptatorch-f16-empty348-complete-originals-c10d-v1','/tmp/heptatorch-typed-physical72-complete-originals-c10d-v1')
change('/tmp/heptatorch-f16-empty348-native-c10d-v1','/tmp/heptatorch-typed-physical72-native-c10d-v1')
change("REFERENCE=Path('/tmp/heptatorch-f16-empty348-c10d-v1')","REFERENCE=Path('/tmp/heptatorch-f16-physical-div36-c10d-v1')")
change("JOB_IDS=('1a286be326a-774e-3d0a','1a286ca9309-774e-3dac','1a286cc4d35-774e-3dbf','1a286ce61ac-774e-3dda')","JOB_IDS=('1a286d7abca-774e-3e4c','1a286e65ef7-774e-3ef6','1a286e6c154-774e-3efb')")
change('/tmp/heptatorch-f16-empty348-c10d-v1.py','/tmp/heptatorch-f16-physical-div36-c10d-v1.py')
change('/tmp/heptatorch-f16-empty348-deploy-c10d-v1.py','/tmp/heptatorch-typed-physical72-deploy-c10d-v1.py')
change('/tmp/heptatorch-f16-empty348-native-capsule-c10d-v1.zip','/tmp/heptatorch-typed-physical72-capsule-c10d-v1.zip')
change('heptatorch.f16-empty348-complete-originals.v1','heptatorch.typed-physical72-complete-originals.v1')
change("('debug24',24,456,1224,'e55536cc84f2aed96e7f84c40568ab67d14d4084b6c75864f96ab776f19410d8'),\n   ('full348',348,6612,17748,'a21dc972fb1187145e743978192a469850e2ca6fd6fcc57d666d219a1f22957d')","('full72',72,1584,4032,'2937d56ec3c40cc0d7bbb8a720938fbeb9b6bf784b2f970fa6f609d3c010fcb9'),")
change('backward_calls=2*expected','backward_calls=expected')
change('All completed Half reference/native source-deployment/debug/full files and eight original durable files for each job.','All completed Half36 reference and two-dtype72 native source-deployment/full files and eight original durable files for each of three jobs. The original BF16 failed36 report is copied intact into source/fixture/references and is still FAIL; only its actual observations are used.')
change('PASS_COMPLETE_ORIGINAL_HALF348_ARCHIVE_AND_MEMBER_READBACK','PASS_COMPLETE_ORIGINAL_TYPED_PHYSICAL72_ARCHIVE_AND_MEMBER_READBACK')
old="  archive_identity,_=identity(archive)"
new="  report_raw=files['native/full72/actual/report.json'].read_bytes()\n  save(OUT/'native-report.json.gz',gzip.compress(report_raw,compresslevel=9,mtime=0))\n  save(OUT/'manifest.json.gz',gzip.compress(manifest_raw,compresslevel=9,mtime=0))\n  archive_identity,_=identity(archive)"
change(old,new)
ast.parse(text)
inverse=text
for row in reversed(edits):
 assert inverse.count(row['new'])==row['count'],row
 inverse=inverse.replace(row['new'],row['old'])
assert inverse==basis
def pin(s):
 raw=s.encode();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
(ROOT/'preserve-native72.py').write_text(text)
(ROOT/'preserve-native72-basis.py').write_text(basis)
(ROOT/'preserve-native72-inverse.json').write_text(json.dumps(dict(status='PASS_WHOLE_PRESERVER_SOURCE_INVERSE_ONLY',basis=pin(basis),adapted=pin(text),edits=edits,complete_inverse_equal=True,numerical_reexecution=False),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_WHOLE_PRESERVER_SOURCE_INVERSE_ONLY',source=pin(text),edits=len(edits)),sort_keys=True))
