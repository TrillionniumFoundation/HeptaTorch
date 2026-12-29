python3 - <<'PY'
from pathlib import Path
import json,subprocess,time,resource,hashlib
root=Path('/home/qian-qi/HeptaTorch-work/query96-page-cache-39d4e389-bench-paired')
root.mkdir(exist_ok=False)
script=Path('/home/qian-qi/HeptaTorch-work/query96-page-cache-39d4e389-controls/native_benchmark.py')
base=Path('/home/qian-qi/HeptaTorch-work/r47-complex-channels-layout-root-v1/actual-build-v1')
new=Path('/home/qian-qi/HeptaTorch-work/query96-page-cache-39d4e389-build')
rows=[]
def bounded():resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
for ordinal,which in enumerate(['before','after','after','before']):
 output=root/('%02d-%s'%(ordinal,which));binary=(base if which=='before' else new)/'cold/heptatorch'
 command=['/usr/bin/python3','-B',str(script),'--client-root',str(base/'candidate/client14'),'--binary',str(binary),'--output',str(output),'--samples','3','--queries','30']
 started=time.monotonic()
 with (root/('%02d.stdout'%ordinal)).open('xb')as out,(root/('%02d.stderr'%ordinal)).open('xb')as err:
  p=subprocess.run(command,stdout=out,stderr=err,env={},timeout=240,preexec_fn=bounded)
 row={'ordinal':ordinal,'which':which,'command':command,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-started}
 if(output/'REPORT.json').exists():row['report']=json.loads((output/'REPORT.json').read_text())
 rows.append(row);(root/'BATCH.json').write_text(json.dumps({'status':'RUNNING','rows':rows},indent=2,sort_keys=True)+'\n')
 print(json.dumps({'ordinal':ordinal,'which':which,'exit':p.returncode,'elapsed':row['elapsed_seconds'],'cases':[{k:c[k]for k in ['churn_constructions','median_ns_per_query']}for c in row.get('report',{}).get('cases',[])]}),flush=True)
 assert p.returncode==0
(root/'BATCH.json').write_text(json.dumps({'status':'PASS','rows':rows},indent=2,sort_keys=True)+'\n')
PY
