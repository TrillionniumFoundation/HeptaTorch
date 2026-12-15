"""Publish both complete Saved supplement objects through two exact bounded Git commits."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
BASE=Path("/home/qian-qi/heptatorch-1b03-saved-domain-complete-publication-v3")
SOURCE=BASE/"git-source"
PUBLISHER=SOURCE/"publisher.py"
REPOSITORY=Path("/home/qian-qi/heptatorch-1b03-run/repo")
BRANCH="codex/hia-common2019-saved-domain-raw-20261215"
PARENT="ac94a27244a28bddcc5751f41a3b687aa9271bc0"
EXPECTED_PUBLISHER="9e2f06485ae6a94a9ca2e7f5b66fe5910678bd144fdaa2eb86481269b05b696d"
def pin(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,x):
 with Path(p).open("x")as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
assert pin(PUBLISHER)["sha256"]==EXPECTED_PUBLISHER
authority=json.loads((SOURCE/"archive-authority.json").read_bytes())
assert authority["status"]["state"]=="succeeded" and authority["status"]["exit_code"]==0
assert authority["status"]["output_complete"] and authority["status"]["output_durable"]
assert authority["streams"]["stdout"]["eof"] and authority["streams"]["stderr"]["eof"]
assert authority["streams"]["stderr"]["size"]==0
parent=PARENT
reports=[]
for number in (1,2):
 out=BASE/("publication-phase-"+str(number))
 argv=[sys.executable,"-I","-S","-B",str(PUBLISHER),"--repository",str(REPOSITORY),
 "--manifest",str(SOURCE/("manifest-phase-"+str(number)+".json")),
 "--output",str(out),"--objects",str(BASE/("git-objects-phase-"+str(number))),
 "--parent",parent,"--branch",BRANCH,
 "--message","Publish Saved field supplement complete original evidence phase "+str(number)]
 if number==1:argv.append("--create-branch")
 start=time.monotonic()
 proc=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (SOURCE/("phase-"+str(number)+".stdout")).write_bytes(proc.stdout)
 (SOURCE/("phase-"+str(number)+".stderr")).write_bytes(proc.stderr)
 receipt=dict(argv=argv,exit_code=proc.returncode,elapsed_seconds=time.monotonic()-start,
 stdout=pin(SOURCE/("phase-"+str(number)+".stdout")),stderr=pin(SOURCE/("phase-"+str(number)+".stderr")),
 stdout_EOF=True,stderr_EOF=True)
 dump(SOURCE/("phase-"+str(number)+"-process.json"),receipt)
 assert proc.returncode==0,(number,proc.returncode)
 result=json.loads((out/"report.json").read_bytes())
 assert result["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
 assert result["parent"]==parent and result["remote_readback"]==result["commit"]
 assert result["checkout_head_before"]==result["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
 assert result["real_index_before"]==result["real_index_after"]
 assert result["shared_worktree_not_modified"]
 reports.append(dict(phase=number,commit=result["commit"],tree=result["tree"],
 files=result["staged"],process=receipt,report=pin(out/"report.json")))
 parent=result["commit"]
 print(proc.stdout.decode("utf-8"),end="",flush=True)
assert pin(PUBLISHER)["sha256"]==EXPECTED_PUBLISHER
summary=dict(status="PASS_BOTH_COMPLETE_SAVED_DOMAIN_PUBLICATION_PHASES",branch=BRANCH,parent=PARENT,
 final_commit=parent,phases=reports,complete_archive_and_manifest_published=True,source_index_and_worktree_unchanged=True,
 new_native_or_Torch_executed=False)
dump(SOURCE/"publication-driver-report.json",summary)
print(json.dumps(dict(status=summary["status"],branch=BRANCH,final_commit=parent,phases=2),sort_keys=True),flush=True)
