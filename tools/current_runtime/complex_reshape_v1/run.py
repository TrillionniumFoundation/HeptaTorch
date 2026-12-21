"""One-command complete offline reproduction; no native executable or Torch is run."""
import argparse,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,j):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write((json.dumps(j,indent=2,sort_keys=True)+'\n').encode());f.flush();os.fsync(f.fileno())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 package=Path(__file__).resolve().parent;a.output.mkdir(parents=True,exist_ok=False);publication=json.loads((package/'PUBLICATION.json').read_bytes());inputs={}
 for row in publication['files']:
  p=package/row['path'];ph=physical(p);raw=p.read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(ph[2])==row['mode'];inputs[row['path']]={**pin(raw),'physical':ph}
 inputs['PUBLICATION.json']={**pin((package/'PUBLICATION.json').read_bytes()),'physical':physical(package/'PUBLICATION.json')}
 stages=[]
 def run(name,script,args,expected=0):
  folder=a.output/name;folder.mkdir();argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)];save(folder/'request.json',{'argv':argv,'cwd':str(package),'timeout_seconds':180,'expected_exit':expected,'native_and_Torch_producers_forbidden':True})
  start=time.monotonic();result=subprocess.run(argv,cwd=package,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
  for n,b in [('stdout.bin',result.stdout),('stderr.bin',result.stderr)]:
   with (folder/n).open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  terminal={'exit_code':result.returncode,'expected_exit_code':expected,'stdout':pin(result.stdout),'stderr':pin(result.stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'elapsed_seconds':time.monotonic()-start};save(folder/'terminal.json',terminal);stages.append({'name':name,**terminal})
  assert result.returncode==expected and not result.stderr,(name,terminal)
 run('restore-control',package/'source/restore.py',['--package',package,'--output',a.output/'restored'])
 restored=a.output/'restored';root=restored/'originals';cur=root/'current';history=root/'shape-history';shape=cur/'frozen-v3/shape113'
 run('products-control',package/'source/verify_products.py',['--restored',restored,'--output',a.output/'products'])
 groups=[]
 configs=[('baseline-v1',history/'development/plans/baseline-profile-v1.json',history/'development/baseline/heptatorch',history/'baseline',0),('candidate-v1',history/'development/plans/candidate-profile-v1.json',history/'development/candidate-v1/heptatorch',history/'candidate-v1',81),('candidate-v2',history/'development/plans/candidate-profile-v2.json',history/'development/candidate-v2/heptatorch',history/'candidate-v2',93),('candidate-v5-ba739',cur/'shape113-profile-v3.json',cur/'frozen-v3/bindings/python/heptatorch',cur/'shape113-v3',113)]
 for name,profile,bindings,actual,expected in configs:
  original=json.loads((actual/'report.json').read_bytes());groups.append({'name':name,'profile':str(profile),'profile_pin':pin(profile.read_bytes()),'bindings':str(bindings),'actual':str(actual),'report_pin':pin((actual/'report.json').read_bytes()),'frames':original['frames']})
  output=a.output/('comparison-'+name)
  run('comparison-control-'+name,shape/'source/compare_v1.py',['--native',actual/'report.json','--reference',shape/'reference/report.json','--plan',shape/'plans/frozen-plan-v1.json','--output',output],expected=0 if expected==113 else 1)
  comparison=json.loads((output/'report.json').read_bytes());assert comparison['passed']==expected and comparison['failed']==113-expected
 group_file=a.output/'shape-groups.json';save(group_file,{'schema':'heptatorch.shape-modules.recorded-populations.v1','populations':groups})
 run('shape-replay-control',shape/'source/replay_v2.py',['--root',shape,'--groups',group_file,'--output',a.output/'shape-replay'])
 replay=json.loads((a.output/'shape-replay/report.json').read_bytes());assert replay['sessions']==452 and replay['frames']==9136
 for kind,passed,frames in [('baseline',0,214),('candidate',14,554)]:
  output=a.output/(kind+'14-replay')
  run(kind+'14-control',cur/'source/run_successor14_v2.py',['--fixture',cur/'frozen14-v2/cases.json','--profile',cur/'frozen14-v2'/(kind+'-profile.json'),'--bindings',cur/'frozen-v3/bindings/python/heptatorch','--primitives',shape/'source/record_primitives.py','--replay',cur/(kind+'14-v2'),'--output',output])
  report=json.loads((output/'report.json').read_bytes());assert report['passed']==passed and report['sessions']==14 and report['frames']==frames and not report['native_executed']
 run('failure-control',package/'source/verify_failures.py',['--current',cur,'--output',a.output/'failures'])
 manifest=json.loads((restored/'capsule-manifest.json').read_bytes())
 for row in manifest['files']:
  p=root/row['name'];assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(p.stat().st_mode)==row['mode']
 for path,row in inputs.items():
  p=package/path;assert physical(p)==row['physical'] and pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 result={'status':'PASS_COMPLETE_COMPLEX_RESHAPE_AND_SHAPE_API_CAPSULE','restored_files':manifest['count'],'restored_bytes':manifest['logical_bytes'],'complete_sessions':480,'complete_frames':9904,'historical_shape':{'sessions':339,'frames':5744,'strict_pass_counts':[0,81,93]},'current_shape':{'cases':113,'passed':113,'frames':3392},'current_successor14':{'cases':14,'passed':14,'frames':554},'new_baseline14':{'cases':14,'passed':0,'frames':214},'aborted_recorder':{'sessions':1,'complete_frames':11,'exit_code':-15,'qualified':False},'old14_unavailable_originals_gap':True,'source_products':{'tools':32,'products':66,'units':31,'unchanged_unit_objects':29,'external_calls':32273},'stages':stages,'inputs':inputs,'all_public_inputs_unchanged':True,'all_restored_original_bytes_and_modes_unchanged':True,'native_executed':False,'compiler_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
 save(a.output/'report.json',result);print(json.dumps({k:result[k] for k in ('status','restored_files','restored_bytes','complete_sessions','complete_frames','current_shape','current_successor14')}))
if __name__=='__main__':main()
