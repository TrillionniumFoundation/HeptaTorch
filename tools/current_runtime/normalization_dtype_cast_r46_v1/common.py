import argparse,ast,base64,copy,hashlib,io,json,lzma,os,pathlib,re,stat,struct,subprocess,sys,tarfile,time,traceback,types
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def norm(v):return{k:v[k]for k in("bytes","sha256")}
def maps(v):return{k:norm(e)for k,e in v.items()}
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)==norm(e),(str(p),pin(b),norm(e))
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b,mode=0o600):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def ref(p):return dict(path=str(p),**pin(read(p)))
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def tree(root,expected):
 root=pathlib.Path(root);assert members(root)==sorted(expected),str(root)
 return{n:read(root/n,e)for n,e in expected.items()}
def stable():
 for p,e in list(watch.items()):read(p,e)
def manifest(root,index,expected,complete=False):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():
  pn=pathlib.PurePosixPath(n);assert not pn.is_absolute()and".."not in pn.parts;read(root/n,e)
 return d
def parser(names):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in names:ap.add_argument("--"+n,required=True)
 g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256")
 return ap
def own(a):
 manifest(P,"INPUTS.json"if a.inputs_sha256 else"SOURCE_INPUTS.json",a.inputs_sha256 or a.source_inputs_sha256,bool(a.inputs_sha256))
 return json.loads(read(P/"CONTRACT.json"))
def fresh(p,inputs=()):
 p=pathlib.Path(p).absolute();assert not p.exists()and all(p!=x and p not in x.parents and x not in p.parents for x in(P,*inputs));p.mkdir(parents=True,mode=0o700);return p
def source(C,S):
 S=pathlib.Path(S);sr=json.loads(read(S/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_CAST_SOURCE70"
 sp=json.loads(read(sr["source"]["path"],sr["source"]))
 assert sp["status"]=="PASS_SOURCE_ONLY"and(sp["functions"],sp["unit_count"],sp["source_files"],sp["cold_processes_expected"],sp["external_calls_after"])==(4233,52,70,53,22303)
 for k in("complete67_parent_inverse","complete14_client_inverse","whole_runtime_inverse","whole_manifest_inverse","whole_function_inverse","all4195_parent_functions_accounted","all_existing_owners_unchanged","all_existing_ABIs_preserved","all14limits_unchanged"):assert sp[k]is True,k
 assert not sp["old_owner_moves"]and sp["limits"]==C["limits"]and len(sp["limits"])==14
 assert maps(sp["before"])==C["before_source67"]and maps(sp["after"])==C["after_source70"]and maps(sp["client_before"])==C["before_client14"]and maps(sp["client_after"])==C["after_client14"]
 assert pathlib.Path(sp["candidate"])==S/"generated/candidate"and pathlib.Path(sp["client14"])==S/"generated/client14"
 tree(S/"generated/candidate",C["after_source70"]);tree(S/"generated/client14",C["after_client14"])
 assert tree(S/"generated/reverse-parent67",C["before_source67"])==tree(S/"base/candidate",C["before_source67"])
 assert tree(S/"generated/reverse-client14",C["before_client14"])==tree(S/"base/client14",C["before_client14"])
 for k in("inputs","source"):
  e=sr[k];read(e["path"],e)
 for path,e in json.loads(read(sr["inputs"]["path"],sr["inputs"])).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 return sp,sr
def cold(C,D,sp):
 D=pathlib.Path(D);cr=json.loads(read(D/"REPORT.json"));assert cr["status"]=="PASS_PUBLIC_CAST_COLD53"
 N=D/"native";b=json.loads(read(cr["build"]["path"],cr["build"]))
 assert b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["functions"]==4233 and b["units_planned"]==52 and b["complete_core_bodies_matched"]==4233
 assert len(b["units"])==52 and len(b["processes"])==53 and not b["objects_reused"]and b["limits"]==C["limits"]and b["all_inputs_unchanged"]
 for n,e in C["products"].items():read(N/n,e)
 assert norm(cr["native"])==C["native"]and read(N/"heptatorch",C["native"])
 assert read(N/"runtime.hepta")==read(pathlib.Path(sp["candidate"])/"tools/current_runtime/source/runtime.hepta")
 assert read(N/"manifest.json")==read(pathlib.Path(sp["candidate"])/"tools/current_runtime/source/manifest.json")
 for path,e in b["inputs"].items():read(path,e)
 for path,e in json.loads(read(cr["inputs"]["path"],cr["inputs"])).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 return cr
