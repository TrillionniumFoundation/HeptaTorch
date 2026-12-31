#!/usr/bin/env python3
"""Read all seven direct CXX inputs and both fixed-commit tool captures."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
MP={"bytes":6387,"sha256":"4054720f5e790adc9a7b710a74785c5403070b7a7171dd3668f2e906e7f918af"}
COMMITS={"target":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","oracle_source":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"}
PATHS=("c10/core/Scalar.h","c10/core/DefaultDtype.cpp","aten/src/ATen/native/TypeProperties.cpp","aten/src/ATen/native/TypeProperties.h","c10/core/ScalarType.cpp","torch/headeronly/core/ScalarType.h","c10/core/ScalarType.h")
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,w):
 before=p.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary unique input")
 with p.open("rb")as f:b=f.read();need(f.read()==b"","complete EOF")
 need(fields(before)==fields(p.lstat()),"complete stable entity")
 need(pin(b)=={k:w[k]for k in("bytes","sha256")},"whole input pin "+str(p));return b
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated complete reader")
 m=parse(read(a.root/"INPUT_MANIFEST.json",MP));need(m["schema"]=="heptatorch.scalar-result.complete-seven-CXX-input-dual-commit-readback.v1"and m["source_repository"]=="pytorch/pytorch","exact inventory")
 need(m["commits"]==COMMITS and len(set(COMMITS.values()))==2,"distinct fixed commits")
 need(tuple(r["source"]["source_path"]for r in m["entries"])==PATHS,"complete original order")
 rows=[]
 for r in m["entries"]:
  s=r["source"];path=s["source_path"];need(s["path"]=="source/"+path,"exact source path");b=read(a.root/s["path"],s);need(git(b)==s["git_blob_sha"],"whole Git identity")
  need(set(r["captures"])==set(COMMITS),"two complete captures");origins=[]
  for role,commit in COMMITS.items():
   c=r["captures"][role];need(c["path"]=="observed-github-tool-results/"+role+"/"+path+".json","exact capture path")
   q=parse(read(a.root/c["path"],c));need(q["isError"]is False,"actual successful tool read");v=q["structuredContent"]
   url="https://github.com/pytorch/pytorch/blob/"+commit+"/"+path
   need(v["encoding"]=="utf-8"and not v.get("git_lfs_pointer",False)and v["display_url"]==url,"full original repo/ref/path")
   need(v["content"].encode()==b and v["sha"]==s["git_blob_sha"],"entire observed bytes equal")
   origins.append({"role":role,"commit":commit,"url":url,"tool_capture":c})
  rows.append({"source":s,"origins":origins,"whole_file_equal":True})
 report={"schema":"heptatorch.scalar-result.seven-CXX-input-dual-commit-readback-result.v1","status":"PASS_COMPLETE_SEVEN_DIRECT_CXX_SOURCE_FILES_EQUAL","input_manifest":MP,"controller":pin(Path(__file__).read_bytes()),"files":7,"complete_structured_tool_results":14,"rows":rows,"distinct_commits_preserved":True,"native_executed":False,"Torch_executed":False,"HIA_model_executed":False,"CXX_frontend_semantic_qualification_granted":False,"whole_dependency_closure_identity_claimed":False,"built_binary_identity_claimed":False,"runtime_qualified":False,"production_registry_changed":False}
 need(not a.output.exists(),"fresh report");a.output.mkdir(parents=True);raw=enc(report)
 with(a.output/"REPORT.json").open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need((a.output/"REPORT.json").read_bytes()==raw,"whole report inverse");print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
