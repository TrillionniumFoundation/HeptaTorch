"""Actual original rank-N132 observers on the exact newly paired baseline3222 image."""
from pathlib import Path
import hashlib,importlib.util,json,os,sys
R=Path(__file__).resolve().parent
D=Path('/data/heptatorch-rankn-partial3207-r125-v1')
BASE=Path('/data/heptatorch-root-shared-profiles-r126-v1')
PAIR=BASE/'r126-baseline3222-paired-v1'
SOURCE=dict(bytes=10497017,sha256='0b06bce4bcfb890d14ef893e47c86393d8ddc5a2cd1e8750db02fd12549c26fe')
NATIVE=dict(bytes=11976704,sha256='c2009ab2e954f87ccd40019e7dd180ce7f32285ff2493a4a80bce524d65728a4')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,indent=2,sort_keys=True)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022);out=R/'actual-v1';out.mkdir();inputs={}
 def fixed(path,expected=None):
  raw=path.read_bytes();v=pin(raw)
  if expected is not None:assert v==expected, str(path)
  inputs[str(path)]=v;return raw
 pairraw=fixed(PAIR/'report.json',dict(bytes=87461,sha256='a39b28c9a99231361aae07ad31b58061177c22ea4c81a1f5bb0ca49165762bcc'))
 pair=json.loads(pairraw);assert pair['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and pair['source']==SOURCE and pair['native']==NATIVE and pair['functions']==3222 and pair['math_profile']=='baseline' and pair['complete_products_identical'] and pair['all_inputs_unchanged']
 assert pair['builds']['native-first']['products']==pair['builds']['native-second']['products'] and len(pair['builds']['native-first']['products'])==190
 admission=json.loads(fixed(PAIR/'composed/source-admission.json',pair['source_admission']))
 assert admission['status']=='PASS_COMPLETE_JOINT_SOURCE' and admission['source']==SOURCE and admission['frozen_source_pin_asserted'] and admission['whole_parent_inverse'] and admission['whole_sequential_inverse'] and len(admission['inputs']['files'])==633
 for n,w in admission['inputs']['files'].items():fixed(BASE/'repository'/n,w)
 observer=json.loads(fixed(D/'observer-stage.json'));assert observer['status']=='PASS_ALL31_WHOLE_OBSERVER_CASE_DRIVER_INPUTS_AND_ORIGINAL19_INVERSE' and len(observer['files'])==31
 for n,w in observer['files'].items():fixed(D/n,w)
 for n,w in {'reference90/native-reference.json':dict(bytes=734811,sha256='255352099ce8a3daa7533153fe12529575e9b75aab24de0d916c3b972b5d049d'),'referenceK1/native-reference.json':dict(bytes=106425,sha256='475cab265dde4b5b4c4df13c7e550529efc6bd145d034c4a52adbde7997bf79f')}.items():fixed(D/n,w)
 build=PAIR/'native-first';fixed(build/'runtime.hepta',SOURCE);fixed(build/'heptatorch',NATIVE);fixed(build/'build.json',dict(bytes=95234,sha256='69ad74d14dc1de85432bd1e9c21e392ca467687d29f360292adcdc0e1dde90f2'))
 fixed(Path(__file__))
 p=D/'qualification-recovery-v2/observer-basis/process.py';fixed(p,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 s=importlib.util.spec_from_file_location('whole_original_exact_process',p);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
 steps=[]
 def run(label,script,args):
  logs=out/(label+'-process');logs.mkdir();argv=[sys.executable,'-I','-S','-B',str(D/script),*map(str,args)]
  save(logs/'request.json',dict(argv=argv,cwd=str(D),timeout_seconds=600))
  r=P.execute(argv,logs,600,cwd=D)
  for c in ('stdout','stderr'):assert pin((logs/('runner.'+c)).read_bytes())==dict(bytes=r[c+'_bytes'],sha256=r[c+'_sha256'])
  ok=r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not any(r.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
  steps.append(dict(label=label,status='PASS' if ok else 'FAIL',terminal=r))
  print(json.dumps(dict(stage=label,status=steps[-1]['status'],exit_code=r['exit_code'])),flush=True);return ok
 for label,script,extra in [('runtime6','runtime6.py',[]),('boundary12','boundary.py',['--opcode','58']),('protocol10','probe_partial58.py',['--extension'])]:
  run(label,script,['--build',build,'--output',out/label,*extra])
 for label,plan,ref in [('numeric90','literal90-cases.json','reference90'),('numericK1','literalK1-cases.json','referenceK1')]:
  ok=run(label,'qualification-recovery-v2/native.py',['--build',build,'--cases',D/'plans'/plan,'--output',out/label,'--opcode','58'])
  if ok:run(label+'-join','join.py',['--native',out/label/'report.json','--reference',D/ref/'native-reference.json','--plan',D/'plans'/plan,'--output',out/(label+'-join.json')])
 for path,w in inputs.items():assert pin(Path(path).read_bytes())==w,'complete actual input unchanged '+path
 result=dict(schema='heptatorch.unified3222.fresh-rankn132.v1',status='PASS' if len(steps)==7 and all(s['status']=='PASS' for s in steps) else 'FAIL',source=SOURCE,native=NATIVE,paired_report=pin(pairraw),inputs=inputs,steps=steps,native_executed=True,original132_observer_and_literal_plan_bytes_unchanged=True,previous_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(out/'report.json',result);print(json.dumps(dict(status=result['status'],stages=len(steps),output=str(out))),flush=True);return int(result['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
