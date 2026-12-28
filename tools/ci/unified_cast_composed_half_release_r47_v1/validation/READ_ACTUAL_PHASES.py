import ast,json,os,pathlib,sys,types
q=json.loads("".join(sys.argv[1:]));P=pathlib.Path;d=P(q["directory"]);assert not d.exists();d.mkdir(parents=True)
for n,t in q["files"].items():
 if n.endswith(".py"):ast.parse(t,filename=n)
 p=d/n
 with p.open("xb")as f:f.write(t.encode())
 assert p.read_bytes()==t.encode()
def module(n,p):
 m=types.ModuleType(n);m.__file__=str(p);sys.modules[n]=m;exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
C=module("_ci21_validation",d/"RUN_CI21.py");old=module("_ci15_fixed_readers",d/"RUN_CI15.original.py")
repo=P(q["repository"]);B=P(q["local_root"]);cfg=json.loads((d/"INPUTS.json").read_bytes());scode=repo/cfg["source"]["namespace"]
sfiles={n:C.read(scode/n,e)for n,e in cfg["source"]["files"].items()};W=module("_ci21_fixed_portable_reader",scode/"materialize.py");scfg=json.loads(sfiles["INPUTS.json"])
_,cb=W.package(repo,scfg["combined"]);_,rb=W.package(repo,scfg["release"]);rows=[]
for declaration in cfg["stages"]:
 phase=declaration["phase"];base=ip=controls=None
 if phase=="compose":base=P(q["base_assembly"]);ip=P(q["base_index"]);controls=B/"prepare-v1/recovered/controls"
 if phase=="release":base=B/"compose-v1/source/candidate";ip=base.parent/"STATIC_SOURCE_INDEX.json"
 rows.append(C.verify_phase_at(old,W,repo,B,cfg,declaration,sfiles,cb,rb,B/(phase+"-v1"),base,ip,controls))
R=dict(status="PASS_CI21_COMPLETE_THREE_PHASE_READERS_ON_ACTUAL_RECORDS",new_source_execution=False,new_native_execution=False,original18_reexecuted=False,phases=rows,runner=C.entry(d/"RUN_CI21.py"))
rp=C.put(d/"VALIDATION_REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True)
