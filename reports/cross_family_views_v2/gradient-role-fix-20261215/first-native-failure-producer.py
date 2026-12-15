from pathlib import Path
import hashlib,importlib.util,json,os,signal,struct,sys,traceback
root=Path("/data/heptatorch-1b03-cross217220-native-initial-v1");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1])
out=(root/"quiet.stdout").open("xb");err=(root/"quiet.stderr").open("xb");os.dup2(out.fileno(),1);os.dup2(err.fileno(),2)
prior=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source")
path=prior/"tests/typed_backward_ieee_v1/run.py"
spec=importlib.util.spec_from_file_location("frozen_ieee_transport_create",path);helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
binary=Path("/data/heptatorch-1b03-cross217220-image16-v1/cold-a/native/heptatorch")
def sha(raw):return hashlib.sha256(raw).hexdigest()
assert sha(binary.read_bytes())=="9b19e2aa291df34909875c292d882d51af2f6edc1f82d63ecf225e27783a29fa"
report=dict(schema="heptatorch.cross-family-initial-native-observation.v1",status="RUNNING",cases=[],binary_sha256=sha(binary.read_bytes()),runtime_qualified=False,complete_Owner_replay=False)
session=None
try:
 for case,families in enumerate(((217,220),(220,217),(217,220,220,217))):
  session=helper.wire.Session(binary,directory=root/("case-"+str(case)))
  base=helper.create(session,5,helper.S.desc(64,5,[0x3c00]*64))
  seed=helper.create(session,5,helper.S.desc(48,5,[0x3c00]*48))
  row,=session.run([(202,1,1,base,0,0,0,0)]);assert row["value"]==base
  parents=(-1,0)if len(families)==2 else(-1,-1,0,1)
  geos=((60,2),(48,4))if len(families)==2 else((60,2),(56,4),(48,4),(48,8))
  views=[]
  for family,parent,(count,offset)in zip(families,parents,geos):
   g=helper.S.desc(count,5,[],offset);raw=helper.S.wire_geometry(5,g,64)
   row,=session.run([(2300,1,11 if family==217 else 7,base if parent<0 else views[parent],helper.wire.Payload(raw),len(raw),0,0)])
   assert row["value"]and not row["payload"];views.append(row["value"])
  roots=[i for i in range(len(views))if i not in parents];expected=[0]*64;grad=0
  for j,index in enumerate((roots[0],roots[-1])):
   session.run([(2300,1,1,views[index],seed,1,0,0)])
   row,=session.run([(2300,1,2,base,0,0,0,0)])
   assert not grad or grad==row["value"];grad=row["value"]
   for k in range(geos[index][1],geos[index][1]+48):expected[k]+=1
   data,=session.run([(2300,1,5,grad,0,0,0,0)])
   wanted=struct.pack("<64H",*({0:0,1:0x3c00,2:0x4000}[x]for x in expected));assert data["payload"]==wanted
  for i,v in enumerate(views):
   if i not in roots:session.run([(2300,1,10,v,0,0,0,0)])
  session.run([(2300,1,10,base,0,0,0,0)])
  for i in roots:session.run([(2300,1,10,views[i],0,0,0,0)])
  data,=session.run([(2300,1,5,grad,0,0,0,0)]);assert data["payload"]==wanted
  session.run([(147,1,5,seed,0,0,0,0),(2300,1,6,grad,0,0,0,0)])
  session.finish();report["cases"].append(dict(index=case,families=list(families),frames=session.frames,exit_code=session.poll()));session=None
 report.update(status="PASS_INITIAL_THREE_MIXED_NATIVE_OBSERVATIONS",actual_mixed_parent_and_shared_leaf=True)
except BaseException as error:
 report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 if session is not None:
  try:session.finish()
  except BaseException:
   if session.poll() is None:os.kill(session.pid,signal.SIGKILL);os.waitpid(session.pid,0)
  report["failed_child_exit_code"]=session.poll()
 raise
finally:
 (root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
