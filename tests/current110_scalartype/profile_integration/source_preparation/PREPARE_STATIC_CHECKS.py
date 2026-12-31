#!/usr/bin/env python3
"""Prepare exact original scope and unchanged framework for the real checker."""
import hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/'heptatorch-current110-scalartype-v1'
OUT=Path('/dev/shm/heptatorch-scalartype-selector-original-scope-v1')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    need(p.read_bytes()==b,'entire prepared file readback')
    return {'path':str(p),**pin(b),'git_blob_sha':git(b)}
need(not OUT.exists(),'fresh exact-scope preparation')
scope_raw=(HERE/'original-r53/SCOPE_INPUTS.json').read_bytes()
need(pin(scope_raw)=={'bytes':842873,'sha256':'05f4b2a6752922cb5405a10f6ae49c09d3373cf258e0851a834d45a815c9ac9b'},'entire source-owned R53 scope')
scope=json.loads(scope_raw);need((scope['native_denominator'],scope['derivative_denominator'],scope['subsystems'])==(2590,688,17),'all original denominators')
rows=[]
for name,row in scope['files'].items():
    b=row['utf8'].encode();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'whole original scope member');rows.append(put(OUT/name,b))
for source,target,wanted in [
    (PRIOR/'original/acceptance_contracts.py','tools/acceptance_contracts.py','3c6e2b0a670c14ca114846b0fc7165872d2a17af'),
    (PRIOR/'original/puretype48_r53_v1.py','tools/acceptance_verifiers/puretype48_r53_v1.py','528867d585bda74190a0d0969f0afd2bc39c4bd8'),
    (PRIOR/'original/CURRENT_CHECK_ACCEPTANCE.py','tools/original_check_acceptance.py','ecb39dc0039dc19134864121715fb23fb2b72d70'),
    (HERE/'original-r53/check_acceptance_contracts.py','tests/check_acceptance_contracts.py','4613a907d3fd31c122554ac5cb701f79ed8bf837'),
    (HERE/'selector-01/tools/check_acceptance.py','tools/check_acceptance.py','c2748d2f9a6be9b7748b821e3e38470f4e53ea22')]:
    raw=source.read_bytes();need(git(raw)==wanted,'exact unchanged original or derived source');rows.append(put(OUT/target,raw))
for row in rows:need(pin(Path(row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')},'complete final preparation reread')
report={'schema':'heptatorch.scalartype.profile-selector.original-scope-preparation.v1','source_scope':pin(scope_raw),'files':rows,'scope':[2590,688,17],'qualified_counts':[0,0,0],'full_native_contracts_observed':False,'current110_profile_admitted':False}
(HERE/'STATIC_PREPARATION.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({'root':str(OUT),'files':len(rows),'status':'PREPARED_REAL_ORIGINAL_SCOPE_ONLY'}))
