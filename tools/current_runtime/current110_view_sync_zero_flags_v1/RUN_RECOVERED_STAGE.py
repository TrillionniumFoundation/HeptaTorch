"""Run one separately identified bounded attempt, then immediately capture it."""
from pathlib import Path
import hashlib,json,subprocess,sys,time

root=Path('/workspace/heptatorch-zero-flags-recovered-v2')
delivery=Path(__file__).resolve().parent
stage=sys.argv[1]
commands={
    'model':[sys.executable,'-u',str(root/'RUN_MODEL_V1.py')],
    'build':[sys.executable,'-u',str(root/'BUILD_ZERO_FLAGS_NATIVE_V1.py')],
    'candidate':[sys.executable,'-u',str(root/'PROFILE_ZERO_FLAGS_FIXED_FRAMES_V2.py'),'candidate']}
assert stage in commands
started=time.monotonic()
# The unchanged bounded child controllers own their original CPU/wall/AS guards.
p=subprocess.run(commands[stage],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for suffix,raw in [('stdout',p.stdout),('stderr',p.stderr)]:
    with (root/(stage.upper()+'_COLLECTED.'+suffix)).open('xb')as f:f.write(raw)
report=dict(schema='heptatorch.zero-flags.separately-collected-recovered-stage.v1',stage=stage,exit_code=p.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_eof=True,stderr_eof=True,original_controller_resource_limits_unchanged=True,first_attempt_results_unchanged=True)
(root/(stage.upper()+'_COLLECTION.json')).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True),flush=True)
print(p.stdout.decode(errors='replace'),flush=True)
print(p.stderr.decode(errors='replace'),flush=True)
# Capture even a failed attempt when its original controller produced a report.
for script in ['SNAPSHOT_STAGE_V2.py','PREPARE_STAGE_TRANSPORT_V2.py']:
    capture=subprocess.run([sys.executable,str(delivery/script),stage],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    for suffix,raw in [('stdout',capture.stdout),('stderr',capture.stderr)]:
        with (root/(stage.upper()+'_'+script+'.'+suffix)).open('xb')as f:f.write(raw)
    print(capture.stdout.decode(errors='replace'),flush=True)
    print(capture.stderr.decode(errors='replace'),flush=True)
    if capture.returncode:raise RuntimeError('post-attempt complete capture failed: '+script)
sys.exit(p.returncode)
