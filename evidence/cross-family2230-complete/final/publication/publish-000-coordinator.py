import hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross2230-publication-git-v1");assert root.is_dir();os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
(root/"publish-000-payload.json").open("xb").write(payload_raw);(root/"publish-000-coordinator.py").open("x").write(sys.argv[1])
a=(root/"publish-000-quiet.stdout").open("xb");b=(root/"publish-000-quiet.stderr").open("xb");os.dup2(a.fileno(),1);os.dup2(b.fileno(),2)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=sha(raw))
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
report=dict(schema="heptatorch.cross2230.first-raw-part-publication.v1",status="STAGING")
try:
 source=root/"source";publisher=source/"publisher.py";publisher.open("x").write(payload["publisher"]);publisher.chmod(0o400)
 for p in source.iterdir():compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
 spec=importlib.util.spec_from_file_location("cross2230_publisher_preflight",publisher);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 derived,proof=module.derive();compile(derived,str(source/"frozen_publisher.py")+":derived","exec",dont_inherit=True,optimize=0)
 report["whole_source_inverse"]=proof
 report["source_files"]={p.name:identity(p)for p in source.iterdir()};save(root/"publisher-source-staging-final.json",report["source_files"])
 archive_root=Path("/home/qian-qi/heptatorch-1b03-cross2230-complete-publication-v1")
 receipt_path=archive_root/"archive-receipt.json";assert identity(receipt_path)["sha256"]=="8b6fd33e8bdc1ebf2739789f7b625947ba7a389cae63e3ae3244a6beaf63a3fb"
 receipt=json.loads(receipt_path.read_bytes());assert receipt["status"]=="PASS_COMPLETE_ARCHIVE_READBACK"
 part=receipt["archive_parts"][0];assert part["offset"]==0 and part["bytes"]==67108864 and part["sha256"]=="dbd5648db31b68133c8e4b0523dddd2136fac8e8a38f899cb8eb57dfe1069aa5"
 assert identity(part["path"])=={k:part[k]for k in("bytes","sha256")}
 gitpath="evidence/cross-family2230-complete/complete.tar.xz.part-000"
 manifest=dict(schema="heptatorch.cross2230.explicit-publication-members.v1",parent="da191c69699db2c4160474cdc623c57910b630bf",
  archive_sha256=receipt["archive"]["sha256"],exact_paths=[gitpath],files=[dict(path=gitpath,source=part["path"],bytes=part["bytes"],sha256=part["sha256"])])
 manifest_path=root/"publish-000-manifest.json";save(manifest_path,manifest);manifest_path.chmod(0o400)
 argv=["/usr/bin/python3.12","-I","-S","-B",str(publisher),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
  "--manifest",str(manifest_path),"--output",str(root/"run-000"),"--objects",str(root/"objects"),
  "--parent",manifest["parent"],"--branch","codex/hia-cross-family2230-full-raw-20261214",
  "--message","Mixed217220 complete88: exact first64MiB raw archive part, all original failures retained","--create-branch"]
 folder=root/"processes/publish-000";folder.mkdir(parents=True);report.update(status="RUNNING_ACTUAL_GIT_PUBLICATION",argv=argv,manifest=identity(manifest_path));save(root/"publish-000-coordinator-report.json",report)
 tick=time.monotonic()
 with(folder/"stdout").open("xb")as out,(folder/"stderr").open("xb")as err:
  with subprocess.Popen(argv,stdout=out,stderr=err,stdin=subprocess.DEVNULL,cwd=root,start_new_session=True)as child:
   try:code=child.wait(timeout=7200)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait();report["timed_out"]=True
 report["process"]=dict(argv=argv,exit_code=code,elapsed_seconds=time.monotonic()-tick,stdout=identity(folder/"stdout"),stderr=identity(folder/"stderr"),stdout_EOF=True,stderr_EOF=True)
 save(folder/"process.json",report["process"]);assert code==0 and not report.get("timed_out"),report["process"]
 published=json.loads((root/"run-000/report.json").read_bytes());assert published["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
 assert published["remote_readback"]==published["commit"]and published["shared_worktree_not_modified"]
 assert report["source_files"]=={p.name:identity(p)for p in source.iterdir()}
 report.update(status="PASS_FIRST_ARCHIVE_PART_PUSHED_AND_READ_BACK",commit=published["commit"],git_report=identity(root/"run-000/report.json"),
  all_git_processes=identity(root/"run-000/all-git-processes.json"),shared_checkout_untouched=True)
except BaseException as error:report.update(status="FAIL_OR_INDETERMINATE_PUBLICATION",error=str(error),traceback=traceback.format_exc());raise
finally:save(root/"publish-000-coordinator-report.json",report)
