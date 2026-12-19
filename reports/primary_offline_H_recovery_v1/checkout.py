import json,os,subprocess
from pathlib import Path
R=Path('/tmp/HeptaTorch-primary-offline-recovery-v1')
R.mkdir(exist_ok=False);C=R/'git-control';C.mkdir();P=R/'repository';P.mkdir()
commit='3c7a5d765bc6ae572996274c42a71faf6ba62a18'
paths=[
 'tools/current_runtime/optimizer_scalar67_step64_v1',
 'tools/current_runtime/f64_leaf_view_ad3822_v2',
 'tools/current_runtime/f64_leaf_view_joint3815_v2',
 'tests/optimizer_scalar67_legacy_regressions_v1',
 'tests/optimizer_joint3815_regressions_v1',
 'tests/adam_f32_step_boundary_public16_v1',
 'tests/adam_step_word_f64_public16_v1',
 'tests/f64_leaf_view_ad_public_diagnostic3815_v1'
]
commands=[['git','init',str(P)],['git','-C',str(P),'remote','add','origin','https://github.com/TrillionniumFoundation/HeptaTorch.git'],['git','-C',str(P),'sparse-checkout','init','--cone'],['git','-C',str(P),'sparse-checkout','set',*paths],['git','-C',str(P),'fetch','--filter=blob:none','--no-tags','--depth=1','origin',commit],['git','-C',str(P),'checkout','--detach',commit]]
(C/'request.json').write_text(json.dumps(dict(commit=commit,paths=paths,commands=commands,host='desktop',scope='Read-only origin fetch and new isolated local checkout'),indent=2)+'\n')
rows=[]
for i,argv in enumerate(commands):
 r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'})
 (C/(str(i)+'.stdout')).write_bytes(r.stdout);(C/(str(i)+'.stderr')).write_bytes(r.stderr)
 rows.append(dict(step=i,exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr)))
 (C/'progress.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(json.dumps(rows[-1]),flush=True)
 if r.returncode:raise SystemExit(r.returncode)
actual=subprocess.check_output(['git','-C',str(P),'rev-parse','HEAD'],text=True).strip();assert actual==commit
print(json.dumps(dict(status='PASS_EXACT_SPARSE_CHECKOUT',commit=actual,repository=str(P),paths=paths)))
