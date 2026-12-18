import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
base=Path("/workspace/scratch/c10d27f434b9/branch252-hosted-reference-v1")
out=base/"artifact-controls-preservation-v1"
assert not out.exists()
out.mkdir()
root=out/"originals"
root.mkdir()
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pin(p):
    s=p.stat()
    return {"bytes":s.st_size,"sha256":sha(p)}
def save(p,x):
    p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
old=base/"artifact-reader-v1/read_artifact.py"
new=base/"artifact-reader-v2/read_artifact.py"
proof=json.loads((base/"artifact-reader-v2/source-inverse.json").read_bytes())
before={str(p):pin(p) for p in (old,new)}
text=new.read_text()
for e in reversed(proof["edits"]):
    assert text.count(e["after"])==1
    text=text.replace(e["after"],e["before"])
assert text.encode()==old.read_bytes()
text=old.read_text()
for e in proof["edits"]:
    assert text.count(e["before"])==1
    text=text.replace(e["before"],e["after"])
assert text.encode()==new.read_bytes()
assert {str(p):pin(p) for p in (old,new)}==before
save(root/"actual-source-inverse.json",{"status":"PASS_COMPLETE_PYTHON_SOURCE_INVERSE","inputs":before,"insertions":len(proof["edits"]),"whole_inverse_and_forward_equal":True,"Torch_executed":False,"native_HIA_executed":False})
for rel,name in [("artifact-reader-v1/read_artifact.py","read_artifact.initial.py"),("artifact-reader-v2/read_artifact.py","read_artifact.py"),("artifact-reader-v1/controls.py","controls.py"),("artifact-reader-v2/source-inverse.json","source-inverse.json"),("repository/tools/ci/package_evidence_v1.py","package_evidence_v1.py"),("repository/.github/workflows/torch-overlap-branch252-reference-v1.yml","workflow.yml")]:
    src=base/rel
    dst=root/name
    shutil.copy2(src,dst)
    assert pin(src)==pin(dst)
for source,dest in [(base/"artifact-reader-v1/controls-initial-v1",root/"initial-failure"),(base/"artifact-reader-v2/controls-actual-v2",root/"corrected-controls")]:
    shutil.copytree(source,dest,symlinks=True,copy_function=shutil.copy2)
initial=json.loads((root/"initial-failure/report.json").read_bytes())
corrected=json.loads((root/"corrected-controls/report.json").read_bytes())
assert initial["status"]=="FAIL_REAL_FILE_ARCHIVE_CONTROLS"
assert initial["failed_controls"]==["outer_ZIP_trailing_nonzero","tar_trailing_nonzero"]
assert corrected["status"]=="PASS_REAL_FILE_ARCHIVE_CONTROLS_ONLY" and corrected["failed_controls"]==[]
assert [(x["id"],x["expect_accept"],x["expected_error_marker"]) for x in initial["controls"]]==[(x["id"],x["expect_accept"],x["expected_error_marker"]) for x in corrected["controls"]]
assert corrected["positive_controls"]==2 and corrected["rejection_controls"]==21
assert all(x["reference_qualified"] in (None,False) for x in corrected["controls"])
assert not corrected["real252_report_consumed"] and not corrected["Torch_executed"] and not corrected["HIA_native_executed"]
save(root/"population-inverse.json",{"status":"PASS_IDENTICAL23_CONTROL_POPULATION","positive":2,"rejection":21,"source_only":True,"initial_failure_preserved":True,"fixed_original_reader_and_torch_observer_unchanged":True})
archive=out/"HeptaTorch_Branch252_ArchiveReader_CompleteControls_v1.tar.gz"
argv=[sys.executable,"-I","-S","-B",str(root/"package_evidence_v1.py"),"--root",str(root),"--output",str(archive)]
p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
(out/"package.stdout").write_bytes(p.stdout)
(out/"package.stderr").write_bytes(p.stderr)
terminal={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"timeout_seconds":120,"stdout":pin(out/"package.stdout"),"stderr":pin(out/"package.stderr")}
save(out/"package-terminal.json",terminal)
assert p.returncode==0 and p.stderr==b""
v=json.loads((out/(archive.name+".verification.json")).read_bytes())
assert v["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK" and v["exclusions"]==[]
print(json.dumps({"status":"PASS_COMPLETE_READER_CONTROLS_PRESERVED","archive":pin(archive),"verification":v,"initial_failed_controls":initial["failed_controls"],"corrected_controls":23,"real252_report_consumed":False},sort_keys=True))
