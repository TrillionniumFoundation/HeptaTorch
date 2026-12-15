import sys,json,pathlib,hashlib,traceback,os,signal,struct
P=pathlib.Path
out=P("/home/qian-qi/heptatorch-1b03-cross-add2280-dev-v1");out.mkdir(exist_ok=False)
(out/"producer.py").write_text(sys.argv[1])
pkg=P("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4/tests/cross_family_views_v3")
sys.path.insert(0,str(pkg));import gate
f=gate.framework(P("/data/heptatorch-1b03-owned-sgd2191-v1/source/tests/typed_view_vjp_common_v1"))
binary=P("/home/qian-qi/heptatorch-1b03-cross-add2280-build-v1/cold-a/native/heptatorch")
def identity(q):
 b=q.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
pin=identity(binary);assert pin==dict(bytes=8531968,sha256="37fa8ed017da19e9b6d70e58398341f3f3c8506dec50fd011533117a2e9cd85c")
report=dict(schema="heptatorch.cross224.development.v1",status="RUNNING",native=pin,cases=[],runtime_qualified=False)
current=None
try:
 for dtype in(5,6):
  for shared in(True,False):
   name=("half"if dtype==5 else"bf16")+("-shared"if shared else"-two-leaves")
   current=f.native.CapturedRun(f.wire,f.observe,binary,out/name)
   g=dict(dtype=dtype,shape=[1,1,1,1,4],strides=[4,4,4,4,1],offset=0,storage_elements=4,physical_hex=("003c"if dtype==5 else"803f")*4)
   leaves=[];views=[];roots=[]
   for i in range(1 if shared else 2):
    h=current.call((current.create(g),),label="leaf"+str(i)+"-create")[0]["value"]
    assert h;current.call(((164,1,1,h,0,0,0,0),),label="leaf"+str(i)+"-requires-grad");leaves.append(h)
   for branch in range(2):
    parent=leaves[0 if shared else branch]
    for depth,family in enumerate((217,220)if branch==0 else(220,217)):
     raw=f.native.geometry({k:v for k,v in g.items()if k!="physical_hex"})
     h=current.call(((2301,1,11 if family==217 else 7,parent,current.wire.Payload(raw),len(raw),0,0),),label="branch"+str(branch)+"-view"+str(depth))[0]["value"]
     assert h;views.append(h);parent=h
    roots.append(parent)
   current.call(((218,1,2,roots[0],roots[1],0,0,0),),label="legacy217-guard-preserved",error=7)
   add=current.call(((2301,1,12,roots[0],roots[1],0,0,0),),label="actual-mixed-Add")[0]["value"];assert add
   seed=current.call((current.create(g),),label="seed-create")[0]["value"];assert seed
   q=current.call(((2301,1,8,add,0,0,0,0),(2301,1,9,add,0,0,0,0)),label="Add-query-values",readonly=True)
   assert q[1]["payload"]==struct.pack("<4H",*[0x4000]*4)
   gradients=[]
   for step in range(3):
    if step==2:
     for h in reversed(views):current.call(((2301,1,10,h,0,0,0,0),),label="release-view-"+str(h))
     for h in leaves:current.call(((2301,1,10,h,0,0,0,0),),label="release-leaf-"+str(h))
    request=(2301,1,1,add,seed,1,0,0)
    current.call((request,(2301,1,99,add,0,0,0,0)),label="late-rollback-"+str(step),error=7)
    current.call((request,),label="backward-"+str(step))
    if step==0:
     gradients=[current.call(((2301,1,2,h,0,0,0,0),),label="get-grad-"+str(i))[0]["value"]for i,h in enumerate(leaves)]
    snapshots=[]
    for i,h in enumerate(gradients):
     q=current.call(((2301,1,4,h,0,0,0,0),(2301,1,5,h,0,0,0,0)),label="grad-query-"+str(step)+"-"+str(i),readonly=True)
     n=(step+1)*(2 if shared else 1)
     codes={5:{1:0x3c00,2:0x4000,3:0x4200,4:0x4400,6:0x4600},6:{1:0x3f80,2:0x4000,3:0x4040,4:0x4080,6:0x40c0}}
     assert q[1]["payload"]==struct.pack("<4H",*[codes[dtype][n]]*4),(name,step,q)
     words=f.native.words(q[0]["payload"]);assert words[8]==step+(0 if shared else 1),(name,step,words)
     snapshots.append(dict(gradient=h,query=list(words),raw16=q[1]["payload"].hex()))
    report["cases"].append(dict(name=name,step=step,gradients=snapshots))
   current.call(((2301,1,10,add,0,0,0,0),),label="release-Add-and-private-parents")
   for h in gradients:current.call(((2301,1,5,h,0,0,0,0),),label="public-gradient-survives-leaf",readonly=True)
   current.call(((147,1,5,seed,0,0,0,0),),label="release-seed")
   for h in gradients:current.call(((2301,1,6,h,0,0,0,0),),label="release-grad")
   current.owner("final-complete-owner",True);current.finish();assert current.session.poll()==0
   current=None
 assert identity(binary)==pin
 report["status"]="PASS_DEVELOPMENT_FOUR_TOPOLOGIES_NOT_NUMERICAL_QUALIFICATION"
except BaseException as ex:
 report.update(status="FAIL_DEVELOPMENT",error=str(ex),traceback=traceback.format_exc())
 if current is not None:
  try:
   current.failure()
   if current.session.poll()is None:os.kill(current.session.pid,signal.SIGKILL)
  except BaseException:report["cleanup_error"]=traceback.format_exc()
 raise
finally:(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":report["status"],"events":len(report["cases"]),"runtime_qualified":False}))
