#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,stat,sys,zipfile
from pathlib import Path
R=Path('/tmp/heptatorch-root-unified3124-r115-v1');P=R/'repository';REST=Path('/tmp/heptatorch-root-r113-unified3112-restored')
OUT=Path('/workspace/scratch/26f138161a0c/unified3124-r115-inputs/finished-cold');OUT.mkdir(exist_ok=False)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
source=REST/'paired/native-first/runtime.hepta';assert pin(source.read_bytes())==dict(bytes=10173445,sha256='2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17')
shutil.copy2(source,R/'parent3112.hepta');shutil.copy2(REST/'original-process.py',R/'original-process.py');process=R/'original-process.py'
assert pin(process.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
s=importlib.util.spec_from_file_location('unified3124_original_supervisor',process);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
log=R/'cold-process';log.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(P/'tools/current_runtime/unified3124_v2/build.py'),'--project',str(P),'--parent',str(R/'parent3112.hepta'),'--compiler',str(REST/'paired/native-first/toolchain/stack-module-compiler'),'--linker-image16',str(REST/'paired/native-first/toolchain/stack-linker-session'),'--output',str(R/'paired-v2'),'--timeout','1800']
(R/'cold-request.json').write_text(json.dumps(dict(argv=argv,cwd=str(P),timeout_seconds=4000),sort_keys=True,indent=2)+'\n')
receipt=m.execute(argv,log,4000,cwd=P);(R/'cold-terminal.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
for channel in ['stdout','stderr']:
 assert pin((log/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
ok=receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and receipt['stderr_bytes']==0
summary=dict(schema='heptatorch.unified3124.actual-paired-cold-r115.v2',status='PASS_DOUBLE_COLD' if ok else 'FAIL_DOUBLE_COLD',receipt=receipt,native_application_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
if ok:
 report=json.loads((R/'paired-v2/report.json').read_bytes());assert report['status']=='PASS_UNIFIED3124_PAIRED_COLD_BUILD_ONLY' and report['complete_products_identical'] and report['all_inputs_unchanged'] and report['complete_parent_inverse']
 assert report['source']==dict(bytes=10210578,sha256='e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b')
 summary.update(source=report['source'],native=pin((R/'paired-v2/native-first/heptatorch').read_bytes()),functions=report['functions'],paired_artifacts=report['paired_artifacts'],units=report['builds']['native-first']['units'],paired_report=pin((R/'paired-v2/report.json').read_bytes()))
(R/'cold-summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
archive=OUT/'HeptaTorch_Unified3124_NanV2_CompleteCold_r115_v1.zip';members=OUT/'HeptaTorch_Unified3124_NanV2_CompleteCold_r115_v1.members.json';rows=[]
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(R.rglob('*')):
  if p.is_dir():continue
  a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
  b=p.read_bytes();c=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ['st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'])
  name=p.relative_to(R).as_posix();mode=stat.S_IMODE(a.st_mode);info=zipfile.ZipInfo(name,(2026,12,16,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6);rows.append(dict(path=name,mode=mode,**pin(b)))
with zipfile.ZipFile(archive) as z:
 assert len(z.infolist())==len(rows) and z.testzip() is None
 for x in rows:
  assert pin(z.read(x['path']))=={k:x[k] for k in ['bytes','sha256']} and stat.S_IMODE(z.getinfo(x['path']).external_attr>>16)==x['mode']
  assert pin((R/x['path']).read_bytes())=={k:x[k] for k in ['bytes','sha256']}
capture=dict(schema='heptatorch.unified3124.complete-cold-originals-r115.v2',root=str(R),archive=dict(path=str(archive),**pin(archive.read_bytes())),file_count=len(rows),uncompressed_bytes=sum(x['bytes'] for x in rows),all_original_bytes_crc_sha_modes_verified=True,members=rows,actual_cold_status=summary['status'])
members.write_text(json.dumps(capture,sort_keys=True,indent=2)+'\n');small={k:v for k,v in capture.items() if k!='members'};small['manifest']=dict(path=str(members),**pin(members.read_bytes()));(OUT/'capture.json').write_text(json.dumps(small,sort_keys=True,indent=2)+'\n')
print(json.dumps({'summary':summary,'capture':small}),flush=True);sys.exit(0 if ok else 1)
