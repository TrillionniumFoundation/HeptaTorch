"""Release only the exact dead transient unit after preserving its terminal state.

This does not start, signal, restart, or re-execute any SOURCE process.
All original SOURCE files and durable H jobs remain unchanged.
"""
import json,os,subprocess
UNIT='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
EXPECTED_DESCRIPTION='[systemd-run] /usr/bin/python3 -I -S -B '+H+'/r56-current110-source147-controls-v13/LOCAL_STAGE_ENTRY.py '+H+'/r56-current110-source147-actual-v13/receipts/r56-current110-source147-ci-v1/REQUEST.json '+H+'/r56-current110-source147-actual-v13/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json'
env=dict(os.environ,XDG_RUNTIME_DIR='/run/user/'+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(os.getuid())+'/bus')
def query():
 argv=['/usr/bin/systemctl','--user','show',UNIT,'--property=Id,Description,LoadState,ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,ControlGroup,MemoryMax,RuntimeMaxUSec,InvocationID']
 r=subprocess.run(argv,env=env,capture_output=True,timeout=5)
 result=dict(argv=argv,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode())
 result['properties']=dict(line.split('=',1)for line in result['stdout'].splitlines()if '='in line)
 return result
before=query();p=before['properties']
assert before['exit_code']==0 and not before['stderr']
assert p['Id']==UNIT and p['Description']==EXPECTED_DESCRIPTION
assert p['LoadState']=='loaded'and p['ActiveState']==p['SubState']=='failed'
assert p['Result']=='oom-kill'and p['ExecMainCode']=='2'and p['ExecMainStatus']=='9'and p['MainPID']=='0'and p['ControlGroup']==''
assert p['InvocationID']=='dc43ad79a575497ea53349cbd889239c'
assert p['MemoryMax']=='2147483648'and p['RuntimeMaxUSec']=='3min'
print(json.dumps(dict(phase='exact_dead_original_v13_unit_verified',before=before),sort_keys=True),flush=True)
argv=['/usr/bin/systemctl','--user','reset-failed',UNIT]
r=subprocess.run(argv,env=env,capture_output=True,timeout=5)
reset=dict(argv=argv,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode())
assert r.returncode==0
after=query();a=after['properties']
assert after['exit_code']in(0,1,4)and a['LoadState']=='not-found'and a['MainPID']=='0'and a['ControlGroup']==''
print(json.dumps(dict(schema='heptatorch.exact-terminated-source-unit-release.v1',status='PASS_EXACT_TERMINATED_V13_UNIT_NAME_RELEASED',before=before,reset=reset,after=after,source_process_started=False,source_process_signalled=False,original_failure_files_modified=False,old_H_job_replayed=False),sort_keys=True),flush=True)
