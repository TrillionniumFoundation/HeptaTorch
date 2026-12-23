#!/usr/bin/env python3
"""Reconstruct the one-function numerical F32 NaN codec from the public frozen SGD v2 source."""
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
for n in("base-source","base-client14","sgd-package","parent-package","wire3-package","training-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));G=pathlib.Path(a.sgd_package).absolute();D=pathlib.Path(a.parent_package).absolute();W=pathlib.Path(a.wire3_package).absolute();T=pathlib.Path(a.training_package).absolute();B0=pathlib.Path(a.base_source).absolute();J0=pathlib.Path(a.base_client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,G,D,W,T,B0,J0))
for root,name in((G,"sgdv2"),(D,"da844"),(W,"wire3"),(T,"training")):
 d=C["dependencies"][name];dependency(root,d["index"],d["inputs"])
PC=json.loads(read(G/"CONTRACT.json",C["parent_sgd_contract"]));assert PC["after_client14"]==C["client_before"]and PC["image"]==C["image"]and PC["functions"]==4068 and PC["units"]==42 and PC["external_calls"]==20608 and PC["limits"]==C["limits"]
O.mkdir(parents=True,mode=0o700)
argv=[sys.executable,"-I","-B","-S",str(G/"reconstruct.py"),"--base-source",str(B0),"--base-client14",str(J0),"--parent-package",str(D),"--wire3-package",str(W),"--training-package",str(T),"--output",str(O/"sgdv2"),"--inputs-sha256",C["dependencies"]["sgdv2"]["inputs"]["sha256"]]
p=subprocess.run(argv,capture_output=True,timeout=600);put(O/"parent.stdout",p.stdout);put(O/"parent.stderr",p.stderr);put(O/"PARENT_PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)));assert p.returncode==0
pr=json.loads(read(O/"sgdv2/REPORT.json"));assert pr["status"]=="PASS_PUBLIC_SGD3_OPTIM3_FULL60_14_INVERSE"and pr["whole_composed_inverse_to4065"]and pr["all60_plus14_physical_inverse"]
B=O/"sgdv2/candidate";J=O/"sgdv2/client14";assert members(B)==sorted(PC["after_source60"])and members(J)==sorted(C["client_before"])
native_source={n:read(B/n,e)for n,e in PC["after_source60"].items()};before={n:read(J/n,e)for n,e in C["client_before"].items()}
fn=C["transform"];old=read(P/fn["before"]["file"],fn["before"]);new=read(P/fn["after"]["file"],fn["after"]);module="heptatorch/_tensor.py";raw=before[module];tree=ast.parse(raw);matches=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="_pack"];assert len(matches)==1;node=matches[0]
lines=raw.decode().splitlines(keepends=True);start=min([node.lineno]+[d.lineno for d in node.decorator_list])-1;assert"".join(lines[start:node.end_lineno]).encode()==old and raw.count(old)==1
changed=raw.replace(old,new,1);assert changed.count(new)==1 and changed.replace(new,old,1)==raw;newtree=ast.parse(changed);nodes=[n for n in newtree.body if isinstance(n,ast.FunctionDef)and n.name=="_pack"];assert len(nodes)==1
assert ast.dump(node.args,include_attributes=False)==ast.dump(nodes[0].args,include_attributes=False)and[ast.dump(x,include_attributes=False)for x in node.decorator_list]==[ast.dump(x,include_attributes=False)for x in nodes[0].decorator_list]
assert(ast.dump(node.returns,include_attributes=False)if node.returns else None)==(ast.dump(nodes[0].returns,include_attributes=False)if nodes[0].returns else None)
reverse_tree=copy.deepcopy(newtree);at=[i for i,n in enumerate(reverse_tree.body)if isinstance(n,ast.FunctionDef)and n.name=="_pack"];assert len(at)==1;reverse_tree.body[at[0]]=copy.deepcopy(node);assert ast.dump(reverse_tree,include_attributes=False)==ast.dump(tree,include_attributes=False)
after=dict(before);after[module]=changed;assert{n:pin(b)for n,b in after.items()}==C["client_after"]and[n for n in before if before[n]!=after[n]]==[module]
records={}
for n,b in before.items():
 mode=stat.S_IMODE((J/n).lstat().st_mode);put(O/"client14"/n,after[n],mode);put(O/"reverse-client14"/n,b,mode);assert read(O/"reverse-client14"/n)==b;records[n]=dict(before=pin(b),after=pin(after[n]),reverse=pin(read(O/"reverse-client14"/n)))
for n,b in native_source.items():put(O/"candidate"/n,b,stat.S_IMODE((B/n).lstat().st_mode))
assert members(O/"candidate")==sorted(PC["after_source60"])and members(O/"client14")==members(O/"reverse-client14")==sorted(C["client_before"])
for n,e in PC["after_source60"].items():read(O/"candidate"/n,e)
stable();report=dict(schema="heptatorch.f32-nan-codec.portable-source.r46.v1",status="PASS_PUBLIC_CODEC_PACK_WHOLE14_INVERSE_SOURCE60_UNCHANGED",source=str(O/"candidate"),client14=str(O/"client14"),baseline_client14=str(O/"reverse-client14"),functions=4068,units=42,external_calls=20608,limits=C["limits"],client_before=C["client_before"],client_after=C["client_after"],only_changed_function="heptatorch._tensor._pack",whole14_physical_inverse=True,all_other_client_AST_unchanged=True,all60_HIA_source_files_unchanged=True,whole_composed_inverse_to4065=True,native_compiler_processes_started=0,native_image_unchanged=C["image"],records=records,parent_report=dict(path=str(O/"sgdv2/REPORT.json"),**pin(read(O/"sgdv2/REPORT.json"))),all_bound_input_bytes_and9_unchanged=True)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
