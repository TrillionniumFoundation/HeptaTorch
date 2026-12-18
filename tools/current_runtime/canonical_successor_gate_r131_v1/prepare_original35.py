#!/usr/bin/env python3
"""Prepare the unchanged original source tree for current-runtime migration."""
import argparse,ast,hashlib,json,os,shutil,stat,subprocess,sys,urllib.request,traceback
from pathlib import Path
REF="2d3671e70f3cb322a9e9c24e3b266601300be361"
URL="https://github.com/TrillionniumFoundation/HeptaTorch.git"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--lock",type=Path,required=True);p.add_argument("--lock-sha256",required=True);a=p.parse_args()
 os.umask(0o022);root=a.root.absolute();need(not root.exists(),"fresh scope");root.mkdir();repo=root/"repository";repo.mkdir();process=root/"processes";process.mkdir()
 lockraw=a.lock.read_bytes();need(pin(lockraw)["sha256"]==a.lock_sha256,"whole source lock");lock=json.loads(lockraw);need(lock["ref"]==REF,"exact original commit")
 git=shutil.which("git");need(git is not None,"git exists");steps=[]
 def run(label,args,timeout=1800):
  command=[git,"-c","gc.auto=0","-c","maintenance.auto=false",*args]
  r=subprocess.run(command,cwd=repo,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
  d=process/label;d.mkdir();(d/"stdout").write_bytes(r.stdout);(d/"stderr").write_bytes(r.stderr)
  row=dict(argv=command,cwd=str(repo),exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True)
  save(d/"process.json",row);steps.append(row);need(r.returncode==0,"git "+label+" failed; raw retained")
  return r.stdout
 run("01-init",["init","--quiet"])
 run("02-remote",["remote","add","origin",URL])
 run("03-promisor",["config","remote.origin.promisor","true"])
 run("04-filter",["config","remote.origin.partialclonefilter","blob:none"])
 run("05-fetch",["fetch","--no-tags","--depth=1","--filter=blob:none","origin",REF])
 need(run("06-revision",["rev-parse","FETCH_HEAD"]).decode().strip()==REF,"exact fetched commit")
 tree_id=run("07-tree-id",["rev-parse",REF+"^{tree}"]).decode().strip()
 api_cache={};api_records=[]
 def tree_response(oid,recursive):
  key=(oid,recursive)
  if key in api_cache:return api_cache[key]
  suffix="?recursive=1" if recursive else ""
  request=urllib.request.Request("https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees/"+oid+suffix,headers={"User-Agent":"HeptaTorch-original35-input-preparation","Accept":"application/vnd.github+json"})
  request_number=len(api_records)+1;api_raw=None
  for attempt in range(1,4):
   captured=bytearray();failure=None
   try:
    with urllib.request.urlopen(request,timeout=120) as response:
     while piece:=response.read(65536):captured.extend(piece)
    parsed=json.loads(captured);need(type(parsed) is dict,"tree response object")
   except Exception as error:
    partial=getattr(error,"partial",b"")
    if isinstance(partial,bytes):captured.extend(partial)
    failure=traceback.format_exc()
   target=root/("github-tree-%04d-attempt-%d"%(request_number,attempt));target.mkdir()
   (target/"response").write_bytes(captured);save(target/"read.json",dict(tree=oid,recursive=recursive,attempt=attempt,response=pin(captured),complete=failure is None,error=failure))
   if failure is None:api_raw=bytes(captured);api=parsed;break
  need(api_raw is not None,"three complete tree read attempts failed; all partial responses retained")
  need(api["sha"]==oid and type(api["truncated"])is bool and type(api["tree"])is list,"exact remote tree object")
  api_records.append(dict(tree=oid,recursive=recursive,truncated=api["truncated"],path=str(target/"response"),response=pin(api_raw),entries=len(api["tree"])))
  save(root/"github-tree-reads.json",api_records);api_cache[key]=api
  print(json.dumps(dict(phase="complete-tree-response",tree=oid,recursive=recursive,truncated=api["truncated"],entries=len(api["tree"]),responses=len(api_records)),sort_keys=True),flush=True)
  return api
 remote={}
 def add(prefix,row):
  name=prefix+row["path"];need(name not in remote,"unique complete remote path");remote[name]=dict(row,path=name)
 def walk(prefix,oid):
  api=tree_response(oid,True)
  if api["truncated"] is False:
   for row in api["tree"]:
    if row["type"]!="tree":add(prefix,row)
   return
  direct=tree_response(oid,False);need(direct["truncated"] is False,"complete direct subtree listing")
  for row in direct["tree"]:
   need("/" not in row["path"] and row["path"] not in ("",".",".."),"literal direct tree entry")
   if row["type"]=="tree":walk(prefix+row["path"]+"/",row["sha"])
   else:add(prefix,row)
 walk("",tree_id)
 need(remote,"complete nonempty remote inventory")
 tree=run("08-tree",["ls-tree","-r","-z","--full-tree",REF]);rows=[]
 for record in tree.split(b"\0"):
  if not record:continue
  meta,name=record.split(b"\t",1);mode,kind,oid=meta.split();name=name.decode();row=remote[name]
  need(kind==b"blob" and mode in (b"100644",b"100755",b"120000"),"no unresolved submodule")
  need(row["sha"]==oid.decode() and row["mode"]==mode.decode() and row["type"]=="blob" and type(row["size"]) is int,"local and remote tree agree")
  rows.append(dict(path=name,mode=mode.decode(),git_blob=oid.decode(),bytes=row["size"]))
 need(len(rows)==len(remote),"complete local and remote tree population")
 need(len({r["path"] for r in rows})==len(rows),"unique paths")
 total=sum(r["bytes"] for r in rows);free=shutil.disk_usage(root).free
 save(root/"git-tree.json",dict(ref=REF,files=len(rows),logical_bytes=total,free_bytes=free,rows=rows))
 need(free>3*total+512*1024*1024,"insufficient isolated-copy space; inventory retained")
 run("09-checkout",["checkout","--detach",REF],3600)
 need(run("10-head",["rev-parse","HEAD"]).decode().strip()==REF,"actual checkout")
 materialized={}
 instructions={}
 for row in rows:
  path=repo/row["path"];s=path.lstat()
  if row["mode"]=="120000":
   need(stat.S_ISLNK(s.st_mode),"original symlink");raw=os.readlink(path).encode();need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob"],"symlink content");continue
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"single-link source")
  h1=hashlib.sha1(b"blob "+str(s.st_size).encode()+b"\0");h2=hashlib.sha256();n=0
  with path.open("rb") as f:
   while b:=f.read(1<<20):h1.update(b);h2.update(b);n+=len(b)
  t=path.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable checkout source")
  need(n==s.st_size==row["bytes"] and h1.hexdigest()==row["git_blob"],"whole Git bytes "+row["path"])
  mode=0o755 if row["mode"]=="100755" else 0o644
  if stat.S_IMODE(s.st_mode)!=mode:path.chmod(mode)
  materialized[row["path"]]=dict(bytes=n,sha256=h2.hexdigest(),mode=mode,git_blob=row["git_blob"])
  if path.name=="AGENTS.md":instructions[row["path"]]=path.read_text()
 for name,wanted in lock["files"].items():need(name in materialized and {k:materialized[name][k] for k in ("bytes","sha256")}==wanted,"frozen original source "+name)
 def assignments(path):
  tree=ast.parse((repo/path).read_bytes());out={}
  for x in tree.body:
   if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name):
    try:out[x.targets[0].id]=ast.literal_eval(x.value)
    except (ValueError,TypeError):pass
  return out,tree
 seal,_=assignments("tools/seal_current_ci_evidence.py");coord,tree=assignments("tests/qualify_current_runtime.py")
 ledger=json.loads((repo/"compatibility/full-acceptance.json").read_bytes())["current_runtime_integration"]
 plan=json.loads((repo/ledger["qualification_plan"]).read_bytes());groups=seal["GROUPS"];cases=seal["REQUIRED_CASES"]
 need(tuple(groups)==tuple(coord["GROUPS"])==tuple(ledger["required_suites"]),"original ordered 35 groups")
 need(cases==ledger["required_cases"]==plan["required_suites"] and len(groups)==35 and sum(cases.values())==seal["REQUIRED_CASES_TOTAL"]==16365,"original exact 16365 denominator")
 mains=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main"];need(len(mains)==1,"one original coordinator")
 result=[x.value for x in mains[0].body if isinstance(x,ast.Assign) and len(x.targets)==1 and isinstance(x.targets[0],ast.Name) and x.targets[0].id=="result"];need(len(result)==1 and isinstance(result[0],ast.Dict),"actual result initializer")
 fields={ast.literal_eval(k):v for k,v in zip(result[0].keys,result[0].values)}
 need(ast.literal_eval(fields["required_cases"])==cases and ast.literal_eval(fields["required_cases_total"])==16365,"actual original executable denominator")
 manifest=json.loads((repo/"tools/current_runtime/source/manifest.json").read_bytes())
 need(manifest["runtime"]["functions"]==800 and len(manifest["units"])==15,"actual historical baseline only")
 additional=ledger["additional_mandatory_gates"]["public_f64_view"]
 need(additional["cases"]==1124 and additional["native_sessions"]==1175 and additional["all_original_provenance_checks"]==11,"independent F64 view retained")
 save(root/"materialized-files.json",materialized);save(root/"instructions.json",instructions)
 report=dict(schema="heptatorch.original35-input-preparation.r130.v1",status="PASS_ORIGINAL_SOURCE_PREPARATION_ONLY",repository=str(repo),ref=REF,files=len(rows),ordinary_files=len(materialized),logical_bytes=total,whole_Git_bytes_verified=True,physical_modes_from_verified_Git_index=True,source_lock=pin(lockraw),groups=list(groups),cases=cases,cases_total=16365,additional_f64_view=additional,baseline_identity=ledger["candidate_identity"],instructions=list(instructions),processes=steps,materialized_files=pin((root/"materialized-files.json").read_bytes()),runtime_executed=False,Torch_executed=False,successor_qualification_transferred=False)
 save(root/"report.json",report)
 print(json.dumps(dict(status=report["status"],repository=str(repo),files=len(rows),logical_bytes=total,report=pin((root/"report.json").read_bytes()),materialized_files=report["materialized_files"],groups=len(groups),cases=16365,additional_f64_view_cases=1124,instructions=list(instructions)),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
