#!/usr/bin/env python3
"""Read every byte of an explicit immutable Git commit blob list through the unchanged original range reader."""
import argparse,ast,concurrent.futures,hashlib,json,re,shutil,stat,sys,textwrap,traceback,types
from pathlib import Path
ORIGINAL_SHA="270ea10b655c62324e91b645469a88c20e3403d53ffcb458a80a3cc92604a9f3"
FETCH_SHA="890b988e0e2ce93da2a7e33c9c70275a363c7ad788a52e0455778623a18bbfa8"
def need(value,message):
 if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def physical(st):return dict(device=st.st_dev,inode=st.st_ino,size=st.st_size,mode=st.st_mode,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns,nlink=st.st_nlink)
def read(path):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link complete source")
 raw=path.read_bytes();after=path.lstat();need(physical(before)==physical(after)and len(raw)==before.st_size,"complete stable bytes")
 return raw,physical(after)
def save(path,value):
 with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--manifest",required=True,type=Path);p.add_argument("--expected-manifest-sha256",required=True)
 p.add_argument("--expected-count",required=True,type=int);p.add_argument("--expected-source-sha256",required=True)
 p.add_argument("--commit",required=True);p.add_argument("--prefix",required=True)
 p.add_argument("--output",required=True,type=Path);p.add_argument("--workers",type=int,default=1)
 p.add_argument("--reserve-free-bytes",type=int,default=1024**3)
 a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized full assertions")
 need(re.fullmatch("[0-9a-f]{40}",a.commit)and 1<=a.workers<=4 and a.expected_count>0 and a.reserve_free_bytes>=512*1024**2,"explicit bounded transport scope")
 prefix=Path(a.prefix)
 need(not prefix.is_absolute()and prefix.parts and ".."not in prefix.parts and prefix.as_posix()==a.prefix,"exact ordinary relative publication prefix")
 watched={}
 def bind(path):
  path=Path(path).resolve(strict=True);raw,pin=read(path);row=dict(identity=pin,**identity(raw))
  need(str(path)not in watched or watched[str(path)]==row,"every repeated original input is unchanged")
  watched[str(path)]=row;return raw
 source=bind(__file__);need(identity(source)["sha256"]==a.expected_source_sha256,"entire executed transport source pin")
 original_path=Path(__file__).with_name("original-complete-reader.py")
 original=bind(original_path);need(identity(original)==dict(bytes=12478,sha256=ORIGINAL_SHA),"whole frozen complete reader")
 manifest_raw=bind(a.manifest);need(identity(manifest_raw)["sha256"]==a.expected_manifest_sha256,"whole explicit manifest")
 items=json.loads(manifest_raw);need(isinstance(items,list)and len(items)==a.expected_count,"entire fixed manifest denominator")
 names=set()
 for item in items:
  need(isinstance(item,dict)and set(item)=={"path","source","bytes","sha256","git_blob_sha1"},"exact explicit source and object identity fields")
  rel=Path(item["path"]);need(item["path"].startswith(a.prefix+"/")and not rel.is_absolute()and ".."not in rel.parts and rel.as_posix()==item["path"]and item["path"]not in names,"all unique intended paths")
  need(type(item["bytes"])is int and item["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",item["sha256"])and re.fullmatch("[0-9a-f]{40}",item["git_blob_sha1"]),"complete object extent and digest")
  raw=bind(item["source"]);need(identity(raw)=={k:item[k]for k in("bytes","sha256")}and git_blob(raw)==item["git_blob_sha1"],"every complete original source byte")
  names.add(item["path"])
 tree=ast.parse(original);parents=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main"]
 need(len(parents)==1,"unique complete original main")
 functions=[n for n in parents[0].body if isinstance(n,ast.FunctionDef)and n.name=="fetch"];need(len(functions)==1,"unique complete original fetch")
 node=functions[0];fragment="".join(original.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno])
 need(hashlib.sha256(fragment.encode()).hexdigest()==FETCH_SHA and textwrap.indent(textwrap.dedent(fragment),"    ")==fragment,"whole original fetch body unchanged")
 need(not a.output.exists()and a.output.parent.is_dir(),"fresh independent output under existing parent")
 budget=sum(x["bytes"]for x in items)*3+a.reserve_free_bytes
 need(shutil.disk_usage(a.output.parent).free>budget,"all response bodies, assembled files and explicit reserved budget")
 a.output.mkdir();(a.output/"files").mkdir();(a.output/"requests").mkdir()
 for name,raw in(("manifest.json",manifest_raw),("http_ranges.py",source),("original-complete-reader.py",original),("unchanged-fetch-fragment.py",fragment.encode())):(a.output/name).write_bytes(raw)
 save(a.output/"inputs-before.json",watched)
 ns={"__name__":"exact_frozen_range_reader","__file__":str(original_path)}
 exec(compile(original,str(original_path),"exec",dont_inherit=True,optimize=0),ns)
 ns.update(OUTPUT=a.output,PREFIX=a.prefix,args=types.SimpleNamespace(commit=a.commit))
 exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),str(original_path)+"::whole-original-fetch","exec",dont_inherit=True,optimize=0),ns)
 def worker(pair):
  index,item=pair
  try:
   result=ns["fetch"](pair)
   local=bind(item["source"])
   remote,_=read(result["downloaded"])
   need(remote==local,"all actual remote bytes equal all original bytes")
   return result
  except BaseException as error:
   path=a.output/"requests"/("%04d"%index)/"report.json"
   prior=json.loads(path.read_bytes())if path.is_file()else None
   return dict(path=item["path"],status="FAIL_MANIFEST_BLOB",error=repr(error),traceback=traceback.format_exc(),original_fetch_report=prior)
 report=dict(schema="heptatorch.explicit-commit-blob-list.complete-http-range-readback.v1",status="FAIL_INCOMPLETE_REMOTE_MANIFEST",commit=a.commit,prefix=a.prefix,expected_count=len(items),manifest=identity(manifest_raw),source=identity(source),original_reader=identity(original),unchanged_fetch_sha256=FETCH_SHA,files=[],workers=a.workers,required_output_budget=budget,native_executed=False,Torch_executed=False,branch_modified=False,archive_decode_claimed=False,old_failed_attempts_relabelled=False)
 success=False
 try:
  with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers)as pool:report["files"]=list(pool.map(worker,enumerate(items)))
  need(len(report["files"])==len(items)and {x["path"]for x in report["files"]}==names,"all and only every original manifest member")
  need(all(x["status"]=="PASS_WHOLE_REMOTE_BLOB"for x in report["files"]),"every full remote object actually read and equal")
  success=True
 except BaseException as error:report.update(error=repr(error),traceback=traceback.format_exc())
 finally:
  try:
   for path,row in list(watched.items()):
    raw,pin=read(path);need(dict(identity=pin,**identity(raw))==row,"all original sources, manifest and executed readers unchanged afterward")
   need((a.output/"manifest.json").read_bytes()==manifest_raw and(a.output/"http_ranges.py").read_bytes()==source and(a.output/"original-complete-reader.py").read_bytes()==original and(a.output/"unchanged-fetch-fragment.py").read_text()==fragment,"all retained producer bytes unchanged")
   save(a.output/"inputs-after.json",watched);report["every_original_input_before_after_equal"]=True
  except BaseException as error:success=False;report["after_error"]=dict(error=repr(error),traceback=traceback.format_exc())
  if success:report.update(status="PASS_EVERY_EXPLICIT_REMOTE_MANIFEST_BYTE",actual_count=len(items),whole_remote_bytes=sum(x["bytes"]for x in items),complete_request_receipt_and_response_body_census_retained=True,actual_empty_files_requested_by_HTTP200=sum(x["bytes"]==0 for x in items),all_actual_remote_bytes_equal_original=True,original_fetch_function_body_unchanged=True)
  save(a.output/"report.json",report)
 print(json.dumps({k:report.get(k)for k in("status","expected_count","actual_count","whole_remote_bytes","all_actual_remote_bytes_equal_original","error","after_error")},sort_keys=True),flush=True)
 return 0 if success else 1
if __name__=="__main__":raise SystemExit(main())
