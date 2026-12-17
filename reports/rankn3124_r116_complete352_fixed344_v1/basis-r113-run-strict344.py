#!/usr/bin/env python3
import hashlib,importlib.util,json,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
R=Path('/tmp/heptatorch-rankn3112-r113-strict344-source-v2')
OUT=Path('/tmp/heptatorch-rankn3112-r113-strict344-actual-v2')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated supervisor')
idxraw=(R/'source-index.json').read_bytes();need(pin(idxraw)==dict(bytes=1216,sha256='eeb67a1fef5a98b1bc2909cfa6fef60c3a36f8c3d2e74f8267d5d0958dc5aece'),'exact frozen9 source index')
idx=json.loads(idxraw);need({p.name for p in R.iterdir()}==set(idx['files'])|{'source-index.json'},'full source9 census')
for n,w in idx['files'].items():need(pin((R/n).read_bytes())==w,'full strict source '+n)
source=Path('/tmp/heptatorch-rankn3112-r113-normal352-v1/source/basis/process.py')
need(pin(source.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original9586 supervisor')
spec=importlib.util.spec_from_file_location('strict344_original9586',source);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
OUT.mkdir();process=OUT/'process';process.mkdir()
command=[sys.executable,'-I','-S','-B',str(R/'compare.py'),'--variant','current3112_r113','--native-report','/tmp/heptatorch-rankn3112-r113-normal352-v1/native352/report.json','--pure-report','/tmp/heptatorch-rankn3112-r113-normal352-v1/pure352/report.json','--build-directory','/tmp/heptatorch-root-r113-unified3112-restored/paired/native-first','--native-sources','/tmp/heptatorch-rankn3112-r113-normal352-v1/prepared/observer','--reference','/tmp/heptatorch-fixed344-cloud-r113-v1/restored/payload/actual344/actual344','--reference-relocations','/tmp/heptatorch-fixed344-cloud-r113-v1/strict-relocations.json','--output',str(OUT/'strict')]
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
