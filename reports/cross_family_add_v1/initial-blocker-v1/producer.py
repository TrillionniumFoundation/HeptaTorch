import sys,json,pathlib,hashlib,traceback,os,signal,time
P=pathlib.Path
out=P("/home/qian-qi/heptatorch-1b03-cross-add224-initial-blocker-v1");out.mkdir(exist_ok=False)
(out/"producer.py").write_text(sys.argv[1])
pkg=P("/home/qian-qi/heptatorch-1b03-cross217220-gate88-src-v4/tests/cross_family_views_v3")
sys.path.insert(0,str(pkg));import gate
f=gate.framework(P("/data/heptatorch-1b03-owned-sgd2191-v1/source/tests/typed_view_vjp_common_v1"))
binary=P("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch")
def identity(q):
 b=q.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
pin=identity(binary);assert pin=={"bytes":8417280,"sha256":"528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76"}
report=dict(schema="heptatorch.cross224.original2230.add-blocker.v1",status="RUNNING",native=pin,cases=[],production_capability_qualified=False,complete_numeric_qualification=False)
current=None
try:
 for dtype in (5,15):
  for shared in (True,False):
   name=("half" if dtype==5 else "bf16")+("-shared-leaf" if shared else "-two-leaves")
   current=f.native.CapturedRun(f.wire,f.observe,binary,out/name)
   g=dict(dtype=dtype,shape=[1,1,1,1,4],strides=[4,4,4,4,1],offset=0,storage_elements=4,physical_hex=("003c" if dtype==5 else "803f")*4)
   leaves=[];views=[];handles={}
   for i in range(1 if shared else 2):
    h=current.call((current.create(g),),label="leaf"+str(i)+"-create")[0]["value"]
    assert h;current.call(((164,1,1,h,0,0,0,0),),label="leaf"+str(i)+"-requires-grad")
    leaves.append(h);handles["leaf"+str(i)]=h
   for branch in range(2):
    parent=leaves[0 if shared else branch]
    for depth,family in enumerate((217,220) if branch==0 else (220,217)):
     wire=f.native.geometry({k:v for k,v in g.items() if k!="physical_hex"})
     h=current.call(((2300,1,11 if family==217 else 7,parent,current.wire.Payload(wire),len(wire),0,0),),label="branch"+str(branch)+"-view"+str(depth))[0]["value"]
     assert h and h not in leaves+views;views.append(h);parent=h
    handles["branch"+str(branch)]=parent
   before=current.owner("complete-constructed-mixed-graph",True)
   current.call(((218,1,2,handles["branch0"],handles["branch1"],0,0,0),),label="original217-Add-rejected-by-preserved-family-guard",error=7)
   assert current.owner("after-original-Add-refusal",True)==before
   current.call(((2300,1,12,handles["branch0"],handles["branch1"],0,0,0),),label="existing2230-has-no-mixed-Add-action",error=7)
   assert current.owner("after-unimplemented-Add-action",True)==before
   for h in reversed(views):current.call(((2300,1,10,h,0,0,0,0),),label="release-original-view-"+str(h))
   for h in leaves:current.call(((2300,1,10,h,0,0,0,0),),label="release-original-leaf-"+str(h))
   final=current.owner("final-original-reclamation",True)
   current.finish()
   report["cases"].append(dict(name=name,dtype=dtype,distinct_leaf_count=len(leaves),views=4,original217_Add_status=7,mixed2230_action12_status=7,entire_Owner_rollback=True,frames=len(current.frames),owner_observations=len(current.owners),exit_code=current.session.poll(),native_sha256=current.session.binary_sha256))
   assert current.session.poll()==0
   current=None
 assert identity(binary)==pin
 report["status"]="OBSERVED_ACTUAL_MIXED_ADD_CAPABILITY_REFUSAL_ON_QUALIFIED2230"
except BaseException as e:
 report.update(status="FAIL_PROBE_INFRASTRUCTURE_OR_ASSERTION",error=str(e),traceback=traceback.format_exc())
 if current is not None:
  try:
   current.failure()
   if current.session.poll() is None:os.kill(current.session.pid,signal.SIGKILL)
  except BaseException:report["cleanup_error"]=traceback.format_exc()
 raise
finally:(out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps({"status":report["status"],"cases":len(report["cases"]),"native_executed":True,"production_capability_qualified":False}))
