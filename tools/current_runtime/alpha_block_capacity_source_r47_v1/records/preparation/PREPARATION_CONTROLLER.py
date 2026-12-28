import ast,copy,hashlib,json,pathlib,sys
q=json.loads(sys.argv[1]);P=pathlib.Path;root=P(q["root"]);pkg=P(q["package"]);dest=root/"relocated-parent-v1";assert not dest.exists();dest.mkdir(parents=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def read(p,e):
 b=P(p).read_bytes();assert pin(b)=={k:e[k]for k in ("bytes","sha256")};return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
for n,e in q["package_files"].items():read(pkg/n,e)
for n,e in q["execution"].items():read(pkg/"execution"/n,e)
for n in ("SOURCE.py","original/SOURCE.py","execution/RUN_ROOT.py","execution/ORIGINAL_SOURCE_SUPERVISOR.py","execution/LOCAL_STAGE_ENTRY.py"):ast.parse((pkg/n).read_bytes(),str(pkg/n));compile((pkg/n).read_bytes(),str(pkg/n),"exec")
I=json.loads(read(q["parent"]["path"],q["parent"]));J=copy.deepcopy(I);mapping=[]
for g,d,n in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
 assert len(I[g])==n
 for name,row in I[g].items():
  actual=dest/"candidate"/d/name;e=put(actual,read(row["path"],row));J[g][name]["path"]=str(actual);mapping.append(dict(role=g,member=name,original=row,relocated=e))
assert len(mapping)==110
ix=put(dest/"STATIC_SOURCE_INDEX.json",J);pr=put(dest/"EXPLICIT_INPUT_RELOCATION.json",dict(parent=q["parent"],relocated_index=ix,all110=mapping,only_paths_changed=True))
name="alpha-block-capacity-portable-v1"
rq=dict(schema="r47.alpha-block-capacity.actual-request.v1",package=str(pkg),package_files=q["package_files"],proposal=str(root/"proposal-v1"),actual_output=str(root/"actual-v1"),stage=dict(name=name,unit="heptatorch-r47-c188-"+name+"-followupv2.service",script="SOURCE.py",command=["/usr/bin/python3","-I","-S","-B",str(pkg/"SOURCE.py"),"--base-assembly",str(dest/"candidate"),"--base-index",ix["path"],"--output",str(root/"proposal-v1")],timeout_seconds=180,memory_max_bytes=2147483648))
rp=put(pkg/"execution"/"REQUEST.json",rq)
cm=put(pkg/"execution"/"CONTROL_MANIFEST.json",dict(schema="r47.alpha-block-capacity.actual-controls.v1",files={**q["execution"],"REQUEST.json":{k:rp[k]for k in ("bytes","sha256")}}))
put(root/"PREPARATION_REQUEST.json",sys.argv[1].encode());put(root/"PREPARATION_CONTROLLER.py",sys.orig_argv[-2].encode())
rr=put(root/"PREPARATION_REPORT.json",dict(status="PASS_EXACT_RELOCATION_AND_AST_ONLY",parent=q["parent"],index=ix,projection=pr,actual_request=rp,control_manifest=cm,complete_files=110,source_stage_started=False,compiler_executed=False,native_executed=False))
print(json.dumps(dict(report=rr,request=rp,index=ix),sort_keys=True))
