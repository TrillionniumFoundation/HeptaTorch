#!/usr/bin/env python3
"""Stage fixed capsule project sources and run the exact2743 paired builder locally."""
import hashlib, importlib.util, json, os, platform, stat, sys
from pathlib import Path
ROOT=Path('/home/agent/heptatorch-native-r3-recovery-v27')
CAPSULE=ROOT/'parent2732'
PACKAGE=ROOT/'repository/tools/current_runtime/typed_clone_view_v3'
OUTPUT=ROOT/'local-cold2743-v3'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 OUTPUT.mkdir(exist_ok=False)
 source=OUTPUT/'project';source.mkdir()
 manifest_raw=(CAPSULE/'capsule-manifest.json').read_bytes()
 assert pin(manifest_raw)==dict(bytes=102503,sha256='39c5149ae06e4cd2dc4d8f3fd845ce13b9f6be5e567183d132362f2c19eab90d')
 manifest=json.loads(manifest_raw);copied={}
 for name,row in manifest['members'].items():
  if not name.startswith('source/'):continue
  raw=(CAPSULE/name).read_bytes()
  assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
  relative=name[len('source/'):];p=source/relative;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as saved:saved.write(raw)
  p.chmod(row['mode']);copied[relative]=row
 target=source/'tools/current_runtime/typed_clone_view_v3';target.mkdir()
 rows=json.loads((PACKAGE/'source-pins.json').read_bytes())['files']
 for row in rows:
  raw=(PACKAGE/row['path']).read_bytes()
  assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
  with (target/row['path']).open('xb') as saved:saved.write(raw)
  (target/row['path']).chmod(0o644)
 dump(OUTPUT/'stage.json',dict(schema='heptatorch.typed-clone-of-view2743.new-local-stage.recovery-v3',
      parent=manifest['source'],capsule=pin(manifest_raw),copied_sources=copied,new_source_files=rows,
      python=sys.version,platform=platform.platform(),GitHub_CI_result=False,numeric_qualification=False))
 process=OUTPUT/'process';process.mkdir()
 supervisor=CAPSULE/'source/tests/current_runtime_process.py'
 assert pin(supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('original2743_cold_supervisor',supervisor)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 argv=[sys.executable,'-I','-S','-B',str(target/'build.py'),
       '--parent',str(CAPSULE/'runtime/aggregate.hepta'),
       '--compiler',str(CAPSULE/'native/toolchain/stack-module-compiler'),
       '--linker-image16',str(CAPSULE/'native/toolchain/stack-linker-session'),
       '--output',str(OUTPUT/'paired')]
 dump(process/'request.json',dict(argv=argv,cwd=str(source),timeout_seconds=1800))
 receipt=module.execute(argv,process,1800,cwd=source)
 assert json.loads((process/'runner.json').read_bytes())==receipt
 for channel in ('stdout','stderr'):
  assert pin((process/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
 dump(OUTPUT/'outer-receipt.json',receipt)
 print(json.dumps(receipt,sort_keys=True),flush=True)
 assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
 assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
 report=json.loads((OUTPUT/'paired/report.json').read_bytes())
 assert report['status']=='PASS_TYPED_CLONE_OF_VIEW2743_PAIRED_COLD_BUILD_ONLY'
 print(json.dumps({k:report[k] for k in ('status','functions','source','native_sha256','paired_artifacts','complete_products_identical')},sort_keys=True),flush=True)
if __name__=='__main__':main()
