#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
R=Path('/dev/shm/heptatorch-rankn3124-r116-strict344-v1/source')
OUT=Path('/dev/shm/heptatorch-rankn3124-r116-strict344-v1/actual')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated supervisor')
idxraw=(R/'source-index.json').read_bytes();need(pin(idxraw)==dict(bytes=1840,sha256='157e5049dbf5fee28f5cdd5d18a79d7fb1faea7f216cb2debf8e4b65b4e3eb20'),'exact frozen13 source index')
idx=json.loads(idxraw);need({p.name for p in R.iterdir()}==set(idx['files'])|{'source-index.json'},'full source13 census')
for n,w in idx['files'].items():need(pin((R/n).read_bytes())==w,'full strict source '+n)
source=Path('/dev/shm/heptatorch-rankn3124-r116-normal352-v1/source/basis/process.py')
need(pin(source.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original9586 supervisor')
spec=importlib.util.spec_from_file_location('strict344_original9586',source);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
OUT.mkdir();process=OUT/'process';process.mkdir()
command=[sys.executable,'-I','-S','-B',str(R/'compare.py'),'--variant','current3124_r116','--native-report','/dev/shm/heptatorch-rankn3124-r116-normal352-v1/native352/report.json','--pure-report','/dev/shm/heptatorch-rankn3124-r116-normal352-v1/pure352/report.json','--build-directory','/tmp/heptatorch-root-unified3124-r116-restored/paired-v2/native-first','--native-sources','/dev/shm/heptatorch-rankn3124-r116-normal352-v1/prepared/observer','--reference','/tmp/heptatorch-fixed344-Git-only-r116-v1/actual-restore/restored/payload/actual344/actual344','--reference-relocations','/dev/shm/heptatorch-rankn3124-r116-strict344-v1/reference-relocations.json','--output',str(OUT/'strict')]
(process/'request.json').write_text(json.dumps(dict(argv=command,cwd=str(OUT),timeout_seconds=1800),sort_keys=True,indent=2)+'\n')
receipt=P.execute(command,process,1800,cwd=OUT,mirror_stderr=False)
need(receipt['argv']==command and receipt['started'] and receipt['exit_code'] in (0,1) and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'] and not receipt.get('error'),'whole actual strict terminal')
need(json.loads((process/'runner.json').read_bytes())==receipt,'full receipt')
for ch in ('stdout','stderr'):need(pin((process/('runner.'+ch)).read_bytes())==dict(bytes=receipt[ch+'_bytes'],sha256=receipt[ch+'_sha256']),'entire original stream')
raw=(OUT/'strict/report.json').read_bytes();report=json.loads(raw)
need((report['status']=='PASS_ALL312_FORWARD1364_VALUES_AND_ALL352_EXPLICIT_SCOPE_WITH_ORIGINAL_FIXED_TORCH344')==(receipt['exit_code']==0),'actual exit and result agree')
result=dict(status=report['status'],report=pin(raw),receipt=receipt,summary={k:report.get(k) for k in ('cases','numeric_forward_cases','forward_values','shape_dtype_refusals','unsupported_highrank_gradient_cases','native_resource_refusals','field_comparisons','failures','audit','error')})
(OUT/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(receipt['exit_code'])
