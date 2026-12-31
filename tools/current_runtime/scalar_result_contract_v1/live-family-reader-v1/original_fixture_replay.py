"""Run unchanged original Owner fixture checks against complete captured real bytes.

Only transport I/O is substituted. Every generated request must equal its
original actual frame, and all original physical Memory/arena checks execute.
No source or identity gate is replaced and no native process is launched.
"""
import importlib.util,sys
from common import need,read,save,pin,ungzip

def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def replay_original_fixture(F,report,original_root,out):
 repo=original_root/'family-basis/repository';branch=repo/'tests/typed_backward_branching_v1';original_sys_path=list(sys.path);old_scenarios=sys.modules.pop('scenarios',None)
 B=load(branch/'run.py','_complete_captured_original_branching_%d'%F.family);I=load(repo/'tests/unified_autograd_isolation_v1/run.py','_complete_captured_original_isolation_%d'%F.family);I.B=B;wire,physical,dependencies=B.dependencies(repo)
 calls=F.cap.json(F.prefix+'calls.json');ordered=[(row,F.original_calls[row['label']])for row in calls];original_session=wire.Session
 class CapturedSession:
  def __init__(self,binary,directory):
   self.cursor=0;self.current=(0,0,1,b'');self.frames=0;self.pid=F.transport['pid'];self.exit_code=None;self.pending=None;self.completed=False
  def owner(self):return dict(zip(('pointer','length','live','bytes'),self.current))
  def begin(self,label):
   need(self.pending is None and self.cursor<len(ordered),'one actual original fixture call pending');row,frame=ordered[self.cursor];need(row['label']==label,'unchanged original execute generates every actual call label in exact order');d=F.decoded[frame]
   need(self.current[1:]==d['before'][1:],'all inserted frames restore entire original fixture Owner content/extent/live before next call');self.current=d['before'];self.pending=(row,frame,d)
  def exchange(self,request):
   need(self.pending is not None,'request belongs to original source call');row,frame,d=self.pending;need(request==d['request'],'every original fixture-generated complete request byte equals actual captured request')
   self.current=d['after'];self.frames=frame;self.cursor+=1;return d['response']
  def after(self,label):
   need(self.pending is not None and self.pending[0]['label']==label,'complete pending actual fixture call');frame=self.pending[1];self.pending=None;end=F.post_ends.get(label,frame)
   need(end>=frame,'postlude follows original frame')
   if self.cursor<len(ordered):need(end<ordered[self.cursor][1],'all same-call inserted frames precede next original call')
   else:need(end==len(F.trace),'last original call is final actual frame')
   for index in range(frame+1,end+1):
    need(index not in F.original_calls.values(),'no original fixture call skipped inside postlude');d=F.decoded[index];need(self.current==d['before'],'whole captured postlude adjacent Owner chain');self.current=d['after'];self.frames=index
   need(self.current[1:]==F.decoded[frame]['after'][1:],'all same-call inserted frames restore entire original fixture Owner')
  def finish(self):
   need(self.cursor==len(ordered)and self.pending is None and self.frames==len(F.trace),'all actual original fixture calls and captured frames exhausted');self.exit_code=F.transport['exit_code'];need(self.exit_code==0,'actual original native zero exit');self.completed=True
 class Replay(I.Isolation,B.Case):
  def call(self,commands,label,error=0,readonly=False):
   self.session.begin(label);result=I.Isolation.call(self,commands,label,error=error,readonly=readonly);self.session.after(label);return result
 wire.Session=CapturedSession;actual=None;runner=None
 try:
  runner=Replay(5,5,F.family,wire,physical,None,out);actual=runner.execute();need(actual==report['original'],'entire original fixture returned summary exactly matches actual observation')
  for name in('calls.json','events.json','owners.json'):
   from common import document
   need(document(read(out/name))==F.cap.json(F.prefix+name),'every original fixture regenerated metadata row equals physical actual capture '+name)
  owners=F.cap.json(F.prefix+'owners.json');used=set()
  for row in owners:
   name=row['file'];need(name=='owners/'+row['sha256']+'.bin.gz','whole original content-addressed physical Owner');original=ungzip(F.cap.get(F.prefix+name));replayed=ungzip(read(out/name));need(original==replayed and pin(original)=={k:row[k]for k in('bytes','sha256')},'entire original Owner bytes rebuilt by unchanged fixture checks');used.add(F.prefix+name)
  need({n for n in F.cap.census if n.startswith(F.prefix+'owners/')}==used,'all and only original complete physical Owner snapshots')
  result={'schema':'heptatorch.scalar-result.unchanged-original-fixture-captured-replay.v1','status':'PASS_WHOLE_ORIGINAL_FIXTURE_REPLAY_ON_ACTUAL_CAPTURE','family':F.family,'original_return':actual,'original_calls':len(calls),'original_Owner_rows':len(owners),'original_Owner_files':len(used),'every_generated_request_full_equal':True,'all_original_Memory_and_arena_assertions_executed':True,'both_complete_reclamations_rechecked':True,'original_execute_and_all_helpers_unchanged':True,'native_executed':False,'Torch_executed':False,'transport_from_real_captured_native':True,'runtime_qualified':False}
  F.proof.add('whole-original-fixture-replay',result);return result
 finally:
  wire.Session=original_session;sys.path[:]=original_sys_path;sys.modules.pop('scenarios',None)
  if old_scenarios is not None:sys.modules['scenarios']=old_scenarios
