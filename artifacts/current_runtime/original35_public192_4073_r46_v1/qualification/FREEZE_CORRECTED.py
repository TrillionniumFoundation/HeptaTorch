import sys,json,pathlib,hashlib,stat,lzma
x=json.load(sys.stdin); R=pathlib.Path(x["root"]); A=R/"artifacts/current_runtime/original35_public192_4073_r46_v1"
Q=A/"qualification"; Q.mkdir(exist_ok=True)
def put(p,b):
    if p.exists():
        assert p.read_bytes()==b, str(p); return
    with p.open("xb") as f: f.write(b)
def enc(v): return (json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def phy(s): return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}
def ent(p):
    s=p.lstat(); assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, str(p)
    b=p.read_bytes(); t=p.lstat(); assert phy(s)==phy(t), str(p)
    return dict(absolute_path=str(p),repository_path=p.relative_to(R).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),mode="100644",physical=phy(s))
for a in x["authorities"].values():
    z=a["status"]; assert z["exit_code"]==0 and z["output_complete"] and z["output_durable"] and z["terminal_publication_confirmed"] and not z["timed_out"]
    q=a["streams"]; assert q["stdout"]["eof"] and q["stderr"]["eof"]
put(Q/"PROCESS_AUTHORITY.json.xz",lzma.compress(enc(x["authorities"]),preset=6))
put(Q/"FREEZE_CORRECTED.py",x["freeze_source"].encode())
put(Q/"FREEZE_INITIAL_FAILURE.json.xz",lzma.compress(enc(x["failed_freeze"]),preset=6))
tpath=A/"complete/TRANSFER.json"; t=json.loads(tpath.read_text())
assert t["status"]=="PASS",t["status"]
v=json.loads((A/"complete/VERIFICATION.json").read_text())
assert v["status"]=="PASS_LOSSLESS_COMPLETE_EVIDENCE" and v["all_original_file_bytes_and_modes_restored_and_compared"] and v["all_original_nine_physical_fields_unchanged"] and v["no_selected_member_omitted"]
assert (v["original_files"],v["original_directories"],v["original_bytes"])==(1377,397,39022095)
files={}; exclusions=[]
for rp in ["tools/current_runtime/original35_public192_profile4073_r46_v1","tools/current_runtime/original35_public192_archive4073_r46_v1"]:
    for p in sorted((R/rp).rglob("*")):
        if p.is_dir(): continue
        if "__pycache__" in p.parts or p.suffix==".pyc":
            exclusions.append(str(p.relative_to(R)));continue
        e=ent(p);files[e["repository_path"]]=e
for p in [A/"README.md",A/"QUALIFICATION.json",A/"EXTERNAL_INPUTS.json.xz",tpath,Q/"PROCESS_AUTHORITY.json.xz",Q/"FREEZE.py",Q/"FREEZE_CORRECTED.py",Q/"FREEZE_INITIAL_FAILURE.json.xz"]:
    e=ent(p);files[e["repository_path"]]=e
for k,f in t["files"].items():
    e=ent(pathlib.Path(f["absolute_path"]))
    for z in ("bytes","sha256","git_blob_sha1","mode","repository_path"): assert e[z]==f[z],(k,z,e[z],f[z])
    assert k==e["repository_path"]
    files[k]=e
for f in files.values():
    e=ent(pathlib.Path(f["absolute_path"]));assert e==f,f["repository_path"]
out=dict(schema="heptatorch.original1924073.source-transfer.r46.v1",status="PASS_FROZEN_PUBLICATION",counts=dict(files=len(files),bytes=sum(f["bytes"] for f in files.values())),files=files,source_publish_exclusions=exclusions,complete_archive_verification=v,all_publication_bytes_and_nine_physical_fields_rechecked=True,no_git_commit_or_ref_updated=True)
put(A/"SOURCE_TRANSFER.json",enc(out))
state=R/"build/root-transport-recovery-r46-v1";state.mkdir(exist_ok=True)
put(state/"FRONTEND-UPLOAD-RECOVERED-0001.json",enc(x["frontend_recovered"]))
e=ent(A/"SOURCE_TRANSFER.json")
print(json.dumps(dict(status=out["status"],files=len(files),bytes=out["counts"]["bytes"],manifest=e,source_publish_exclusions=exclusions),sort_keys=True))
