#!/usr/bin/env python3
"""Assemble exact original and E48 source inputs; never execute candidate code."""
import argparse,gzip,hashlib,json,os,shutil,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCKS={
 "foundation.py":(18829,"b17952c0a8f8809d16d6cc1d623b7a026013587fbc0f61c4530db2ed76ed9fed"),
 "foundation-manifest.json":(680860,"873fe0fe9bf60b8f471d314deacb9310a206e7945ec7f4e0706ca74379aafcd3"),
 "foundation-report.json":(1778311,"88baa2a45375a8e89fef97bd120e17c9315a7d5a98ad61588c2a8c77c7c26719"),
 "supplement-manifest.json":(31459,"14215b4479da3441c4d9c977cfa2a68d1582641c41aeb1c9ebb81809c9ba92f0"),
 "components-manifest.json":(80560,"45f49dbcb3731be1bb8c432268694e634b00cf34e65780932cc07413d6b9ec4f"),
 "materializer-files.json":(221638,"531c196e2b7a5ad6e7767dd7fd85109a9ea7197c765dd5adc607e482d680d45d")}
FOUNDATION=Path("/tmp/heptatorch-noalias-original35-deployment-c10d-v3/foundation-v1/repository")
COMPONENTS=Path("/tmp/heptatorch-noalias-original35-components-c10d-v1/repository")
ORIGINAL_REF="0eed51343a919fdf15775ef25a3b4135dfda0519"
MATERIALIZER_REF="c1ec40b2828facded0424b8eec0593437858cf50"
PYTHON="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
PYTHON_SHA="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("E48 complete input assembly: "+message)
def load_inputs():
 raw=(HERE/"foundation.py").read_bytes()
 need((len(raw),sha(raw))==LOCKS["foundation.py"],"whole original source helper")
 f=types.ModuleType("fixed_foundation_helpers");f.__file__=str(HERE/"foundation.py")
 exec(compile(raw,f.__file__,"exec",dont_inherit=True,optimize=0),f.__dict__)
 data={};records={}
 for name,pin in LOCKS.items():
  body,physical=f.stable(HERE/name);need((len(body),sha(body))==pin,"whole fixed input "+name)
  data[name]=body;records[name]=dict(path=str(HERE/name),bytes=len(body),sha256=sha(body),physical=physical)
 return f,data,records
def inventory(f,data):
 foundation=json.loads(data["foundation-manifest.json"]);original=f.verify_manifest(foundation)
 report=json.loads(data["foundation-report.json"])
 need(report["status"]=="PASS_FIXED_ORIGINAL_SOURCE_INPUT_DEPLOYMENT_ONLY"and report["complete_files"]==2130
      and report["complete_bytes"]==52242980 and report["repository"]==str(FOUNDATION),"complete actual foundation")
 prior={r["relative"]:r for r in report["files"]}
 need(len(prior)==2130 and set(prior)==set(original),"all actual foundation records")
 for name,pin in original.items():
  need(all(prior[name][k]==pin[k]for k in ("bytes","git_blob_sha1","mode")),"actual original Git byte identity")
  if "sha256"in pin:need(prior[name]["sha256"]==pin["sha256"],"all original independent SHA contracts")
 supplement=json.loads(data["supplement-manifest.json"])
 need(supplement["commit"]==ORIGINAL_REF and supplement["expected_files"]==83
      and supplement["expected_bytes"]==5901505 and len(supplement["files"])==83,"complete supplemental originals")
 components=json.loads(data["components-manifest.json"])
 need(components["files_count"]==len(components["files"])==209 and components["files_bytes"]==6170795
      and components["source_sha256"]=="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d","whole E48 components")
 materializer=json.loads(data["materializer-files.json"]);need(len(materializer)==496,"all materializer source and test dependencies")
 groups={"foundation":{n:{**p,"sha256":prior[n]["sha256"]}for n,p in original.items()},
         "supplement":supplement["files"],"components":{r["path"]:r for r in components["files"]},
         "materializer":{r["path"]:r for r in materializer}}
 merged={};overlap=[]
 for role,rows in groups.items():
  for name,pin in rows.items():
   f.relative(name);need(type(pin["bytes"])is int and pin["bytes"]>=0 and pin["mode"]in(0o644,0o755)
     and f.digest_text(pin["git_blob_sha1"],40)and f.digest_text(pin["sha256"],64),"whole ordinary input pin")
   normalized={k:pin[k]for k in ("bytes","git_blob_sha1","sha256","mode")}
   if name in merged:
    need(all(merged[name][k]==v for k,v in normalized.items()),"all overlapping origins agree exactly: "+name)
    merged[name]["origins"].append(role);overlap.append(dict(path=name,role=role))
   else:merged[name]=dict(**normalized,origins=[role])
 need(len(merged)==2907 and sum(r["bytes"]for r in merged.values())==75748810 and len(overlap)==11,"complete exact combined population")
 return groups,merged,prior,overlap
def run(output):
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"active exact -I -S -B checks")
 need(sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==PYTHON,"fixed independent CPython3.12.16")
 f,data,input_records=load_inputs();groups,merged,prior,overlap=inventory(f,data)
 producer,producer_id=f.stable(Path(__file__).resolve());python_raw,python_id=f.stable(Path(PYTHON))
 need(len(python_raw)==13363368 and sha(python_raw)==PYTHON_SHA,"complete frozen Python binary")
 output=output.absolute()
 need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
      and not any(output.is_relative_to(p)for p in (FOUNDATION,COMPONENTS,HERE)),"fresh separate assembly root")
 need(shutil.disk_usage(output.parent).free>=21*(1<<30),"original initial21GiB free-space floor")
 old_umask=os.umask(0o022);os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});output.mkdir()
 report=dict(schema="heptatorch.noalias-original35.complete-input-assembly.v1",status="FAIL_INPUT_ASSEMBLY_ONLY",
  output=str(output),repository=str(output/"repository"),processes=[],inputs=input_records,files=[],overlapping_origins=overlap,
  original_umask=old_umask,explicit_umask=0o022,original_foundation_report_sha256=LOCKS["foundation-report.json"][1],
  foundation_source_commit="84ac262e22259657c9bef6c42a6b3a71a21dff18",supplement_manifest_commit="8f2554f75ad3f0f5f032e33cc7c6d1b1d731c3e4",
  components_deployment_commit="c4ce87097d5bed2eb294ba6d940f1ef7532d2508",materializer_commit=MATERIALIZER_REF,
  credential_values_read_or_printed=False,git_remote_refs_written=False,original_reference_or_qualification_credited=False,
  compiler_executed=False,native_executed=False,Torch_executed=False,original33_executed=False,original35_executed=False,F64_executed=False)
 f.put(output/"executed.py",producer)
 for name,body in data.items():f.put(output/"input-manifests"/name,body)
 calls=0;source_observations=[];records={};entities=set()
 try:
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
   f.dump(directory/"request.json",dict(argv=argv,timeout_seconds=limit,stdin_bytes=0 if body is None else len(body)))
   if body is not None:f.put(directory/"stdin",body)
   print(json.dumps(dict(stage=label,state="starting")),flush=True);started=time.monotonic()
   child=subprocess.Popen(argv,stdin=subprocess.DEVNULL if body is None else subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,process_group=0)
   timed_out=False
   try:stdout,stderr=child.communicate(body,timeout=limit)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(child.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    stdout,stderr=child.communicate()
   f.put(directory/"stdout",stdout);f.put(directory/"stderr",stderr)
   terminal=dict(argv=argv,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
    stdout=dict(bytes=len(stdout),sha256=sha(stdout)),stderr=dict(bytes=len(stderr),sha256=sha(stderr)),
    stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started)
   f.dump(directory/"terminal.json",terminal);report["processes"].append(dict(name=label,**terminal));calls+=1
   print(json.dumps(dict(stage=label,state="terminal",exit_code=child.returncode,timed_out=timed_out)),flush=True)
   need(child.returncode==0 and not timed_out,"complete actual Git stage "+label);return stdout
  repository=output/"repository";repository.mkdir()
  def accept(name,pin,raw):
   f.verify_payload(name,pin,raw);target=repository/f.relative(name)
   if name in records:
    current,current_id=f.stable(target)
    need(current==raw and current_id==records[name]["physical"],"whole-byte agreement of overlapping input origins")
    return
   physical=f.put(target,raw,pin["mode"]);entity=(physical["st_dev"],physical["st_ino"])
   need(entity not in entities,"independent destination physical file");entities.add(entity)
   records[name]=dict(relative=name,path=str(target),bytes=len(raw),sha256=sha(raw),git_blob_sha1=pin["git_blob_sha1"],mode=pin["mode"],physical=physical,origins=merged[name]["origins"])
  source_censuses={}
  for role,root in (("foundation",FOUNDATION),("components",COMPONENTS)):
   source_censuses[role]=f.census(root,groups[role],allow_git=role=="foundation")
   for name,pin in sorted(groups[role].items()):
    path=root/f.relative(name);raw,physical=f.stable(path);f.verify_payload(name,pin,raw)
    if role=="foundation":need(physical==prior[name]["physical"],"original actual foundation physical identity remains")
    source_observations.append(dict(role=role,path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=f.git(raw),mode=stat.S_IMODE(physical["st_mode"]),physical=physical))
    need(stat.S_IMODE(physical["st_mode"])==pin["mode"],"source mode remains original")
    accept(name,pin,raw)
  database=output/"fixed-object-database.git";command("01-git-init",["init","--bare","--template=",str(database)]);prefix=["--git-dir="+str(database)]
  command("02-origin",[*prefix,"remote","add","origin","https://github.com/TrillionniumFoundation/HeptaTorch.git"])
  command("03-promisor",[*prefix,"config","remote.origin.promisor","true"])
  command("04-filter",[*prefix,"config","remote.origin.partialclonefilter","blob:none"])
  for role,ref in (("supplement",ORIGINAL_REF),("materializer",MATERIALIZER_REF)):
   rows=groups[role]
   command(role+"-fixed-fetch",[*prefix,"fetch","--no-tags","--depth=1","--filter=blob:none","origin",ref],limit=600)
   need(command(role+"-fixed-commit",[*prefix,"rev-parse","--verify",ref+"^{commit}"]).decode().strip()==ref,"immutable requested commit")
   listing=command(role+"-entire-fixed-paths",[*prefix,"ls-tree","-r","-z","--full-tree",ref,"--",*sorted(rows)])
   expected={name:dict(mode="100755"if pin["mode"]==0o755 else"100644",type="blob",sha=pin["git_blob_sha1"])for name,pin in rows.items()}
   need(f.parse_tree(listing)==expected,"complete Git path/mode/object membership for "+role)
   batches=f.object_batches(rows)
   report.setdefault("bounded_object_requests",{})[role]=dict(batches=batches,max_objects=f.MAX_BATCH_OBJECTS,max_bytes=f.MAX_BATCH_BYTES,automatic_retries=0)
   for index,batch in enumerate(batches):
    wants=b"".join((r["sha"]+"\n").encode()for r in batch)
    command(role+"-object-batch-"+str(index).zfill(3),[*prefix,"-c","fetch.negotiationAlgorithm=noop","fetch","origin","--no-tags","--no-write-fetch-head","--recurse-submodules=no","--filter=blob:none","--stdin"],body=wants,limit=600)
   body=b"".join((pin["git_blob_sha1"]+"\n").encode()for name,pin in sorted(rows.items()))
   payload=command(role+"-complete-payload",[*prefix,"cat-file","--batch"],body=body,limit=300)
   f.consume_payload(payload,rows,accept);del payload
  need(set(records)==set(merged),"every fixed original/component/materializer input materialized")
  before=f.census(repository,merged)
  command("tracking-init",["init","--template=",str(repository)]);local=["-C",str(repository)]
  command("tracking-all-inputs",[*local,"add","--force","--all"],limit=300)
  listing=command("tracking-entire-index",[*local,"ls-files","--stage","-z"]);tracked={}
  need(listing.endswith(bytes([0])),"whole local index EOF")
  for item in listing.split(bytes([0])):
   if not item:continue
   metadata,name=item.split(bytes([9]),1);mode,oid,stage=metadata.decode().split();name=name.decode()
   need(stage=="0"and name not in tracked,"one ordinary tracked file")
   tracked[name]=dict(mode=mode,sha=oid)
  need(tracked=={name:dict(mode="100755"if pin["mode"]==0o755 else"100644",sha=pin["git_blob_sha1"])for name,pin in merged.items()},"exact complete local index")
  for name,row in records.items():
   raw,physical=f.stable(Path(row["path"]));f.verify_payload(name,merged[name],raw)
   need(physical==row["physical"]and stat.S_IMODE(physical["st_mode"])==row["mode"],"whole final physical postread")
  need(f.census(repository,merged,allow_git=True)==before,"complete final census after local tracking")
  source_entities=set()
  for row in source_observations:
   raw,physical=f.stable(Path(row["path"]))
   need(physical==row["physical"]and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and f.git(raw)==row["git_blob_sha1"],"every source input unchanged")
   source_entities.add((physical["st_dev"],physical["st_ino"]))
  need(not entities.intersection(source_entities),"independent final copies never hardlinked to old input trees")
  for role,root in (("foundation",FOUNDATION),("components",COMPONENTS)):
   need(f.census(root,groups[role],allow_git=role=="foundation")==source_censuses[role],"original source census unchanged")
  for name,body in data.items():
   need(f.stable(HERE/name)==(body,input_records[name]["physical"]),"all immutable manifests/helper unchanged")
  need(f.stable(Path(__file__).resolve())==(producer,producer_id)and f.stable(Path(PYTHON))==(python_raw,python_id),"actual producer and fixed Python unchanged")
  need(shutil.disk_usage(output).free>=20*(1<<30),"original final20GiB free-space floor")
  report.update(status="PASS_COMPLETE_FIXED_INPUT_ASSEMBLY_ONLY",files=[records[n]for n in sorted(records)],source_observations=source_observations,
   source_censuses=source_censuses,complete_census=before,complete_files=len(records),complete_bytes=sum(r["bytes"]for r in records.values()),
   all_complete_original_and_new_source_bytes_modes_git_physical_and_census_postreads=True,independent_files=True,
   git_local_index_exact=True,original_populations_preserved=True,materializer_source_files=496,materializer_tool_dependency_paths=486)
 except BaseException:report["error"]=traceback.format_exc()
 report["git_calls"]=calls
 raw=f.encoded(report);f.put(output/"report.json",raw);packed=gzip.compress(raw,mtime=0)
 need(gzip.decompress(packed)==raw,"whole report compression");f.put(output/"report.json.gz",packed)
 summary=dict(status=report["status"],repository=str(output/"repository"),report_bytes=len(raw),report_sha256=sha(raw),
  gzip_bytes=len(packed),gzip_sha256=sha(packed),git_calls=calls,compiler_executed=False,native_executed=False,Torch_executed=False,
  original33_executed=False,original35_executed=False,F64_executed=False)
 f.dump(output/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_FIXED_INPUT_ASSEMBLY_ONLY"else 1
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--output",type=Path,required=True)
 return run(p.parse_args().output)
if __name__=="__main__":raise SystemExit(main())
