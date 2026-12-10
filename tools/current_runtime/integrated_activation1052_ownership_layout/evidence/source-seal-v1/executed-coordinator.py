import hashlib,json,subprocess,time,traceback
from pathlib import Path
repo=Path('/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch')
work=Path('/home/qq/heptatorch-work/20261210-96be4b2d/integrated-ownership-layout1056/attempt-v2')
work.mkdir(parents=True,exist_ok=False)
py='/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/python-base/bin/python3.12'
source=repo/'tools/current_runtime/integrated_activation1052_ownership_layout'
parent=Path('/home/qq/heptatorch-work/20261210-96be4b2d/integrated-ownership1052/two-cold-v1/native-1/runtime.hepta')
fixed=Path('/home/qq/heptatorch-cbbf7222-20261208/fixed858')
stages=[]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stage(name,argv,timeout):
    print(json.dumps({'stage':name,'status':'RUNNING'}),flush=True)
    start=time.monotonic()
    out=work/(name+'.stdout');err=work/(name+'.stderr')
    with out.open('xb') as o,err.open('xb') as e:
        result=subprocess.run([str(x) for x in argv],cwd=repo,stdin=subprocess.DEVNULL,stdout=o,stderr=e,timeout=timeout,check=False)
    row={'name':name,'argv':[str(x) for x in argv],'exit_code':result.returncode,'seconds':time.monotonic()-start,'stdout_bytes':out.stat().st_size,'stderr_bytes':err.stat().st_size,'stdout_sha256':sha(out.read_bytes()),'stderr_sha256':sha(err.read_bytes()),'stdout_EOF':True,'stderr_EOF':True}
    stages.append(row)
    (work/(name+'.process.json')).write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
    print(json.dumps(row),flush=True)
    if result.returncode:raise RuntimeError('ownership layout cold stage failed: '+name)
try:
    stage('source-seal',[py,'-I','-S','-B',source/'seal.py','--parent-source',parent,'--output-source',work/'sealed-v1/aggregate.hepta'],1800)
    stage('two-cold',[py,'-I','-S','-B',source/'build_pair.py','--parent-source',parent,'--fixed858-source',fixed/'candidate/aggregate.hepta','--compiler',fixed/'inputs/stack-module-compiler','--linker',fixed/'inputs/generator-session-linker','--output',work/'two-cold-v1'],7200)
    report=json.loads((work/'two-cold-v1/report.json').read_bytes())
    assert report['status']=='PASS_TWO_COLD_BUILDS_ONLY' and report['functions']==1056
    result={'status':'PASS_OWNERSHIP_LAYOUT_SOURCE_AND_TWO_COLD_ONLY','source_sha256':report['source_sha256'],'native_sha256':report['native_sha256'],'build_sha256':report['build_sha256'],'processes':stages,'numerical_qualification_transferred':False}
    (work/'cold-coordinator-result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
except BaseException:
    (work/'cold-coordinator-failure.json').write_text(json.dumps({'status':'FAIL','traceback':traceback.format_exc(),'processes':stages},sort_keys=True,indent=2)+'\n')
    raise
