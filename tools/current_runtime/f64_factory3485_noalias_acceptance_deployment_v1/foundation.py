#!/usr/bin/env python3
"""Deploy fixed original source/fixture inputs for the later E48 acceptance path."""
import argparse,gzip,hashlib,json,os,shutil,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
REPOSITORY="TrillionniumFoundation/HeptaTorch"
COMMIT="0eed51343a919fdf15775ef25a3b4135dfda0519"
MANIFEST_BYTES=680860
MANIFEST_SHA256="873fe0fe9bf60b8f471d314deacb9310a206e7945ec7f4e0706ca74379aafcd3"
FILES,BYTES,UNIQUE_OBJECTS,UNIQUE_BYTES,STRONG_CONTRACTS=2130,52242980,1889,51232122,524
ROLE_COUNTS={"original206":206,"original40-basis":34,"original221":221,
 "frozen-inputs.json":23,"frozen-observer-inputs.json":90,"unchanged-controller-reader":1}
MAX_BATCH_BYTES=8*(1<<20)
MAX_BATCH_OBJECTS=32
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("original35 fixed foundation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):
 h=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+bytes([0]));h.update(raw);return h.hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def relative(name):
 need(type(name)is str and bool(name)and name.isascii(),"ASCII relative path")
 p=Path(name);need(bool(p.parts)and not p.is_absolute()and p.as_posix()==name and all(x not in ("",".","..",".git")for x in p.parts),"canonical ordinary relative path")
 return p
def identity(path):
 s=path.lstat();return {k:getattr(s,k)for k in FIELDS}
def stable(path):
 path=Path(path).absolute();need(path.resolve(strict=True)==path,"physical canonical file")
 before=identity(path);need(stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"single-link regular file")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  need({k:getattr(os.fstat(fd),k)for k in FIELDS}==before,"same opened file")
  with os.fdopen(fd,"rb",closefd=False)as h:raw=h.read()
  need({k:getattr(os.fstat(fd),k)for k in FIELDS}==before==identity(path)and len(raw)==before["st_size"],"entire stable file")
 finally:os.close(fd)
 return raw,before
def put(path,raw,mode=0o644):
 path=Path(path).absolute();need(not path.exists()and not path.is_symlink(),"new ordinary file")
 path.parent.mkdir(parents=True,exist_ok=True);need(path.parent.resolve(strict=True)==path.parent,"physical parent")
 with path.open("xb")as h:h.write(raw)
 path.chmod(mode);got,physical=stable(path)
 need(got==raw and stat.S_IMODE(physical["st_mode"])==mode,"complete written bytes and exact mode")
 return physical
def dump(path,value):return put(path,encoded(value))
def digest_text(value,length):return type(value)is str and len(value)==length and all(c in "0123456789abcdef"for c in value)
def verify_manifest(value):
 need(type(value)is dict and value.get("schema")=="heptatorch.noalias-original35.foundation-files.v1"and value.get("repository")==REPOSITORY and value.get("commit")==COMMIT,"fixed original repository and immutable commit")
 need((value.get("expected_files"),value.get("expected_bytes"),value.get("expected_unique_objects"),value.get("expected_unique_object_bytes"),value.get("original_sha256_contracts"))==(FILES,BYTES,UNIQUE_OBJECTS,UNIQUE_BYTES,STRONG_CONTRACTS),"complete fixed populations")
 rows=value.get("files");need(type(rows)is dict and len(rows)==FILES,"all fixed original files")
 unique={};roles={key:0 for key in ROLE_COUNTS};total=strong=0
 for name,row in rows.items():
  relative(name);need(type(row)is dict and row.get("git_ref")==COMMIT,"each fixed original ref")
  need(type(row.get("bytes"))is int and row["bytes"]>=0,"whole file size")
  need(digest_text(row.get("git_blob_sha1"),40),"complete Git object")
  need(row.get("git_mode")in("100644","100755")and row.get("mode")==int(row["git_mode"],8)&0o777,"original Git mode")
  oid=row["git_blob_sha1"];need(oid not in unique or unique[oid]==row["bytes"],"one size per object")
  unique[oid]=row["bytes"];total+=row["bytes"]
  if "sha256"in row:
   need(digest_text(row["sha256"],64),"original strong source identity");declared=row.get("original_roles")
   need(type(declared)is list and bool(declared)and len(declared)==len(set(declared))and all(role in roles for role in declared),"complete original source roles")
   for role in declared:roles[role]+=1
   strong+=1
  else:need("original_roles"not in row,"no unpinned original role")
 need((total,len(unique),sum(unique.values()),strong,roles)==(BYTES,UNIQUE_OBJECTS,UNIQUE_BYTES,STRONG_CONTRACTS,ROLE_COUNTS),"all original bytes, objects and contract populations")
 directories=value.get("directories");individual=value.get("individual_paths")
 need(type(directories)is list and len(directories)==52 and type(individual)is list and len(individual)==192,"all package and individual scopes")
 dirs={}
 for row in directories:
  need(type(row)is dict and set(row)=={"path","sha"},"complete subtree declaration");relative(row["path"])
  need(row["path"]not in dirs and digest_text(row["sha"],40),"unique complete subtree");dirs[row["path"]]=row["sha"]
 need(len(set(individual))==len(individual),"unique individual path")
 for name in individual:
  relative(name);need(name in rows and not any(name.startswith(d+"/")for d in dirs),"individual path outside full packages")
 need(all(name in individual or sum(name.startswith(d+"/")for d in dirs)==1 for name in rows),"every file belongs to exactly one scope")
 need(all(any(name.startswith(d+"/")for name in rows)for d in dirs),"no empty declared scope")
 return rows
def parse_tree(raw):
 need(type(raw)is bytes and(not raw or raw.endswith(bytes([0]))),"whole NUL-terminated tree stream")
 rows={}
 for item in raw.split(bytes([0])):
  if not item:continue
  metadata,name=item.split(bytes([9]),1);mode,kind,oid=metadata.decode("ascii").split();name=name.decode("ascii");relative(name)
  need(name not in rows and kind in("blob","tree")and digest_text(oid,40),"unique ordinary tree member")
  need(mode in("100644","100755","040000")and(kind=="tree")== (mode=="040000"),"original ordinary mode")
  rows[name]=dict(mode=mode,type=kind,sha=oid)
 return rows
def object_batches(rows):
 unique={}
 for row in rows.values():
  oid=row["git_blob_sha1"];need(oid not in unique or unique[oid]==row["bytes"],"object size agreement");unique[oid]=row["bytes"]
 remaining=[dict(sha=oid,size=size)for oid,size in sorted(unique.items())];batches=[];batch=[];size=0
 for row in remaining:
  if batch and(len(batch)==MAX_BATCH_OBJECTS or size+row["size"]>MAX_BATCH_BYTES):
   batches.append(batch);batch=[];size=0
  batch.append(row);size+=row["size"]
 if batch:batches.append(batch)
 need([r for b in batches for r in b]==remaining and all(0<len(b)<=MAX_BATCH_OBJECTS and(sum(r["size"]for r in b)<=MAX_BATCH_BYTES or len(b)==1)for b in batches),"all fixed objects once with bounded requests")
 return batches
def verify_payload(name,pin,raw):
 need(len(raw)==pin["bytes"]and git(raw)==pin["git_blob_sha1"],"whole original object "+name)
 if "sha256"in pin:need(sha(raw)==pin["sha256"],"unchanged original SHA256 contract "+name)
def consume_payload(payload,rows,accept):
 at=0
 for name,row in sorted(rows.items()):
  end=payload.index(b"\n",at);need(payload[at:end]==(row["git_blob_sha1"]+" blob "+str(row["bytes"])).encode("ascii"),"complete Git object header "+name)
  start=end+1;finish=start+row["bytes"];need(finish<len(payload)and payload[finish:finish+1]==b"\n","whole object delimiter")
  raw=memoryview(payload)[start:finish];verify_payload(name,row,raw);accept(name,row,raw);at=finish+1
 need(at==len(payload),"whole object stream EOF without extras")
def census(root,rows,allow_git=False):
 expected_files=set(rows);expected_dirs=set()
 for name in expected_files:expected_dirs.update(p.as_posix()for p in Path(name).parents if p!=Path("."))
 actual_files=set();actual_dirs=set()
 for directory,dirs,files in os.walk(root,followlinks=False):
  parent=Path(directory)
  if parent==root and allow_git:
   need(".git"in dirs and not(root/".git").is_symlink(),"ordinary local tracking database");dirs.remove(".git")
  for name in dirs:
   p=parent/name;need(not p.is_symlink()and stat.S_ISDIR(p.lstat().st_mode),"ordinary source directory");actual_dirs.add(p.relative_to(root).as_posix())
  for name in files:
   p=parent/name;need(not p.is_symlink()and stat.S_ISREG(p.lstat().st_mode),"ordinary source file");actual_files.add(p.relative_to(root).as_posix())
 need((actual_files,actual_dirs)==(expected_files,expected_dirs),"entire source population without extras")
 return dict(files=len(actual_files),directories=len(actual_dirs))
def run(output,manifest_path):
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"active isolated -I -S -B assertions")
 need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16),"actual exact CPython3.12.16")
 output=output.absolute();need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),"fresh independent output")
 need(shutil.disk_usage(output.parent).free>=21*(1<<30),"original initial21GiB free-space floor")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});output.mkdir()
 producer,producer_physical=stable(Path(__file__).resolve(strict=True));manifest_raw,manifest_physical=stable(manifest_path)
 python_raw,python_physical=stable(Path(sys.executable).absolute())
 report=dict(schema="heptatorch.noalias-original35.foundation-deployment.v1",status="FAIL_FIXED_ORIGINAL_SOURCE_INPUT_DEPLOYMENT",
  fixed_commit=COMMIT,output=str(output),repository=str(output/"repository"),processes=[],files=[],old_umask=old_umask,explicit_umask=0o022,
  credential_transport="existing standard gh auth git-credential helper",credential_values_read_or_printed=False,git_remote_ref_writes_requested=False,
  source_gates_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,original35_executed=False,F64_executed=False,
  historical_qualification_credited=False,numerical_qualification_transferred=False,complete_repository_checkout_claimed=False,
  scope="complete fixed original source packages and fixture inputs for subsequent original readers")
 put(output/"executed.py",producer);put(output/"foundation-manifest.json",manifest_raw);calls=0
 try:
  need((len(manifest_raw),sha(manifest_raw))==(MANIFEST_BYTES,MANIFEST_SHA256),"whole frozen foundation manifest")
  manifest=json.loads(manifest_raw);rows=verify_manifest(manifest)
  report["manifest"]=dict(path=str(manifest_path.absolute()),bytes=len(manifest_raw),sha256=sha(manifest_raw),git_blob_sha1=git(manifest_raw),physical=manifest_physical)
  report["producer"]=dict(path=str(Path(__file__).resolve()),bytes=len(producer),sha256=sha(producer),physical=producer_physical)
  report["python"]=dict(path=sys.executable,version=sys.version,bytes=len(python_raw),sha256=sha(python_raw),physical=python_physical)
  git_program=shutil.which("git");gh=shutil.which("gh");need(git_program and gh,"existing ordinary Git and credential helper")
  environment=os.environ.copy()
  for key in list(environment):
   if key.startswith("GIT_TRACE")or key=="GIT_CURL_VERBOSE":environment.pop(key)
  environment["GIT_TERMINAL_PROMPT"]="0"
  common=[git_program,"-c","credential.helper=","-c","credential.helper=!"+gh+" auth git-credential",
   "-c","core.autocrlf=false","-c","core.hooksPath=/dev/null","-c","filter.lfs.process=","-c","filter.lfs.smudge=","-c","filter.lfs.required=false"]
  def command(label,args,body=None,limit=120):
   nonlocal calls
   directory=output/"processes"/label;directory.mkdir(parents=True,exist_ok=False);argv=[*common,*args]
   dump(directory/"request.json",dict(argv=argv,timeout_seconds=limit,stdin_bytes=0 if body is None else len(body)))
   if body is not None:put(directory/"stdin",body)
   print(json.dumps(dict(stage=label,state="starting")),flush=True);started=time.monotonic()
   child=subprocess.Popen(argv,stdin=subprocess.DEVNULL if body is None else subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,process_group=0)
   timed_out=False
   try:stdout,stderr=child.communicate(body,timeout=limit)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(child.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    stdout,stderr=child.communicate()
   put(directory/"stdout",stdout);put(directory/"stderr",stderr)
   terminal=dict(argv=argv,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
    stdout=dict(bytes=len(stdout),sha256=sha(stdout)),stderr=dict(bytes=len(stderr),sha256=sha(stderr)),
    stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started)
   dump(directory/"terminal.json",terminal);report["processes"].append(dict(name=label,**terminal));calls+=1
   print(json.dumps(dict(stage=label,state="terminal",exit_code=child.returncode,timed_out=timed_out,stdout_bytes=len(stdout),stderr_bytes=len(stderr))),flush=True)
   need(child.returncode==0 and not timed_out,"complete actual Git stage "+label);return stdout
  database=output/"fixed-object-database.git"
  command("01-git-init",["init","--bare","--template=",str(database)]);prefix=["--git-dir="+str(database)]
  command("02-origin",[*prefix,"remote","add","origin","https://github.com/"+REPOSITORY+".git"])
  command("03-promisor",[*prefix,"config","remote.origin.promisor","true"])
  command("04-filter",[*prefix,"config","remote.origin.partialclonefilter","blob:none"])
  command("05-exact-fetch",[*prefix,"fetch","--no-tags","--depth=1","--filter=blob:none","origin",COMMIT],limit=600)
  need(command("06-exact-commit",[*prefix,"rev-parse","--verify",COMMIT+"^{commit}"]).decode("ascii").strip()==COMMIT,"fixed original immutable commit")
  scopes=sorted([r["path"]for r in manifest["directories"]]+manifest["individual_paths"])
  listing=command("07-whole-selected-tree",[*prefix,"ls-tree","-r","-z","--full-tree",COMMIT,"--",*scopes])
  expected={name:dict(mode=row["git_mode"],type="blob",sha=row["git_blob_sha1"])for name,row in rows.items()}
  need(parse_tree(listing)==expected,"all complete selected original Git source scopes")
  dirs=[r["path"]for r in manifest["directories"]]
  observed_dirs=parse_tree(command("08-whole-package-roots",[*prefix,"ls-tree","-d","-z","--full-tree",COMMIT,"--",*dirs]))
  need(observed_dirs=={r["path"]:dict(mode="040000",type="tree",sha=r["sha"])for r in manifest["directories"]},"every complete original package tree identity")
  batches=object_batches(rows)
  report["bounded_object_requests"]=dict(max_objects=MAX_BATCH_OBJECTS,max_bytes=MAX_BATCH_BYTES,unique_objects=sum(len(b)for b in batches),
   unique_bytes=sum(r["size"]for b in batches for r in b),oversized_object_rule="one complete fixed object alone",automatic_retries=0,batches=batches)
  for index,batch in enumerate(batches):
   wants=b"".join((r["sha"]+"\n").encode("ascii")for r in batch)
   command("09-fixed-object-batch-"+str(index).zfill(3),[*prefix,"-c","fetch.negotiationAlgorithm=noop","fetch","origin","--no-tags",
    "--no-write-fetch-head","--recurse-submodules=no","--filter=blob:none","--stdin"],body=wants,limit=600)
  body=b"".join((row["git_blob_sha1"]+"\n").encode("ascii")for name,row in sorted(rows.items()))
  payload=command("10-whole-original-objects",[*prefix,"cat-file","--batch"],body=body,limit=300)
  repository=output/"repository";repository.mkdir();records=[];entities=set()
  def accept(name,pin,raw):
   target=repository/relative(name);physical=put(target,raw,pin["mode"]);entity=(physical["st_dev"],physical["st_ino"])
   need(entity not in entities,"distinct physical original file");entities.add(entity)
   records.append(dict(relative=name,path=str(target),bytes=len(raw),sha256=sha(raw),git_blob_sha1=pin["git_blob_sha1"],mode=pin["mode"],physical=physical))
  consume_payload(payload,rows,accept);del payload;before=census(repository,rows)
  command("11-local-tracking-init",["init","--template=",str(repository)]);local=["-C",str(repository)]
  command("12-track-exact-original-inputs",[*local,"add","--force","--all"],limit=300)
  listing=command("13-complete-local-index",[*local,"ls-files","--stage","-z"]);tracked={}
  need(not listing or listing.endswith(bytes([0])),"complete local index EOF")
  for item in listing.split(bytes([0])):
   if not item:continue
   metadata,name=item.split(bytes([9]),1);mode,oid,stage=metadata.decode("ascii").split();name=name.decode("ascii")
   need(name not in tracked and stage=="0","one ordinary tracked original entry");tracked[name]=dict(mode=mode,type="blob",sha=oid)
  need(tracked==expected,"entire local tracking index for unchanged materializer git ls-files")
  for row in records:
   raw,physical=stable(Path(row["path"]))
   need(physical==row["physical"]and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"]
    and stat.S_IMODE(physical["st_mode"])==row["mode"],"every original byte, mode and physical identity survives postread")
  need(census(repository,rows,allow_git=True)==before,"unchanged complete source population after local tracking")
  need(stable(manifest_path)==(manifest_raw,manifest_physical)and stable(Path(__file__).resolve(strict=True))==(producer,producer_physical)
   and stable(Path(sys.executable).absolute())==(python_raw,python_physical),"all actual fixed deployment inputs unchanged")
  need(shutil.disk_usage(output).free>=20*(1<<30),"original final20GiB free-space floor")
  report.update(status="PASS_FIXED_ORIGINAL_SOURCE_INPUT_DEPLOYMENT_ONLY",files=records,complete_files=len(records),
   complete_bytes=sum(r["bytes"]for r in records),complete_source_census=before,original_contract_populations=ROLE_COUNTS,
   all_whole_bytes_modes_git_and_physical_postreads_passed=True,local_materializer_tracking_index_verified=True,git_calls=calls)
 except BaseException:report.update(error=traceback.format_exc(),git_calls=calls)
 raw=encoded(report);put(output/"report.json",raw);packed=gzip.compress(raw,mtime=0)
 need(gzip.decompress(packed)==raw,"whole deployment gzip CRC and EOF");put(output/"report.json.gz",packed)
 summary=dict(status=report["status"],report_bytes=len(raw),report_sha256=sha(raw),gzip_bytes=len(packed),gzip_sha256=sha(packed),
  repository=str(output/"repository"),git_calls=calls,compiler_executed=False,native_executed=False,Torch_executed=False,original35_executed=False,F64_executed=False)
 dump(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FIXED_ORIGINAL_SOURCE_INPUT_DEPLOYMENT_ONLY"else 1
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True)
 a=p.parse_args();return run(a.output,a.manifest)
if __name__=="__main__":raise SystemExit(main())
