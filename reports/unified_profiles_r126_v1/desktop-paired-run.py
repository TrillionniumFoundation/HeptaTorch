"""Run each freshly frozen unified profile through the unchanged paired cold gates."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
R=Path('/data/heptatorch-root-shared-profiles-r126-v1')
REPO=R/'repository'
SOURCE=REPO/'tools/current_runtime/unified_profiles_r126_v1'
TOOLS=Path('/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/native-first/toolchain')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,indent=2,sort_keys=True)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022)
 process=SOURCE/'process.py'
 assert pin(process.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('whole_original_paired_profile_supervisor',process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 lockraw=(SOURCE/'inputs-lock.json').read_bytes();assert pin(lockraw)==dict(bytes=118790,sha256='6173c3564e8e30ab40b4232db4af13ddcfcbc37e06223d892b7a9998d87824ff')
 rows=[]
 for profile,count,sourcehash in [('avx2_ha',3227,'629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39'),('baseline',3222,'0b06bce4bcfb890d14ef893e47c86393d8ddc5a2cd1e8750db02fd12549c26fe')]:
  label='r126-'+profile+str(count)+'-paired-v1';out=R/label;logs=R/(label+'-process');logs.mkdir()
  argv=[sys.executable,'-I','-S','-B',str(SOURCE/'build.py'),'--parent',str(R/'baseline3211-v2/canonical3128/aggregate.hepta'),'--math-profile',profile,'--compiler',str(TOOLS/'stack-module-compiler'),'--linker',str(TOOLS/'stack-linker-session'),'--output',str(out)]
  save(logs/'request.json',dict(argv=argv,cwd=str(REPO),timeout_seconds=2400))
  receipt=P.execute(argv,logs,2400,cwd=REPO)
  assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not any(receipt.get(k) for k in ['timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'])
  for c in ('stdout','stderr'):assert pin((logs/('runner.'+c)).read_bytes())==dict(bytes=receipt[c+'_bytes'],sha256=receipt[c+'_sha256'])
  raw=(out/'report.json').read_bytes();report=json.loads(raw)
  assert report['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and report['functions']==count and report['math_profile']==profile and report['source']['sha256']==sourcehash and report['complete_products_identical'] and report['all_inputs_unchanged']
  assert report['builds']['native-first']['products']==report['builds']['native-second']['products']
  assert pin((out/'native-first/heptatorch').read_bytes())==pin((out/'native-second/heptatorch').read_bytes())==report['native']
  assert pin((out/'composed/aggregate.hepta').read_bytes())==report['source']
  row=dict(status='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY',math_profile=profile,functions=count,source=report['source'],native=report['native'],report=pin(raw),source_admission=pin((out/'composed/source-admission.json').read_bytes()),builds={n:dict(build=pin((out/n/'build.json').read_bytes()),native=report['builds'][n]['native'],products=len(report['builds'][n]['products'])) for n in ['native-first','native-second']},paired_output=str(out),actual_terminal=receipt,numerical_qualification_transferred=False)
  save(R/(label+'-identity.json'),row);rows.append(row)
  print(json.dumps({k:row[k] for k in ['status','math_profile','functions','source','native','report','paired_output']}),flush=True)
 assert (SOURCE/'inputs-lock.json').read_bytes()==lockraw
 save(R/'r126-paired-identities-v1.json',dict(status='PASS_BOTH_FRESH_PAIRED_COLD_PROFILES_ONLY',profiles=rows))
if __name__=='__main__':main()
