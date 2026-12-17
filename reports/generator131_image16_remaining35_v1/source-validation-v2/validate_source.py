import ast,hashlib,json,os,subprocess,sys,time
from pathlib import Path
root=Path('/dev/shm/heptatorch-generator35-c10d-v2');prod=root/'repo/tools/current_runtime/generator131_image16_remaining35_v1'
work=root/'source-validation-v2';assert not work.exists();work.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
steps=[('prepare',[str(prod/'prepare.py'),'--original-source',str(root/'recovered-transport-v1/original-source'),'--output',str(root/'prepared-source-v2')]),('controls',[str(prod/'source_controls.py'),'--original-source',str(root/'recovered-transport-v1/original-source'),'--prepared',str(root/'prepared-source-v2'),'--output',str(root/'source-controls-v2')])]
for name,args in steps:
    directory=work/name;directory.mkdir();argv=[sys.executable,'-I','-S','-B']+args
    (directory/'request.json').write_text(json.dumps({'argv':argv,'timeout_seconds':60},sort_keys=True,indent=2)+'\n')
    start=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
    (directory/'stdout').write_bytes(p.stdout);(directory/'stderr').write_bytes(p.stderr)
    row={'stage':name,'argv':argv,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-start,'stdout':{'bytes':len(p.stdout),'sha256':sha(p.stdout)},'stderr':{'bytes':len(p.stderr),'sha256':sha(p.stderr)},'stdout_EOF':True,'stderr_EOF':True,'native_executed':False,'Torch_executed':False}
    (directory/'terminal.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n');rows.append(row)
    print(json.dumps(row,sort_keys=True),flush=True)
    if p.returncode or p.stderr:raise SystemExit(p.returncode or 1)
help_rows=[]
for name in ('prepare.py','worker.py','replay.py','run.py','source_controls.py'):
    argv=[sys.executable,'-I','-S','-B',str(prod/name),'--help'];p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    directory=work/('help-'+name);directory.mkdir();(directory/'stdout').write_bytes(p.stdout);(directory/'stderr').write_bytes(p.stderr)
    row={'name':name,'argv':argv,'exit_code':p.returncode,'stdout':{'bytes':len(p.stdout),'sha256':sha(p.stdout)},'stderr':{'bytes':len(p.stderr),'sha256':sha(p.stderr)},'stdout_EOF':True,'stderr_EOF':True}
    (directory/'terminal.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n');help_rows.append(row)
    assert p.returncode==0 and p.stdout and not p.stderr,row
source_report=json.loads((root/'prepared-source-v2/source-admission.json').read_bytes());control_report=json.loads((root/'source-controls-v2/report.json').read_bytes())
assert source_report['status']=='PASS_ALL62_SOURCE_INVERSES_PREPARED_NOT_EXECUTED'
assert control_report['status']=='PASS_COMPLETE_SOURCE_AND_REFUSAL_CONTROLS'
report={'schema':'heptatorch.generator35.complete-new-source-validation.v2','status':'PASS_NEW_FULL_SOURCE_PREPARATION_CONTROLS_AND_FIVE_CLI_ENTRIES','stages':rows,'CLI_entries':help_rows,'original_source_files':62,'new35_executed':False,'Torch_executed':False,'full_pytorch_rewrite_complete':False,'source_admission':{'bytes':(root/'prepared-source-v2/source-admission.json').stat().st_size,'sha256':sha((root/'prepared-source-v2/source-admission.json').read_bytes())},'controls':{'bytes':(root/'source-controls-v2/report.json').stat().st_size,'sha256':sha((root/'source-controls-v2/report.json').read_bytes())}}
(work/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':report['status'],'original_source_files':62,'native_executed':False,'Torch_executed':False},sort_keys=True))
