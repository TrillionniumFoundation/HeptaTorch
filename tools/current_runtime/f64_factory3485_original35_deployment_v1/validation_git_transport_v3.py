#!/usr/bin/env python3
"""Restore all fixed validation Git blobs through one sparse smart-Git checkout."""
import argparse,gzip,hashlib,json,os,shutil,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
REPOSITORY="TrillionniumFoundation/HeptaTorch"
COMMIT="a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a"
TREE="1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544"
BASIS_COMMIT="0eed51343a919fdf15775ef25a3b4135dfda0519"
BASIS={
 "validation_inputs.py":(7751,"24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a","127a1b40cc6460da7ca873eac6c9264870f8d96e"),
 "frozen-validation-tree.json":(743177,"95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd","9458e9cc6e055584c13aec2c8da59136ab16df01")}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("complete validation smart Git: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):
 h=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0]));h.update(raw);return h.hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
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
 need(not path.exists()and not path.is_symlink(),"new ordinary file")
 path.parent.mkdir(parents=True,exist_ok=True)
 need(path.parent.resolve(strict=True)==path.parent,"physical parent")
 with path.open("xb")as h:h.write(raw)
 path.chmod(mode);got,physical=stable(path)
 need(got==raw and stat.S_IMODE(physical["st_mode"])==mode,"complete written bytes and exact mode")
 return physical
def dump(path,value):return put(path,encoded(value))
def relative(name):
 p=Path(name);need(type(name)is str and name and not p.is_absolute()and p.as_posix()==name and ".."not in p.parts,"canonical relative path")
 return p
def census(root,manifest):
 expected_files={r["path"]for r in manifest["entries"]if r["type"]=="blob"}
 expected_dirs={r["path"]for r in manifest["entries"]if r["type"]=="tree"}
 actual_files,actual_dirs=set(),set()
 for p in root.rglob("*"):
  mode=p.lstat().st_mode;name=p.relative_to(root).as_posix()
  need(not p.is_symlink(),"no linked validation member")
  if stat.S_ISDIR(mode):actual_dirs.add(name)
  else:need(stat.S_ISREG(mode),"regular validation member");actual_files.add(name)
 need(actual_files==expected_files and actual_dirs==expected_dirs,"entire 2829-file and 603-directory population without extras")
 return dict(files=len(actual_files),directories=len(actual_dirs),entries=len(actual_files)+len(actual_dirs))
def parse_tree(raw):
 rows={}
 for item in raw.split(bytes([0])):
  if not item:continue
  metadata,name=item.split(bytes([9]),1);mode,kind,blob=metadata.decode("ascii").split()
  name=name.decode("utf-8");relative(name);need(name not in rows,"no duplicate tree member")
  row=dict(path=name,mode=mode,type=kind,sha=blob)
  need(kind in ("blob","tree"),"complete tree kind without requesting absent blob sizes")
  rows[name]=row
 return rows
def run(output,basis_root):
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"active isolated assertions")
 need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16),"actual exact CPython3.12.16")
 need(output.is_absolute()and output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),"fresh independent output")
 need(shutil.disk_usage(output.parent).free>=21*(1<<30),"unchanged original initial21GiB deployment floor")
 os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
 output.mkdir();producer,producer_physical=stable(Path(__file__).resolve(strict=True));put(output/"executed.py",producer)
 report=dict(schema="heptatorch.complete-fixed-validation.smart-git.v2",status="FAIL_COMPLETE_VALIDATION_GIT_TRANSPORT",
  commit=COMMIT,validation_tree_sha1=TREE,expected_files=2829,expected_directories=603,expected_bytes=708963896,
  output=str(output),validation_source=str(output/"validation"),processes=[],fixed_sources={},files=[],
  credential_transport="standard Git smart HTTP with the existing gh auth git-credential helper",
  credential_values_read_or_printed=False,git_ref_writes_requested=False,compiler_executed=False,native_executed=False,
  Torch_executed=False,original35_executed=False,source_gates_executed=False,numerical_qualification_transferred=False)
 calls=0
 try:
  basis=output/"basis";basis.mkdir()
  for name,(size,digest,blob)in BASIS.items():
   raw,physical=stable(basis_root/name)
   need(len(raw)==size and sha(raw)==digest and git(raw)==blob,"entire original fixed source "+name)
   put(basis/name,raw);report["fixed_sources"][str(basis_root/name)]=dict(bytes=size,sha256=digest,git_blob_sha1=blob,physical=physical)
  reader_raw,_=stable(basis/"validation_inputs.py");reader=types.ModuleType("unchanged_original_validation_inputs")
  reader.__file__=str(basis/"validation_inputs.py");exec(compile(reader_raw,reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
  manifest_raw,_=stable(basis/"frozen-validation-tree.json");manifest=json.loads(manifest_raw);fixed=reader.verify_manifest(manifest)
  need(len(fixed)==2829 and reader.COMMIT==COMMIT and reader.TREE==TREE,"entire unchanged original manifest reader")
  git_program=shutil.which("git");gh=shutil.which("gh");need(git_program and gh,"existing standard Git and gh tools")
  environment=os.environ.copy()
  for key in list(environment):
   if key.startswith("GIT_TRACE")or key=="GIT_CURL_VERBOSE":environment.pop(key)
  environment["GIT_TERMINAL_PROMPT"]="0"
  common=[git_program,"-c","credential.helper=","-c","credential.helper=!"+gh+" auth git-credential",
          "-c","core.autocrlf=false","-c","core.hooksPath=/dev/null",
          "-c","filter.lfs.process=","-c","filter.lfs.smudge=","-c","filter.lfs.required=false"]
  def command(label,args,body=None,limit=120):
   nonlocal calls
   directory=output/"processes"/label;directory.mkdir(parents=True,exist_ok=False)
   argv=[*common,*args];dump(directory/"request.json",dict(argv=argv,timeout_seconds=limit,stdin_bytes=0 if body is None else len(body)))
   print(json.dumps(dict(stage=label,state="starting")),flush=True)
   started=time.monotonic();child=subprocess.Popen(argv,stdin=subprocess.DEVNULL if body is None else subprocess.PIPE,
    stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,process_group=0)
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
   need(child.returncode==0 and not timed_out,"complete actual Git stage "+label)
   return stdout
  repository=output/"git-repository"
  command("01-git-init",["init","--template=",str(repository)])
  prefix=["-C",str(repository)]
  command("02-origin",[*prefix,"remote","add","origin","https://github.com/"+REPOSITORY+".git"])
  command("03-promisor",[*prefix,"config","remote.origin.promisor","true"])
  command("04-filter",[*prefix,"config","remote.origin.partialclonefilter","blob:none"])
  command("05-sparse-init",[*prefix,"sparse-checkout","init","--no-cone"])
  command("06-sparse-validation",[*prefix,"sparse-checkout","set","--no-cone","/validation/"])
  command("07-exact-fetch",[*prefix,"fetch","--no-tags","--depth=1","--filter=blob:none","origin",COMMIT],limit=600)
  observed=command("08-exact-commit",[*prefix,"rev-parse","--verify",COMMIT+"^{commit}"]).decode("ascii").strip()
  need(observed==COMMIT,"exact fixed commit, never a moving branch")
  observed=command("09-validation-tree",[*prefix,"rev-parse",COMMIT+":validation"]).decode("ascii").strip()
  need(observed==TREE,"entire fixed validation tree object")
  listing=command("10-complete-tree",[*prefix,"ls-tree","-r","-t","-z","--full-tree",COMMIT,"validation"])
  actual=parse_tree(listing);expected={"validation":dict(path="validation",type="tree",mode="040000",sha=TREE)}
  for row in manifest["entries"]:
   name="validation/"+row["path"];expected[name]=dict(path=name,type=row["type"],mode=row["mode"],sha=row["sha"])
  need(actual==expected,"all original3432 entries plus the exact root Git directory")
  command("11-sparse-object-transfer",[*prefix,"checkout","--detach",COMMIT],limit=900)
  need(command("12-detached-head",[*prefix,"rev-parse","HEAD"]).decode("ascii").strip()==COMMIT,"actual detached checkout exact fixed commit")
  ordered=sorted(fixed.items());batch=b"".join((row["sha"]+"\n").encode("ascii")for name,row in ordered)
  payload=command("13-complete-blob-read",[*prefix,"cat-file","--batch"],body=batch,limit=300)
  destination=output/"validation";destination.mkdir()
  for row in sorted((r for r in manifest["entries"]if r["type"]=="tree"),key=lambda r:(len(Path(r["path"]).parts),r["path"])):
   (destination/relative(row["path"])).mkdir()
  at=0;rows=[]
  for name,row in ordered:
   end=payload.index(b"\n",at);need(payload[at:end]==(row["sha"]+" blob "+str(row["size"])).encode("ascii"),"complete original blob header "+name)
   start=end+1;finish=start+row["size"];raw=memoryview(payload)[start:finish]
   need(len(raw)==row["size"]and git(raw)==row["sha"]and payload[finish:finish+1]==b"\n","entire original object and frame delimiter "+name)
   target=destination/relative(name);mode=int(row["mode"],8)&0o777;physical=put(target,raw,mode)
   rows.append(dict(relative=name,path=str(target),bytes=len(raw),sha256=sha(raw),git_blob_sha1=row["sha"],mode=mode,physical=physical))
   at=finish+1
  need(at==len(payload),"complete original blob stream EOF")
  del raw,payload
  before=census(destination,manifest);all_files,matched,inventory=reader.inventory(destination)
  need(all_files==fixed and len(matched)==2829 and not inventory["missing"]and not inventory["mismatched"],"all whole files admitted by unchanged original inventory")
  for row in rows:
   raw,physical=stable(Path(row["path"]));wanted=matched[row["relative"]]
   need(physical==row["physical"]and tuple(physical[k]for k in FIELDS)==tuple(wanted["source_identity"]),"original and independent physical identity agreement")
   need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]==wanted["sha256"]and git(raw)==row["git_blob_sha1"]and stat.S_IMODE(physical["st_mode"])==row["mode"],"every complete payload and exact mode unchanged")
  need(census(destination,manifest)==before,"entire population remains unchanged")
  for path,row in report["fixed_sources"].items():
   raw,physical=stable(Path(path));need(physical==row["physical"]and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and git(raw)==row["git_blob_sha1"],"all complete original source inputs unchanged")
  own,own_physical=stable(Path(__file__).resolve(strict=True))
  need(own==producer and own_physical==producer_physical,"actual whole producer unchanged")
  need(shutil.disk_usage(output).free>=20*(1<<30),"unchanged original final20GiB deployment floor")
  report.update(status="PASS_COMPLETE_IMMUTABLE2829_VALIDATION_GIT_INPUTS_ONLY",files=rows,
   complete_files=len(rows),complete_bytes=sum(r["bytes"]for r in rows),original_inventory=inventory,
   complete_directory_census=before,all_whole_file_postreads_and_identities_unchanged=True,
   producer=dict(bytes=len(own),sha256=sha(own),physical=own_physical),git_calls=calls)
 except BaseException:report.update(error=traceback.format_exc(),git_calls=calls)
 raw=encoded(report);put(output/"report.json",raw);packed=gzip.compress(raw,mtime=0);need(gzip.decompress(packed)==raw,"whole result gzip CRC and EOF")
 put(output/"report.json.gz",packed);summary=dict(status=report["status"],report_bytes=len(raw),report_sha256=sha(raw),
  gzip_bytes=len(packed),gzip_sha256=sha(packed),validation_source=str(output/"validation"),git_calls=calls,compiler_executed=False,native_executed=False,Torch_executed=False)
 dump(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_IMMUTABLE2829_VALIDATION_GIT_INPUTS_ONLY"else 1
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--basis",type=Path,required=True)
 a=p.parse_args();return run(a.output,a.basis)
if __name__=="__main__":raise SystemExit(main())
