#!/usr/bin/env python3
"""Copy all14 fixed client files, append Adagrad, and check whole source relations."""
import argparse,ast,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
PINS={"parent_manifest":{"bytes":1787,"sha256":"ab549fa4df5ff674add4cff0da5e52a0be12f920e16360f707505b2276e5965e","git_blob_sha":"9342cae748101cb527514f9ea8f1d0931b1bbf28"},"candidate":{"bytes":77541,"sha256":"3b0dfdb8c59137bde716645733107dae50fb4a05e1d50159ad9e657f63f0a709","git_blob_sha":"2be80e74bc2fee473d7b4e2377d24280df6961a3"},"relation":{"bytes":161427,"sha256":"867323f02ffdda92ce8efe5ed7d82b11d183aa1c6f7b310ac3664223d191e462","git_blob_sha":"07cb150d69bf9402a571355900b041d4ce2a8ec6"}}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular file");return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,expected):
 need(not p.is_symlink(),"no symlink");v=version(p);b=p.read_bytes();need(version(p)==v and pin(b)=={k:expected[k] for k in ("bytes","sha256")},"fixed full stable file "+str(p));return b,v
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output read");return pin(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","frozen","candidate","relation","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();need(not a.output.exists(),"fresh client14 directory");a.output.mkdir(parents=True)
 raw,mv=read(a.frozen,PINS["parent_manifest"]);manifest=json.loads(raw);need(len(manifest)==14,"full original14")
 candidate,cv=read(a.candidate,PINS["candidate"]);relraw,rv=read(a.relation,PINS["relation"]);rel=json.loads(relraw)
 need(rel["after"].encode()==candidate and rel["before"].encode()+rel["append"].encode()==candidate,"full append/inverse")
 source={};versions={}
 for n,row in manifest.items():source[n],versions[n]=read(a.parent/n,row)
 need(source["optim.py"]==rel["before"].encode(),"exact complete original optim")
 need({p.name for p in a.parent.iterdir() if p.is_file()}==set(manifest),"parent14 membership")
 old_tree=ast.parse(source["optim.py"]);new_tree=ast.parse(candidate)
 need(len(new_tree.body)==len(old_tree.body)+2,"exact appended class and export")
 need([ast.dump(x,include_attributes=False)for x in old_tree.body]==[ast.dump(x,include_attributes=False)for x in new_tree.body[:len(old_tree.body)]],"all original AST retained")
 need(isinstance(new_tree.body[-2],ast.ClassDef)and new_tree.body[-2].name=="Adagrad","complete new class")
 updated={}
 for n,old in source.items():
  body=candidate if n=="optim.py" else old;compile(body,n,"exec");updated[n]=write(a.output/"client"/"heptatorch"/n,body)
 need(sum(updated[n]==manifest[n]for n in manifest)==13,"exact13 unchanged")
 for n,row in manifest.items():
  b,v=read(a.parent/n,row);need(b==source[n]and v==versions[n],"all14 final source reread")
 for p,expected,b,v in ((a.frozen,PINS["parent_manifest"],raw,mv),(a.candidate,PINS["candidate"],candidate,cv),(a.relation,PINS["relation"],relraw,rv)):
  after,av=read(p,expected);need(after==b and av==v,"final control reread")
 write(a.output/"CLIENT14_MANIFEST.json",encode(updated));write(a.output/"COMPLETE_CLIENT_RELATION.json",relraw)
 report={"schema":"heptatorch.adagrad.public-f32.client14-source-admission.v1","status":"PASS_COMPLETE14_SOURCE_ONLY","source":manifest,"candidate":updated,"whole_original_60406_byte_prefix_preserved":True,"all_original_AST_unchanged":True,"appended_class":"Adagrad","public_numeric_API_executed":False,"HIA_executed":False,"native_executed":False,"Torch_executed":False,"original_source_physical":versions,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":10,"wall":15,"outer":20,"AS":268435456,"nice":19}}
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original limits");write(a.output/"REPORT.json",encode(report));print(json.dumps({"status":report["status"],"files":14,"REPORT":pin(encode(report))}),flush=True)
if __name__=="__main__":main()
