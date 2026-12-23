#!/usr/bin/env python3
"""Reconstruct the frozen SGD IEEE v2 successor with complete source/client inverses."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("base-source","base-client14","parent-package","wire3-package","training-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));X=json.loads(read(P/"TRANSFORMS.json"));D=pathlib.Path(a.parent_package).absolute();G=pathlib.Path(a.wire3_package).absolute();T=pathlib.Path(a.training_package).absolute();B0=pathlib.Path(a.base_source).absolute();J0=pathlib.Path(a.base_client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,D,G,T,B0,J0))
for root,name in((D,"da844"),(G,"wire3"),(T,"training")):
 d=C["dependencies"][name];dependency(root,d["index"],d["inputs"])
parentC=json.loads(read(D/"CONTRACT.json"));assert parentC["after_source60"]==C["before_source60"]and parentC["client14"]==C["before_client14"]
for root,expected in((B0,parentC["base4065_source60"]),(J0,parentC["base4065_client14"])):
 assert members(root)==sorted(expected)
 for n,e in expected.items():read(root/n,e)
O.mkdir(parents=True,mode=0o700)
argv=[sys.executable,"-I","-B","-S",str(D/"reconstruct.py"),"--base-source",str(B0),"--base-client14",str(J0),"--parent-package",str(G),"--patch-package",str(T),"--output",str(O/"parentda844"),"--inputs-sha256",C["dependencies"]["da844"]["inputs"]["sha256"]]
p=subprocess.run(argv,capture_output=True,timeout=240);put(O/"parent.stdout",p.stdout);put(O/"parent.stderr",p.stderr);put(O/"PARENT_PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)));assert p.returncode==0
parent_report=json.loads(read(O/"parentda844/REPORT.json"));assert parent_report["status"]=="PASS_COMPLETE60_PLUS14_AND_TEN_WHOLE_FUNCTION_INVERSE"and parent_report["functions"]==4068 and parent_report["external_calls"]==20608 and parent_report["whole_composed_inverse_to4065"]
B=O/"parentda844/candidate";J=O/"parentda844/client14";assert members(B)==sorted(C["before_source60"])and members(J)==sorted(C["before_client14"])
before={n:read(B/n,e)for n,e in C["before_source60"].items()};cb={n:read(J/n,e)for n,e in C["before_client14"].items()}
builder=types.ModuleType("exact_sgd_ieee_source_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__);assert builder.LIMITS==C["limits"]
sr="tools/current_runtime/source/";patches={n:(read(P/e["before"]["file"],e["before"]),read(P/e["after"]["file"],e["after"]))for n,e in X["native_functions"].items()};assert len(patches)==3
after=dict(before)
for n,b in before.items():
 if n.endswith(".hepta"):
  bp=builder.parse_source(b,unit=n!=sr+"runtime.hepta");a2=b
  for fn,(old,new)in patches.items():
   if fn in bp["definitions"]:assert bp["definitions"][fn]==old and a2.count(old)==1;a2=a2.replace(old,new,1)
  inverse=a2
  for fn,(old,new)in reversed(list(patches.items())):
   if fn in bp["definitions"]:assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
  assert inverse==b
  np=builder.parse_source(a2,unit=n!=sr+"runtime.hepta");assert list(np["definitions"])==list(bp["definitions"])and np["signatures"]==bp["signatures"]and np["imports"]==bp["imports"]and np["exports"]==bp["exports"]
  for fn,old in bp["definitions"].items():assert np["definitions"][fn]==(patches[fn][1]if fn in patches else old)
  after[n]=a2
after[sr+"manifest.json"]=read(P/"manifest.after.json",C["after_source60"][sr+"manifest.json"]);bm=json.loads(before[sr+"manifest.json"]);nm=json.loads(after[sr+"manifest.json"]);inverse=copy.deepcopy(nm);inverse["name"]=bm["name"];inverse["runtime"]=bm["runtime"]
assert len(inverse["units"])==len(bm["units"])==42
for x,y in zip(inverse["units"],bm["units"]):x["sha256"]=y["sha256"]
assert inverse==bm and{n:pin(b)for n,b in after.items()}==C["after_source60"]
def ast_nodes(raw):
 t=raw.decode();lines=t.splitlines(keepends=True);tree=ast.parse(t);out={}
 def walk(body,prefix=""):
  for node in body:
   if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
    name=prefix+node.name
    if name in X["frontend_methods"]:
     start=min([node.lineno]+[d.lineno for d in node.decorator_list])-1;end=node.end_lineno;out[name]=(start,end,"".join(lines[start:end]).encode(),node)
   elif isinstance(node,ast.ClassDef):walk(node.body,node.name+".")
 walk(tree.body);assert set(out)==set(X["frontend_methods"]);return tree,lines,out
module=X["frontend_module"];ob=cb[module];ot,lines,nodes=ast_nodes(ob);edits={}
for n,e in X["frontend_methods"].items():
 old=read(P/e["before"]["file"],e["before"]);new=read(P/e["after"]["file"],e["after"]);assert nodes[n][2]==old;edits[n]=(old,new)
for n in sorted(nodes,key=lambda n:nodes[n][0],reverse=True):
 start,end,old,node=nodes[n];lines[start:end]=[edits[n][1].decode()]
ab="".join(lines).encode();nt,_,newnodes=ast_nodes(ab);inverse=ab
for n,(old,new)in reversed(list(edits.items())):
 assert newnodes[n][2]==new and inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert ast.dump(nodes[n][3].args,include_attributes=False)==ast.dump(newnodes[n][3].args,include_attributes=False)
 assert [ast.dump(d,include_attributes=False)for d in nodes[n][3].decorator_list]==[ast.dump(d,include_attributes=False)for d in newnodes[n][3].decorator_list]
 assert (ast.dump(nodes[n][3].returns,include_attributes=False)if nodes[n][3].returns is not None else None)==(ast.dump(newnodes[n][3].returns,include_attributes=False)if newnodes[n][3].returns is not None else None)
 assert nodes[n][3].name==newnodes[n][3].name and type(nodes[n][3])is type(newnodes[n][3])
assert inverse==ob
rev=copy.deepcopy(nt)
def revert(old,new,prefix=""):
 assert len(old)==len(new)
 for i,(x,y)in enumerate(zip(old,new)):
  name=prefix+getattr(x,"name","")
  if name in edits:new[i]=copy.deepcopy(x)
  elif isinstance(x,ast.ClassDef):assert isinstance(y,ast.ClassDef)and x.name==y.name;revert(x.body,y.body,x.name+".")
revert(ot.body,rev.body);assert ast.dump(ot,include_attributes=False)==ast.dump(rev,include_attributes=False)
ca=dict(cb);ca[module]=ab;assert{n:pin(b)for n,b in ca.items()}==C["after_client14"]
records={}
for family,old,new,dest,reverse,root in(("source60",before,after,O/"candidate",O/"reverse-source60",B),("client14",cb,ca,O/"client14",O/"reverse-client14",J)):
 records[family]={}
 for n,b in old.items():
  mode=stat.S_IMODE((root/n).lstat().st_mode);put(dest/n,new[n],mode);put(reverse/n,b,mode);assert read(reverse/n)==b;records[family][n]=dict(before=pin(b),after=pin(new[n]),reverse=pin(read(reverse/n)))
 assert members(dest)==members(reverse)==sorted(old)
ar,au,summary=builder.check_sources(nm,O/"candidate"/sr,read);external=sum(sum(t.decode()in p["imports"]for t in builder.CALL.findall(raw))for _,raw,p in au);assert summary["functions"]==4068 and len(au)==42 and external==20608
assert sorted(n for n in before if before[n]!=after[n])==C["changed_source_files"]and[n for n in cb if cb[n]!=ca[n]]==[module]
stable();report=dict(schema="heptatorch.sgd-ieee-v2.portable-source.v1",status="PASS_PUBLIC_SGD3_OPTIM3_FULL60_14_INVERSE",functions=4068,units=42,external_calls=20608,source=str(O/"candidate"),client14=str(O/"client14"),changed_functions=sorted(patches),changed_frontend_methods=sorted(edits),all_ABIs_imports_exports_owners_positions_unchanged=True,all_other4065_native_bodies_unchanged=True,all_other_frontend_AST_unchanged=True,all14_limits_unchanged=True,all60_plus14_physical_inverse=True,whole_composed_inverse_to4065=True,records=records,parent_report=dict(path=str(O/"parentda844/REPORT.json"),**pin(read(O/"parentda844/REPORT.json"))),all_bound_input_bytes_and9_unchanged=True,native_compilers_started=0)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
