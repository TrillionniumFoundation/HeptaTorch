import hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross2230-publication-git-v1");assert root.is_dir();os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
(root/"publish-001-payload.json").open("xb").write(payload_raw);(root/"publish-001-coordinator.py").open("x").write(sys.argv[1])
a=(root/"publish-001-quiet.stdout").open("xb");b=(root/"publish-001-quiet.stderr").open("xb");os.dup2(a.fileno(),1);os.dup2(b.fileno(),2)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=sha(raw))
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
report=dict(schema="heptatorch.cross2230.final-raw-parts-publication.v1",status="STAGING")
try:
 source=root/"source";publisher=source/"publisher.py";assert identity(publisher)==dict(bytes=9243,sha256="b7f4901a9238e8e32324b96e9b8f6a8e930b232b9c84e546e5be61dc9184966c")
 for p in source.iterdir():compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
 spec=importlib.util.spec_from_file_location("cross2230_publisher_preflight",publisher);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 derived,proof=module.derive();compile(derived,str(source/"frozen_publisher.py")+":derived","exec",dont_inherit=True,optimize=0)
 report["whole_source_inverse"]=proof
 report["source_files"]={p.name:identity(p)for p in source.iterdir()};assert report["source_files"]==json.loads((root/"publish-000-coordinator-report.json").read_bytes())["source_files"]
 archive_root=Path("/home/qian-qi/heptatorch-1b03-cross2230-complete-publication-v1")
 receipt_path=archive_root/"archive-receipt.json";assert identity(receipt_path)["sha256"]=="8b6fd33e8bdc1ebf2739789f7b625947ba7a389cae63e3ae3244a6beaf63a3fb"
 receipt=json.loads(receipt_path.read_bytes());assert receipt["status"]=="PASS_COMPLETE_ARCHIVE_READBACK"
 part=receipt["archive_parts"][1];assert part["offset"]==67108864 and part["bytes"]==17252660 and part["sha256"]=="08380b89af15f461f405d2f17fa259af9d7fd192663fec2c6ad47c8881ba08cb"
 assert identity(part["path"])=={k:part[k]for k in("bytes","sha256")}
 entries=[(Path(part["path"]),{k:part[k]for k in("bytes","sha256")}),
  (archive_root/"files.json",{k:receipt["manifest"][k]for k in("bytes","sha256")}),
  (receipt_path,dict(bytes=3507,sha256="8b6fd33e8bdc1ebf2739789f7b625947ba7a389cae63e3ae3244a6beaf63a3fb"))]
 files=[]
 for path,pin in entries:
  assert identity(path)==pin
  files.append(dict(path="evidence/cross-family2230-complete/"+path.name,source=str(path),**pin))
 manifest=dict(schema="heptatorch.cross2230.explicit-publication-members.v1",parent="18ba55e6439c682af3d9d7d502e1dbc919b49e4f",
  archive_sha256=receipt["archive"]["sha256"],exact_paths=[x["path"]for x in files],files=files)
 manifest_path=root/"publish-001-manifest.json";save(manifest_path,manifest);manifest_path.chmod(0o400)
 argv=["/usr/bin/python3.12","-I","-S","-B",str(publisher),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
  "--manifest",str(manifest_path),"--output",str(root/"run-001"),"--objects",str(root/"objects"),
  "--parent",manifest["parent"],"--branch","codex/hia-cross-family2230-full-raw-20261214",
  "--message","Mixed217220 complete88: remaining exact archive bytes, complete5804-file census and full readback receipt"]
 folder=root/"processes/publish-001";folder.mkdir(parents=True);report.update(status="RUNNING_ACTUAL_GIT_PUBLICATION",argv=argv,manifest=identity(manifest_path));save(root/"publish-001-coordinator-report.json",report)
 tick=time.monotonic()
 with(folder/"stdout").open("xb")as out,(folder/"stderr").open("xb")as err:
  with subprocess.Popen(argv,stdout=out,stderr=err,stdin=subprocess.DEVNULL,cwd=root,start_new_session=True)as child:
   try:code=child.wait(timeout=7200)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait();report["timed_out"]=True
 report["process"]=dict(argv=argv,exit_code=code,elapsed_seconds=time.monotonic()-tick,stdout=identity(folder/"stdout"),stderr=identity(folder/"stderr"),stdout_EOF=True,stderr_EOF=True)
 save(folder/"process.json",report["process"]);assert code==0 and not report.get("timed_out"),report["process"]
 published=json.loads((root/"run-001/report.json").read_bytes());assert published["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
 assert published["remote_readback"]==published["commit"]and published["shared_worktree_not_modified"]
 assert report["source_files"]=={p.name:identity(p)for p in source.iterdir()}
 report.update(status="PASS_COMPLETE_ARCHIVE_TWO_PARTS_PUSHED_AND_READ_BACK",commit=published["commit"],git_report=identity(root/"run-001/report.json"),
  all_git_processes=identity(root/"run-001/all-git-processes.json"),shared_checkout_untouched=True)
except BaseException as error:report.update(status="FAIL_OR_INDETERMINATE_PUBLICATION",error=str(error),traceback=traceback.format_exc());raise
finally:save(root/"publish-001-coordinator-report.json",report)
